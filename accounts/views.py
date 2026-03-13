from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse
from django.utils import timezone
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from .forms import CustomUserCreationForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name()}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('login')

@login_required
def dashboard(request):
    user = request.user
    context = {
        'user': user,
        'role': user.role,
    }

    if user.role in ['admin', 'clinic_manager']:
        # Admin dashboard data
        from patients.models import Patient
        from appointments.models import Appointment
        from records.models import MedicalRecord

        today = timezone.now().date()
        pending_appointments_list = Appointment.objects.filter(status='pending').select_related('patient', 'doctor').order_by('doctor__first_name', 'appointment_date', 'appointment_time')
        from collections import defaultdict
        pending_by_doctor = defaultdict(list)
        for app in pending_appointments_list:
            pending_by_doctor[app.doctor].append(app)
        # Limit to 4 pending appointments total
        pending_limited = []
        for doctor, apps in pending_by_doctor.items():
            for app in apps:
                if len(pending_limited) < 4:
                    pending_limited.append(app)
                else:
                    break
            if len(pending_limited) >= 4:
                break
        pending_by_doctor_limited = defaultdict(list)
        for app in pending_limited:
            pending_by_doctor_limited[app.doctor].append(app)
        today_appointments_list = Appointment.objects.filter(appointment_date=today).select_related('patient', 'doctor').order_by('appointment_time')[:4]
        today_appointments_total = Appointment.objects.filter(appointment_date=today).count()
        context.update({
            'total_patients': Patient.objects.count(),
            'total_doctors': user.__class__.objects.filter(role='doctor').count(),
            'total_staff': user.__class__.objects.filter(role='staff').count(),
            'total_appointments': Appointment.objects.count(),
            'pending_appointments': pending_appointments_list.count(),
            'today_appointments': today_appointments_total,
            'pending_by_doctor': dict(pending_by_doctor_limited),
            'today_appointments_list': today_appointments_list,
            'all_staff': user.__class__.objects.filter(role__in=['doctor', 'staff']).order_by('role', 'first_name'),
        })

    elif user.role == 'doctor':
        # Doctor dashboard data
        from patients.models import Patient
        from appointments.models import Appointment
        from records.models import MedicalRecord

        today = timezone.now().date()
        context.update({
            'my_patients': Patient.objects.filter(assigned_doctor=user).count(),
            'today_appointments': Appointment.objects.filter(
                doctor=user,
                appointment_date=today
            ).count(),
            'total_appointments': Appointment.objects.filter(doctor=user).count(),
            'recent_records': MedicalRecord.objects.filter(doctor=user).order_by('-visit_date')[:5],
            'upcoming_appointments': Appointment.objects.filter(
                doctor=user,
                appointment_date__gte=today
            ).order_by('appointment_date', 'appointment_time')[:5],
            'recent_patients': Patient.objects.filter(assigned_doctor=user).order_by('-created_at')[:5],
        })

    elif user.role == 'staff':
        # Staff dashboard data
        from patients.models import Patient
        from appointments.models import Appointment

        today = timezone.now().date()
        pending_appointments_list = Appointment.objects.filter(status='pending').select_related('patient', 'doctor').order_by('appointment_date', 'appointment_time')[:10]  # Limit to 10 for staff
        context.update({
            'pending_appointments': Appointment.objects.filter(status='pending').count(),
            'pending_appointments_list': pending_appointments_list,
            'today_appointments': Appointment.objects.filter(appointment_date=today).count(),
            'today_appointments_list': Appointment.objects.filter(appointment_date=today).select_related('patient', 'doctor').order_by('appointment_time'),
            'total_patients': Patient.objects.count(),
            'recent_patients': Patient.objects.all().order_by('-created_at')[:5],
        })


    return render(request, 'accounts/dashboard.html', context)

@login_required
def daily_report(request):
    # Create Excel workbook
    wb = Workbook()
    ws_patients = wb.active
    ws_patients.title = "المرضى"

    # Patients sheet
    headers_patients = ['رقم الملف', 'الاسم الأول', 'اسم العائلة', 'تاريخ الميلاد', 'العمر', 'الجنس', 'رقم الهاتف', 'البريد الإلكتروني', 'العنوان', 'التاريخ الطبي', 'ملاحظات', 'الطبيب المسؤول', 'تاريخ الإنشاء']
    for col_num, header in enumerate(headers_patients, 1):
        cell = ws_patients.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')

    from patients.models import Patient
    patients = Patient.objects.select_related('assigned_doctor').all()
    for row_num, patient in enumerate(patients, 2):
        ws_patients.cell(row=row_num, column=1, value=patient.file_number)
        ws_patients.cell(row=row_num, column=2, value=patient.first_name)
        ws_patients.cell(row=row_num, column=3, value=patient.last_name)
        ws_patients.cell(row=row_num, column=4, value=str(patient.date_of_birth))
        ws_patients.cell(row=row_num, column=5, value=patient.age)
        ws_patients.cell(row=row_num, column=6, value=patient.get_gender_display())
        ws_patients.cell(row=row_num, column=7, value=patient.phone)
        ws_patients.cell(row=row_num, column=8, value=patient.email)
        ws_patients.cell(row=row_num, column=9, value=patient.address)
        ws_patients.cell(row=row_num, column=10, value=patient.medical_history)
        ws_patients.cell(row=row_num, column=11, value=patient.notes)
        ws_patients.cell(row=row_num, column=12, value=str(patient.assigned_doctor) if patient.assigned_doctor else '')
        ws_patients.cell(row=row_num, column=13, value=str(patient.created_at.date()))

    # Appointments sheet
    ws_appointments = wb.create_sheet("المواعيد")
    headers_appointments = ['المريض', 'الطبيب', 'تاريخ الموعد', 'وقت الموعد', 'الحالة', 'ملاحظات', 'تاريخ الإنشاء']
    for col_num, header in enumerate(headers_appointments, 1):
        cell = ws_appointments.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')

    from appointments.models import Appointment
    appointments = Appointment.objects.select_related('patient', 'doctor').all()
    for row_num, appointment in enumerate(appointments, 2):
        ws_appointments.cell(row=row_num, column=1, value=str(appointment.patient))
        ws_appointments.cell(row=row_num, column=2, value=str(appointment.doctor))
        ws_appointments.cell(row=row_num, column=3, value=str(appointment.appointment_date))
        ws_appointments.cell(row=row_num, column=4, value=str(appointment.appointment_time))
        ws_appointments.cell(row=row_num, column=5, value=appointment.get_status_display())
        ws_appointments.cell(row=row_num, column=6, value=appointment.notes)
        ws_appointments.cell(row=row_num, column=7, value=str(appointment.created_at.date()))

    # Medical Records sheet
    ws_records = wb.create_sheet("السجلات الطبية")
    headers_records = ['المريض', 'الطبيب', 'تاريخ الزيارة', 'التشخيص', 'العلاج', 'ملاحظات', 'تاريخ الإنشاء']
    for col_num, header in enumerate(headers_records, 1):
        cell = ws_records.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')

    from records.models import MedicalRecord
    records = MedicalRecord.objects.select_related('patient', 'doctor').all()
    for row_num, record in enumerate(records, 2):
        ws_records.cell(row=row_num, column=1, value=str(record.patient))
        ws_records.cell(row=row_num, column=2, value=str(record.doctor))
        ws_records.cell(row=row_num, column=3, value=str(record.visit_date))
        ws_records.cell(row=row_num, column=4, value=record.diagnosis)
        ws_records.cell(row=row_num, column=5, value=record.treatment)
        ws_records.cell(row=row_num, column=6, value=record.notes)
        ws_records.cell(row=row_num, column=7, value=str(record.created_at.date()))

    # Test Results sheet
    ws_tests = wb.create_sheet("نتائج التحاليل")
    headers_tests = ['المريض', 'اسم التحليل', 'النتيجة', 'الوحدة', 'القيمة الطبيعية', 'طبيعي', 'تاريخ التحليل', 'ملاحظات']
    for col_num, header in enumerate(headers_tests, 1):
        cell = ws_tests.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')

    from records.models import TestResult
    tests = TestResult.objects.select_related('medical_record__patient').all()
    for row_num, test in enumerate(tests, 2):
        ws_tests.cell(row=row_num, column=1, value=str(test.medical_record.patient))
        ws_tests.cell(row=row_num, column=2, value=test.test_name)
        ws_tests.cell(row=row_num, column=3, value=test.result)
        ws_tests.cell(row=row_num, column=4, value=test.unit)
        ws_tests.cell(row=row_num, column=5, value=test.normal_range)
        ws_tests.cell(row=row_num, column=6, value='نعم' if test.is_normal else 'لا')
        ws_tests.cell(row=row_num, column=7, value=str(test.test_date))
        ws_tests.cell(row=row_num, column=8, value=test.notes)

    # Invoices sheet
    ws_invoices = wb.create_sheet("الفواتير")
    headers_invoices = ['رقم الفاتورة', 'المريض', 'المبلغ', 'المدفوع', 'المتبقي', 'تاريخ الإنشاء']
    for col_num, header in enumerate(headers_invoices, 1):
        cell = ws_invoices.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')

    from payments.models import Invoice
    invoices = Invoice.objects.select_related('patient').all()
    total_invoice_amount = 0
    invoice_count = 0

    for row_num, invoice in enumerate(invoices, 2):
        ws_invoices.cell(row=row_num, column=1, value=invoice.id)
        ws_invoices.cell(row=row_num, column=2, value=str(invoice.patient))
        ws_invoices.cell(row=row_num, column=3, value=float(invoice.amount))
        ws_invoices.cell(row=row_num, column=4, value=float(invoice.amount))  # Assuming fully paid
        ws_invoices.cell(row=row_num, column=5, value=0.0)  # No remaining amount
        ws_invoices.cell(row=row_num, column=6, value=str(invoice.created_at.date()))
        total_invoice_amount += float(invoice.amount)
        invoice_count += 1

    # Add summary row
    summary_row = len(invoices) + 2
    ws_invoices.cell(row=summary_row, column=1, value='الإجمالي')
    ws_invoices.cell(row=summary_row, column=2, value=f'عدد الفواتير: {invoice_count}')
    ws_invoices.cell(row=summary_row, column=3, value=total_invoice_amount)
    ws_invoices.cell(row=summary_row, column=4, value=total_invoice_amount)
    ws_invoices.cell(row=summary_row, column=5, value=0.0)

    # Style the summary row
    for col in range(1, 7):
        cell = ws_invoices.cell(row=summary_row, column=col)
        cell.font = Font(bold=True)

    # Set column widths
    for ws in [ws_patients, ws_appointments, ws_records, ws_tests, ws_invoices]:
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2)
            ws.column_dimensions[column_letter].width = adjusted_width

    # Create response
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    today = timezone.now().date()
    filename = f'تقرير_يومي_{today}.xlsx'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    wb.save(response)
    return response

def home_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')
