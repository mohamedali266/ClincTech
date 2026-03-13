from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import models
from django.utils import timezone
from datetime import datetime, timedelta
from patients.models import Patient
from appointments.models import Appointment
from payments.models import Invoice
from records.models import MedicalRecord


def get_user_role(request):
    """Helper function to get user role"""
    if not request.user.is_authenticated:
        return None
    # Get role directly from the user object
    try:
        return request.user.role
    except AttributeError:
        return 'staff'


@login_required
def financial_dashboard(request):
    """لوحة仪表盘 للإحصائيات المالية"""
    user_role = get_user_role(request)
    
    # Only admin, clinic_manager, and doctor can view reports
    if user_role not in ['admin', 'clinic_manager', 'doctor']:
        messages.error(request, 'ليس لديك صلاحية لعرض التقارير.')
        return redirect('dashboard')
    today = timezone.now().date()
    this_month_start = today.replace(day=1)
    
    # Doctors can only see their own data
    is_doctor = user_role == 'doctor'
    doctor_filter = {'doctor': request.user} if is_doctor else {}
    
    # Today's stats
    today_income = Invoice.objects.filter(**doctor_filter, invoice_date=today).aggregate(total=models.Sum('amount'))['total'] or 0
    today_invoices = Invoice.objects.filter(**doctor_filter, invoice_date=today).count()
    today_appointments = Appointment.objects.filter(**doctor_filter, appointment_date=today).count()
    
    # This month stats
    month_income = Invoice.objects.filter(**doctor_filter, invoice_date__gte=this_month_start).aggregate(total=models.Sum('amount'))['total'] or 0
    month_invoices = Invoice.objects.filter(**doctor_filter, invoice_date__gte=this_month_start).count()
    month_patients = Patient.objects.filter(created_at__gte=this_month_start).count()
    
    # This week stats
    week_start = today - timedelta(days=today.weekday())
    week_income = Invoice.objects.filter(**doctor_filter, invoice_date__gte=week_start).aggregate(total=models.Sum('amount'))['total'] or 0
    week_appointments = Appointment.objects.filter(**doctor_filter, appointment_date__gte=week_start).count()
    
    # Payment methods breakdown
    payment_methods = Invoice.objects.filter(**doctor_filter, invoice_date=today).values('payment_method').annotate(
        total=models.Sum('amount')
    )
    
    # Service types breakdown
    service_types = Invoice.objects.filter(**doctor_filter, invoice_date__gte=this_month_start).values('service_type').annotate(
        total=models.Sum('amount'),
        count=models.Count('id')
    )
    
    context = {
        'today_income': today_income,
        'today_invoices': today_invoices,
        'today_appointments': today_appointments,
        'month_income': month_income,
        'month_invoices': month_invoices,
        'month_patients': month_patients,
        'week_income': week_income,
        'week_appointments': week_appointments,
        'payment_methods': payment_methods,
        'service_types': service_types,
        'date': today,
        'is_doctor': is_doctor,
    }
    return render(request, 'reports/financial_dashboard.html', context)


@login_required
def daily_report(request):
    """تقرير اليومية"""
    user_role = get_user_role(request)
    
    # Only admin, clinic_manager, and doctor can view reports
    if user_role not in ['admin', 'clinic_manager', 'doctor']:
        messages.error(request, 'ليس لديك صلاحية لعرض التقارير.')
        return redirect('dashboard')
    
    today = timezone.now().date()
    
    # Get date from request or use today
    date_str = request.GET.get('date')
    if date_str:
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            date = today
    else:
        date = today
    
    # Doctors can only see their own data
    is_doctor = user_role == 'doctor'
    doctor_filter = {'doctor': request.user} if is_doctor else {}
    
    # Get invoices for the date
    invoices = Invoice.objects.filter(**doctor_filter, invoice_date=date).order_by('-created_at')
    total_income = invoices.aggregate(total=models.Sum('amount'))['total'] or 0
    
    # Payment methods breakdown
    cash_income = invoices.filter(payment_method='cash').aggregate(total=models.Sum('amount'))['total'] or 0
    card_income = invoices.filter(payment_method='card').aggregate(total=models.Sum('amount'))['total'] or 0
    bank_income = invoices.filter(payment_method='bank_transfer').aggregate(total=models.Sum('amount'))['total'] or 0
    check_income = invoices.filter(payment_method='check').aggregate(total=models.Sum('amount'))['total'] or 0
    
    # Appointments
    appointments = Appointment.objects.filter(**doctor_filter, appointment_date=date)
    completed_appointments = appointments.filter(status='completed').count()
    pending_appointments = appointments.filter(status='pending').count()
    confirmed_appointments = appointments.filter(status='confirmed').count()
    cancelled_appointments = appointments.filter(status='cancelled').count()
    
    # New patients today
    new_patients = Patient.objects.filter(created_at__date=date).count()
    
    # Medical records
    medical_records = MedicalRecord.objects.filter(**doctor_filter, visit_date__date=date).count()
    
    context = {
        'date': date,
        'invoices': invoices,
        'total_income': total_income,
        'cash_income': cash_income,
        'card_income': card_income,
        'bank_income': bank_income,
        'check_income': check_income,
        'appointments': appointments,
        'completed_appointments': completed_appointments,
        'pending_appointments': pending_appointments,
        'confirmed_appointments': confirmed_appointments,
        'cancelled_appointments': cancelled_appointments,
        'new_patients': new_patients,
        'medical_records': medical_records,
        'is_doctor': is_doctor,
    }
    return render(request, 'reports/daily_report.html', context)


@login_required
def weekly_report(request):
    """تقرير الأسبوع"""
    user_role = get_user_role(request)
    
    # Only admin, clinic_manager, and doctor can view reports
    if user_role not in ['admin', 'clinic_manager', 'doctor']:
        messages.error(request, 'ليس لديك صلاحية لعرض التقارير.')
        return redirect('dashboard')
    
    today = timezone.now().date()
    
    # Get week start from request or calculate
    week_str = request.GET.get('week')
    if week_str:
        try:
            week_start = datetime.strptime(week_str, '%Y-%m-%d').date()
        except ValueError:
            week_start = today - timedelta(days=today.weekday())
    else:
        week_start = today - timedelta(days=today.weekday())
    
    week_end = week_start + timedelta(days=6)
    
    # Doctors can only see their own data
    is_doctor = user_role == 'doctor'
    doctor_filter = {'doctor': request.user} if is_doctor else {}
    
    # Get invoices for the week
    invoices = Invoice.objects.filter(**doctor_filter, invoice_date__range=[week_start, week_end]).order_by('invoice_date')
    total_income = invoices.aggregate(total=models.Sum('amount'))['total'] or 0
    
    # Income by day
    income_by_day = invoices.values('invoice_date').annotate(
        daily_total=models.Sum('amount'),
        count=models.Count('id')
    ).order_by('invoice_date')
    
    # Income by doctor (only for admin/manager)
    if is_doctor:
        income_by_doctor = []
    else:
        income_by_doctor = invoices.filter(doctor__isnull=False).values('doctor__id', 'doctor__first_name', 'doctor__last_name').annotate(
            doctor_total=models.Sum('amount')
        ).order_by('-doctor_total')
    
    # Appointments by day
    appointments_by_day = []
    for i in range(7):
        day = week_start + timedelta(days=i)
        day_appointments = Appointment.objects.filter(**doctor_filter, appointment_date=day).count()
        appointments_by_day.append({
            'date': day,
            'count': day_appointments
        })
    
    # Total stats
    total_appointments = Appointment.objects.filter(**doctor_filter, appointment_date__range=[week_start, week_end]).count()
    completed_appointments = Appointment.objects.filter(**doctor_filter, appointment_date__range=[week_start, week_end], status='completed').count()
    new_patients = Patient.objects.filter(created_at__date__range=[week_start, week_end]).count()
    
    context = {
        'week_start': week_start,
        'week_end': week_end,
        'invoices': invoices,
        'total_income': total_income,
        'income_by_day': income_by_day,
        'income_by_doctor': income_by_doctor,
        'appointments_by_day': appointments_by_day,
        'total_appointments': total_appointments,
        'completed_appointments': completed_appointments,
        'new_patients': new_patients,
        'is_doctor': is_doctor,
    }
    return render(request, 'reports/weekly_report.html', context)


@login_required
def monthly_report(request):
    """تقرير الشهري"""
    user_role = get_user_role(request)
    
    # Only admin, clinic_manager, and doctor can view reports
    if user_role not in ['admin', 'clinic_manager', 'doctor']:
        messages.error(request, 'ليس لديك صلاحية لعرض التقارير.')
        return redirect('dashboard')
    
    today = timezone.now().date()
    
    # Get month from request or use current month
    year = request.GET.get('year')
    month = request.GET.get('month')
    
    if year and month:
        try:
            year = int(year)
            month = int(month)
        except ValueError:
            year = today.year
            month = today.month
    else:
        year = today.year
        month = today.month
    
    # Get first and last day of month
    if month == 12:
        next_month = datetime(year + 1, 1, 1)
    else:
        next_month = datetime(year, month + 1, 1)
    month_start = datetime(year, month, 1)
    month_end = next_month - timedelta(days=1)
    
    # Doctors can only see their own data
    is_doctor = user_role == 'doctor'
    doctor_filter = {'doctor': request.user} if is_doctor else {}
    
    # Get invoices for the month
    invoices = Invoice.objects.filter(**doctor_filter, invoice_date__range=[month_start, month_end]).order_by('invoice_date')
    total_income = invoices.aggregate(total=models.Sum('amount'))['total'] or 0
    
    # Income by day
    income_by_day = invoices.values('invoice_date').annotate(
        daily_total=models.Sum('amount'),
        count=models.Count('id')
    ).order_by('invoice_date')
    
    # Income by service type
    income_by_service = invoices.values('service_type').annotate(
        service_total=models.Sum('amount'),
        count=models.Count('id')
    ).order_by('-service_total')
    
    # Income by doctor (only for admin/manager)
    if is_doctor:
        income_by_doctor = []
    else:
        income_by_doctor = invoices.filter(doctor__isnull=False).values('doctor__id', 'doctor__first_name', 'doctor__last_name').annotate(
            doctor_total=models.Sum('amount')
        ).order_by('-doctor_total')
    
    # Total stats
    total_invoices = invoices.count()
    avg_invoice = total_income / total_invoices if total_invoices > 0 else 0
    total_patients = invoices.values('patient').distinct().count()
    total_appointments = Appointment.objects.filter(**doctor_filter, appointment_date__range=[month_start, month_end]).count()
    completed_appointments = Appointment.objects.filter(**doctor_filter, appointment_date__range=[month_start, month_end], status='completed').count()
    new_patients = Patient.objects.filter(created_at__date__range=[month_start, month_end]).count()
    
    # Monthly comparison
    prev_month = month_start - timedelta(days=1)
    prev_month_income = Invoice.objects.filter(**doctor_filter, invoice_date__range=[prev_month.replace(day=1), prev_month]).aggregate(
        total=models.Sum('amount')
    )['total'] or 0
    income_change = ((total_income - prev_month_income) / prev_month_income * 100) if prev_month_income > 0 else 0
    
    # Generate years for dropdown
    current_year = today.year
    years = list(range(current_year - 1, current_year + 3))
    
    context = {
        'year': year,
        'month': month,
        'month_start': month_start,
        'month_end': month_end,
        'invoices': invoices,
        'total_income': total_income,
        'income_by_day': income_by_day,
        'income_by_service': income_by_service,
        'income_by_doctor': income_by_doctor,
        'total_invoices': total_invoices,
        'avg_invoice': avg_invoice,
        'total_patients': total_patients,
        'total_appointments': total_appointments,
        'completed_appointments': completed_appointments,
        'new_patients': new_patients,
        'prev_month_income': prev_month_income,
        'income_change': income_change,
        'years': years,
        'is_doctor': is_doctor,
    }
    return render(request, 'reports/monthly_report.html', context)


@login_required
def doctor_performance_report(request):
    """تقرير أداء الأطباء"""
    user_role = get_user_role(request)
    
    # Only admin, clinic_manager, and doctor can view reports
    if user_role not in ['admin', 'clinic_manager', 'doctor']:
        messages.error(request, 'ليس لديك صلاحية لعرض التقارير.')
        return redirect('dashboard')
    
    today = timezone.now().date()
    
    # Get month from request or use current month
    year = request.GET.get('year')
    month = request.GET.get('month')
    
    if year and month:
        try:
            year = int(year)
            month = int(month)
        except ValueError:
            year = today.year
            month = today.month
    else:
        year = today.year
        month = today.month
    
    # Get first and last day of month
    if month == 12:
        next_month = datetime(year + 1, 1, 1)
    else:
        next_month = datetime(year, month + 1, 1)
    month_start = datetime(year, month, 1)
    month_end = next_month - timedelta(days=1)
    
    # Doctors can only see their own performance
    is_doctor = user_role == 'doctor'
    
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    if is_doctor:
        # Doctor sees only their own stats
        doctor = request.user
        doctor_invoices = Invoice.objects.filter(doctor=doctor, invoice_date__range=[month_start, month_end])
        doctor_appointments = Appointment.objects.filter(doctor=doctor, appointment_date__range=[month_start, month_end])
        doctor_records = MedicalRecord.objects.filter(doctor=doctor, visit_date__date__range=[month_start, month_end])
        
        total_income = doctor_invoices.aggregate(total=models.Sum('amount'))['total'] or 0
        total_appointments = doctor_appointments.count()
        completed_appointments = doctor_appointments.filter(status='completed').count()
        total_records = doctor_records.count()
        
        doctor_stats = [{
            'doctor': doctor,
            'total_income': total_income,
            'total_appointments': total_appointments,
            'completed_appointments': completed_appointments,
            'total_records': total_records,
        }]
    else:
        # Admin/Manager sees all doctors' stats
        doctors = User.objects.filter(role='doctor')
        
        # Calculate stats for each doctor
        doctor_stats = []
        for doctor in doctors:
            doctor_invoices = Invoice.objects.filter(doctor=doctor, invoice_date__range=[month_start, month_end])
            doctor_appointments = Appointment.objects.filter(doctor=doctor, appointment_date__range=[month_start, month_end])
            doctor_records = MedicalRecord.objects.filter(doctor=doctor, visit_date__date__range=[month_start, month_end])
            
            total_income = doctor_invoices.aggregate(total=models.Sum('amount'))['total'] or 0
            total_appointments = doctor_appointments.count()
            completed_appointments = doctor_appointments.filter(status='completed').count()
            total_records = doctor_records.count()
            
            doctor_stats.append({
                'doctor': doctor,
                'total_income': total_income,
                'total_appointments': total_appointments,
                'completed_appointments': completed_appointments,
                'total_records': total_records,
            })
        
        # Sort by income
        doctor_stats.sort(key=lambda x: x['total_income'], reverse=True)
    
    # Generate years for dropdown
    current_year = today.year
    years = list(range(current_year - 1, current_year + 3))
    
    context = {
        'year': year,
        'month': month,
        'month_start': month_start,
        'month_end': month_end,
        'doctor_stats': doctor_stats,
        'years': years,
        'is_doctor': is_doctor,
    }
    return render(request, 'reports/doctor_performance.html', context)
