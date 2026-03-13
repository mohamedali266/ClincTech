from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Patient
from .forms import PatientForm
from .filters import PatientFilter

@login_required
def patient_list(request):
    patients = Patient.objects.all().order_by('-created_at')

    # Filter by assigned doctor for doctors
    if request.user.role == 'doctor':
        patients = patients.filter(assigned_doctor=request.user)

    # Filtering
    patient_filter = PatientFilter(request.GET, queryset=patients)
    patients = patient_filter.qs

    # Pagination
    paginator = Paginator(patients, 10)  # Show 10 patients per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'filter': patient_filter,
    }
    return render(request, 'patients/patient_list.html', context)

@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    # Check permission for doctors
    if request.user.role == 'doctor' and patient.assigned_doctor != request.user:
        messages.error(request, 'You do not have permission to view this patient.')
        return redirect('patient_list')

    appointments = patient.appointment_set.all().order_by('-appointment_date')
    medical_records = patient.medicalrecord_set.all().order_by('-visit_date')
    allergies = patient.allergies.all().order_by('-severity')
    current_medications = patient.current_medications.all().order_by('-start_date')

    context = {
        'patient': patient,
        'appointments': appointments,
        'medical_records': medical_records,
        'allergies': allergies,
        'current_medications': current_medications,
    }
    return render(request, 'patients/patient_detail.html', context)

@login_required
def patient_create(request):
    if request.method == 'POST':
        form = PatientForm(request.POST, user=request.user)
        if form.is_valid():
            patient = form.save(commit=False)
            if request.user.role == 'doctor':
                patient.assigned_doctor = request.user
            patient.save()
            messages.success(request, f'Patient {patient.full_name} created successfully!')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm(user=request.user)

    return render(request, 'patients/patient_form.html', {'form': form, 'title': 'Add New Patient'})

@login_required
def patient_update(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    # Check permission for doctors
    if request.user.role == 'doctor' and patient.assigned_doctor != request.user:
        messages.error(request, 'You do not have permission to edit this patient.')
        return redirect('patient_list')

    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient, user=request.user)
        if form.is_valid():
            patient = form.save()
            messages.success(request, f'Patient {patient.full_name} updated successfully!')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm(instance=patient, user=request.user)

    return render(request, 'patients/patient_form.html', {'form': form, 'title': f'Edit {patient.full_name}'})

@login_required
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)

    # Check permission for doctors
    if request.user.role == 'doctor' and patient.assigned_doctor != request.user:
        messages.error(request, 'You do not have permission to delete this patient.')
        return redirect('patient_list')

    if request.method == 'POST':
        patient.delete()
        messages.success(request, f'Patient {patient.full_name} deleted successfully!')
        return redirect('patient_list')

    return render(request, 'patients/patient_confirm_delete.html', {'patient': patient})
