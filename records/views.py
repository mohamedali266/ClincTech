from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
import datetime
from .models import MedicalRecord, TestResult, Allergy, CurrentMedication
from .forms import MedicalRecordForm, TestResultForm, AllergyForm, CurrentMedicationForm
from appointments.models import Appointment

def find_available_time(doctor, date):
    current_time = datetime.time(9, 0)
    end_time = datetime.time(17, 0)  # End at 5 PM
    while current_time <= end_time:
        if not Appointment.objects.filter(doctor=doctor, appointment_date=date, appointment_time=current_time).exists():
            return current_time
        # Add 30 minutes
        dt = datetime.datetime.combine(date, current_time) + datetime.timedelta(minutes=30)
        current_time = dt.time()
    return None

@login_required
def medical_record_list(request):
    records = MedicalRecord.objects.all().order_by('-visit_date')

    # Filter by current user if doctor
    if request.user.role == 'doctor':
        records = records.filter(doctor=request.user)

    # Pagination
    paginator = Paginator(records, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
    }
    return render(request, 'records/medical_record_list.html', context)

@login_required
def medical_record_detail(request, pk):
    record = get_object_or_404(MedicalRecord, pk=pk)
    test_results = record.test_results.all().order_by('-test_date')

    context = {
        'record': record,
        'test_results': test_results,
    }
    return render(request, 'records/medical_record_detail.html', context)

@login_required
def medical_record_create(request):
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
        form = MedicalRecordForm(request.POST)
        if form.is_valid():
            record = form.save()
            # Create follow-up appointment if follow_up_date is set
            if record.follow_up_date:
                Appointment.objects.get_or_create(
                    patient=record.patient,
                    doctor=record.doctor,
                    appointment_date=record.follow_up_date,
                    defaults={
                        'appointment_time': record.visit_date.time(),
                        'status': 'pending',
                        'notes': f'Follow-up appointment for medical record on {record.visit_date.date()}'
                    }
                )
            messages.success(request, f'Medical record created for {record.patient.full_name}!')
            return redirect('medical_record_detail', pk=record.pk)
    else:
        form = MedicalRecordForm(initial=initial)

    return render(request, 'records/medical_record_form.html', {'form': form, 'title': 'Create Medical Record'})

@login_required
def medical_record_update(request, pk):
    record = get_object_or_404(MedicalRecord, pk=pk)
    if request.method == 'POST':
        form = MedicalRecordForm(request.POST, instance=record)
        if form.is_valid():
            record = form.save()
            # Create follow-up appointment if follow_up_date is set
            if record.follow_up_date:
                Appointment.objects.get_or_create(
                    patient=record.patient,
                    doctor=record.doctor,
                    appointment_date=record.follow_up_date,
                    defaults={
                        'appointment_time': record.visit_date.time(),
                        'status': 'pending',
                        'notes': f'Follow-up appointment for medical record on {record.visit_date.date()}'
                    }
                )
            messages.success(request, f'Medical record updated for {record.patient.full_name}!')
            return redirect('medical_record_detail', pk=record.pk)
    else:
        form = MedicalRecordForm(instance=record)

    return render(request, 'records/medical_record_form.html', {'form': form, 'title': f'Edit Record for {record.patient.full_name}'})

@login_required
def medical_record_delete(request, pk):
    record = get_object_or_404(MedicalRecord, pk=pk)
    if request.method == 'POST':
        record.delete()
        messages.success(request, f'Medical record deleted for {record.patient.full_name}!')
        return redirect('medical_record_list')

    return render(request, 'records/medical_record_confirm_delete.html', {'record': record})

@login_required
def test_result_create(request, record_pk):
    record = get_object_or_404(MedicalRecord, pk=record_pk)

    if request.method == 'POST':
        form = TestResultForm(request.POST, request.FILES)
        if form.is_valid():
            test_result = form.save(commit=False)
            test_result.medical_record = record
            test_result.save()
            messages.success(request, f'Test result "{test_result.test_name}" added successfully!')
            return redirect('medical_record_detail', pk=record.pk)
    else:
        form = TestResultForm()

    return render(request, 'records/test_result_form.html', {
        'form': form,
        'record': record,
        'title': 'Add Test Result'
    })

@login_required
def test_result_update(request, pk):
    test_result = get_object_or_404(TestResult, pk=pk)
    record = test_result.medical_record

    if request.method == 'POST':
        form = TestResultForm(request.POST, request.FILES, instance=test_result)
        if form.is_valid():
            form.save()
            messages.success(request, f'Test result "{test_result.test_name}" updated successfully!')
            return redirect('medical_record_detail', pk=record.pk)
    else:
        form = TestResultForm(instance=test_result)

    return render(request, 'records/test_result_form.html', {
        'form': form,
        'record': record,
        'title': f'Edit Test Result: {test_result.test_name}'
    })

@login_required
def test_result_delete(request, pk):
    test_result = get_object_or_404(TestResult, pk=pk)
    record = test_result.medical_record

    if request.method == 'POST':
        test_result.delete()
        messages.success(request, f'Test result "{test_result.test_name}" deleted successfully!')
        return redirect('medical_record_detail', pk=record.pk)

    return render(request, 'records/test_result_confirm_delete.html', {'test_result': test_result})


# Allergy Views
@login_required
def allergy_list(request):
    allergies = Allergy.objects.all().order_by('-created_at')
    
    patient_id = request.GET.get('patient')
    if patient_id:
        allergies = allergies.filter(patient_id=patient_id)
    
    paginator = Paginator(allergies, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'records/allergy_list.html', context)

@login_required
def allergy_detail(request, pk):
    allergy = get_object_or_404(Allergy, pk=pk)
    
    context = {
        'allergy': allergy,
    }
    return render(request, 'records/allergy_detail.html', context)

@login_required
def allergy_create(request):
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
        form = AllergyForm(request.POST)
        if form.is_valid():
            allergy = form.save()
            messages.success(request, f'Allergy "{allergy.allergen}" added successfully!')
            return redirect('allergy_list')
    else:
        form = AllergyForm(initial=initial)
    
    return render(request, 'records/allergy_form.html', {'form': form, 'title': 'Add Allergy'})

@login_required
def allergy_update(request, pk):
    allergy = get_object_or_404(Allergy, pk=pk)
    
    if request.method == 'POST':
        form = AllergyForm(request.POST, instance=allergy)
        if form.is_valid():
            allergy = form.save()
            messages.success(request, f'Allergy "{allergy.allergen}" updated successfully!')
            return redirect('allergy_detail', pk=allergy.pk)
    else:
        form = AllergyForm(instance=allergy)
    
    return render(request, 'records/allergy_form.html', {'form': form, 'title': f'Edit Allergy: {allergy.allergen}'})

@login_required
def allergy_delete(request, pk):
    allergy = get_object_or_404(Allergy, pk=pk)
    
    if request.method == 'POST':
        allergy_name = allergy.allergen
        allergy.delete()
        messages.success(request, f'Allergy "{allergy_name}" deleted successfully!')
        return redirect('allergy_list')
    
    return render(request, 'records/allergy_confirm_delete.html', {'allergy': allergy})


# Current Medication Views
@login_required
def current_medication_list(request):
    medications = CurrentMedication.objects.all().order_by('-created_at')
    
    patient_id = request.GET.get('patient')
    if patient_id:
        medications = medications.filter(patient_id=patient_id)
    
    # Filter by active status
    is_active = request.GET.get('is_active')
    if is_active:
        medications = medications.filter(is_active=is_active == 'true')
    
    paginator = Paginator(medications, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'records/current_medication_list.html', context)

@login_required
def current_medication_detail(request, pk):
    medication = get_object_or_404(CurrentMedication, pk=pk)
    
    context = {
        'medication': medication,
    }
    return render(request, 'records/current_medication_detail.html', context)

@login_required
def current_medication_create(request):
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
        form = CurrentMedicationForm(request.POST)
        if form.is_valid():
            medication = form.save()
            messages.success(request, f'Medication "{medication.medication_name}" added successfully!')
            return redirect('current_medication_list')
    else:
        form = CurrentMedicationForm(initial=initial)
    
    return render(request, 'records/current_medication_form.html', {'form': form, 'title': 'Add Medication'})

@login_required
def current_medication_update(request, pk):
    medication = get_object_or_404(CurrentMedication, pk=pk)
    
    if request.method == 'POST':
        form = CurrentMedicationForm(request.POST, instance=medication)
        if form.is_valid():
            medication = form.save()
            messages.success(request, f'Medication "{medication.medication_name}" updated successfully!')
            return redirect('current_medication_detail', pk=medication.pk)
    else:
        form = CurrentMedicationForm(instance=medication)
    
    return render(request, 'records/current_medication_form.html', {'form': form, 'title': f'Edit Medication: {medication.medication_name}'})

@login_required
def current_medication_delete(request, pk):
    medication = get_object_or_404(CurrentMedication, pk=pk)
    
    if request.method == 'POST':
        med_name = medication.medication_name
        medication.delete()
        messages.success(request, f'Medication "{med_name}" deleted successfully!')
        return redirect('current_medication_list')
    
    return render(request, 'records/current_medication_confirm_delete.html', {'medication': medication})
