from django.urls import path
from . import views

app_name = 'systems'

urlpatterns = [
    # System 1: SIEM
    path('siem/', views.siem_dashboard, name='siem'),
    path('siem/api/logs/', views.api_siem_logs, name='siem_api_logs'),
    path('siem/api/alert/create/', views.siem_create_alert, name='siem_create_alert'),
    path('siem/api/alert/<uuid:alert_id>/update/', views.siem_update_alert, name='siem_update_alert'),
    path('siem/api/incident/create/', views.siem_create_incident, name='siem_create_incident'),
    # SIEM CRUD
    path('siem/alert/add/', views.siem_alert_add, name='siem_alert_add'),
    path('siem/alert/<uuid:alert_id>/edit/', views.siem_alert_edit, name='siem_alert_edit'),
    path('siem/alert/<uuid:alert_id>/delete/', views.siem_alert_delete, name='siem_alert_delete'),
    path('siem/incident/add/', views.siem_incident_add, name='siem_incident_add'),
    path('siem/incident/<uuid:incident_id>/edit/', views.siem_incident_edit, name='siem_incident_edit'),
    path('siem/incident/<uuid:incident_id>/delete/', views.siem_incident_delete, name='siem_incident_delete'),

    # System 2: Hacking Lab
    path('hacking-lab/', views.hacking_lab, name='hacking_lab'),
    path('hacking-lab/api/submit/<uuid:lab_id>/', views.lab_submit_flag, name='lab_submit_flag'),

    # System 3: Appointments
    path('appointments/', views.appointments_dashboard, name='appointments'),
    path('appointments/api/create/', views.appointment_create, name='appointment_create'),
    path('appointments/api/<uuid:appt_id>/update/', views.appointment_update_status, name='appointment_update'),
    # Appointments CRUD
    path('appointments/add/', views.appointment_add, name='appointment_add'),
    path('appointments/<uuid:appt_id>/edit/', views.appointment_edit, name='appointment_edit'),
    path('appointments/<uuid:appt_id>/delete/', views.appointment_delete, name='appointment_delete'),

    # System 4: Inventory
    path('inventory/', views.inventory_dashboard, name='inventory'),
    path('inventory/api/products/', views.api_inventory_products, name='inventory_api_products'),
    path('inventory/api/sensors/', views.api_iot_sensors, name='inventory_api_sensors'),
    path('inventory/api/stock-move/', views.inventory_stock_move, name='inventory_stock_move'),
    path('inventory/api/product/add/', views.inventory_add_product, name='inventory_add_product'),
    # Inventory CRUD
    path('inventory/product/add/', views.product_add, name='product_add'),
    path('inventory/product/<uuid:product_id>/edit/', views.product_edit, name='product_edit'),
    path('inventory/product/<uuid:product_id>/delete/', views.product_delete, name='product_delete'),

    # System 5: Payments
    path('payments/', views.payments_dashboard, name='payments'),
    path('payments/api/transactions/', views.api_transactions, name='payments_api_transactions'),
    path('payments/api/transfer/', views.payment_transfer, name='payment_transfer'),
    path('payments/api/deposit/', views.payment_deposit, name='payment_deposit'),
    # Payments CRUD
    path('payments/transaction/add/', views.transaction_add, name='transaction_add'),
    path('payments/transaction/<uuid:transaction_id>/delete/', views.transaction_delete, name='transaction_delete'),

    # System 6: Training
    path('training/', views.training_dashboard, name='training'),
    path('training/api/enroll/', views.training_enroll, name='training_enroll'),
    path('training/api/quiz/<int:quiz_id>/submit/', views.training_submit_quiz, name='training_submit_quiz'),
    # Training CRUD
    path('training/enroll/add/', views.enrollment_add, name='enrollment_add'),
    path('training/enrollment/<int:enrollment_id>/delete/', views.enrollment_delete, name='enrollment_delete'),

    # System 7: Jobs
    path('jobs/', views.jobs_dashboard, name='jobs'),
    path('jobs/api/apply/<uuid:job_id>/', views.job_apply, name='job_apply'),
    path('jobs/api/create/', views.job_create, name='job_create'),
    # Jobs CRUD
    path('jobs/apply/add/', views.job_application_add, name='job_application_add'),
    path('jobs/application/<uuid:application_id>/delete/', views.job_application_delete, name='job_application_delete'),

    # System 8: PBX
    path('pbx/', views.pbx_dashboard, name='pbx'),

    # System 9: Chatbot Analytics
    path('chatbot-analytics/', views.chatbot_dashboard, name='chatbot_analytics'),

    # System 10: Attendance
    path('attendance/', views.attendance_dashboard, name='attendance'),
    path('attendance/api/today/', views.api_attendance_today, name='attendance_api_today'),
    path('attendance/api/check-in/', views.attendance_check_in, name='attendance_check_in'),
    path('attendance/api/check-out/', views.attendance_check_out, name='attendance_check_out'),
    # Attendance CRUD
    path('attendance/record/add/', views.attendance_record_add, name='attendance_record_add'),
    path('attendance/record/<int:record_id>/edit/', views.attendance_record_edit, name='attendance_record_edit'),
    path('attendance/record/<int:record_id>/delete/', views.attendance_record_delete, name='attendance_record_delete'),

    # Hacking Lab CRUD
    path('hacking-lab/challenge/add/', views.lab_challenge_add, name='lab_challenge_add'),
    path('hacking-lab/challenge/<uuid:lab_id>/edit/', views.lab_challenge_edit, name='lab_challenge_edit'),
    path('hacking-lab/challenge/<uuid:lab_id>/delete/', views.lab_challenge_delete, name='lab_challenge_delete'),

    # PBX CRUD
    path('pbx/extension/add/', views.pbx_extension_add, name='pbx_extension_add'),
    path('pbx/extension/<int:ext_id>/edit/', views.pbx_extension_edit, name='pbx_extension_edit'),
    path('pbx/extension/<int:ext_id>/delete/', views.pbx_extension_delete, name='pbx_extension_delete'),
    path('pbx/call/add/', views.pbx_call_add, name='pbx_call_add'),
    path('pbx/call/<uuid:call_id>/delete/', views.pbx_call_delete, name='pbx_call_delete'),

    # Generic sub-page route for all 367 feature templates
    path('<slug:system_slug>/<slug:page_slug>/', views.system_subpage, name='system_subpage'),
]
