# Authentication Setup Guide

## Overview
The application now includes:
- ✅ User login and registration
- ✅ Admin panel with statistics dashboard  
- ✅ User dashboard for accessing systems
- ✅ Protected routes requiring authentication

## User Access

### As a Regular User
1. Visit `http://127.0.0.1:8000/login/`
2. Enter credentials or register a new account
3. Access the Systems Hub and dashboards
4. View chat history in user dashboard

### As an Admin
1. Create a superuser account (see below)
2. Login with admin credentials
3. Access the Admin Panel at `http://127.0.0.1:8000/admin/`
4. View system statistics and manage sessions

## Creating Admin Account

Run this command in the Django project directory:

```bash
python manage.py createsuperuser
```

Then enter:
- Username: `admin`
- Email: `admin@example.com`
- Password: (choose a password)

## Creating Demo User Account

Option 1: Use the Registration Page
- Visit `http://127.0.0.1:8000/register/`
- Create a new account with credentials

Option 2: Use Django Shell
```bash
python manage.py shell

from django.contrib.auth.models import User
User.objects.create_user(username='demo', email='demo@example.com', password='demo123')
exit()
```

## URL Routes

### Authentication
- `http://127.0.0.1:8000/login/` - User login
- `http://127.0.0.1:8000/register/` - New user registration
- `http://127.0.0.1:8000/logout/` - Logout (requires login)

### Dashboards
- `http://127.0.0.1:8000/` - Systems Hub (requires login)
- `http://127.0.0.1:8000/dashboard/` - User Dashboard (requires login)
- `http://127.0.0.1:8000/admin/` - Admin Panel (requires admin/staff status)

### Chat Systems
- `http://127.0.0.1:8000/general/` - General chat
- `http://127.0.0.1:8000/customer-support/` - Customer support
- `http://127.0.0.1:8000/enterprise/` - Enterprise dashboard

### Systems
- `http://127.0.0.1:8000/systems/siem/dashboard/` - SIEM system
- `http://127.0.0.1:8000/systems/hacking-lab/dashboard/` - Hacking Lab
- `http://127.0.0.1:8000/systems/appointments/dashboard/` - Appointments
- `http://127.0.0.1:8000/systems/inventory/dashboard/` - Inventory
- `http://127.0.0.1:8000/systems/payments/dashboard/` - Payments
- `http://127.0.0.1:8000/systems/training/dashboard/` - Training
- `http://127.0.0.1:8000/systems/jobs/dashboard/` - Jobs
- `http://127.0.0.1:8000/systems/pbx/dashboard/` - PBX
- `http://127.0.0.1:8000/systems/chatbot-analytics/dashboard/` - Chatbot
- `http://127.0.0.1:8000/systems/attendance/dashboard/` - Attendance

## Login Flow

1. **Unauthenticated User** tries to visit `/`
   - Redirected to `/login/`

2. **New User** visits `/register/`
   - Creates account
   - Auto-logged in
   - Redirected to Systems Hub

3. **Existing User** visits `/login/`
   - Enters credentials
   - Redirected to Systems Hub or saved URL

4. **Admin User** logs in
   - Automatically redirected to Admin Panel
   - Can view all statistics and sessions

## Features

### User Side
- ✅ Registration with email validation
- ✅ Login with "remember me" option
- ✅ Access all enterprise systems
- ✅ View personal chat history
- ✅ Quick access dashboard

### Admin Side  
- ✅ Monitor total sessions and messages
- ✅ View recent chat activity
- ✅ System module status
- ✅ Database connectivity status
- ✅ Automatic dashboard redirect for admins

## Troubleshooting

**"Page not found" at /login/**
- Make sure you've restarted Django server after changes

**"Logout not working"**
- Clear browser cookies and cache
- Try an incognito/private window

**Can't access admin panel**
- Make sure user account has `is_staff=True`
- Create new superuser and try again

**Password reset needed**
- Current version doesn't have password reset, use admin panel or Django shell to reset

## Next Steps

1. Restart Django: `python manage.py runserver`
2. Visit `http://127.0.0.1:8000/login/`
3. Create a user account via registration
4. Explore the systems hub!
