from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import models
from django.utils import timezone
from django.http import JsonResponse
from django.db.models import Q
from patients.models import Patient
from .models import Invoice
from .forms import InvoiceForm

@login_required
def invoice_list(request):
    # Check permission - only admin, clinic_manager and staff
    if request.user.role not in ['admin', 'clinic_manager', 'staff']:
        messages.error(request, 'You do not have permission to access invoices.')
        return redirect('dashboard')

    today = timezone.now().date()
    
    # Get all invoices for the list
    invoices = Invoice.objects.all().order_by('-invoice_date', '-created_at')

    # Calculate total amount and count for TODAY only
    today_invoices = Invoice.objects.filter(invoice_date=today)
    total_amount = today_invoices.aggregate(total=models.Sum('amount'))['total'] or 0
    total_count = today_invoices.count()

    # Pagination
    paginator = Paginator(invoices, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'total_amount': total_amount,
        'total_count': total_count,
        'today': today,
    }
    return render(request, 'payments/invoice_list.html', context)

@login_required
def invoice_create(request):
    # Check permission
    if request.user.role not in ['admin', 'clinic_manager', 'staff']:
        messages.error(request, 'You do not have permission to create invoices.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = InvoiceForm(request.POST, user=request.user)
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.created_by = request.user
            invoice.save()
            messages.success(request, f'Invoice of {invoice.amount} for {invoice.patient.full_name} created successfully!')
            return redirect('payment_detail', pk=invoice.pk)
    else:
        form = InvoiceForm(user=request.user)

    return render(request, 'payments/invoice_form.html', {'form': form, 'title': 'إضافة فاتورة جديدة'})

@login_required
def invoice_detail(request, pk):
    # Check permission
    if request.user.role not in ['admin', 'clinic_manager', 'staff']:
        messages.error(request, 'You do not have permission to view invoices.')
        return redirect('dashboard')

    invoice = get_object_or_404(Invoice, pk=pk)

    context = {
        'invoice': invoice,
    }
    return render(request, 'payments/invoice_detail.html', context)

@login_required
def invoice_update(request, pk):
    # Check permission
    if request.user.role not in ['admin', 'clinic_manager', 'staff']:
        messages.error(request, 'You do not have permission to edit invoices.')
        return redirect('dashboard')

    invoice = get_object_or_404(Invoice, pk=pk)

    if request.method == 'POST':
        form = InvoiceForm(request.POST, instance=invoice, user=request.user)
        if form.is_valid():
            invoice = form.save()
            messages.success(request, f'Invoice updated successfully!')
            return redirect('payment_detail', pk=invoice.pk)
    else:
        form = InvoiceForm(instance=invoice, user=request.user)

    return render(request, 'payments/invoice_form.html', {'form': form, 'title': f'تعديل فاتورة - {invoice.patient.full_name}'})

@login_required
def invoice_delete(request, pk):
    # Check permission
    if request.user.role not in ['admin', 'clinic_manager', 'staff']:
        messages.error(request, 'You do not have permission to delete invoices.')
        return redirect('dashboard')

    invoice = get_object_or_404(Invoice, pk=pk)

    if request.method == 'POST':
        invoice.delete()
        messages.success(request, f'Invoice deleted successfully!')
        return redirect('payment_list')

    return render(request, 'payments/invoice_confirm_delete.html', {'invoice': invoice})

@login_required
def patient_search(request):
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse([], safe=False)

    patients = Patient.objects.filter(
        Q(first_name__icontains=query) |
        Q(last_name__icontains=query) |
        Q(file_number__icontains=query) |
        Q(phone__icontains=query)
    )[:10]  # Limit to 10 results

    results = []
    for patient in patients:
        results.append({
            'id': patient.id,
            'file_number': patient.file_number,
            'full_name': patient.full_name,
            'phone': patient.phone,
            'assigned_doctor': patient.assigned_doctor.id if patient.assigned_doctor else None,
        })

    return JsonResponse(results, safe=False)
