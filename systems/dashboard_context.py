"""
Dashboard Context Builders
Build real data context for all 10 system dashboards
"""
from django.db.models import Count, Sum, Q, F
from django.utils import timezone
from datetime import timedelta, date
import json

from .models import (
    SecurityLog, ThreatAlert, DetectionRule, Incident,
    Lab, LabSubmission, CTFTeam,
    Doctor, Patient, Appointment,
    Warehouse, Product, Supplier, StockMovement, IoTSensor,
    Wallet, Transaction, FraudAlert,
    Course, Enrollment, Quiz, QuizAttempt, Certificate,
    Company, JobListing, Resume, JobApplication,
    Extension, CallLog, IVRMenu,
    Employee, AttendanceRecord, Camera,
)


# =============================================================================
# SYSTEM 1: SIEM — Security Information & Event Management
# =============================================================================
def get_siem_dashboard_context():
    """Get real SIEM dashboard data"""
    
    # Critical counts
    critical_count = SecurityLog.objects.filter(severity='critical').count()
    high_count = SecurityLog.objects.filter(severity='high').count()
    medium_count = SecurityLog.objects.filter(severity='medium').count()
    low_count = SecurityLog.objects.filter(severity='low').count()
    
    # Recent events
    recent_logs = SecurityLog.objects.order_by('-timestamp')[:10]
    recent_alerts = ThreatAlert.objects.select_related('assigned_to').order_by('-created_at')[:10]
    
    # Trend data (last 7 days)
    today = timezone.now().date()
    trend_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = SecurityLog.objects.filter(
            timestamp__date=day
        ).count()
        trend_data.append({
            'day': day.strftime('%a'),
            'count': count,
            'critical': SecurityLog.objects.filter(timestamp__date=day, severity='critical').count(),
            'high': SecurityLog.objects.filter(timestamp__date=day, severity='high').count(),
        })
    
    # Alert status breakdown
    new_alerts = ThreatAlert.objects.filter(status='new').count()
    investigating = ThreatAlert.objects.filter(status='investigating').count()
    resolved = ThreatAlert.objects.filter(status='resolved').count()
    false_positive = ThreatAlert.objects.filter(status='false_positive').count()
    
    return {
        'critical_count': critical_count,
        'high_count': high_count,
        'medium_count': medium_count,
        'low_count': low_count,
        'total_count': critical_count + high_count + medium_count + low_count,
        'trend_labels': json.dumps([d['day'] for d in trend_data]),
        'trend_data': json.dumps([d['count'] for d in trend_data]),
        'trend_critical': json.dumps([d['critical'] for d in trend_data]),
        'distribution_labels': json.dumps(['New', 'Investigating', 'Resolved', 'False Positive']),
        'distribution_data': json.dumps([new_alerts, investigating, resolved, false_positive]),
        'recent_alerts': recent_alerts,
        'open_incidents': Incident.objects.exclude(status__in=['resolved', 'closed']),
    }


# =============================================================================
# SYSTEM 2: Ethical Hacking Lab
# =============================================================================
def get_hacking_lab_dashboard_context():
    """Get real Hacking Lab dashboard data"""
    
    # Difficulty stats
    beginner_count = Lab.objects.filter(difficulty='beginner', is_active=True).count()
    intermediate_count = Lab.objects.filter(difficulty='intermediate', is_active=True).count()
    advanced_count = Lab.objects.filter(difficulty='advanced', is_active=True).count()
    expert_count = Lab.objects.filter(difficulty='expert', is_active=True).count()
    
    # Submissions data
    completed_submissions = LabSubmission.objects.filter(is_correct=True)
    total_submissions = LabSubmission.objects.count()
    
    # Trend (last 7 days)
    today = timezone.now().date()
    trend_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = LabSubmission.objects.filter(
            submitted_at__date=day
        ).count()
        correct = LabSubmission.objects.filter(
            submitted_at__date=day,
            is_correct=True
        ).count()
        trend_data.append({
            'day': day.strftime('%a'),
            'attempts': count,
            'solved': correct,
        })
    
    # Category breakdown
    categories = Lab.objects.filter(is_active=True).values('category').annotate(
        count=Count('id'),
        completions=Count('labsubmission', filter=Q(labsubmission__is_correct=True))
    )
    
    # Top teams
    teams = CTFTeam.objects.order_by('-score')[:10]
    
    # Recent submissions
    recent = LabSubmission.objects.select_related('user', 'lab').order_by('-submitted_at')[:10]
    
    return {
        'beginner_count': beginner_count,
        'intermediate_count': intermediate_count,
        'advanced_count': advanced_count,
        'expert_count': expert_count,
        'total_count': beginner_count + intermediate_count + advanced_count + expert_count,
        'trend_labels': json.dumps([d['day'] for d in trend_data]),
        'trend_attempts': json.dumps([d['attempts'] for d in trend_data]),
        'trend_solved': json.dumps([d['solved'] for d in trend_data]),
        'distribution_labels': json.dumps([c['category'].replace('_', ' ').title() for c in categories]),
        'distribution_data': json.dumps([c['count'] for c in categories]),
        'teams': teams,
        'recent_submissions': recent,
        'total_completions': completed_submissions.count(),
    }


# =============================================================================
# SYSTEM 3: Appointment Scheduling
# =============================================================================
def get_appointments_dashboard_context():
    """Get real Appointments dashboard data"""
    
    today = date.today()
    
    # Status counts
    scheduled_count = Appointment.objects.filter(status='scheduled').count()
    confirmed_count = Appointment.objects.filter(status='confirmed').count()
    completed_count = Appointment.objects.filter(status='completed').count()
    cancelled_count = Appointment.objects.filter(status='cancelled').count()
    
    # Upcoming appointments
    upcoming = Appointment.objects.filter(
        date__gte=today,
        status__in=['scheduled', 'confirmed']
    ).select_related('doctor', 'patient').order_by('date', 'time')[:10]
    
    # Trend (last 7 days)
    trend_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = Appointment.objects.filter(created_at__date=day).count()
        completed = Appointment.objects.filter(created_at__date=day, status='completed').count()
        trend_data.append({
            'day': day.strftime('%a'),
            'created': count,
            'completed': completed,
        })
    
    # Doctor stats
    doctor_stats = Doctor.objects.annotate(
        total_appointments=Count('appointment')
    ).order_by('-total_appointments')[:10]
    
    # No-show risk
    high_risk_appointments = Appointment.objects.filter(
        no_show_risk__gt=0.7,
        status__in=['scheduled', 'confirmed'],
        date__gte=today
    ).count()
    
    return {
        'scheduled_count': scheduled_count,
        'confirmed_count': confirmed_count,
        'completed_count': completed_count,
        'cancelled_count': cancelled_count,
        'total_count': scheduled_count + confirmed_count + completed_count + cancelled_count,
        'high_risk_count': high_risk_appointments,
        'trend_labels': json.dumps([d['day'] for d in trend_data]),
        'trend_created': json.dumps([d['created'] for d in trend_data]),
        'trend_completed': json.dumps([d['completed'] for d in trend_data]),
        'distribution_labels': json.dumps(['Scheduled', 'Confirmed', 'Completed', 'Cancelled']),
        'distribution_data': json.dumps([scheduled_count, confirmed_count, completed_count, cancelled_count]),
        'upcoming_appointments': upcoming,
        'doctor_stats': doctor_stats,
    }


# =============================================================================
# SYSTEM 4: Smart Inventory (IoT)
# =============================================================================
def get_inventory_dashboard_context():
    """Get real Inventory dashboard data"""
    
    # Stock status counts
    out_of_stock = Product.objects.filter(quantity__lte=0).count()
    low_stock = Product.objects.filter(quantity__gt=0, quantity__lte=F('reorder_level')).count()
    optimal_stock = Product.objects.filter(quantity__gt=F('reorder_level')).count()
    total_products = Product.objects.count()
    
    # Inventory value
    total_value = Product.objects.aggregate(
        total=Sum(F('quantity') * F('unit_price'))
    )['total'] or 0
    
    # Movement trend (last 7 days)
    today = timezone.now().date()
    trend_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        ins = StockMovement.objects.filter(timestamp__date=day, movement_type='in').aggregate(
            total=Sum('quantity')
        )['total'] or 0
        outs = StockMovement.objects.filter(timestamp__date=day, movement_type='out').aggregate(
            total=Sum('quantity')
        )['total'] or 0
        trend_data.append({
            'day': day.strftime('%a'),
            'in': ins,
            'out': outs,
        })
    
    # Movement type breakdown
    movement_types = StockMovement.objects.values('movement_type').annotate(count=Count('id'))
    
    # IoT Sensors status
    sensors_online = IoTSensor.objects.filter(is_online=True).count()
    sensors_alert = IoTSensor.objects.filter(is_online=True).exclude(
        Q(threshold_max__isnull=True, threshold_min__isnull=True)
    ).filter(
        Q(current_value__gt=F('threshold_max')) | Q(current_value__lt=F('threshold_min'))
    ).count()
    
    # Recent movements
    recent_movements = StockMovement.objects.select_related('product', 'performed_by').order_by('-timestamp')[:10]
    
    return {
        'out_of_stock': out_of_stock,
        'low_stock': low_stock,
        'optimal_stock': optimal_stock,
        'total_count': total_products,
        'total_value': float(total_value),
        'sensors_online': sensors_online,
        'sensors_alert': sensors_alert,
        'trend_labels': json.dumps([d['day'] for d in trend_data]),
        'trend_in': json.dumps([d['in'] for d in trend_data]),
        'trend_out': json.dumps([d['out'] for d in trend_data]),
        'distribution_labels': json.dumps([m['movement_type'].replace('_', ' ').title() for m in movement_types]),
        'distribution_data': json.dumps([m['count'] for m in movement_types]),
        'recent_movements': recent_movements,
        'warehouses': Warehouse.objects.all(),
    }


# =============================================================================
# SYSTEM 5: Digital Payment & Wallet
# =============================================================================
def get_payments_dashboard_context():
    """Get real Payments dashboard data"""
    
    # Transaction counts by type
    deposits = Transaction.objects.filter(transaction_type='deposit').count()
    withdrawals = Transaction.objects.filter(transaction_type='withdrawal').count()
    transfers = Transaction.objects.filter(transaction_type='transfer').count()
    payments = Transaction.objects.filter(transaction_type='payment').count()
    total_transactions = deposits + withdrawals + transfers + payments
    
    # Transaction statuses
    completed = Transaction.objects.filter(status='completed').count()
    pending = Transaction.objects.filter(status='pending').count()
    failed = Transaction.objects.filter(status='failed').count()
    
    # Total volume
    total_volume = Transaction.objects.filter(
        status='completed'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Trend (last 7 days)
    today = timezone.now().date()
    trend_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = Transaction.objects.filter(created_at__date=day).count()
        volume = Transaction.objects.filter(
            created_at__date=day,
            status='completed'
        ).aggregate(total=Sum('amount'))['total'] or 0
        trend_data.append({
            'day': day.strftime('%a'),
            'count': count,
            'volume': float(volume),
        })
    
    # Type breakdown
    types_data = [deposits, withdrawals, transfers, payments]
    
    # Fraud alerts (last 7 days)
    recent_date = today - timedelta(days=7)
    fraud_alerts = FraudAlert.objects.filter(created_at__date__gte=recent_date)
    confirmed_fraud = FraudAlert.objects.filter(
        created_at__date__gte=recent_date,
        is_confirmed_fraud=True
    ).count()
    
    # Recent transactions
    recent_tx = Transaction.objects.select_related('sender', 'receiver').order_by('-created_at')[:10]
    
    return {
        'deposits': deposits,
        'withdrawals': withdrawals,
        'transfers': transfers,
        'payments': payments,
        'total_count': total_transactions,
        'completed': completed,
        'pending': pending,
        'failed': failed,
        'total_volume': float(total_volume),
        'fraud_alerts': fraud_alerts.count(),
        'confirmed_fraud': confirmed_fraud,
        'trend_labels': json.dumps([d['day'] for d in trend_data]),
        'trend_count': json.dumps([d['count'] for d in trend_data]),
        'trend_volume': json.dumps([d['volume'] for d in trend_data]),
        'distribution_labels': json.dumps(['Deposits', 'Withdrawals', 'Transfers', 'Payments']),
        'distribution_data': json.dumps(types_data),
        'recent_transactions': recent_tx,
    }


# =============================================================================
# SYSTEM 6: Training Institute
# =============================================================================
def get_training_dashboard_context():
    """Get real Training dashboard data"""
    
    # Course stats
    active_courses = Course.objects.filter(is_active=True).count()
    inactive_courses = Course.objects.filter(is_active=False).count()
    total_courses = active_courses + inactive_courses
    
    # Enrollment stats
    active_enrollments = Enrollment.objects.filter(status='active').count()
    completed_enrollments = Enrollment.objects.filter(status='completed').count()
    dropped = Enrollment.objects.filter(status='dropped').count()
    
    # Course details with enrollment
    course_stats = Course.objects.annotate(
        enrolled=Count('enrollment', filter=Q(enrollment__status='active')),
        completed=Count('enrollment', filter=Q(enrollment__status='completed'))
    ).order_by('-enrolled')[:10]
    
    # Quiz performance (last 7 days)
    today = timezone.now().date()
    quiz_attempt_trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        attempts = QuizAttempt.objects.filter(started_at__date=day).count()
        passed = QuizAttempt.objects.filter(started_at__date=day, passed=True).count()
        quiz_attempt_trend.append({
            'day': day.strftime('%a'),
            'attempts': attempts,
            'passed': passed,
        })
    
    # Overall quiz stats
    total_attempts = QuizAttempt.objects.count()
    total_passed = QuizAttempt.objects.filter(passed=True).count()
    avg_score = QuizAttempt.objects.aggregate(avg=Sum('score') / Count('id'))['avg'] or 0
    
    # Recent enrollments
    recent_enrollments = Enrollment.objects.select_related('student', 'course').order_by('-enrolled_at')[:10]
    
    return {
        'active_courses': active_courses,
        'inactive_courses': inactive_courses,
        'total_count': total_courses,
        'active_enrollments': active_enrollments,
        'completed_enrollments': completed_enrollments,
        'dropped': dropped,
        'total_attempts': total_attempts,
        'total_passed': total_passed,
        'avg_score': float(avg_score),
        'trend_labels': json.dumps([d['day'] for d in quiz_attempt_trend]),
        'trend_attempts': json.dumps([d['attempts'] for d in quiz_attempt_trend]),
        'trend_passed': json.dumps([d['passed'] for d in quiz_attempt_trend]),
        'distribution_labels': json.dumps(['Active', 'Completed', 'Dropped']),
        'distribution_data': json.dumps([active_enrollments, completed_enrollments, dropped]),
        'course_stats': course_stats,
        'recent_enrollments': recent_enrollments,
    }


# =============================================================================
# SYSTEM 7: Job Matching Platform
# =============================================================================
def get_jobs_dashboard_context():
    """Get real Jobs dashboard data"""
    
    # Job listings status
    open_jobs = JobListing.objects.filter(status='open').count()
    closed_jobs = JobListing.objects.filter(status='closed').count()
    paused_jobs = JobListing.objects.filter(status='paused').count()
    total_jobs = open_jobs + closed_jobs + paused_jobs
    
    # Applications stats
    total_applications = JobApplication.objects.count()
    screening = JobApplication.objects.filter(status='screening').count()
    interview = JobApplication.objects.filter(status='interview').count()
    offered = JobApplication.objects.filter(status='offered').count()
    hired = JobApplication.objects.filter(status='hired').count()
    
    # Job trend (last 7 days)
    today = timezone.now().date()
    trend_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        posted = JobListing.objects.filter(posted_at__date=day).count()
        applied = JobApplication.objects.filter(applied_at__date=day).count()
        trend_data.append({
            'day': day.strftime('%a'),
            'posted': posted,
            'applied': applied,
        })
    
    # Application status breakdown
    applied_count = JobApplication.objects.filter(status='applied').count()
    rejected_count = JobApplication.objects.filter(status='rejected').count()
    
    # Top companies
    top_companies = Company.objects.annotate(
        job_count=Count('joblisting'),
        application_count=Count('joblisting__jobapplication')
    ).order_by('-job_count')[:10]
    
    # Recent applications
    recent_apps = JobApplication.objects.select_related('applicant', 'job', 'job__company').order_by('-applied_at')[:10]
    
    return {
        'open_jobs': open_jobs,
        'closed_jobs': closed_jobs,
        'paused_jobs': paused_jobs,
        'total_count': total_jobs,
        'screening': screening,
        'interview': interview,
        'offered': offered,
        'hired': hired,
        'total_applications': total_applications,
        'trend_labels': json.dumps([d['day'] for d in trend_data]),
        'trend_posted': json.dumps([d['posted'] for d in trend_data]),
        'trend_applied': json.dumps([d['applied'] for d in trend_data]),
        'distribution_labels': json.dumps(['Applied', 'Screening', 'Interview', 'Offered', 'Hired', 'Rejected']),
        'distribution_data': json.dumps([applied_count, screening, interview, offered, hired, rejected_count]),
        'top_companies': top_companies,
        'recent_applications': recent_apps,
    }


# =============================================================================
# SYSTEM 8: IP PBX Management
# =============================================================================
def get_pbx_dashboard_context():
    """Get real PBX dashboard data"""
    
    # Extension status
    online_ext = Extension.objects.filter(status='online').count()
    offline_ext = Extension.objects.filter(status='offline').count()
    busy_ext = Extension.objects.filter(status='busy').count()
    dnd_ext = Extension.objects.filter(status='dnd').count()
    total_ext = online_ext + offline_ext + busy_ext + dnd_ext
    
    # Call stats
    inbound_calls = CallLog.objects.filter(direction='inbound').count()
    outbound_calls = CallLog.objects.filter(direction='outbound').count()
    internal_calls = CallLog.objects.filter(direction='internal').count()
    total_calls = inbound_calls + outbound_calls + internal_calls
    
    # Call status breakdown
    answered = CallLog.objects.filter(status='answered').count()
    missed = CallLog.objects.filter(status='missed').count()
    voicemail = CallLog.objects.filter(status='voicemail').count()
    
    # Call trend (last 7 days)
    today = timezone.now().date()
    trend_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = CallLog.objects.filter(started_at__date=day).count()
        duration = CallLog.objects.filter(started_at__date=day).aggregate(
            total=Sum('duration_seconds')
        )['total'] or 0
        trend_data.append({
            'day': day.strftime('%a'),
            'count': count,
            'duration': duration,
        })
    
    # Direction breakdown
    direction_data = [inbound_calls, outbound_calls, internal_calls]
    
    # Top extensions
    top_extensions = Extension.objects.annotate(
        call_count=Count('calllog')
    ).order_by('-call_count')[:10]
    
    # Recent calls
    recent_calls = CallLog.objects.order_by('-started_at')[:10]
    
    return {
        'online_ext': online_ext,
        'offline_ext': offline_ext,
        'busy_ext': busy_ext,
        'dnd_ext': dnd_ext,
        'total_count': total_ext,
        'inbound_calls': inbound_calls,
        'outbound_calls': outbound_calls,
        'internal_calls': internal_calls,
        'answered': answered,
        'missed': missed,
        'voicemail': voicemail,
        'trend_labels': json.dumps([d['day'] for d in trend_data]),
        'trend_count': json.dumps([d['count'] for d in trend_data]),
        'trend_duration': json.dumps([d['duration'] for d in trend_data]),
        'distribution_labels': json.dumps(['Inbound', 'Outbound', 'Internal']),
        'distribution_data': json.dumps(direction_data),
        'top_extensions': top_extensions,
        'recent_calls': recent_calls,
    }


# =============================================================================
# SYSTEM 9: AI Chatbot
# =============================================================================
def get_chatbot_dashboard_context():
    """Get real Chatbot dashboard data"""
    from chatbot.models import ChatSession, Message, ConversationAnalytics
    
    # Session stats
    total_sessions = ChatSession.objects.count()
    today = timezone.now().date()
    today_sessions = ChatSession.objects.filter(created_at__date=today).count()
    week_sessions = ChatSession.objects.filter(
        created_at__date__gte=today - timedelta(days=7)
    ).count()
    
    # Message stats
    total_messages = Message.objects.count()
    user_messages = Message.objects.filter(message_type='user').count()
    bot_responses = Message.objects.filter(message_type='bot').count()
    
    # Session trend (last 7 days)
    trend_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        sessions = ChatSession.objects.filter(created_at__date=day).count()
        messages = Message.objects.filter(created_at__date=day).count()
        trend_data.append({
            'day': day.strftime('%a'),
            'sessions': sessions,
            'messages': messages,
        })
    
    # Analytics
    avg_satisfaction = ConversationAnalytics.objects.aggregate(
        avg=Sum('satisfaction_score') / Count('id')
    )['avg'] or 0
    
    # Chat type breakdown
    chat_types = ChatSession.objects.values('chat_type').annotate(count=Count('id'))
    
    # Recent sessions
    recent_sessions = ChatSession.objects.order_by('-last_active')[:10]
    
    return {
        'total_sessions': total_sessions,
        'today_sessions': today_sessions,
        'week_sessions': week_sessions,
        'total_messages': total_messages,
        'user_messages': user_messages,
        'bot_responses': bot_responses,
        'total_count': total_sessions,
        'avg_satisfaction': float(avg_satisfaction),
        'trend_labels': json.dumps([d['day'] for d in trend_data]),
        'trend_sessions': json.dumps([d['sessions'] for d in trend_data]),
        'trend_messages': json.dumps([d['messages'] for d in trend_data]),
        'distribution_labels': json.dumps([c['chat_type'].replace('_', ' ').title() for c in chat_types]),
        'distribution_data': json.dumps([c['count'] for c in chat_types]),
        'recent_sessions': recent_sessions,
    }


# =============================================================================
# SYSTEM 10: Face Recognition Attendance
# =============================================================================
def get_attendance_dashboard_context():
    """Get real Attendance dashboard data"""
    
    today = date.today()
    
    # Attendance today
    present_today = AttendanceRecord.objects.filter(date=today, status='present').count()
    late_today = AttendanceRecord.objects.filter(date=today, status='late').count()
    absent_today = AttendanceRecord.objects.filter(date=today, status='absent').count()
    total_today = present_today + late_today + absent_today
    
    # Employee status
    enrolled_employees = Employee.objects.filter(is_enrolled=True).count()
    active_employees = Employee.objects.filter(is_active=True).count()
    total_employees = Employee.objects.count()
    
    # Trend (last 7 days)
    trend_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        present = AttendanceRecord.objects.filter(date=day, status='present').count()
        late = AttendanceRecord.objects.filter(date=day, status='late').count()
        absent = AttendanceRecord.objects.filter(date=day, status='absent').count()
        trend_data.append({
            'day': day.strftime('%a'),
            'present': present,
            'late': late,
            'absent': absent,
        })
    
    # Status breakdown
    status_data = [present_today, late_today, absent_today]
    
    # Camera status
    online_cameras = Camera.objects.filter(is_online=True).count()
    offline_cameras = Camera.objects.filter(is_online=False).count()
    
    # High overtime employees
    high_overtime = AttendanceRecord.objects.filter(
        date=today,
        overtime_hours__gt=2
    ).select_related('employee').order_by('-overtime_hours')[:10]
    
    # Recent records
    recent_records = AttendanceRecord.objects.select_related('employee').order_by('-date', '-check_in')[:10]
    
    return {
        'present_today': present_today,
        'late_today': late_today,
        'absent_today': absent_today,
        'total_count': total_today,
        'enrolled_employees': enrolled_employees,
        'active_employees': active_employees,
        'online_cameras': online_cameras,
        'offline_cameras': offline_cameras,
        'trend_labels': json.dumps([d['day'] for d in trend_data]),
        'trend_present': json.dumps([d['present'] for d in trend_data]),
        'trend_late': json.dumps([d['late'] for d in trend_data]),
        'trend_absent': json.dumps([d['absent'] for d in trend_data]),
        'distribution_labels': json.dumps(['Present', 'Late', 'Absent']),
        'distribution_data': json.dumps(status_data),
        'high_overtime': high_overtime,
        'recent_records': recent_records,
    }
