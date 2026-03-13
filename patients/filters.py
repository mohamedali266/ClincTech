import django_filters
from django.db.models import Q
from .models import Patient

class PatientFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(method='filter_by_name', label='الاسم')
    file_number = django_filters.CharFilter(field_name='file_number', lookup_expr='icontains', label='رقم الملف')
    phone = django_filters.CharFilter(field_name='phone', lookup_expr='icontains', label='رقم الهاتف')

    class Meta:
        model = Patient
        fields = ['gender', 'assigned_doctor', 'name', 'file_number', 'phone']

    def filter_by_name(self, queryset, name, value):
        return queryset.filter(
            Q(first_name__icontains=value) |
            Q(last_name__icontains=value)
        )