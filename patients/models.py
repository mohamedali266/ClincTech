from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Patient(models.Model):
    GENDER_CHOICES = [
        ('M', 'ذكر'),
        ('F', 'أنثى'),
    ]

    file_number = models.CharField(max_length=20, unique=True, editable=False, help_text="رقم الملف الطبي", verbose_name="رقم الملف")
    first_name = models.CharField(max_length=50, verbose_name="الاسم الأول")
    last_name = models.CharField(max_length=50, verbose_name="اسم العائلة")
    date_of_birth = models.DateField(verbose_name="تاريخ الميلاد")
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, verbose_name="الجنس")
    phone = models.CharField(max_length=15, verbose_name="رقم الهاتف")
    email = models.EmailField(blank=True, verbose_name="البريد الإلكتروني")
    address = models.TextField(blank=True, verbose_name="العنوان")
    medical_history = models.TextField(blank=True, verbose_name="التاريخ الطبي")
    notes = models.TextField(blank=True, verbose_name="ملاحظات")
    assigned_doctor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'role': 'doctor'}, verbose_name="الطبيب المسؤول")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="تاريخ التحديث")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self):
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))

    def save(self, *args, **kwargs):
        if not self.file_number:
            # Generate file number starting from 1001
            last_patient = Patient.objects.order_by('-id').first()
            if last_patient and last_patient.file_number.isdigit():
                next_number = int(last_patient.file_number) + 1
            else:
                next_number = 1001
            self.file_number = str(next_number)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.file_number} - {self.full_name}"
