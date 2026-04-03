from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    # Landing page (home)
    path('', views.landing, name='landing'),
    
    # Authentication routes
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard routes
    path('dashboard/', views.dashboard, name='dashboard'),
    path('enterprise/', views.enterprise_dashboard, name='enterprise_dashboard'),
    
    # Chat interfaces
    path('general/', views.general_chat, name='general_chat'),
    path('customer-support/', views.customer_support, name='customer_support'),
    path('student-helpdesk/', views.student_helpdesk, name='student_helpdesk'),
    path('it-troubleshooting/', views.it_troubleshooting, name='it_troubleshooting'),
    path('system-development/', views.system_development, name='system_development'),
    
    # API endpoints
    path('api/create-session/', views.create_session, name='create_session'),
    path('api/send-message/', views.send_message, name='send_message'),
    path('api/conversation/<str:session_id>/', views.get_conversation_history, name='conversation_history'),
    
    # User and admin routes
    path('my-dashboard/', views.user_dashboard, name='user_dashboard'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
]
