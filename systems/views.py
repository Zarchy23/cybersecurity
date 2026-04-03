from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_http_methods
from django.db.models import Count, Sum, Avg, Q, F
from django.utils import timezone
from datetime import timedelta, date
from django.contrib.auth.decorators import login_required
import json, uuid, hashlib, random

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

from .forms import (
    ThreatAlertForm, IncidentForm, AppointmentForm, ProductForm,
    TransactionForm, EnrollmentForm, JobApplicationForm, AttendanceRecordForm,
    LabForm, ExtensionForm, CallLogForm
)

# Import real dashboard context builders
from .dashboard_context import (
    get_siem_dashboard_context,
    get_hacking_lab_dashboard_context,
    get_appointments_dashboard_context,
    get_inventory_dashboard_context,
    get_payments_dashboard_context,
    get_training_dashboard_context,
    get_jobs_dashboard_context,
    get_pbx_dashboard_context,
    get_chatbot_dashboard_context,
    get_attendance_dashboard_context,
)


# ─────────────────────────────────────────────────────────────
# SYSTEM 1 — SIEM Dashboard
# ─────────────────────────────────────────────────────────────
def siem_dashboard(request):
    ctx = get_siem_dashboard_context()
    return render(request, 'systems/siem/dashboard.html', ctx)


@csrf_exempt
@require_POST
def siem_create_alert(request):
    data = json.loads(request.body)
    alert = ThreatAlert.objects.create(
        title=data.get('title', ''),
        description=data.get('description', ''),
        severity=data.get('severity', 'medium'),
        mitre_tactic=data.get('mitre_tactic', ''),
        mitre_technique=data.get('mitre_technique', ''),
    )
    return JsonResponse({'id': str(alert.id), 'status': 'created'})


@csrf_exempt
@require_POST
def siem_update_alert(request, alert_id):
    alert = get_object_or_404(ThreatAlert, id=alert_id)
    data = json.loads(request.body)
    alert.status = data.get('status', alert.status)
    alert.save()
    return JsonResponse({'id': str(alert.id), 'status': alert.status})


@csrf_exempt
@require_POST
def siem_create_incident(request):
    data = json.loads(request.body)
    incident = Incident.objects.create(
        title=data.get('title', ''),
        description=data.get('description', ''),
        priority=data.get('priority', 'p3'),
    )
    return JsonResponse({'id': str(incident.id), 'status': 'created'})


# ─────────────────────────────────────────────────────────────
# SYSTEM 2 — Ethical Hacking Lab
# ─────────────────────────────────────────────────────────────
def hacking_lab(request):
    ctx = get_hacking_lab_dashboard_context()
    return render(request, 'systems/hacking_lab/dashboard.html', ctx)


@csrf_exempt
@require_POST
def lab_submit_flag(request, lab_id):
    lab = get_object_or_404(Lab, id=lab_id)
    data = json.loads(request.body)
    submitted = data.get('flag', '').strip()
    is_correct = (submitted == lab.flag)
    points = lab.points if is_correct else 0

    sub = LabSubmission.objects.create(
        user=request.user if request.user.is_authenticated else None,
        lab=lab, submitted_flag=submitted, is_correct=is_correct, points_earned=points
    )
    if is_correct:
        lab.completions += 1
        lab.save()

    return JsonResponse({'correct': is_correct, 'points': points, 'message': 'Correct! Flag captured!' if is_correct else 'Wrong flag. Try again.'})


# ─────────────────────────────────────────────────────────────
# SYSTEM 3 — Appointment System
# ─────────────────────────────────────────────────────────────
def appointments_dashboard(request):
    ctx = get_appointments_dashboard_context()
    return render(request, 'systems/appointments/dashboard.html', ctx)


@csrf_exempt
@require_POST
def appointment_create(request):
    data = json.loads(request.body)
    doctor = get_object_or_404(Doctor, id=data['doctor_id'])
    patient = get_object_or_404(Patient, id=data['patient_id'])
    risk = round(random.uniform(0.05, 0.45), 2)
    appt = Appointment.objects.create(
        doctor=doctor, patient=patient,
        date=data['date'], time=data['time'],
        reason=data.get('reason', ''), no_show_risk=risk
    )
    return JsonResponse({'id': str(appt.id), 'no_show_risk': risk, 'status': 'scheduled'})


@csrf_exempt
@require_POST
def appointment_update_status(request, appt_id):
    appt = get_object_or_404(Appointment, id=appt_id)
    data = json.loads(request.body)
    appt.status = data.get('status', appt.status)
    if data.get('notes'):
        appt.notes = data['notes']
    if data.get('prescription'):
        appt.prescription = data['prescription']
    appt.save()
    return JsonResponse({'id': str(appt.id), 'status': appt.status})


# ─────────────────────────────────────────────────────────────
# SYSTEM 4 — Smart Inventory
# ─────────────────────────────────────────────────────────────
def inventory_dashboard(request):
    ctx = get_inventory_dashboard_context()
    return render(request, 'systems/inventory/dashboard.html', ctx)


@csrf_exempt
@require_POST
def inventory_stock_move(request):
    data = json.loads(request.body)
    product = get_object_or_404(Product, id=data['product_id'])
    qty = int(data['quantity'])
    mtype = data['movement_type']

    if mtype == 'in':
        product.quantity += qty
    elif mtype == 'out':
        product.quantity = max(0, product.quantity - qty)
    elif mtype == 'adjustment':
        product.quantity = qty
    product.save()

    StockMovement.objects.create(
        product=product, movement_type=mtype, quantity=qty,
        reference=data.get('reference', ''), notes=data.get('notes', '')
    )
    return JsonResponse({'product': product.name, 'new_quantity': product.quantity, 'status': product.stock_status})


@csrf_exempt
@require_POST
def inventory_add_product(request):
    data = json.loads(request.body)
    wh = Warehouse.objects.first()
    product = Product.objects.create(
        sku=data.get('sku', f'SKU-{uuid.uuid4().hex[:8].upper()}'),
        name=data['name'], category=data.get('category', 'General'),
        unit_price=data.get('unit_price', 0), cost_price=data.get('cost_price', 0),
        quantity=data.get('quantity', 0), reorder_level=data.get('reorder_level', 10),
        warehouse=wh
    )
    return JsonResponse({'id': product.id, 'sku': product.sku, 'status': 'created'})


# ─────────────────────────────────────────────────────────────
# SYSTEM 5 — Payment System
# ─────────────────────────────────────────────────────────────
def payments_dashboard(request):
    ctx = get_payments_dashboard_context()
    return render(request, 'systems/payments/dashboard.html', ctx)


@csrf_exempt
@require_POST
def payment_transfer(request):
    data = json.loads(request.body)
    sender = get_object_or_404(Wallet, id=data['sender_id'])
    receiver = get_object_or_404(Wallet, id=data['receiver_id'])
    amount = round(float(data['amount']), 2)
    fee = round(amount * 0.015, 2)

    risk = round(random.uniform(0, 0.3), 2)
    if amount > 5000:
        risk = round(random.uniform(0.4, 0.9), 2)

    idem_key = data.get('idempotency_key', uuid.uuid4().hex)

    if sender.balance < (amount + fee):
        return JsonResponse({'error': 'Insufficient funds'}, status=400)

    txn = Transaction.objects.create(
        idempotency_key=idem_key, sender=sender, receiver=receiver,
        transaction_type='transfer', amount=amount, fee=fee,
        currency=sender.currency, status='completed',
        description=data.get('description', ''), risk_score=risk
    )
    sender.balance -= (amount + fee)
    sender.save()
    receiver.balance += amount
    receiver.save()

    if risk > 0.6:
        FraudAlert.objects.create(transaction=txn, reason='High risk score detected', risk_score=risk)

    return JsonResponse({'id': str(txn.id), 'fee': float(fee), 'risk_score': risk, 'status': 'completed'})


@csrf_exempt
@require_POST
def payment_deposit(request):
    data = json.loads(request.body)
    wallet = get_object_or_404(Wallet, id=data['wallet_id'])
    amount = round(float(data['amount']), 2)

    txn = Transaction.objects.create(
        idempotency_key=uuid.uuid4().hex, receiver=wallet,
        transaction_type='deposit', amount=amount, currency=wallet.currency,
        status='completed', description=data.get('description', 'Deposit')
    )
    wallet.balance += amount
    wallet.save()
    return JsonResponse({'id': str(txn.id), 'new_balance': float(wallet.balance), 'status': 'completed'})


# ─────────────────────────────────────────────────────────────
# SYSTEM 6 — Training Institute
# ─────────────────────────────────────────────────────────────
def training_dashboard(request):
    ctx = get_training_dashboard_context()
    return render(request, 'systems/training/dashboard.html', ctx)


@csrf_exempt
@require_POST
def training_enroll(request):
    data = json.loads(request.body)
    course = get_object_or_404(Course, id=data['course_id'])
    if course.enrolled_count >= course.max_students:
        return JsonResponse({'error': 'Course is full', 'status': 'waitlisted'}, status=400)
    from django.contrib.auth.models import User
    student = User.objects.filter(id=data.get('student_id')).first()
    if not student:
        return JsonResponse({'error': 'Student not found'}, status=404)
    enrollment, created = Enrollment.objects.get_or_create(student=student, course=course)
    return JsonResponse({'enrolled': created, 'status': enrollment.status})


@csrf_exempt
@require_POST
def training_submit_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    data = json.loads(request.body)
    answers = data.get('answers', [])

    correct = 0
    for i, q in enumerate(quiz.questions):
        if i < len(answers) and answers[i] == q.get('answer'):
            correct += 1

    total = len(quiz.questions) if quiz.questions else 1
    score = round((correct / total) * 100, 1)
    passed = score >= quiz.pass_score

    attempt = QuizAttempt.objects.create(
        student=request.user if request.user.is_authenticated else None,
        quiz=quiz, answers=answers, score=score, passed=passed,
        completed_at=timezone.now()
    )

    if passed:
        h = hashlib.sha256(f"{attempt.id}-{quiz.course_id}".encode()).hexdigest()
        Certificate.objects.get_or_create(
            student=attempt.student, course=quiz.course,
            defaults={'grade': 'A' if score >= 90 else 'B' if score >= 80 else 'C', 'verification_hash': h}
        )

    return JsonResponse({'score': score, 'passed': passed, 'correct': correct, 'total': total})


# ─────────────────────────────────────────────────────────────
# SYSTEM 7 — Job Platform
# ─────────────────────────────────────────────────────────────
def jobs_dashboard(request):
    ctx = get_jobs_dashboard_context()
    return render(request, 'systems/jobs/dashboard.html', ctx)


@csrf_exempt
@require_POST
def job_apply(request, job_id):
    job = get_object_or_404(JobListing, id=job_id)
    data = json.loads(request.body)
    from django.contrib.auth.models import User
    applicant = User.objects.filter(id=data.get('applicant_id')).first()
    if not applicant:
        return JsonResponse({'error': 'User not found'}, status=404)

    match_score = round(random.uniform(0.4, 0.98), 2)
    app, created = JobApplication.objects.get_or_create(
        applicant=applicant, job=job,
        defaults={'cover_letter': data.get('cover_letter', ''), 'match_score': match_score}
    )
    return JsonResponse({'id': app.id, 'match_score': match_score, 'created': created})


@csrf_exempt
@require_POST
def job_create(request):
    data = json.loads(request.body)
    company = get_object_or_404(Company, id=data['company_id'])
    job = JobListing.objects.create(
        company=company, title=data['title'],
        description=data.get('description', ''), requirements=data.get('requirements', ''),
        skills=data.get('skills', []), job_type=data.get('job_type', 'full_time'),
        location=data.get('location', ''), is_remote=data.get('is_remote', False),
        salary_min=data.get('salary_min'), salary_max=data.get('salary_max'),
    )
    return JsonResponse({'id': str(job.id), 'status': 'created'})


# ─────────────────────────────────────────────────────────────
# SYSTEM 8 — IP PBX
# ─────────────────────────────────────────────────────────────
def pbx_dashboard(request):
    ctx = get_pbx_dashboard_context()
    return render(request, 'systems/pbx/dashboard.html', ctx)


# ─────────────────────────────────────────────────────────────
# SYSTEM 9 — AI Chatbot (already functional via chatbot app)
# ─────────────────────────────────────────────────────────────
def chatbot_dashboard(request):
    ctx = get_chatbot_dashboard_context()
    return render(request, 'systems/chatbot_ai/dashboard.html', ctx)


# ─────────────────────────────────────────────────────────────
# SYSTEM 10 — Face Recognition Attendance
# ─────────────────────────────────────────────────────────────
def attendance_dashboard(request):
    ctx = get_attendance_dashboard_context()
    return render(request, 'systems/attendance/dashboard.html', ctx)


@csrf_exempt
@require_POST
def attendance_check_in(request):
    data = json.loads(request.body)
    employee = get_object_or_404(Employee, employee_id=data['employee_id'])
    today = date.today()
    record, created = AttendanceRecord.objects.get_or_create(
        employee=employee, date=today,
        defaults={
            'check_in': timezone.now(),
            'status': 'late' if timezone.now().hour >= 9 else 'present',
            'confidence_score': round(random.uniform(0.85, 0.99), 2),
            'camera_id': data.get('camera_id', 'CAM-01'),
        }
    )
    return JsonResponse({
        'employee': employee.name, 'status': record.status,
        'check_in': record.check_in.isoformat() if record.check_in else None,
        'new_record': created, 'confidence': record.confidence_score
    })


@csrf_exempt
@require_POST
def attendance_check_out(request):
    data = json.loads(request.body)
    employee = get_object_or_404(Employee, employee_id=data['employee_id'])
    today = date.today()
    try:
        record = AttendanceRecord.objects.get(employee=employee, date=today)
        record.check_out = timezone.now()
        if record.check_in:
            hours = (record.check_out - record.check_in).total_seconds() / 3600
            record.overtime_hours = max(0, round(hours - 8, 2))
        record.save()
        return JsonResponse({'employee': employee.name, 'check_out': record.check_out.isoformat(), 'overtime': record.overtime_hours})
    except AttendanceRecord.DoesNotExist:
        return JsonResponse({'error': 'No check-in record found'}, status=404)


# ─────────────────────────────────────────────────────────────
# CRUD VIEWS - Add, Edit, Delete Operations
# ─────────────────────────────────────────────────────────────

# SIEM - Alert Management
@login_required
@require_http_methods(["GET", "POST"])
def siem_alert_add(request):
    if request.method == 'POST':
        form = ThreatAlertForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:siem')
    else:
        form = ThreatAlertForm()
    return render(request, 'systems/siem/alert_form.html', {'form': form, 'title': 'Add Alert'})


@login_required
@require_http_methods(["GET", "POST"])
def siem_alert_edit(request, alert_id):
    alert = get_object_or_404(ThreatAlert, id=alert_id)
    if request.method == 'POST':
        form = ThreatAlertForm(request.POST, instance=alert)
        if form.is_valid():
            form.save()
            return redirect('systems:siem')
    else:
        form = ThreatAlertForm(instance=alert)
    return render(request, 'systems/siem/alert_form.html', {'form': form, 'alert': alert, 'title': 'Edit Alert'})


@login_required
@require_http_methods(["POST"])
def siem_alert_delete(request, alert_id):
    alert = get_object_or_404(ThreatAlert, id=alert_id)
    alert.delete()
    return redirect('systems:siem')


# SIEM - Incident Management
@login_required
@require_http_methods(["GET", "POST"])
def siem_incident_add(request):
    if request.method == 'POST':
        form = IncidentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:siem')
    else:
        form = IncidentForm()
    return render(request, 'systems/siem/incident_form.html', {'form': form, 'title': 'Add Incident'})


@login_required
@require_http_methods(["GET", "POST"])
def siem_incident_edit(request, incident_id):
    incident = get_object_or_404(Incident, id=incident_id)
    if request.method == 'POST':
        form = IncidentForm(request.POST, instance=incident)
        if form.is_valid():
            form.save()
            return redirect('systems:siem')
    else:
        form = IncidentForm(instance=incident)
    return render(request, 'systems/siem/incident_form.html', {'form': form, 'incident': incident, 'title': 'Edit Incident'})


@login_required
@require_http_methods(["POST"])
def siem_incident_delete(request, incident_id):
    incident = get_object_or_404(Incident, id=incident_id)
    incident.delete()
    return redirect('systems:siem')


# Appointments Management
@login_required
@require_http_methods(["GET", "POST"])
def appointment_add(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:appointments')
    else:
        form = AppointmentForm()
    return render(request, 'systems/appointments/form.html', {'form': form, 'title': 'Book Appointment'})


@login_required
@require_http_methods(["GET", "POST"])
def appointment_edit(request, appt_id):
    appointment = get_object_or_404(Appointment, id=appt_id)
    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            return redirect('systems:appointments')
    else:
        form = AppointmentForm(instance=appointment)
    return render(request, 'systems/appointments/form.html', {'form': form, 'appointment': appointment, 'title': 'Edit Appointment'})


@login_required
@require_http_methods(["POST"])
def appointment_delete(request, appt_id):
    appointment = get_object_or_404(Appointment, id=appt_id)
    appointment.delete()
    return redirect('systems:appointments')


# Inventory Management
@login_required
@require_http_methods(["GET", "POST"])
def product_add(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:inventory')
    else:
        form = ProductForm()
    return render(request, 'systems/inventory/product_form.html', {'form': form, 'title': 'Add Product'})


@login_required
@require_http_methods(["GET", "POST"])
def product_edit(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('systems:inventory')
    else:
        form = ProductForm(instance=product)
    return render(request, 'systems/inventory/product_form.html', {'form': form, 'product': product, 'title': 'Edit Product'})


@login_required
@require_http_methods(["POST"])
def product_delete(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.delete()
    return redirect('systems:inventory')


# Payment Management
@login_required
@require_http_methods(["GET", "POST"])
def transaction_add(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:payments')
    else:
        form = TransactionForm()
    return render(request, 'systems/payments/transaction_form.html', {'form': form, 'title': 'New Transaction'})


@login_required
@require_http_methods(["POST"])
def transaction_delete(request, transaction_id):
    transaction = get_object_or_404(Transaction, id=transaction_id)
    transaction.delete()
    return redirect('systems:payments')


# Training Management
@login_required
@require_http_methods(["GET", "POST"])
def enrollment_add(request):
    if request.method == 'POST':
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:training')
    else:
        form = EnrollmentForm()
    return render(request, 'systems/training/enrollment_form.html', {'form': form, 'title': 'Enroll Course'})


@login_required
@require_http_methods(["POST"])
def enrollment_delete(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    enrollment.delete()
    return redirect('systems:training')


# Jobs Management
@login_required
@require_http_methods(["GET", "POST"])
def job_application_add(request):
    if request.method == 'POST':
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:jobs')
    else:
        form = JobApplicationForm()
    return render(request, 'systems/jobs/application_form.html', {'form': form, 'title': 'Apply for Job'})


@login_required
@require_http_methods(["POST"])
def job_application_delete(request, application_id):
    application = get_object_or_404(JobApplication, id=application_id)
    application.delete()
    return redirect('systems:jobs')


# Attendance Management
@login_required
@require_http_methods(["GET", "POST"])
def attendance_record_add(request):
    if request.method == 'POST':
        form = AttendanceRecordForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:attendance')
    else:
        form = AttendanceRecordForm()
    return render(request, 'systems/attendance/record_form.html', {'form': form, 'title': 'Add Attendance'})


@login_required
@require_http_methods(["GET", "POST"])
def attendance_record_edit(request, record_id):
    record = get_object_or_404(AttendanceRecord, id=record_id)
    if request.method == 'POST':
        form = AttendanceRecordForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            return redirect('systems:attendance')
    else:
        form = AttendanceRecordForm(instance=record)
    return render(request, 'systems/attendance/record_form.html', {'form': form, 'record': record, 'title': 'Edit Attendance'})


@login_required
@require_http_methods(["POST"])
def attendance_record_delete(request, record_id):
    record = get_object_or_404(AttendanceRecord, id=record_id)
    record.delete()
    return redirect('systems:attendance')


# ─────────────────────────────────────────────────────────────
# SYSTEM 2B — Hacking Lab CRUD Views
# ─────────────────────────────────────────────────────────────

@login_required
@require_http_methods(["GET", "POST"])
def lab_challenge_add(request):
    if request.method == 'POST':
        form = LabForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:hacking_lab')
    else:
        form = LabForm()
    return render(request, 'systems/hacking_lab/challenge_form.html', {'form': form, 'title': 'Add Challenge'})


@login_required
@require_http_methods(["GET", "POST"])
def lab_challenge_edit(request, lab_id):
    lab = get_object_or_404(Lab, id=lab_id)
    if request.method == 'POST':
        form = LabForm(request.POST, instance=lab)
        if form.is_valid():
            form.save()
            return redirect('systems:hacking_lab')
    else:
        form = LabForm(instance=lab)
    return render(request, 'systems/hacking_lab/challenge_form.html', {'form': form, 'title': 'Edit Challenge'})


@login_required
@require_http_methods(["GET", "POST"])
def lab_challenge_delete(request, lab_id):
    lab = get_object_or_404(Lab, id=lab_id)
    if request.method == 'POST':
        lab.delete()
        return redirect('systems:hacking_lab')
    return render(request, 'systems/hacking_lab/challenge_confirm_delete.html', {'lab': lab})


# ─────────────────────────────────────────────────────────────
# SYSTEM 8 — PBX CRUD Views
# ─────────────────────────────────────────────────────────────

@login_required
@require_http_methods(["GET", "POST"])
def pbx_extension_add(request):
    if request.method == 'POST':
        form = ExtensionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:pbx')
    else:
        form = ExtensionForm()
    return render(request, 'systems/pbx/extension_form.html', {'form': form, 'title': 'Add Extension'})


@login_required
@require_http_methods(["GET", "POST"])
def pbx_extension_edit(request, ext_id):
    extension = get_object_or_404(Extension, id=ext_id)
    if request.method == 'POST':
        form = ExtensionForm(request.POST, instance=extension)
        if form.is_valid():
            form.save()
            return redirect('systems:pbx')
    else:
        form = ExtensionForm(instance=extension)
    return render(request, 'systems/pbx/extension_form.html', {'form': form, 'title': 'Edit Extension'})


@login_required
@require_http_methods(["GET", "POST"])
def pbx_extension_delete(request, ext_id):
    extension = get_object_or_404(Extension, id=ext_id)
    extension.delete()
    return redirect('systems:pbx')


@login_required
@require_http_methods(["GET", "POST"])
def pbx_call_add(request):
    if request.method == 'POST':
        form = CallLogForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('systems:pbx')
    else:
        form = CallLogForm()
    return render(request, 'systems/pbx/call_form.html', {'form': form, 'title': 'Log Call'})


@login_required
@require_http_methods(["GET", "POST"])
def pbx_call_delete(request, call_id):
    call = get_object_or_404(CallLog, id=call_id)
    call.delete()
    return redirect('systems:pbx')


# ─────────────────────────────────────────────────────────────
# GENERIC SUB-PAGE VIEW — serves all 367 feature templates
# ─────────────────────────────────────────────────────────────
SYSTEM_TEMPLATE_MAP = {
    'siem': 'siem',
    'hacking-lab': 'hacking_lab',
    'appointments': 'appointments',
    'inventory': 'inventory',
    'payments': 'payments',
    'training': 'training',
    'jobs': 'jobs',
    'pbx': 'pbx',
    'chatbot-analytics': 'chatbot_ai',
    'attendance': 'attendance',
}

def system_subpage(request, system_slug, page_slug):
    from django.http import Http404
    template_dir = SYSTEM_TEMPLATE_MAP.get(system_slug)
    if not template_dir:
        raise Http404(f'System not found: {system_slug}')
    
    template_name = f'systems/{template_dir}/{page_slug.replace("-", "_")}.html'
    context = {'system_slug': system_slug, 'page_slug': page_slug}
    
    # Load real data based on system and page
    try:
        if system_slug == 'siem':
            if 'alert' in page_slug or 'routing' in page_slug:
                context['items'] = list(ThreatAlert.objects.values('id', 'title', 'severity', 'status', 'created_at')[:50])
                context['api_endpoint'] = '/systems/siem/api/alert/create/'
            elif 'incident' in page_slug:
                context['items'] = list(Incident.objects.values('id', 'title', 'priority', 'status', 'created_at')[:50])
                context['api_endpoint'] = '/systems/siem/api/incident/create/'
            elif 'log' in page_slug or 'event' in page_slug:
                context['items'] = list(SecurityLog.objects.values('id', 'source', 'severity', 'event_type', 'timestamp')[:50])
                
        elif system_slug == 'appointments':
            if 'appointment' in page_slug or 'booking' in page_slug or 'scheduling' in page_slug:
                context['items'] = list(Appointment.objects.values('id', 'patient', 'doctor', 'date', 'status', 'created_at')[:50])
                context['api_endpoint'] = '/systems/appointments/api/create/'
            elif 'doctor' in page_slug:
                context['items'] = list(Doctor.objects.values('id', 'name', 'specialization', 'is_active')[:50])
                
        elif system_slug == 'inventory':
            if 'product' in page_slug or 'stock' in page_slug or 'accounting' in page_slug:
                context['items'] = list(Product.objects.values('id', 'sku', 'name', 'category', 'quantity', 'unit_price')[:50])
                context['api_endpoint'] = '/systems/inventory/api/product/add/'
            elif 'sensor' in page_slug or 'iot' in page_slug:
                context['items'] = list(IoTSensor.objects.values('id', 'name', 'sensor_type', 'current_value', 'is_online')[:50])
                
        elif system_slug == 'payments':
            if 'transaction' in page_slug or 'wallet' in page_slug:
                context['items'] = list(Transaction.objects.values('id', 'transaction_type', 'amount', 'status', 'created_at')[:50])
                context['api_endpoint'] = '/systems/payments/api/transfer/'
                
        elif system_slug == 'training':
            if 'enrollment' in page_slug or 'course' in page_slug:
                context['items'] = list(Enrollment.objects.values('id', 'student', 'course', 'status', 'created_at')[:50])
                context['api_endpoint'] = '/systems/training/api/enroll/'
                
        elif system_slug == 'jobs':
            if 'application' in page_slug or 'hiring' in page_slug:
                context['items'] = list(JobApplication.objects.values('id', 'applicant', 'job', 'status', 'created_at')[:50])
                context['api_endpoint'] = '/systems/jobs/api/create/'
            elif 'listing' in page_slug or 'vacancy' in page_slug:
                context['items'] = list(JobListing.objects.values('id', 'title', 'department', 'status', 'created_at')[:50])
                
        elif system_slug == 'hacking-lab':
            if 'challenge' in page_slug or 'challenge' in page_slug:
                context['items'] = list(Lab.objects.values('id', 'name', 'difficulty', 'category', 'points', 'is_active')[:50])
                context['api_endpoint'] = '/systems/hacking-lab/api/submit/'
            elif 'team' in page_slug:
                context['items'] = list(CTFTeam.objects.values('id', 'name', 'score', 'created_at')[:50])
                
        elif system_slug == 'pbx':
            if 'extension' in page_slug or 'extensions' in page_slug:
                context['items'] = list(Extension.objects.values('id', 'extension_number', 'owner_name', 'status', 'created_at')[:50])
                context['api_endpoint'] = '/systems/pbx/extension/add/'
            elif 'call' in page_slug or 'log' in page_slug:
                context['items'] = list(CallLog.objects.values('id', 'caller', 'callee', 'duration', 'status', 'created_at')[:50])
                
        elif system_slug == 'attendance':
            if 'record' in page_slug or 'check' in page_slug:
                today = date.today()
                context['items'] = list(AttendanceRecord.objects.filter(date=today).values('id', 'employee', 'status', 'check_in', 'check_out')[:50])
                context['api_endpoint'] = '/systems/attendance/api/check-in/'
                
        elif system_slug == 'chatbot-analytics':
            if 'conversation' in page_slug or 'chat' in page_slug:
                from chatbot.models import ChatSession
                context['items'] = list(ChatSession.objects.values('id', 'session_id', 'chat_type', 'created_at', 'last_active')[:50])
                
    except Exception as e:
        # If model doesn't exist or query fails, just pass empty list
        context['items'] = []
    
    return render(request, template_name, context)


# ─────────────────────────────────────────────────────────────
# JSON API endpoints for AJAX data
# ─────────────────────────────────────────────────────────────
def api_siem_logs(request):
    logs = SecurityLog.objects.values('id', 'source', 'source_ip', 'severity', 'event_type', 'message', 'timestamp')[:200]
    return JsonResponse(list(logs), safe=False)

def api_inventory_products(request):
    products = Product.objects.values('id', 'sku', 'name', 'category', 'quantity', 'reorder_level', 'unit_price')
    return JsonResponse(list(products), safe=False)

def api_iot_sensors(request):
    sensors = IoTSensor.objects.values('id', 'name', 'sensor_type', 'current_value', 'unit', 'threshold_min', 'threshold_max', 'is_online')
    return JsonResponse(list(sensors), safe=False)

def api_transactions(request):
    txns = Transaction.objects.values('id', 'transaction_type', 'amount', 'currency', 'status', 'risk_score', 'created_at')[:100]
    return JsonResponse(list(txns), safe=False)

def api_attendance_today(request):
    today = date.today()
    records = AttendanceRecord.objects.filter(date=today).select_related('employee')
    data = [{'employee': r.employee.name, 'department': r.employee.department, 'status': r.status,
             'check_in': r.check_in.isoformat() if r.check_in else None, 'confidence': r.confidence_score} for r in records]
    return JsonResponse(data, safe=False)
