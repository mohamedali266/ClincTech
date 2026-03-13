from django.db import models
from django.contrib.auth import get_user_model
from patients.models import Patient

User = get_user_model()

class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'doctor'})
    visit_date = models.DateTimeField()
    diagnosis = models.TextField()
    symptoms = models.TextField(blank=True)
    treatment = models.TextField()
    prescription = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    follow_up_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-visit_date']

    def __str__(self):
        return f"{self.patient.full_name} - {self.visit_date.date()}"

class TestResult(models.Model):
    TEST_TYPES = [
        ('blood', 'تحاليل دم'),
        ('urine', 'تحاليل بول'),
        ('xray', 'أشعة سينية'),
        ('ultrasound', 'موجات صوتية'),
        ('ct', 'أشعة مقطعية'),
        ('mri', 'رنين مغناطيسي'),
        ('ecg', 'تخطيط قلب'),
        ('other', 'أخرى'),
    ]

    medical_record = models.ForeignKey(MedicalRecord, on_delete=models.CASCADE, related_name='test_results')
    test_name = models.CharField(max_length=200)
    test_type = models.CharField(max_length=20, choices=TEST_TYPES, default='blood')
    test_date = models.DateField()
    result = models.TextField()
    normal_range = models.CharField(max_length=100, blank=True)
    unit = models.CharField(max_length=50, blank=True, help_text="وحدة القياس")
    is_normal = models.BooleanField(null=True, blank=True)
    notes = models.TextField(blank=True)
    attachment = models.FileField(upload_to='test_results/', blank=True, null=True)
    performed_by = models.CharField(max_length=100, blank=True)
    lab_name = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['-test_date']

    def __str__(self):
        return f"{self.test_name} - {self.medical_record.patient.full_name}"

    def get_status_display(self):
        if self.is_normal is None:
            return "غير محدد"
        return "طبيعي" if self.is_normal else "غير طبيعي"


class Allergy(models.Model):
    SEVERITY_CHOICES = [
        ('mild', 'خفيف'),
        ('moderate', 'متوسط'),
        ('severe', 'خطير'),
    ]
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='allergies')
    allergen = models.CharField(max_length=200, help_text="اسم المادة المسببة للحساسية")
    reaction = models.TextField(help_text="رد الفعل التحسسي")
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='mild')
    diagnosed_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-severity', 'allergen']
        verbose_name = "حساسية"
        verbose_name_plural = "الحساسيات"
    
    def __str__(self):
        return f"{self.patient.full_name} - {self.allergen}"


class CurrentMedication(models.Model):
    FREQUENCY_CHOICES = [
        ('once_daily', 'مرة واحدة يومياً'),
        ('twice_daily', 'مرتين يومياً'),
        ('three_times_daily', 'ثلاث مرات يومياً'),
        ('four_times_daily', 'أربع مرات يومياً'),
        ('every_4_hours', 'كل 4 ساعات'),
        ('every_6_hours', 'كل 6 ساعات'),
        ('every_8_hours', 'كل 8 ساعات'),
        ('every_12_hours', 'كل 12 ساعة'),
        ('as_needed', 'عند الحاجة'),
        ('weekly', 'أسبوعياً'),
        ('monthly', 'شهرياً'),
        ('other', 'أخرى'),
    ]
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='current_medications')
    medication_name = models.CharField(max_length=200, help_text="اسم الدواء")
    dosage = models.CharField(max_length=100, help_text="الجرعة (مثلاً: 500 ملجم)")
    frequency = models.CharField(max_length=50, choices=FREQUENCY_CHOICES, default='once_daily')
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True, help_text="تاريخ انتهاء العلاج (إن وجد)")
    prescribed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role': 'doctor'})
    reason = models.CharField(max_length=200, blank=True, help_text="السبب/التشخيص")
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-start_date']
        verbose_name = "دواء حالياً"
        verbose_name_plural = "الأدوية الحالية"
    
    def __str__(self):
        return f"{self.patient.full_name} - {self.medication_name}"
