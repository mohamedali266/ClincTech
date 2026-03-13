from django.db import models

class ClinicSettings(models.Model):
    clinic_name = models.CharField(max_length=100, default='عيادة الدكتور مانج', verbose_name='اسم العيادة')
    logo = models.ImageField(upload_to='clinic/', blank=True, null=True, verbose_name='الشعار')
    navbar_color = models.CharField(max_length=7, default='#007bff', verbose_name='لون شريط التنقل', help_text='رمز لون HEX مثل #007bff')

    # Footer settings
    description = models.TextField(blank=True, default='نظام إدارة عيادة طبية شامل', verbose_name='وصف العيادة')
    address = models.CharField(max_length=255, blank=True, default='العنوان غير محدد', verbose_name='العنوان')
    phone = models.CharField(max_length=20, blank=True, default='الهاتف غير محدد', verbose_name='رقم الهاتف')
    email = models.EmailField(blank=True, default='البريد الإلكتروني غير محدد', verbose_name='البريد الإلكتروني')
    working_hours = models.CharField(max_length=100, blank=True, default='غير محدد', verbose_name='ساعات العمل')
    show_footer = models.BooleanField(default=True, verbose_name='إظهار الفوتر')

    class Meta:
        verbose_name = 'إعدادات العيادة'
        verbose_name_plural = 'إعدادات العيادة'

    def __str__(self):
        return self.clinic_name

    @classmethod
    def get_settings(cls):
        settings, created = cls.objects.get_or_create(pk=1, defaults={'clinic_name': 'عيادة الدكتور مانج', 'navbar_color': '#007bff'})
        return settings
