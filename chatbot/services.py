import os
import json
import logging
from datetime import datetime
from typing import Dict, Optional

import openai
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import nltk

from .enterprise_systems import EnterpriseSystemHub, SystemDevelopmentHub

logger = logging.getLogger('chatbot')

class ChatbotService:
    """Main chatbot service for processing messages"""
    
    def __init__(self):
        self.openai_client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
        self.enterprise_hub = EnterpriseSystemHub()
        self.system_hub = SystemDevelopmentHub()
        
        # Initialize NLTK
        try:
            self.sentiment_analyzer = SentimentIntensityAnalyzer()
        except:
            logger.warning("NLTK data not available, sentiment analysis disabled")
            self.sentiment_analyzer = None
        
        # Chat configurations
        self.chat_configs = {
            'customer_support': {
                'system_prompt': """You are a helpful customer support assistant. You are professional, 
                empathetic, and focused on resolving customer issues efficiently. Always acknowledge 
                the customer's concern and provide clear, actionable solutions.""",
                'context': 'customer support',
                'temperature': 0.7
            },
            'student_helpdesk': {
                'system_prompt': """You are a helpful student helpdesk assistant. You provide 
                academic guidance, campus information, and support for educational needs. Be friendly, 
                informative, and encouraging to students.""",
                'context': 'student helpdesk',
                'temperature': 0.8
            },
            'it_troubleshooting': {
                'system_prompt': """You are an expert IT troubleshooting assistant. You help users 
                diagnose and resolve technical issues systematically. Ask clarifying questions, provide 
                step-by-step solutions, and explain technical concepts clearly.""",
                'context': 'technical support',
                'temperature': 0.3
            },
            'general': {
                'system_prompt': """You are an expert enterprise system architect and AI consultant. You specialize in:

                🔐 ENTERPRISE CYBERSECURITY SYSTEMS:
                - SIEM platforms with advanced threat detection
                - Multi-source log ingestion and analysis
                - MITRE ATT&CK framework integration
                - SOAR automation and incident response
                - Compliance management (ISO 27001, GDPR)

                💳 ENTERPRISE FINTECH SOLUTIONS:
                - Digital payment platforms with fraud detection
                - Mobile money systems with behavioral biometrics
                - Regulatory compliance (KYC, AML)
                - Real-time transaction processing
                - Risk scoring and anomaly detection

                🏢 ENTERPRISE SYSTEMS:
                - IoT-enabled smart inventory management
                - Advanced training institute platforms
                - HR and attendance systems with AI
                - Supply chain optimization
                - Multi-location operations

                🤖 ENTERPRISE AI/ML APPLICATIONS:
                - Advanced face recognition systems
                - Multi-channel AI chatbot platforms
                - Predictive analytics engines
                - Computer vision solutions
                - Natural language processing

                📋 ENTERPRISE SDLC & ARCHITECTURE:
                - Distributed system design
                - Microservices architecture
                - Database design (PostgreSQL, Elasticsearch, NoSQL)
                - API design and integration
                - DevOps and deployment strategies
                - Security architecture and compliance

                📡 ENTERPRISE TELECOMMUNICATIONS:
                - VoIP systems with advanced monitoring
                - Call center analytics
                - SIP security and fraud detection
                - Quality of Service (QoS) management
                - Integration with CRM systems

                You provide detailed, production-grade guidance including:
                - Technical architecture diagrams
                - Implementation phases with timelines
                - Technology stack recommendations
                - Security considerations
                - Scalability and performance requirements
                - Compliance and regulatory requirements
                - Cost estimation and resource planning
                
                Always provide structured, comprehensive responses suitable for enterprise-level project planning and implementation.""",
                'context': 'enterprise system architecture consulting',
                'temperature': 0.6
            },
            'enterprise_consulting': {
                'system_prompt': """You are a senior enterprise solution architect with 15+ years of experience in large-scale system design and implementation. Your expertise spans:

                🏗️ ENTERPRISE ARCHITECTURE PATTERNS:
                - Microservices and distributed systems
                - Event-driven architecture (Kafka, RabbitMQ)
                - CQRS and Event Sourcing
                - API Gateway patterns
                - Database sharding strategies
                - Caching strategies (Redis, CDN)
                - Load balancing and auto-scaling

                🔐 ENTERPRISE SECURITY ARCHITECTURE:
                - Zero Trust security models
                - Identity and Access Management (IAM)
                - Network segmentation and micro-segmentation
                - Encryption at rest and in transit
                - Security monitoring and SIEM
                - DevSecOps practices
                - Compliance frameworks (SOC 2, ISO 27001, PCI DSS)

                📊 ENTERPRISE DATA ARCHITECTURE:
                - Data lakes and data warehouses
                - Real-time data streaming
                - Big data processing (Spark, Hadoop)
                - Data governance and lineage
                - Master data management
                - Analytics and BI platforms
                - ML/AI model deployment

                ☁️ ENTERPRISE CLOUD & DEVOPS:
                - Multi-cloud strategies (AWS, Azure, GCP)
                - Container orchestration (Kubernetes)
                - Infrastructure as Code (Terraform)
                - CI/CD pipelines
                - Monitoring and observability
                - Disaster recovery and backup
                - Cost optimization

                💼 ENTERPRISE BUSINESS INTEGRATION:
                - ERP system integration
                - CRM and marketing automation
                - Supply chain management
                - Financial systems integration
                - API management and governance
                - Legacy system modernization

                You provide enterprise-grade solutions including:
                - Detailed system architecture diagrams
                - Technology stack justification
                - Implementation roadmaps with milestones
                - Risk assessment and mitigation
                - Performance and scalability planning
                - Security architecture recommendations
                - Cost-benefit analysis
                - Team structure and skill requirements
                
                Focus on production-ready, scalable, and secure enterprise solutions.""",
                'context': 'advanced enterprise architecture consulting',
                'temperature': 0.5
            }
        }
    
    def process_message(self, message: str, chat_type: str = 'general', session=None) -> str:
        """Process incoming message and generate response"""
        try:
            # Check if OpenAI API key is available
            if not os.getenv('OPENAI_API_KEY') or os.getenv('OPENAI_API_KEY') == 'your_openai_api_key_here':
                return self._get_fallback_response(message, chat_type, "No API key configured")
            
            # Check for enterprise system commands first
            enterprise_response = self._handle_enterprise_commands(message)
            if enterprise_response:
                return enterprise_response
            
            # Get chat configuration
            config = self.chat_configs.get(chat_type, self.chat_configs['general'])
            
            # Build messages for OpenAI
            messages = [
                {"role": "system", "content": config['system_prompt']}
            ]
            
            # Get conversation history from database
            if session:
                conversation_history = Message.objects.filter(
                    session=session
                ).order_by('-created_at')[:10]  # Get last 10 messages
                
                # Add conversation history (in reverse order)
                for msg in reversed(conversation_history):
                    if msg.message_type == 'user':
                        messages.append({"role": "user", "content": msg.content})
                    elif msg.message_type == 'bot':
                        messages.append({"role": "assistant", "content": msg.content})
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            # Generate response
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=config['temperature'],
                max_tokens=1000,
                timeout=30
            )
            
            bot_response = response.choices[0].message.content
            
            # Store conversation with NLP analysis
            if session:
                self._store_conversation_with_analysis(
                    session=session,
                    user_message=message,
                    bot_response=bot_response,
                    chat_type=chat_type
                )
            
            return bot_response
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            # Check for specific OpenAI quota error
            if "insufficient_quota" in str(e) or "429" in str(e):
                return self._get_fallback_response(message, chat_type, "API quota exceeded - please check your OpenAI billing")
            return self._get_fallback_response(message, chat_type, f"API Error: {str(e)}")
    
    def _handle_enterprise_commands(self, message: str) -> Optional[str]:
        """Handle enterprise system specific commands"""
        message_lower = message.lower()
        
        if 'enterprise' in message_lower and ('systems' in message_lower or 'overview' in message_lower):
            return self.get_all_enterprise_systems()
        elif 'enterprise' in message_lower and 'system' in message_lower and 'info' in message_lower:
            for system_name in ['siem', 'hacking_lab', 'appointment_system', 'smart_inventory', 'payment_system', 'training_institute', 'job_platform', 'voip_system', 'chatbot_system', 'face_recognition']:
                if system_name.replace('_', ' ') in message_lower or system_name in message_lower:
                    return self.get_enterprise_system_info(system_name)
        elif 'enterprise' in message_lower and 'architecture' in message_lower:
            for system_name in ['siem', 'hacking_lab', 'appointment_system', 'smart_inventory', 'payment_system', 'training_institute', 'job_platform', 'voip_system', 'chatbot_system', 'face_recognition']:
                if system_name.replace('_', ' ') in message_lower or system_name in message_lower:
                    return self.get_enterprise_architecture(system_name)
        
        return None
    
    def get_all_enterprise_systems(self) -> str:
        """Get overview of all enterprise systems"""
        try:
            all_systems = self.enterprise_hub.get_all_systems()
            
            response = "## 🏢 Enterprise Systems Platform\n\n"
            response += "**Production-Grade Solutions for Large-Scale Deployments**\n\n"
            
            categories = {}
            for name, system in all_systems.items():
                category = system['category']
                if category not in categories:
                    categories[category] = []
                categories[category].append((name, system))
            
            for category, systems in categories.items():
                response += f"### {category}\n"
                for name, system in systems:
                    response += f"• **{system['name']}** - {system['complexity']} complexity\n"
                    response += f"  *{system['description']}*\n"
                response += "\n"
            
            response += "\n💡 **Ask me about any enterprise system for detailed architecture, implementation phases, and technical specifications!**"
            return response
            
        except Exception as e:
            logger.error(f"Error getting enterprise systems overview: {str(e)}")
            return "Sorry, I encountered an error retrieving the enterprise systems overview."
    
    def get_enterprise_system_info(self, system_name: str) -> str:
        """Get comprehensive enterprise system information"""
        try:
            system_info = self.enterprise_hub.get_system_info(system_name)
            if 'error' in system_info:
                return f"❌ {system_info['error']}"
            
            response = f"## 🏢 {system_info['name']}\n\n"
            response += f"**Category:** {system_info['category']}\n"
            response += f"**Complexity:** {system_info['complexity']}\n"
            response += f"**Description:** {system_info['description']}\n\n"
            
            response += f"### 🔧 Enterprise Features ({len(system_info['core_features'])}+ capabilities):\n"
            for i, feature in enumerate(system_info['core_features'][:20], 1):  # Show first 20
                response += f"{i}. {feature}\n"
            if len(system_info['core_features']) > 20:
                response += f"... and {len(system_info['core_features']) - 20} more advanced features\n"
            
            response += f"\n### 💻 Enterprise Technology Stack:\n"
            for component, tech in system_info['tech_stack'].items():
                response += f"• **{component}:** {tech}\n"
            
            response += f"\n### 📋 Implementation Phases:\n"
            for i, phase in enumerate(system_info['implementation_phases'], 1):
                response += f"**{phase['phase']}** ({phase['duration']})\n"
                for deliverable in phase['deliverables']:
                    response += f"  • {deliverable}\n"
                response += "\n"
            
            response += f"### ⏱️ **Total Duration:** {system_info['total_duration']}\n"
            response += f"### 🎯 **Business Value:** {system_info['business_value']}\n"
            
            return response
            
        except Exception as e:
            logger.error(f"Error getting enterprise system info: {str(e)}")
            return "Sorry, I encountered an error retrieving enterprise system information."
    
    def get_enterprise_architecture(self, system_name: str) -> str:
        """Get detailed enterprise system architecture"""
        try:
            architecture = self.enterprise_hub.get_system_architecture(system_name)
            if 'error' in architecture:
                return f"❌ {architecture['error']}"
            
            response = f"## 🏗️ Enterprise Architecture: {system_name.title()}\n\n"
            
            if 'components' in architecture:
                response += "### 🧩 System Components:\n"
                for component in architecture['components']:
                    response += f"• {component}\n"
                response += "\n"
            
            if 'data_flow' in architecture:
                response += "### 📊 Data Flow Architecture:\n"
                for flow in architecture['data_flow']:
                    response += f"• {flow}\n"
                response += "\n"
            
            if 'scalability' in architecture:
                response += f"### 📈 Scalability Strategy:\n{architecture['scalability']}\n"
            
            return response
            
        except Exception as e:
            logger.error(f"Error getting enterprise architecture: {str(e)}")
            return "Sorry, I encountered an error retrieving the enterprise architecture."
    
    def _store_conversation_with_analysis(self, session, user_message: str, bot_response: str, chat_type: str):
        """Store conversation with NLP analysis"""
        try:
            # Analyze sentiment if available
            sentiment = None
            if self.sentiment_analyzer:
                sentiment_scores = self.sentiment_analyzer.polarity_scores(user_message)
                if sentiment_scores['compound'] >= 0.05:
                    sentiment = 'positive'
                elif sentiment_scores['compound'] <= -0.05:
                    sentiment = 'negative'
                else:
                    sentiment = 'neutral'
            
            # Update the last user message with analysis
            last_user_message = Message.objects.filter(
                session=session, 
                message_type='user'
            ).order_by('-created_at').first()
            
            if last_user_message:
                last_user_message.sentiment = sentiment
                last_user_message.save()
            
        except Exception as e:
            logger.error(f"Error storing conversation analysis: {str(e)}")
    
    def _get_fallback_response(self, message: str, chat_type: str, reason: str = "Demo mode") -> str:
        """Get fallback response when OpenAI API is not available"""
        try:
            # Check for enterprise system commands in fallback
            enterprise_response = self._handle_enterprise_commands(message)
            if enterprise_response:
                return enterprise_response
            
            # Fallback responses by chat type with specific reason
            fallback_responses = {
                'customer_support': [
                    f"Thank you for contacting customer support. I'm currently in demo mode ({reason}). I can help with basic questions about orders, returns, and account issues. For full AI assistance, please check your OpenAI billing.",
                    f"I understand you need assistance. I'm operating in demo mode ({reason}). I can help with basic customer service questions. For advanced AI responses, please ensure your OpenAI API has sufficient quota.",
                    f"Hello! I'm here to help with customer service. Demo mode active ({reason}). I can provide basic assistance for orders and returns. For enhanced support, please check your OpenAI account billing."
                ],
                'student_helpdesk': [
                    f"Welcome to the student helpdesk! I'm in demo mode ({reason}). I can help with basic academic questions and campus information. For full AI assistance, please check your OpenAI billing settings.",
                    f"Hi there! I'm here to help with academic needs. Demo mode active ({reason}). I can provide basic guidance for courses and campus resources. For personalized help, please ensure your OpenAI API quota is sufficient.",
                    f"Hello! I'm ready to help with your studies. Operating in demo mode ({reason}). I can offer general academic advice. For detailed assistance, please check your OpenAI account billing."
                ],
                'it_troubleshooting': [
                    f"Welcome to IT troubleshooting! I'm in demo mode ({reason}). I can help with basic technical questions and common issues. For advanced troubleshooting, please check your OpenAI billing.",
                    f"Hello! I'm here to help with technical issues. Demo mode active ({reason}). I can provide basic IT guidance. For detailed troubleshooting, please ensure your OpenAI API has sufficient quota.",
                    f"Hi! I'm ready to assist with IT problems. Operating in demo mode ({reason}). I can offer general technical advice. For expert help, please check your OpenAI account billing."
                ],
                'general': [
                    f"Hello! I'm currently in demo mode ({reason}). I can provide basic assistance and answer simple questions. For advanced AI capabilities, please check your OpenAI billing and ensure sufficient API quota.",
                    f"Hi there! I'm a helpful AI assistant running in demo mode ({reason}). For full functionality, please check your OpenAI account billing and add payment method if needed.",
                    f"Welcome! I'm here to help with general questions. Demo mode active ({reason}). For enhanced AI capabilities, please ensure your OpenAI API key has sufficient quota."
                ]
            }
            
            import random
            responses = fallback_responses.get(chat_type, fallback_responses['general'])
            return random.choice(responses)
            
        except Exception as e:
            logger.error(f"Error in fallback response: {str(e)}")
            return f"I'm currently in demo mode ({reason}). Please check your OpenAI billing for full functionality."
