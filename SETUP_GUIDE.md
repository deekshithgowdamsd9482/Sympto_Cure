# SymptoCure - Multi-Role Authentication Setup Guide

## Overview
This system now supports three types of users:
1. **Patients (Users)** - Can use symptom checker and get predictions
2. **Doctors** - Require admin approval, can view patient consultations
3. **Admins** - Can approve/reject doctors, manage all users

## Setup Instructions

### Step 1: Stop the Running Application
If the app is currently running, stop it with `Ctrl+C`

### Step 2: Run Database Migration
```bash
python migrate_db.py
```
This will add new columns to support role-based authentication.

### Step 3: Create Admin Account
```bash
python create_admin.py
```
This creates the first admin account with credentials:
- **Email**: admin@symptocure.com
- **Password**: Admin@123

⚠️ **IMPORTANT**: Change this password after first login!

### Step 4: Start the Application
```bash
python app.py
```

## User Workflows

### For Patients (Regular Users)
1. Go to `/auth/signup`
2. Select "Patient" role
3. Fill in basic information
4. Click "Create Account"
5. Automatically logged in and can use all features

### For Doctors
1. Go to `/auth/signup`
2. Select "Doctor" role
3. Fill in:
   - Basic information (name, email, username, password)
   - Professional information (specialty, hospital, city, license number)
4. Click "Create Account"
5. **Wait for admin approval** - You'll see a pending approval page
6. Once approved by admin, you can login and access doctor dashboard

### For Admins
1. Login with admin credentials at `/auth/login`
2. Select "Admin" role
3. Access admin dashboard at `/auth/admin/dashboard`
4. Review pending doctor applications
5. Approve or reject doctor registrations

## Access URLs

### Authentication
- **Login**: `/auth/login`
- **Signup**: `/auth/signup`
- **Logout**: `/auth/logout`

### Dashboards
- **Patient Dashboard**: `/dashboard` (after login)
- **Doctor Dashboard**: `/auth/doctor/dashboard` (approved doctors only)
- **Admin Dashboard**: `/auth/admin/dashboard` (admins only)
- **Pending Approval**: `/auth/pending-approval` (unapproved doctors)

### Features
- **Symptom Prediction**: `/predict` (logged-in users & approved doctors)
- **Profile**: `/profile`
- **Hospitals**: `/hospitals`
- **About**: `/about`

## Database Schema Changes

### New User Fields
- `role` - VARCHAR(20): 'user', 'doctor', or 'admin'
- `specialty` - VARCHAR(100): Doctor's specialty
- `hospital` - VARCHAR(200): Hospital/clinic name
- `city` - VARCHAR(100): City location
- `license_number` - VARCHAR(100): Medical license number
- `is_approved` - BOOLEAN: Doctor approval status
- `approval_date` - DATETIME: When doctor was approved

## Security Features

1. **Role-Based Access Control**
   - Different login types for different roles
   - Role verification during login
   - Access restrictions based on role

2. **Doctor Approval System**
   - Doctors cannot access system until approved
   - Admin must manually approve each doctor
   - Pending approval page for waiting doctors

3. **Password Security**
   - Minimum 8 characters required
   - Passwords hashed using pbkdf2:sha256
   - Confirmation required during signup

## Testing the System

### Test as Patient
1. Signup as patient
2. Login immediately
3. Access symptom prediction
4. View dashboard and profile

### Test as Doctor
1. Signup as doctor with all required fields
2. See pending approval page
3. Login as admin
4. Approve the doctor
5. Logout and login as doctor
6. Access doctor dashboard

### Test as Admin
1. Login with admin credentials
2. View pending doctor approvals
3. Approve/reject doctors
4. View all users and approved doctors

## Troubleshooting

### Issue: "Column already exists" error
**Solution**: The migration script is safe to run multiple times. It checks for existing columns.

### Issue: Cannot login as admin
**Solution**: Run `python create_admin.py` again to verify admin account exists.

### Issue: Doctor can't access features
**Solution**: Ensure the doctor has been approved by an admin in the admin dashboard.

### Issue: Database locked
**Solution**: Stop the running app before running migration scripts.

## Default Credentials

### Admin Account
- Email: `admin@symptocure.com`
- Password: `Admin@123`
- Role: Admin

**Remember to change the default admin password after first login!**

## Next Steps

1. ✅ Run migration script
2. ✅ Create admin account
3. ✅ Start the application
4. ✅ Login as admin and change password
5. ✅ Test patient registration
6. ✅ Test doctor registration and approval workflow
7. ✅ Customize email notifications (optional)
8. ✅ Add more admin accounts if needed

## Support

For issues or questions, check the application logs or contact the development team.
