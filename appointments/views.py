from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone
from django.http import JsonResponse
from .models import Appointment
from .forms import AppointmentForm
from .filters import AppointmentFilter

@login_required
def appointment_list(request):
    appointments = Appointment.objects.all().order_by('-appointment_date', '-appointment_time')

    # Filter by doctor for doctors
    if request.user.role == 'doctor':
        appointments = appointments.filter(doctor=request.user)

    # Custom filtering based on GET parameters
    patient_name = request.GET.get('patient_name', '').strip()
    file_number = request.GET.get('file_number', '').strip()
    status = request.GET.get('status', '').strip()
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()

    if patient_name:
        appointments = appointments.filter(
            patient__first_name__icontains=patient_name
        ) | appointments.filter(
            patient__last_name__icontains=patient_name
        )

    if file_number:
        appointments = appointments.filter(patient__file_number__icontains=file_number)

    if status:
        appointments = appointments.filter(status=status)

    if date_from:
        appointments = appointments.filter(appointment_date__gte=date_from)

    if date_to:
        appointments = appointments.filter(appointment_date__lte=date_to)

    # Remove duplicates if any from OR query
    appointments = appointments.distinct()

    # Pagination
    paginator = Paginator(appointments, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'request': request,  # Pass request to template for form values
    }
    return render(request, 'appointments/appointment_list.html', context)

@login_required
def appointment_detail(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)

    # Check permission for doctors
    if request.user.role == 'doctor' and appointment.doctor != request.user:
        messages.error(request, 'You do not have permission to view this appointment.')
        return redirect('appointment_list')

    # Handle status change via AJAX
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        new_status = request.POST.get('status')
        if new_status in ['confirmed', 'completed', 'cancelled']:
            appointment.status = new_status
            appointment.save()
            return JsonResponse({
                'success': True,
                'message': 'تم تحديث حالة الموعد بنجاح!',
                'new_status': new_status,
                'status_display': appointment.get_status_display()
            })
        return JsonResponse({'success': False, 'message': 'حالة غير صحيحة'})

    # Handle regular POST (fallback)
    if request.method == 'POST' and 'status' in request.POST:
        new_status = request.POST.get('status')
        if new_status in ['confirmed', 'completed', 'cancelled']:
            appointment.status = new_status
            appointment.save()
            messages.success(request, 'تم تحديث حالة الموعد بنجاح!')

    context = {
        'appointment': appointment,
    }
    return render(request, 'appointments/appointment_detail.html', context)

@login_required
def appointment_create(request):
    initial = {}
    patient_id = request.GET.get('patient')
    if patient_id:
        try:
            from patients.models import Patient
            patient = Patient.objects.get(pk=patient_id)
            initial['patient'] = patient
        except Patient.DoesNotExist:
            pass

    if request.method == 'POST':
        form = AppointmentForm(request.POST, user=request.user)
        if form.is_valid():
            appointment = form.save(commit=False)
            if request.user.role == 'doctor':
                appointment.doctor = request.user
            appointment.save()
            messages.success(request, f'Appointment created for {appointment.patient.full_name}!')
            return redirect('appointment_detail', pk=appointment.pk)
    else:
        form = AppointmentForm(initial=initial, user=request.user)

    return render(request, 'appointments/appointment_form.html', {'form': form, 'title': 'Create Appointment'})

@login_required
def appointment_update(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)

    # Check permission for doctors
    if request.user.role == 'doctor' and appointment.doctor != request.user:
        messages.error(request, 'You do not have permission to edit this appointment.')
        return redirect('appointment_list')

    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment, user=request.user)
        if form.is_valid():
            appointment = form.save()
            messages.success(request, f'Appointment updated for {appointment.patient.full_name}!')
            return redirect('appointment_detail', pk=appointment.pk)
    else:
        form = AppointmentForm(instance=appointment, user=request.user)

    return render(request, 'appointments/appointment_form.html', {'form': form, 'title': f'Edit Appointment for {appointment.patient.full_name}'})

@login_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)

    # Check permission for doctors
    if request.user.role == 'doctor' and appointment.doctor != request.user:
        messages.error(request, 'You do not have permission to delete this appointment.')
        return redirect('appointment_list')

    if request.method == 'POST':
        appointment.delete()
        messages.success(request, f'Appointment deleted for {appointment.patient.full_name}!')
        return redirect('appointment_list')

    return render(request, 'appointments/appointment_confirm_delete.html', {'appointment': appointment})
