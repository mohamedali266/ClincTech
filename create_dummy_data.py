import os
import django
from django.conf import settings
from datetime import date, datetime, time
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'clinic_management.settings')
django.setup()

from accounts.models import User
from patients.models import Patient
from appointments.models import Appointment
from records.models import MedicalRecord, TestResult
from payments.models import Invoice

# Dummy data in Arabic
dummy_patients = [
    {
        'first_name': 'أحمد',
        'last_name': 'العلي',
        'date_of_birth': date(1985, 5, 15),
        'gender': 'M',
        'phone': '0501234567',
        'email': 'ahmed.ali@example.com',
        'address': 'الرياض، السعودية',
        'medical_history': 'تاريخ مرضي: ارتفاع ضغط الدم، حساسية من البنسلين',
        'notes': 'مريض منتظم في الزيارات',
    },
    {
        'first_name': 'فاطمة',
        'last_name': 'الزهراء',
        'date_of_birth': date(1990, 8, 22),
        'gender': 'F',
        'phone': '0502345678',
        'email': 'fatima.zahra@example.com',
        'address': 'جدة، السعودية',
        'medical_history': 'تاريخ مرضي: سكري، عملية جراحية سابقة',
        'notes': 'تحتاج متابعة دورية',
    },
    {
        'first_name': 'محمد',
        'last_name': 'الحسن',
        'date_of_birth': date(1975, 12, 10),
        'gender': 'M',
        'phone': '0503456789',
        'email': 'mohamed.hassan@example.com',
        'address': 'الدمام، السعودية',
        'medical_history': 'تاريخ مرضي: أمراض قلبية، تدخين سابق',
        'notes': 'يحتاج تغيير نمط الحياة',
    },
    {
        'first_name': 'سارة',
        'last_name': 'الكريم',
        'date_of_birth': date(1995, 3, 5),
        'gender': 'F',
        'phone': '0504567890',
        'email': 'sara.karim@example.com',
        'address': 'مكة، السعودية',
        'medical_history': 'تاريخ مرضي: حساسية غذائية، حمل سابق',
        'notes': 'مريضة جديدة',
    },
    {
        'first_name': 'علي',
        'last_name': 'الفيصل',
        'date_of_birth': date(1980, 7, 18),
        'gender': 'M',
        'phone': '0505678901',
        'email': 'ali.faisal@example.com',
        'address': 'المدينة المنورة، السعودية',
        'medical_history': 'تاريخ مرضي: كسور سابقة، رياضي',
        'notes': 'يحتاج فحوصات دورية',
    },
    {
        'first_name': 'نور',
        'last_name': 'الأحمد',
        'date_of_birth': date(2000, 1, 30),
        'gender': 'F',
        'phone': '0506789012',
        'email': 'nour.ahmed@example.com',
        'address': 'الطائف، السعودية',
        'medical_history': 'تاريخ مرضي: أنيميا، فقر دم',
        'notes': 'شابة تحتاج دعم غذائي',
    },
    {
        'first_name': 'خالد',
        'last_name': 'السالم',
        'date_of_birth': date(1970, 11, 25),
        'gender': 'M',
        'phone': '0507890123',
        'email': 'khalid.salem@example.com',
        'address': 'الخبر، السعودية',
        'medical_history': 'تاريخ مرضي: سرطان سابق، ناجي',
        'notes': 'يحتاج متابعة سنوية',
    },
    {
        'first_name': 'لينا',
        'last_name': 'المصري',
        'date_of_birth': date(1988, 9, 12),
        'gender': 'F',
        'phone': '0508901234',
        'email': 'lina.misri@example.com',
        'address': 'الرياض، السعودية',
        'medical_history': 'تاريخ مرضي: مشاكل نسائية، علاج هرموني',
        'notes': 'مريضة منتظمة',
    },
    {
        'first_name': 'عمر',
        'last_name': 'القاسم',
        'date_of_birth': date(1992, 4, 8),
        'gender': 'M',
        'phone': '0509012345',
        'email': 'omar.qasim@example.com',
        'address': 'جدة، السعودية',
        'medical_history': 'تاريخ مرضي: إصابات رياضية، كسور',
        'notes': 'رياضي محترف',
    },
    {
        'first_name': 'هدى',
        'last_name': 'الشريف',
        'date_of_birth': date(1978, 6, 20),
        'gender': 'F',
        'phone': '0500123456',
        'email': 'huda.sharif@example.com',
        'address': 'الدمام، السعودية',
        'medical_history': 'تاريخ مرضي: أمراض جلدية، حساسية',
        'notes': 'تحتاج علاج جلدي',
    },
]

# Create dummy doctors if not exist
doctors = []
for i in range(1, 4):  # Create 3 doctors
    doctor, created = User.objects.get_or_create(
        username=f'doctor{i}',
        defaults={
            'email': f'doctor{i}@example.com',
            'first_name': f'دكتور{i}',
            'last_name': f'الطبيب{i}',
            'role': 'doctor',
            'specialization': 'طب عام' if i == 1 else 'طب أطفال' if i == 2 else 'طب نسائي',
        }
    )
    if created:
        doctor.set_password('doctor123')
        doctor.save()
    doctors.append(doctor)

# Create patients and related data
for patient_data in dummy_patients:
    patient = Patient.objects.create(**patient_data)
    doctor = doctors[len(doctors) % len(doctors)]  # Cycle through doctors
    patient.assigned_doctor = doctor
    patient.save()

    # Create appointment
    appointment = Appointment.objects.create(
        patient=patient,
        doctor=doctor,
        appointment_date=date.today(),
        appointment_time=time(10, 0),
        status='confirmed',
        notes='موعد روتيني',
    )

    # Create medical record
    medical_record = MedicalRecord.objects.create(
        patient=patient,
        doctor=doctor,
        visit_date=datetime.now(),
        diagnosis='تشخيص أولي: صحة جيدة',
        symptoms='أعراض خفيفة',
        treatment='علاج وقائي',
        prescription='أدوية خفيفة',
        notes='ملاحظات إضافية',
        follow_up_date=date.today(),
    )

    # Create test result
    test_result = TestResult.objects.create(
        medical_record=medical_record,
        test_name='تحليل دم عام',
        test_type='blood',
        test_date=date.today(),
        result='نتائج طبيعية',
        normal_range='طبيعي',
        unit='ملغ/دل',
        is_normal=True,
        notes='تحليل روتيني',
        performed_by='مختبر العيادة',
        lab_name='مختبر العيادة',
    )

    # Create invoice
    invoice = Invoice.objects.create(
        patient=patient,
        doctor=doctor,
        service_type='examination',
        amount=Decimal('150.00'),
        invoice_date=date.today(),
        payment_method='cash',
        description='فاتورة كشف طبي',
        created_by=doctor,
    )

print("تم إنشاء 10 مرضى وهميين مع البيانات المرتبطة بنجاح!")
