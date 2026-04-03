from django.db import models
from django.contrib.auth.models import User
import uuid


# =============================================================================
# SYSTEM 1: SIEM — Security Information & Event Management
# =============================================================================
class SecurityLog(models.Model):
    SEVERITY_CHOICES = [('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('critical', 'Critical')]
    SOURCE_CHOICES = [('firewall', 'Firewall'), ('server', 'Server'), ('endpoint', 'Endpoint'), ('router', 'Router'), ('cloud', 'Cloud'), ('ids', 'IDS/IPS')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.CharField(max_length=30, choices=SOURCE_CHOICES, default='server')
    source_ip = models.GenericIPAddressField(null=True, blank=True)
    destination_ip = models.GenericIPAddressField(null=True, blank=True)
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default='low')
    event_type = models.CharField(max_length=100)
    message = models.TextField()
    raw_log = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"[{self.severity.upper()}] {self.event_type} from {self.source}"


class ThreatAlert(models.Model):
    STATUS_CHOICES = [('new', 'New'), ('investigating', 'Investigating'), ('resolved', 'Resolved'), ('false_positive', 'False Positive')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.CharField(max_length=10, choices=SecurityLog.SEVERITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    mitre_tactic = models.CharField(max_length=100, blank=True)
    mitre_technique = models.CharField(max_length=100, blank=True)
    source_log = models.ForeignKey(SecurityLog, on_delete=models.SET_NULL, null=True, blank=True)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.status}] {self.title}"


class DetectionRule(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    rule_type = models.CharField(max_length=30, choices=[('sigma', 'Sigma'), ('custom', 'Custom'), ('behavioral', 'Behavioral')])
    pattern = models.TextField(help_text="Detection pattern / query")
    severity = models.CharField(max_length=10, choices=SecurityLog.SEVERITY_CHOICES, default='medium')
    enabled = models.BooleanField(default=True)
    hits = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Incident(models.Model):
    PRIORITY_CHOICES = [('p1', 'P1 - Critical'), ('p2', 'P2 - High'), ('p3', 'P3 - Medium'), ('p4', 'P4 - Low')]
    STATUS_CHOICES = [('open', 'Open'), ('in_progress', 'In Progress'), ('contained', 'Contained'), ('resolved', 'Resolved'), ('closed', 'Closed')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField()
    priority = models.CharField(max_length=5, choices=PRIORITY_CHOICES, default='p3')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='open')
    alerts = models.ManyToManyField(ThreatAlert, blank=True)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    evidence = models.TextField(blank=True, help_text="Attached evidence notes")
    resolution = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.priority}] {self.title}"


# =============================================================================
# SYSTEM 2: Ethical Hacking Lab
# =============================================================================
class Lab(models.Model):
    DIFFICULTY_CHOICES = [('beginner', 'Beginner'), ('intermediate', 'Intermediate'), ('advanced', 'Advanced'), ('expert', 'Expert')]
    CATEGORY_CHOICES = [('web', 'Web App'), ('network', 'Network'), ('ad', 'Active Directory'), ('cloud', 'Cloud'), ('mobile', 'Mobile'), ('binary', 'Binary Exploitation'), ('forensics', 'Forensics'), ('scada', 'SCADA/ICS')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='web')
    difficulty = models.CharField(max_length=15, choices=DIFFICULTY_CHOICES, default='beginner')
    points = models.IntegerField(default=100)
    flag = models.CharField(max_length=200, help_text="The flag to capture")
    hints = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    completions = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['difficulty', 'name']

    def __str__(self):
        return f"[{self.difficulty}] {self.name}"


class LabSubmission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    lab = models.ForeignKey(Lab, on_delete=models.CASCADE)
    submitted_flag = models.CharField(max_length=200)
    is_correct = models.BooleanField(default=False)
    points_earned = models.IntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']


class CTFTeam(models.Model):
    name = models.CharField(max_length=100)
    members = models.ManyToManyField(User, blank=True)
    score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.score} pts)"


# =============================================================================
# SYSTEM 3: Appointment Scheduling
# =============================================================================
class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200)
    specialization = models.CharField(max_length=100)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    available_days = models.JSONField(default=list, help_text="e.g. ['Monday','Tuesday']")
    slot_duration = models.IntegerField(default=30, help_text="Minutes per slot")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Dr. {self.name} ({self.specialization})"


class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    medical_history = models.TextField(blank=True)
    insurance_provider = models.CharField(max_length=100, blank=True)
    insurance_number = models.CharField(max_length=50, blank=True)

    def __str__(self):
        return self.name


class Appointment(models.Model):
    STATUS_CHOICES = [('scheduled', 'Scheduled'), ('confirmed', 'Confirmed'), ('in_progress', 'In Progress'), ('completed', 'Completed'), ('cancelled', 'Cancelled'), ('no_show', 'No Show')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='scheduled')
    reason = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    prescription = models.TextField(blank=True)
    no_show_risk = models.FloatField(default=0.0, help_text="AI predicted no-show probability 0-1")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'time']

    def __str__(self):
        return f"{self.patient.name} → Dr. {self.doctor.name} on {self.date}"


# =============================================================================
# SYSTEM 4: Smart Inventory (IoT)
# =============================================================================
class Warehouse(models.Model):
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=300)
    capacity = models.IntegerField(default=10000)
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    sku = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quantity = models.IntegerField(default=0)
    reorder_level = models.IntegerField(default=10)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    barcode = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.sku} — {self.name} (Qty: {self.quantity})"

    @property
    def stock_status(self):
        if self.quantity <= 0:
            return 'out_of_stock'
        elif self.quantity <= self.reorder_level:
            return 'low_stock'
        return 'in_stock'

    @property
    def stock_value(self):
        return self.quantity * self.unit_price


class Supplier(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    rating = models.FloatField(default=3.0, help_text="1-5 supplier score")
    on_time_delivery_pct = models.FloatField(default=90.0)
    products = models.ManyToManyField(Product, blank=True)

    def __str__(self):
        return self.name


class StockMovement(models.Model):
    TYPE_CHOICES = [('in', 'Stock In'), ('out', 'Stock Out'), ('transfer', 'Transfer'), ('adjustment', 'Adjustment'), ('return', 'Return')]
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    movement_type = models.CharField(max_length=12, choices=TYPE_CHOICES)
    quantity = models.IntegerField()
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']


class IoTSensor(models.Model):
    SENSOR_TYPES = [('weight', 'Weight Sensor'), ('temperature', 'Temperature'), ('humidity', 'Humidity'), ('motion', 'Motion'), ('rfid', 'RFID Gate')]
    name = models.CharField(max_length=100)
    sensor_type = models.CharField(max_length=15, choices=SENSOR_TYPES)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    location_detail = models.CharField(max_length=100, blank=True, help_text="e.g. Aisle 3, Shelf B")
    current_value = models.FloatField(default=0)
    unit = models.CharField(max_length=20, default='units')
    threshold_min = models.FloatField(null=True, blank=True)
    threshold_max = models.FloatField(null=True, blank=True)
    is_online = models.BooleanField(default=True)
    last_reading = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.sensor_type})"

    @property
    def is_alert(self):
        if self.threshold_max and self.current_value > self.threshold_max:
            return True
        if self.threshold_min and self.current_value < self.threshold_min:
            return True
        return False


# =============================================================================
# SYSTEM 5: Digital Payment & Wallet
# =============================================================================
class Wallet(models.Model):
    WALLET_TYPES = [('personal', 'Personal'), ('business', 'Business'), ('savings', 'Savings')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    owner_name = models.CharField(max_length=200)
    wallet_type = models.CharField(max_length=10, choices=WALLET_TYPES, default='personal')
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default='USD')
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.owner_name} [{self.wallet_type}] — {self.currency} {self.balance}"


class Transaction(models.Model):
    TYPE_CHOICES = [('deposit', 'Deposit'), ('withdrawal', 'Withdrawal'), ('transfer', 'Transfer'), ('payment', 'Payment'), ('refund', 'Refund')]
    STATUS_CHOICES = [('pending', 'Pending'), ('completed', 'Completed'), ('failed', 'Failed'), ('reversed', 'Reversed')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    idempotency_key = models.CharField(max_length=64, unique=True)
    sender = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name='sent_transactions', null=True, blank=True)
    receiver = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name='received_transactions', null=True, blank=True)
    transaction_type = models.CharField(max_length=12, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default='USD')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    description = models.TextField(blank=True)
    risk_score = models.FloatField(default=0.0, help_text="AI fraud risk 0-1")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.transaction_type} {self.currency} {self.amount} [{self.status}]"


class FraudAlert(models.Model):
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE)
    reason = models.CharField(max_length=200)
    risk_score = models.FloatField()
    is_confirmed_fraud = models.BooleanField(null=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


# =============================================================================
# SYSTEM 6: Training Institute
# =============================================================================
class Course(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField()
    instructor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    category = models.CharField(max_length=100)
    duration_weeks = models.IntegerField(default=8)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_students = models.IntegerField(default=30)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    @property
    def enrolled_count(self):
        return self.enrollment_set.filter(status='active').count()


class Enrollment(models.Model):
    STATUS_CHOICES = [('active', 'Active'), ('completed', 'Completed'), ('dropped', 'Dropped'), ('waitlisted', 'Waitlisted')]
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='active')
    progress = models.FloatField(default=0.0, help_text="0-100 completion %")
    grade = models.CharField(max_length=5, blank=True)
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['student', 'course']

    def __str__(self):
        return f"{self.student.username} → {self.course.title}"


class Quiz(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    questions = models.JSONField(default=list, help_text="List of {question, options[], answer}")
    time_limit_minutes = models.IntegerField(default=30)
    pass_score = models.IntegerField(default=70)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Quizzes"

    def __str__(self):
        return f"{self.course.title} — {self.title}"


class QuizAttempt(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    answers = models.JSONField(default=list)
    score = models.FloatField(default=0)
    passed = models.BooleanField(default=False)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']


class Certificate(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    grade = models.CharField(max_length=5)
    issued_at = models.DateTimeField(auto_now_add=True)
    verification_hash = models.CharField(max_length=64, unique=True)

    def __str__(self):
        return f"Cert: {self.student.username} — {self.course.title}"


# =============================================================================
# SYSTEM 7: Job Matching Platform
# =============================================================================
class Company(models.Model):
    name = models.CharField(max_length=200)
    industry = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    size = models.CharField(max_length=50, blank=True, help_text="e.g. 50-100")
    logo_url = models.URLField(blank=True)
    rating = models.FloatField(default=0.0)
    owner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Companies"

    def __str__(self):
        return self.name


class JobListing(models.Model):
    TYPE_CHOICES = [('full_time', 'Full Time'), ('part_time', 'Part Time'), ('contract', 'Contract'), ('freelance', 'Freelance'), ('internship', 'Internship')]
    STATUS_CHOICES = [('open', 'Open'), ('closed', 'Closed'), ('paused', 'Paused')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.TextField(blank=True)
    skills = models.JSONField(default=list)
    job_type = models.CharField(max_length=12, choices=TYPE_CHOICES, default='full_time')
    location = models.CharField(max_length=200, blank=True)
    is_remote = models.BooleanField(default=False)
    salary_min = models.IntegerField(null=True, blank=True)
    salary_max = models.IntegerField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
    posted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-posted_at']

    def __str__(self):
        return f"{self.title} at {self.company.name}"


class Resume(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=200)
    headline = models.CharField(max_length=200, blank=True)
    summary = models.TextField(blank=True)
    skills = models.JSONField(default=list)
    experience = models.JSONField(default=list, help_text="List of {title, company, duration, description}")
    education = models.JSONField(default=list, help_text="List of {degree, institution, year}")
    match_score = models.FloatField(default=0.0)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.full_name}"


class JobApplication(models.Model):
    STATUS_CHOICES = [('applied', 'Applied'), ('screening', 'Screening'), ('interview', 'Interview'), ('offered', 'Offered'), ('hired', 'Hired'), ('rejected', 'Rejected')]
    applicant = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(JobListing, on_delete=models.CASCADE)
    resume = models.ForeignKey(Resume, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='applied')
    cover_letter = models.TextField(blank=True)
    match_score = models.FloatField(default=0.0)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-applied_at']
        unique_together = ['applicant', 'job']

    def __str__(self):
        return f"{self.applicant.username} → {self.job.title}"


# =============================================================================
# SYSTEM 8: IP PBX Management
# =============================================================================
class Extension(models.Model):
    number = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100, blank=True)
    type = models.CharField(max_length=20, choices=[('user', 'User'), ('queue', 'Queue'), ('conference', 'Conference'), ('ivr', 'IVR')])
    status = models.CharField(max_length=15, choices=[('online', 'Online'), ('offline', 'Offline'), ('busy', 'Busy'), ('dnd', 'Do Not Disturb')])
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    voicemail_enabled = models.BooleanField(default=True)

    def __str__(self):
        return f"Ext {self.number} — {self.name}"


class CallLog(models.Model):
    DIRECTION_CHOICES = [('inbound', 'Inbound'), ('outbound', 'Outbound'), ('internal', 'Internal')]
    STATUS_CHOICES = [('answered', 'Answered'), ('missed', 'Missed'), ('voicemail', 'Voicemail'), ('busy', 'Busy'), ('failed', 'Failed')]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    caller = models.CharField(max_length=30)
    callee = models.CharField(max_length=30)
    extension = models.ForeignKey(Extension, on_delete=models.SET_NULL, null=True, blank=True)
    direction = models.CharField(max_length=10, choices=DIRECTION_CHOICES)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='answered')
    duration_seconds = models.IntegerField(default=0)
    recording_url = models.URLField(blank=True)
    transcript = models.TextField(blank=True)
    sentiment = models.CharField(max_length=20, blank=True)
    cost = models.DecimalField(max_digits=8, decimal_places=4, default=0)
    started_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.caller} → {self.callee} ({self.duration_seconds}s)"


class IVRMenu(models.Model):
    name = models.CharField(max_length=100)
    greeting_text = models.TextField()
    options = models.JSONField(default=list, help_text='[{"key":"1","label":"Sales","action":"transfer","target":"100"}]')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# =============================================================================
# SYSTEM 9: AI Chatbot (extends chatbot app models — reference only)
# =============================================================================
# Models already in chatbot/models.py: ChatSession, Message, ConversationAnalytics


# =============================================================================
# SYSTEM 10: Face Recognition Attendance
# =============================================================================
class Employee(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    employee_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    department = models.CharField(max_length=100)
    position = models.CharField(max_length=100, blank=True)
    shift = models.CharField(max_length=20, choices=[('morning', 'Morning'), ('afternoon', 'Afternoon'), ('night', 'Night'), ('flexible', 'Flexible')], default='morning')
    face_encoding = models.TextField(blank=True, help_text="Base64 encoded face vector")
    is_enrolled = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.employee_id} — {self.name}"


class AttendanceRecord(models.Model):
    STATUS_CHOICES = [('present', 'Present'), ('late', 'Late'), ('absent', 'Absent'), ('half_day', 'Half Day'), ('leave', 'Leave')]
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    date = models.DateField()
    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='present')
    confidence_score = models.FloatField(default=0.0)
    camera_id = models.CharField(max_length=50, blank=True)
    is_manual = models.BooleanField(default=False)
    overtime_hours = models.FloatField(default=0.0)

    class Meta:
        unique_together = ['employee', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.employee.name} — {self.date} [{self.status}]"


class Camera(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    rtsp_url = models.CharField(max_length=300, blank=True)
    camera_type = models.CharField(max_length=20, choices=[('entrance', 'Entrance'), ('exit', 'Exit'), ('hallway', 'Hallway'), ('thermal', 'Thermal')])
    is_online = models.BooleanField(default=True)
    last_heartbeat = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.location})"
