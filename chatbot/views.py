from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_POST
import json
import uuid
import logging
from datetime import datetime

from .models import ChatSession, Message, ConversationAnalytics, UserProfile
from .services import ChatbotService
from .enterprise_systems import EnterpriseSystemHub
from .utils import get_client_ip, get_user_agent

logger = logging.getLogger('chatbot')

SYSTEM_ICONS = {
    'siem': {'icon': 'fa-shield-halved', 'gradient': 'from-red-600 to-rose-700', 'color': 'red', 'url': '/systems/siem/'},
    'hacking_lab': {'icon': 'fa-flask', 'gradient': 'from-emerald-600 to-teal-700', 'color': 'emerald', 'url': '/systems/hacking-lab/'},
    'appointment_system': {'icon': 'fa-calendar-check', 'gradient': 'from-sky-600 to-blue-700', 'color': 'sky', 'url': '/systems/appointments/'},
    'smart_inventory': {'icon': 'fa-boxes-stacked', 'gradient': 'from-amber-600 to-orange-700', 'color': 'amber', 'url': '/systems/inventory/'},
    'payment_system': {'icon': 'fa-credit-card', 'gradient': 'from-violet-600 to-purple-700', 'color': 'violet', 'url': '/systems/payments/'},
    'training_institute': {'icon': 'fa-graduation-cap', 'gradient': 'from-cyan-600 to-blue-700', 'color': 'cyan', 'url': '/systems/training/'},
    'job_platform': {'icon': 'fa-briefcase', 'gradient': 'from-indigo-600 to-blue-800', 'color': 'indigo', 'url': '/systems/jobs/'},
    'voip_system': {'icon': 'fa-phone-volume', 'gradient': 'from-lime-600 to-green-700', 'color': 'lime', 'url': '/systems/pbx/'},
    'chatbot_system': {'icon': 'fa-robot', 'gradient': 'from-pink-600 to-fuchsia-700', 'color': 'pink', 'url': '/systems/chatbot-analytics/'},
    'face_recognition': {'icon': 'fa-face-smile', 'gradient': 'from-slate-600 to-gray-800', 'color': 'slate', 'url': '/systems/attendance/'},
}

SYSTEM_TEMPLATES = {
    'siem': '/systems/siem',
    'hacking_lab': '/systems/hacking-lab',
    'appointment_system': '/systems/appointments',
    'smart_inventory': '/systems/inventory',
    'payment_system': '/systems/payments',
    'training_institute': '/systems/training',
    'job_platform': '/systems/jobs',
    'voip_system': '/systems/pbx',
    'chatbot_system': '/systems/chatbot-analytics',
    'face_recognition': '/systems/attendance',
}

def _get_template_pages():
    """Load template sub-page data from generator data files."""
    import sys as _sys, os
    proj = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if proj not in _sys.path:
        _sys.path.insert(0, proj)
    try:
        from gen_part1_data import S as S1
        from gen_part2_data import S as S2
        return {**S1, **S2}
    except ImportError:
        return {}

_TEMPLATE_KEY_MAP = {
    'siem': 'siem',
    'hacking_lab': 'hacking_lab',
    'appointment_system': 'appointments',
    'smart_inventory': 'inventory',
    'payment_system': 'payments',
    'training_institute': 'training',
    'job_platform': 'jobs',
    'voip_system': 'pbx',
    'chatbot_system': 'chatbot_ai',
    'face_recognition': 'attendance',
}

TYPE_LABELS = {'D': 'Dashboard', 'T': 'Management', 'F': 'Configuration', 'M': 'Monitoring', 'A': 'Analytics', 'V': 'Detail'}

def _get_enterprise_context():
    """Build enterprise system context for templates"""
    hub = EnterpriseSystemHub()
    all_systems = hub.get_all_systems()
    tpl_data = _get_template_pages()
    systems_list = []
    total_features = 0
    total_templates = 0
    for key, info in all_systems.items():
        feature_count = len(info.get('core_features', []))
        total_features += feature_count
        meta = SYSTEM_ICONS.get(key, {'icon': 'fa-cube', 'gradient': 'from-gray-600 to-gray-700', 'color': 'gray'})
        arch = hub.get_system_architecture(key)
        base_url = SYSTEM_TEMPLATES.get(key, '#')
        tpl_key = _TEMPLATE_KEY_MAP.get(key)
        pages = []
        if tpl_key and tpl_key in tpl_data:
            _, _, _, _, tpls = tpl_data[tpl_key]
            for t in tpls:
                fname, title, icon, color, ui_type = t
                pages.append({
                    'name': fname,
                    'title': title,
                    'icon': icon,
                    'color': color,
                    'type': TYPE_LABELS.get(ui_type, 'Feature'),
                    'type_code': ui_type,
                    'url': f'{base_url}/{fname}/',
                })
            total_templates += len(pages)
        systems_list.append({
            'key': key,
            'name': info['name'],
            'category': info.get('category', ''),
            'complexity': info.get('complexity', ''),
            'description': info.get('description', ''),
            'features': info.get('core_features', []),
            'feature_count': feature_count,
            'tech_stack': info.get('tech_stack', {}),
            'phases': info.get('implementation_phases', []),
            'duration': info.get('total_duration', ''),
            'skills': info.get('skills_required', []),
            'business_value': info.get('business_value', ''),
            'architecture': arch,
            'icon': meta['icon'],
            'gradient': meta['gradient'],
            'color': meta['color'],
            'url': meta.get('url', '#'),
            'pages': pages,
            'page_count': len(pages),
        })
    return {
        'systems': systems_list,
        'total_systems': len(systems_list),
        'total_features': total_features,
        'total_templates': total_templates,
    }

def landing(request):
    """Landing page - home page with login/register options"""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('chatbot:admin_panel')
        return redirect('dashboard')
    
    return render(request, 'landing.html')


def dashboard(request):
    """Main dashboard page - shows systems hub (requires authentication)"""
    if not request.user.is_authenticated:
        return redirect('chatbot:landing')
    
    if request.user.is_staff:
        return redirect('chatbot:admin_panel')
    
    return render(request, 'index.html', {'user': request.user})


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('chatbot:admin_panel')
        return redirect('chatbot:dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            next_url = request.GET.get('next', 'chatbot:dashboard')
            return redirect(next_url)
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    
    return render(request, 'login.html')


def register_view(request):
    """User registration view"""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('chatbot:admin_panel')
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        if password != password_confirm:
            return render(request, 'register.html', {'error': 'Passwords do not match'})
        
        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username already exists'})
        
        if User.objects.filter(email=email).exists():
            return render(request, 'register.html', {'error': 'Email already exists'})
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        
        login(request, user)
        return redirect('dashboard')
    
    return render(request, 'register.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    return redirect('landing')

def enterprise_dashboard(request):
    """Enterprise systems dashboard page"""
    context = _get_enterprise_context()
    system_key = request.GET.get('system')
    if system_key:
        context['selected_system'] = next((s for s in context['systems'] if s['key'] == system_key), None)
    return render(request, 'enterprise_dashboard.html', context)

def general_chat(request):
    """General chat interface"""
    return render(request, 'general_chat.html')

def customer_support(request):
    """Customer support chat interface"""
    return render(request, 'customer_support.html')

def student_helpdesk(request):
    """Student helpdesk chat interface"""
    return render(request, 'student_helpdesk.html')

def it_troubleshooting(request):
    """IT troubleshooting chat interface"""
    return render(request, 'it_troubleshooting.html')

def system_development(request):
    """System development hub page"""
    return render(request, 'system_development.html')

@csrf_exempt
@require_POST
def create_session(request):
    """Create a new chat session"""
    try:
        session_id = str(uuid.uuid4())[:16]
        chat_type = request.POST.get('chat_type', 'general')
        
        # Get or create user session
        if request.user.is_authenticated:
            session = ChatSession.objects.create(
                user=request.user,
                session_id=session_id,
                ip_address=get_client_ip(request),
                user_agent=get_user_agent(request),
                chat_type=chat_type
            )
        else:
            session = ChatSession.objects.create(
                session_id=session_id,
                ip_address=get_client_ip(request),
                user_agent=get_user_agent(request),
                chat_type=chat_type
            )
        
        # Create analytics
        ConversationAnalytics.objects.create(session=session)
        
        return JsonResponse({
            'session_id': session.session_id,
            'chat_type': session.chat_type
        })
        
    except Exception as e:
        logger.error(f"Error creating session: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
@require_POST
def send_message(request):
    """Process and send chat message"""
    try:
        data = json.loads(request.body)
        message_content = data.get('message', '')
        session_id = data.get('session_id', '')
        chat_type = data.get('chat_type', 'general')
        
        if not message_content or not session_id:
            return JsonResponse({'error': 'Missing message or session_id'}, status=400)
        
        # Get session
        try:
            session = ChatSession.objects.get(session_id=session_id)
        except ChatSession.DoesNotExist:
            return JsonResponse({'error': 'Invalid session'}, status=404)
        
        # Save user message
        user_message = Message.objects.create(
            session=session,
            message_type='user',
            content=message_content
        )
        
        # Get bot response
        chatbot_service = ChatbotService()
        bot_response = chatbot_service.process_message(
            message=message_content,
            chat_type=chat_type,
            session=session
        )
        
        # Save bot response
        bot_message = Message.objects.create(
            session=session,
            message_type='bot',
            content=bot_response
        )
        
        # Update analytics
        analytics = session.analytics
        analytics.total_messages += 2  # user + bot message
        analytics.save()
        
        # Update session last active
        session.last_active = datetime.now()
        session.save()
        
        return JsonResponse({
            'message': bot_response,
            'message_id': str(bot_message.id)
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)

def get_conversation_history(request, session_id):
    """Get conversation history for a session"""
    try:
        session = ChatSession.objects.get(session_id=session_id)
        messages = Message.objects.filter(session=session).order_by('created_at')
        
        history = []
        for message in messages:
            history.append({
                'id': str(message.id),
                'type': message.message_type,
                'content': message.content,
                'created_at': message.created_at.isoformat(),
                'intent': message.intent,
                'sentiment': message.sentiment
            })
        
        return JsonResponse({'history': history})
        
    except ChatSession.DoesNotExist:
        return JsonResponse({'error': 'Session not found'}, status=404)
    except Exception as e:
        logger.error(f"Error getting conversation history: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)

@login_required
@login_required(login_url='landing')
def user_dashboard(request):
    """User dashboard with conversation history"""
    sessions = ChatSession.objects.filter(user=request.user).order_by('-last_active')
    return render(request, 'user_dashboard.html', {'sessions': sessions})

@login_required(login_url='landing')
def admin_panel(request):
    """Admin panel for system management"""
    if not request.user.is_staff:
        return redirect('chatbot:dashboard')
    
    from systems.models import (
        SecurityLog, ThreatAlert, Incident,
        Lab, CTFTeam, LabSubmission,
        Doctor, Patient, Appointment,
        Warehouse, Product, StockMovement, IoTSensor,
        Wallet, Transaction, FraudAlert,
        Course, Enrollment, Quiz, Certificate,
        Company, JobListing, Resume, JobApplication,
        Extension, CallLog, IVRMenu,
        Employee, AttendanceRecord, Camera
    )
    
    context = {
        # Chatbot
        'total_sessions': ChatSession.objects.count(),
        'total_messages': Message.objects.count(),
        'recent_sessions': ChatSession.objects.order_by('-last_active')[:5],
        
        # SIEM
        'siem_logs': SecurityLog.objects.count(),
        'siem_alerts': ThreatAlert.objects.count(),
        'siem_incidents': Incident.objects.count(),
        
        # Hacking Lab
        'labs_count': Lab.objects.count(),
        'ctf_teams': CTFTeam.objects.count(),
        'lab_submissions': LabSubmission.objects.count(),
        
        # Appointments
        'doctors': Doctor.objects.count(),
        'patients': Patient.objects.count(),
        'appointments': Appointment.objects.count(),
        
        # Inventory
        'warehouses': Warehouse.objects.count(),
        'products': Product.objects.count(),
        'stock_movements': StockMovement.objects.count(),
        'iot_sensors': IoTSensor.objects.count(),
        
        # Payments
        'wallets': Wallet.objects.count(),
        'transactions': Transaction.objects.count(),
        'fraud_alerts': FraudAlert.objects.count(),
        
        # Training
        'courses': Course.objects.count(),
        'enrollments': Enrollment.objects.count(),
        'quizzes': Quiz.objects.count(),
        'certificates': Certificate.objects.count(),
        
        # Jobs
        'companies': Company.objects.count(),
        'job_listings': JobListing.objects.count(),
        'resumes': Resume.objects.count(),
        'job_applications': JobApplication.objects.count(),
        
        # PBX
        'extensions': Extension.objects.count(),
        'call_logs': CallLog.objects.count(),
        'ivr_menus': IVRMenu.objects.count(),
        
        # Attendance
        'employees': Employee.objects.count(),
        'attendance_records': AttendanceRecord.objects.count(),
        'cameras': Camera.objects.count(),
        
        # Total records
        'total_records': (SecurityLog.objects.count() + ThreatAlert.objects.count() + Incident.objects.count() +
                         Lab.objects.count() + CTFTeam.objects.count() + LabSubmission.objects.count() +
                         Doctor.objects.count() + Patient.objects.count() + Appointment.objects.count() +
                         Warehouse.objects.count() + Product.objects.count() + StockMovement.objects.count() + IoTSensor.objects.count() +
                         Wallet.objects.count() + Transaction.objects.count() + FraudAlert.objects.count() +
                         Course.objects.count() + Enrollment.objects.count() + Quiz.objects.count() + Certificate.objects.count() +
                         Company.objects.count() + JobListing.objects.count() + Resume.objects.count() + JobApplication.objects.count() +
                         Extension.objects.count() + CallLog.objects.count() + IVRMenu.objects.count() +
                         ChatSession.objects.count() + Message.objects.count() +
                         Employee.objects.count() + AttendanceRecord.objects.count() + Camera.objects.count())
    }
    
    return render(request, 'admin_panel.html', context)
