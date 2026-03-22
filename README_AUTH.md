# SymptoCure - Multi-Role Authentication System

## 🎯 Overview

SymptoCure now features a comprehensive role-based authentication system with three distinct user types:

### 👤 User Roles

1. **Patients (Regular Users)**
   - Can register and login immediately
   - Access symptom prediction features
   - View personal health history
   - Generate medical reports

2. **Doctors**
   - Require admin approval before activation
   - Can view patient consultations
   - Access professional dashboard
   - Must provide medical credentials

3. **Administrators**
   - Manage doctor approvals
   - View all system users
   - Access admin dashboard
   - Full system control

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)
```bash
quick_start.bat
```
This will:
- Recreate the database with new schema
- Create default admin account
- Start the application

### Option 2: Manual Setup
```bash
# Step 1: Recreate database
python recreate_db.py

# Step 2: Create admin account
python create_admin.py

# Step 3: Start application
python app.py
```

## 🔐 Default Credentials

**Admin Account:**
- Email: `admin@symptocure.com`
- Password: `Admin@123`

⚠️ **Change this password immediately after first login!**

## 📋 Features

### For Patients
✅ Instant registration and access
✅ AI-powered symptom analysis
✅ Medical report generation
✅ Health history tracking
✅ Hospital finder
✅ Doctor consultation requests

### For Doctors
✅ Professional registration with credentials
✅ Admin approval workflow
✅ Patient consultation management
✅ Professional dashboard
✅ Verified doctor badge
✅ Specialty-based categorization

### For Admins
✅ Doctor approval/rejection system
✅ User management dashboard
✅ System statistics overview
✅ Pending approvals queue
✅ Complete user oversight

## 🌐 Access URLs

### Authentication
- **Login**: http://localhost:5001/auth/login
- **Signup**: http://localhost:5001/auth/signup
- **Logout**: http://localhost:5001/auth/logout

### Dashboards
- **Patient Dashboard**: http://localhost:5001/dashboard
- **Doctor Dashboard**: http://localhost:5001/auth/doctor/dashboard
- **Admin Dashboard**: http://localhost:5001/auth/admin/dashboard
- **Pending Approval**: http://localhost:5001/auth/pending-approval

### Features
- **Home**: http://localhost:5001/
- **Symptom Checker**: http://localhost:5001/predict
- **Profile**: http://localhost:5001/profile
- **Hospitals**: http://localhost:5001/hospitals
- **About**: http://localhost:5001/about

## 📝 User Workflows

### Patient Registration
1. Navigate to `/auth/signup`
2. Select **"Patient"** role
3. Fill in:
   - First Name, Last Name
   - Username
   - Email
   - Password (min 8 characters)
4. Click "Create Account"
5. ✅ Automatically logged in

### Doctor Registration
1. Navigate to `/auth/signup`
2. Select **"Doctor"** role
3. Fill in basic information
4. Fill in professional information:
   - Specialty (e.g., Cardiologist)
   - Hospital/Clinic name
   - City
   - Medical License Number
5. Click "Create Account"
6. ⏳ Wait for admin approval
7. ✅ Login after approval

### Admin Approval Process
1. Login as admin
2. Go to Admin Dashboard
3. View "Pending Doctor Approvals"
4. Review doctor credentials:
   - Name and contact
   - Specialty
   - Hospital affiliation
   - License number
5. Click **"Approve"** or **"Reject"**
6. ✅ Doctor receives access

## 🗄️ Database Schema

### New User Fields
```sql
role VARCHAR(20) DEFAULT 'user' NOT NULL
specialty VARCHAR(100)
hospital VARCHAR(200)
city VARCHAR(100)
license_number VARCHAR(100)
is_approved BOOLEAN DEFAULT 0
approval_date DATETIME
```

## 🔒 Security Features

### Password Requirements
- Minimum 8 characters
- Confirmation required
- Hashed using pbkdf2:sha256

### Role-Based Access Control
- Login type verification
- Role-specific redirects
- Protected routes with decorators
- Approval-based access for doctors

### Doctor Verification
- Medical license validation
- Admin manual approval
- Professional credentials required
- Pending state management

## 🎨 UI/UX Features

### Modern Design
- Gradient backgrounds
- Rounded corners (border-radius: 24px)
- Smooth animations
- Responsive layout
- Professional color scheme

### Role Selection
- Visual role picker
- Clear role descriptions
- Conditional form fields
- Inline validation

### Dashboard Cards
- Statistics overview
- Color-coded status badges
- Avatar circles
- Actionable buttons

## 🛠️ Technical Stack

### Backend
- **Flask** - Web framework
- **SQLAlchemy** - ORM
- **Flask-Login** - Authentication
- **Werkzeug** - Password hashing

### Frontend
- **Bootstrap 5** - UI framework
- **Font Awesome** - Icons
- **Custom CSS** - Styling
- **Vanilla JavaScript** - Interactivity

### Database
- **SQLite** - Development database
- Role-based schema
- Relationship management

## 📊 File Structure

```
sympto_cure/
├── app.py                      # Main application
├── auth.py                     # Authentication logic
├── db_models.py                # Database models
├── extensions.py               # Flask extensions
├── recreate_db.py              # Database recreation script
├── create_admin.py             # Admin creation script
├── migrate_db.py               # Migration script
├── quick_start.bat             # Automated setup
├── SETUP_GUIDE.md              # Detailed setup guide
├── templates/
│   ├── login.html              # Login page
│   ├── signup.html             # Signup page
│   ├── pending_approval.html   # Doctor pending page
│   ├── admin_dashboard.html    # Admin dashboard
│   ├── doctor_dashboard.html   # Doctor dashboard
│   └── ...                     # Other templates
└── static/
    └── ...                     # Static assets
```

## 🧪 Testing Guide

### Test Patient Flow
1. Register as patient
2. Login immediately
3. Access symptom checker
4. Generate prediction
5. View dashboard

### Test Doctor Flow
1. Register as doctor with credentials
2. See pending approval page
3. Login as admin
4. Approve doctor
5. Logout and login as doctor
6. Access doctor dashboard

### Test Admin Flow
1. Login with default admin credentials
2. View pending approvals
3. Approve/reject doctors
4. View all users
5. Check statistics

## ⚠️ Important Notes

1. **First Time Setup**: Always run `quick_start.bat` or `recreate_db.py` for fresh installations
2. **Admin Password**: Change default admin password immediately
3. **Doctor Approval**: Doctors cannot access features until approved
4. **Database Backup**: Backup `symptocure.db` before running migration scripts
5. **Production**: Use environment variables for sensitive data in production

## 🐛 Troubleshooting

### Cannot login as admin
**Solution**: Run `python create_admin.py` to recreate admin account

### Doctor can't access features
**Solution**: Login as admin and approve the doctor in admin dashboard

### Database errors
**Solution**: Run `python recreate_db.py` to reset database (⚠️ deletes all data)

### Migration fails
**Solution**: Use `recreate_db.py` instead of `migrate_db.py`

## 📞 Support

For issues or questions:
1. Check SETUP_GUIDE.md for detailed instructions
2. Review application logs
3. Verify database schema
4. Contact development team

## 🎉 Success Indicators

You'll know the system is working when:
- ✅ Admin can login and see dashboard
- ✅ Patients can register and use symptom checker
- ✅ Doctors see pending approval page
- ✅ Admin can approve doctors
- ✅ Approved doctors can access doctor dashboard

## 📈 Next Steps

After setup:
1. Change admin password
2. Create additional admin accounts if needed
3. Test all three user flows
4. Customize email notifications (optional)
5. Deploy to production server
6. Set up proper database backups

---

**Version**: 2.0.0  
**Last Updated**: December 2025  
**Status**: ✅ Production Ready
