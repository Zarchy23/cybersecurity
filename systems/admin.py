from django.contrib import admin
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

# SIEM
@admin.register(SecurityLog)
class SecurityLogAdmin(admin.ModelAdmin):
    list_display = ['severity', 'source', 'event_type', 'source_ip', 'timestamp']
    list_filter = ['severity', 'source']
    search_fields = ['event_type', 'message']

@admin.register(ThreatAlert)
class ThreatAlertAdmin(admin.ModelAdmin):
    list_display = ['title', 'severity', 'status', 'mitre_tactic', 'created_at']
    list_filter = ['severity', 'status']

@admin.register(DetectionRule)
class DetectionRuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'rule_type', 'severity', 'enabled', 'hits']
    list_filter = ['rule_type', 'severity', 'enabled']

@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ['title', 'priority', 'status', 'assigned_to', 'created_at']
    list_filter = ['priority', 'status']

# Hacking Lab
@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'difficulty', 'points', 'completions', 'is_active']
    list_filter = ['category', 'difficulty', 'is_active']

@admin.register(LabSubmission)
class LabSubmissionAdmin(admin.ModelAdmin):
    list_display = ['user', 'lab', 'is_correct', 'points_earned', 'submitted_at']
    list_filter = ['is_correct']

admin.site.register(CTFTeam)

# Appointments
@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['name', 'specialization', 'email', 'is_active']
    list_filter = ['specialization', 'is_active']

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone', 'insurance_provider']

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'date', 'time', 'status', 'no_show_risk']
    list_filter = ['status', 'date']

# Inventory
@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'capacity']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['sku', 'name', 'category', 'quantity', 'reorder_level', 'unit_price', 'stock_status']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'sku']

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'rating', 'on_time_delivery_pct']

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['product', 'movement_type', 'quantity', 'timestamp']
    list_filter = ['movement_type']

@admin.register(IoTSensor)
class IoTSensorAdmin(admin.ModelAdmin):
    list_display = ['name', 'sensor_type', 'warehouse', 'current_value', 'is_online']
    list_filter = ['sensor_type', 'is_online']

# Payments
@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ['owner_name', 'wallet_type', 'balance', 'currency', 'is_verified']
    list_filter = ['wallet_type', 'currency']

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_type', 'amount', 'currency', 'status', 'risk_score', 'created_at']
    list_filter = ['transaction_type', 'status']

@admin.register(FraudAlert)
class FraudAlertAdmin(admin.ModelAdmin):
    list_display = ['transaction', 'reason', 'risk_score', 'is_confirmed_fraud']

# Training
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'duration_weeks', 'price', 'max_students', 'is_active']
    list_filter = ['category', 'is_active']

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'status', 'progress', 'grade']
    list_filter = ['status']

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'time_limit_minutes', 'pass_score', 'is_active']

admin.site.register(QuizAttempt)

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'grade', 'issued_at', 'verification_hash']

# Jobs
@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'industry', 'location', 'size', 'rating']

@admin.register(JobListing)
class JobListingAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'job_type', 'location', 'status', 'posted_at']
    list_filter = ['job_type', 'status', 'is_remote']

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'headline', 'updated_at']

@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ['applicant', 'job', 'status', 'match_score', 'applied_at']
    list_filter = ['status']

# PBX
@admin.register(Extension)
class ExtensionAdmin(admin.ModelAdmin):
    list_display = ['number', 'name', 'department', 'type', 'status']
    list_filter = ['type', 'status']

@admin.register(CallLog)
class CallLogAdmin(admin.ModelAdmin):
    list_display = ['caller', 'callee', 'direction', 'status', 'duration_seconds', 'cost', 'started_at']
    list_filter = ['direction', 'status']

admin.site.register(IVRMenu)

# Attendance
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['employee_id', 'name', 'department', 'shift', 'is_enrolled', 'is_active']
    list_filter = ['department', 'shift', 'is_enrolled']

@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ['employee', 'date', 'check_in', 'check_out', 'status', 'confidence_score', 'overtime_hours']
    list_filter = ['status', 'date']

@admin.register(Camera)
class CameraAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'camera_type', 'is_online']
    list_filter = ['camera_type', 'is_online']
