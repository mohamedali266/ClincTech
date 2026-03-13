import django_filters
from .models import Appointment

class AppointmentFilter(django_filters.FilterSet):
    date_from = django_filters.DateFilter(field_name='appointment_date', lookup_expr='gte', label='From Date')
    date_to = django_filters.DateFilter(field_name='appointment_date', lookup_expr='lte', label='To Date')
    patient_name = django_filters.CharFilter(method='filter_by_patient_name', label='Patient Name')
    doctor_name = django_filters.CharFilter(method='filter_by_doctor_name', label='Doctor Name')

    class Meta:
        model = Appointment
        fields = ['status', 'doctor', 'date_from', 'date_to']

    def filter_by_patient_name(self, queryset, name, value):
        return queryset.filter(
            django_filters.Q(patient__first_name__icontains=value) |
            django_filters.Q(patient__last_name__icontains=value)
        )

    def filter_by_doctor_name(self, queryset, name, value):
        return queryset.filter(
            django_filters.Q(doctor__first_name__icontains=value) |
            django_filters.Q(doctor__last_name__icontains=value)
        )