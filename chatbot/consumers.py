import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser

from .models import ChatSession, Message, ConversationAnalytics
from .services import ChatbotService
from .utils import get_client_ip, generate_session_id

logger = logging.getLogger('chatbot')

class ChatConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time chat"""
    
    async def connect(self):
        """Handle WebSocket connection"""
        self.chat_type = self.scope['url_route']['kwargs'].get('chat_type', 'general')
        self.session_id = None
        
        # Accept the connection
        await self.accept()
        
        # Send welcome message
        await self.send_text_message({
            'type': 'connection',
            'message': 'Connected to chat server',
            'chat_type': self.chat_type
        })
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection"""
        logger.info(f"WebSocket disconnected: {close_code}")
    
    async def receive(self, text_data):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type', 'message')
            
            if message_type == 'create_session':
                await self.handle_create_session(data)
            elif message_type == 'message':
                await self.handle_message(data)
            elif message_type == 'typing':
                await self.handle_typing(data)
            else:
                await self.send_error_message('Unknown message type')
                
        except json.JSONDecodeError:
            await self.send_error_message('Invalid JSON format')
        except Exception as e:
            logger.error(f"Error receiving message: {str(e)}")
            await self.send_error_message(str(e))
    
    async def handle_create_session(self, data):
        """Handle session creation"""
        try:
            # Generate session ID
            self.session_id = generate_session_id()
            
            # Get user from scope if authenticated
            user = self.scope.get('user', AnonymousUser())
            
            # Create session in database
            session = await self.create_chat_session(
                session_id=self.session_id,
                user=user if user.is_authenticated else None,
                chat_type=self.chat_type,
                ip_address=self.get_client_ip_from_scope(),
                user_agent=self.get_user_agent_from_scope()
            )
            
            # Create analytics
            await self.create_conversation_analytics(session)
            
            # Send session info back
            await self.send_text_message({
                'type': 'session_created',
                'session_id': self.session_id,
                'chat_type': self.chat_type
            })
            
        except Exception as e:
            logger.error(f"Error creating session: {str(e)}")
            await self.send_error_message('Failed to create session')
    
    async def handle_message(self, data):
        """Handle chat messages"""
        try:
            message_content = data.get('message', '')
            
            if not message_content:
                await self.send_error_message('Message cannot be empty')
                return
            
            if not self.session_id:
                await self.send_error_message('No active session')
                return
            
            # Get session
            session = await self.get_chat_session(self.session_id)
            if not session:
                await self.send_error_message('Invalid session')
                return
            
            # Save user message
            user_message = await self.create_message(
                session=session,
                message_type='user',
                content=message_content
            )
            
            # Get bot response
            chatbot_service = ChatbotService()
            bot_response = await self.get_bot_response(
                message=message_content,
                chat_type=self.chat_type,
                session=session
            )
            
            # Save bot response
            bot_message = await self.create_message(
                session=session,
                message_type='bot',
                content=bot_response
            )
            
            # Update analytics
            await self.update_analytics(session)
            
            # Send bot response
            await self.send_text_message({
                'type': 'bot_response',
                'message': bot_response,
                'message_id': str(bot_message.id),
                'session_id': self.session_id
            })
            
        except Exception as e:
            logger.error(f"Error handling message: {str(e)}")
            await self.send_error_message('Failed to process message')
    
    async def handle_typing(self, data):
        """Handle typing indicators"""
        # Broadcast typing indicator to other users in the same session
        await self.send_text_message({
            'type': 'typing',
            'is_typing': data.get('is_typing', False)
        })
    
    async def send_text_message(self, data):
        """Send text message to WebSocket"""
        await self.send(text_data=json.dumps(data))
    
    async def send_error_message(self, error_message):
        """Send error message to WebSocket"""
        await self.send_text_message({
            'type': 'error',
            'error': error_message
        })
    
    @database_sync_to_async
    def create_chat_session(self, session_id, user, chat_type, ip_address, user_agent):
        """Create chat session in database"""
        return ChatSession.objects.create(
            session_id=session_id,
            user=user,
            chat_type=chat_type,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    @database_sync_to_async
    def create_conversation_analytics(self, session):
        """Create conversation analytics"""
        return ConversationAnalytics.objects.create(session=session)
    
    @database_sync_to_async
    def get_chat_session(self, session_id):
        """Get chat session from database"""
        try:
            return ChatSession.objects.get(session_id=session_id)
        except ChatSession.DoesNotExist:
            return None
    
    @database_sync_to_async
    def create_message(self, session, message_type, content):
        """Create message in database"""
        return Message.objects.create(
            session=session,
            message_type=message_type,
            content=content
        )
    
    @database_sync_to_async
    def update_analytics(self, session):
        """Update conversation analytics"""
        analytics = session.analytics
        analytics.total_messages += 2  # user + bot
        analytics.save()
    
    def get_client_ip_from_scope(self):
        """Get client IP from WebSocket scope"""
        # For WebSocket, we need to get IP from the connection info
        client = self.scope.get('client', ['127.0.0.1', 0])
        return client[0] if client else '127.0.0.1'
    
    def get_user_agent_from_scope(self):
        """Get user agent from WebSocket scope"""
        headers = self.scope.get('headers', {})
        for header_name, header_value in headers:
            if header_name.decode('utf-8').lower() == 'user-agent':
                return header_value.decode('utf-8')
        return 'WebSocket Client'
    
    async def get_bot_response(self, message, chat_type, session):
        """Get bot response (synchronous call to service)"""
        import asyncio
        loop = asyncio.get_event_loop()
        
        # Run the synchronous chatbot service in thread pool
        chatbot_service = ChatbotService()
        response = await loop.run_in_executor(
            None, 
            chatbot_service.process_message,
            message,
            chat_type,
            session
        )
        return response
