from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q
from django.contrib import messages
from .models import Patient, Doctor, LabTest, LabRequest, LabRequestItem, Specimen, LabResult
from .forms import PatientRegistrationForm, DoctorForm, LabTestForm, LabRequestForm, SpecimenForm, LabResultForm


def home(request):
    """Home page with navigation and laboratory statistics"""
    from django.utils import timezone
    from datetime import timedelta

    # Get date filters
    date_filter = request.GET.get('date_filter', '7')  # default: last 7 days
    try:
        days = int(date_filter)
    except ValueError:
        days = 7

    date_since = timezone.now() - timedelta(days=days)

    context = {
        'total_patients': Patient.objects.count(),
        'pending_requests': LabRequest.objects.filter(status='pending').count(),
        'collected_requests': LabRequest.objects.filter(status='sample_collected').count(),
        'in_progress_requests': LabRequest.objects.filter(status='in_progress').count(),
        'completed_requests': LabRequest.objects.filter(status='completed').count(),
        'total_tests': LabTest.objects.filter(is_active=True).count(),
        'recent_requests': LabRequest.objects.select_related('patient', 'doctor').filter(created_at__gte=date_since).order_by('-created_at')[:8],
        'date_filter': date_filter,
    }
    return render(request, 'demo/home.html', context)


# ========== PATIENT REGISTRATION ==========
def register_patient(request):
    """Register a new patient with auto-generated ID"""
    if request.method == 'POST':
        form = PatientRegistrationForm(request.POST)
        if form.is_valid():
            patient = form.save()
            messages.success(request, f'Patient registered successfully. ID: {patient.patient_id}')
            return redirect('demo:patient_detail', patient_id=patient.patient_id)
    else:
        form = PatientRegistrationForm()
    
    return render(request, 'demo/register_patient.html', {'form': form})


def patient_list(request):
    """List all patients with filtering"""
    patients = Patient.objects.all()
    search = request.GET.get('search')
    gender = request.GET.get('gender')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    if search:
        patients = patients.filter(
            Q(patient_id__icontains=search) |
            Q(specimen_barcode__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(phone__icontains=search)
        )

    if gender:
        patients = patients.filter(gender=gender)

    if date_from:
        patients = patients.filter(created_at__gte=date_from)

    if date_to:
        patients = patients.filter(created_at__lte=date_to)

    return render(request, 'demo/patient_list.html', {
        'patients': patients,
        'search': search,
        'gender': gender,
        'date_from': date_from,
        'date_to': date_to,
    })


def patient_detail(request, patient_id):
    """View patient details"""
    patient = get_object_or_404(Patient, patient_id=patient_id)
    lab_requests = patient.lab_requests.all()
    return render(request, 'demo/patient_detail.html', {'patient': patient, 'lab_requests': lab_requests})


# ========== LAB TEST MANAGEMENT ==========
def lab_test_list(request):
    """List all lab tests with filtering"""
    # Fix any tests accidentally saved as inactive
    LabTest.objects.filter(is_active=False).update(is_active=True)
    
    tests = LabTest.objects.all().select_related('parent_panel')
    category = request.GET.get('category')
    show_panels = request.GET.get('panels') == 'true'
    
    if category:
        tests = tests.filter(category=category)
    if show_panels:
        tests = tests.filter(is_panel=True)
    
    categories = LabTest.CATEGORY_CHOICES
    return render(request, 'demo/lab_test_list.html', {
        'tests': tests,
        'categories': categories,
        'category': category,
        'show_panels': show_panels,
    })


def create_lab_test(request):
    """Create a new lab test or panel package"""
    if request.method == 'POST':
        form = LabTestForm(request.POST)
        if form.is_valid():
            lab_test = form.save(commit=False)
            lab_test.is_active = True  # always active when saved from UI
            lab_test.save()
            
            # Handle panel sub-tests assignment if it's a panel
            if lab_test.is_panel:
                sub_test_ids = request.POST.getlist('sub_test_ids')
                LabTest.objects.filter(parent_panel=lab_test).update(parent_panel=None)
                if sub_test_ids:
                    LabTest.objects.filter(id__in=sub_test_ids).update(parent_panel=lab_test, is_active=True)

            messages.success(request, f'Lab test "{lab_test.name}" created successfully.')
            return redirect('demo:lab_test_list')
        else:
            messages.error(request, 'Please correct the errors in the form below.')
    else:
        form = LabTestForm()
    
    available_sub_tests = LabTest.objects.filter(is_panel=False)
    return render(request, 'demo/create_lab_test.html', {
        'form': form,
        'available_sub_tests': available_sub_tests
    })


def edit_lab_test(request, test_id):
    """Edit an existing lab test or panel package"""
    test = get_object_or_404(LabTest, id=test_id)
    
    if request.method == 'POST':
        form = LabTestForm(request.POST, instance=test)
        if form.is_valid():
            lab_test = form.save(commit=False)
            lab_test.is_active = True  # always active when saved from UI
            lab_test.save()
            
            # Handle panel sub-tests assignment if it's a panel
            if lab_test.is_panel:
                sub_test_ids = request.POST.getlist('sub_test_ids')
                # Reset old sub-tests
                LabTest.objects.filter(parent_panel=lab_test).update(parent_panel=None)
                # Set new sub-tests
                if sub_test_ids:
                    LabTest.objects.filter(id__in=sub_test_ids).update(parent_panel=lab_test, is_active=True)
                    
            messages.success(request, f'Lab test "{lab_test.name}" updated successfully.')
            return redirect('demo:lab_test_list')
        else:
            messages.error(request, 'Please correct the errors in the form below.')
    else:
        form = LabTestForm(instance=test)
    
    available_sub_tests = LabTest.objects.filter(is_panel=False).exclude(id=test.id)
    current_sub_test_ids = list(test.sub_tests.values_list('id', flat=True)) if test.is_panel else []

    return render(request, 'demo/edit_lab_test.html', {
        'form': form, 
        'test': test,
        'available_sub_tests': available_sub_tests,
        'current_sub_test_ids': current_sub_test_ids,
    })


def lab_test_detail(request, test_id):
    """View lab test details including sub-tests if it's a panel"""
    test = get_object_or_404(LabTest, id=test_id)
    sub_tests = test.sub_tests.all() if test.is_panel else []
    return render(request, 'demo/lab_test_detail.html', {'test': test, 'sub_tests': sub_tests})


# ========== LAB REQUEST MANAGEMENT ==========
def create_lab_request(request, patient_id=None):
    """Create a new lab request (walk-in or doctor-ordered)"""
    # Reactivate any tests that were inadvertently saved as inactive
    LabTest.objects.filter(is_active=False).update(is_active=True)

    if patient_id:
        patient = get_object_or_404(Patient, patient_id=patient_id)
    else:
        patient = None
    
    if request.method == 'POST':
        form = LabRequestForm(request.POST)
        test_ids = request.POST.getlist('test_ids')
        
        if form.is_valid() and test_ids:
            # If patient not selected, get from form
            if not patient:
                patient_id_post = request.POST.get('patient')
                if patient_id_post:
                    patient = get_object_or_404(Patient, id=patient_id_post)
            
            if patient:
                lab_request = form.save(commit=False)
                lab_request.patient = patient
                lab_request.save()
                
                # Add selected tests and sub-tests
                selected_test_objs = LabTest.objects.filter(id__in=test_ids)
                items_to_add = set()

                for test in selected_test_objs:
                    if test.is_panel:
                        sub_tests = test.sub_tests.filter(is_active=True)
                        explicit_subs = [s for s in sub_tests if str(s.id) in test_ids]
                        if explicit_subs:
                            # User picked specific sub-tests in this panel
                            items_to_add.update(explicit_subs)
                        else:
                            # User selected whole panel
                            if sub_tests.exists():
                                items_to_add.update(sub_tests)
                            else:
                                items_to_add.add(test)
                    else:
                        items_to_add.add(test)

                for test_item in items_to_add:
                    LabRequestItem.objects.get_or_create(
                        lab_request=lab_request,
                        lab_test=test_item
                    )
                
                messages.success(request, f'Lab request created: {lab_request.request_id}')
                return redirect('demo:lab_request_detail', request_id=lab_request.request_id)
    else:
        form = LabRequestForm()
    
    panels = LabTest.objects.filter(is_panel=True).prefetch_related('sub_tests')
    standalone_tests = LabTest.objects.filter(is_panel=False, parent_panel__isnull=True)
    patients = Patient.objects.all() if not patient else None
    doctors = Doctor.objects.all()
    
    return render(request, 'demo/create_lab_request.html', {
        'form': form,
        'panels': panels,
        'standalone_tests': standalone_tests,
        'patient': patient,
        'patients': patients,
        'doctors': doctors,
    })


def lab_request_list(request):
    """List all lab requests with filtering"""
    from django.utils import timezone
    from datetime import timedelta

    status = request.GET.get('status', 'pending')
    priority = request.GET.get('priority')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    doctor_id = request.GET.get('doctor')
    search = request.GET.get('search')

    requests = LabRequest.objects.filter(status=status).select_related('patient', 'doctor')

    if priority:
        requests = requests.filter(priority=priority)

    if date_from:
        requests = requests.filter(created_at__gte=date_from)

    if date_to:
        requests = requests.filter(created_at__lte=date_to)

    if doctor_id:
        requests = requests.filter(doctor_id=doctor_id)

    if search:
        requests = requests.filter(
            Q(request_id__icontains=search) |
            Q(patient__patient_id__icontains=search) |
            Q(patient__first_name__icontains=search) |
            Q(patient__last_name__icontains=search) |
            Q(patient__phone__icontains=search) |
            Q(patient__specimen_barcode__icontains=search)
        )

    # Sort by priority
    priority_order = {'stat': 0, 'urgent': 1, 'routine': 2}
    requests = sorted(requests, key=lambda x: priority_order.get(x.priority, 3))

    doctors = Doctor.objects.all()

    return render(request, 'demo/lab_request_list.html', {
        'requests': requests,
        'status': status,
        'priority': priority,
        'date_from': date_from,
        'date_to': date_to,
        'doctor_id': doctor_id,
        'doctors': doctors,
        'search': search,
    })


def lab_request_detail(request, request_id):
    """View lab request details"""
    lab_request = get_object_or_404(LabRequest, request_id=request_id)
    return render(request, 'demo/lab_request_detail.html', {'lab_request': lab_request})


# ========== SAMPLE COLLECTION ==========
def collect_specimen(request, request_id):
    """Record specimen collection for a lab request"""
    lab_request = get_object_or_404(LabRequest, request_id=request_id)
    
    if request.method == 'POST':
        form = SpecimenForm(request.POST)
        if form.is_valid():
            specimen = form.save(commit=False)
            specimen.lab_request = lab_request
            specimen.collected_by = request.user if request.user.is_authenticated else None
            specimen.save()
            
            # Sync patient's specimen_barcode if not set
            patient = lab_request.patient
            if not patient.specimen_barcode:
                patient.specimen_barcode = specimen.barcode
                patient.save(update_fields=['specimen_barcode'])
            
            lab_request.status = 'sample_collected'
            lab_request.save()
            
            messages.success(request, f'Specimen {specimen.barcode} collected successfully.')
            return redirect('demo:lab_request_list')
    else:
        initial = {}
        if lab_request.patient.specimen_barcode:
            initial['barcode'] = lab_request.patient.specimen_barcode
        form = SpecimenForm(initial=initial)
    
    return render(request, 'demo/collect_specimen.html', {'form': form, 'lab_request': lab_request})


# ========== RESULT ENTRY WITH VALIDATION ==========
def start_processing(request, request_id):
    """Start processing a lab request"""
    lab_request = get_object_or_404(LabRequest, request_id=request_id)
    
    if lab_request.status == 'sample_collected':
        lab_request.status = 'in_progress'
        lab_request.save()
        lab_request.request_items.update(status='in_progress')
        messages.success(request, f'Processing started for {lab_request.request_id}')
    
    return redirect('demo:lab_request_detail', request_id=request_id)


def enter_results(request, request_id):
    """Enter results for a lab request with dynamic form generation and validation"""
    lab_request = get_object_or_404(LabRequest, request_id=request_id)
    items = lab_request.request_items.filter(status__in=['pending', 'in_progress'])
    
    if request.method == 'POST':
        results_data = []
        all_valid = True
        
        for item in items:
            value = request.POST.get(f'value_{item.id}')
            if value:
                # Auto-validate against reference range
                flag = item.lab_test.validate_value(value)
                
                result = LabResult(
                    request_item=item,
                    value=value,
                    unit=item.lab_test.unit,
                    reference_range_used=item.lab_test.get_reference_range_display(),
                    flag=flag or 'normal',
                    performed_by=request.user if request.user.is_authenticated else None
                )
                results_data.append(result)
                
                # Update item status
                item.status = 'completed'
                item.save()
        
        if results_data:
            LabResult.objects.bulk_create(results_data)
            messages.success(request, f'{len(results_data)} results saved with automatic validation.')
            
            # Check if all items are completed
            remaining = lab_request.request_items.filter(status__in=['pending', 'in_progress']).count()
            if remaining == 0:
                lab_request.status = 'completed'
                lab_request.save()
                messages.info(request, f'Lab request {lab_request.request_id} marked as completed.')
            
            return redirect('demo:lab_request_detail', request_id=request_id)
    
    return render(request, 'demo/enter_results.html', {
        'lab_request': lab_request,
        'items': items,
    })


def validate_result_api(request, test_id, value):
    """API endpoint to validate a value against reference range"""
    test = get_object_or_404(LabTest, id=test_id)
    flag = test.validate_value(value)
    return JsonResponse({
        'flag': flag,
        'reference_range': test.get_reference_range_display(),
        'unit': test.unit,
    })


# ========== DOCTOR MANAGEMENT ==========
def doctor_list(request):
    """List all doctors"""
    doctors = Doctor.objects.all()
    return render(request, 'demo/doctor_list.html', {'doctors': doctors})


def create_doctor(request):
    """Create a new doctor"""
    if request.method == 'POST':
        form = DoctorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Doctor created successfully.')
            return redirect('demo:doctor_list')
    else:
        form = DoctorForm()
    
    return render(request, 'demo/create_doctor.html', {'form': form})


def print_report(request, request_id):
    """Printable lab diagnostic report view (PDF ready)"""
    lab_request = get_object_or_404(LabRequest, request_id=request_id)
    return render(request, 'demo/print_report.html', {'lab_request': lab_request})

