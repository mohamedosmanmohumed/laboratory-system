from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
import re


def generate_patient_id():
    """Generate unique Patient ID in format PAT-YYYY-NNNN"""
    from django.utils import timezone
    year = timezone.now().year
    prefix = f"PAT-{year}-"
    
    # Get the latest patient ID for this year
    latest_patient = Patient.objects.filter(patient_id__startswith=prefix).order_by('-patient_id').first()
    
    if latest_patient:
        # Extract the numeric part and increment
        match = re.search(r'PAT-\d{4}-(\d+)', latest_patient.patient_id)
        if match:
            last_number = int(match.group(1))
            new_number = last_number + 1
        else:
            new_number = 1
    else:
        new_number = 1
    
    return f"{prefix}{new_number:04d}"


class Patient(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
    ]
    
    patient_id = models.CharField(max_length=20, unique=True, editable=False, default=generate_patient_id)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField(null=True, blank=True)
    specimen_barcode = models.CharField(max_length=100, blank=True, null=True, unique=True, help_text="Specimen Tube / Patient Barcode ID")
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        barcode_str = f" [Barcode: {self.specimen_barcode}]" if self.specimen_barcode else ""
        return f"{self.patient_id} - {self.first_name} {self.last_name}{barcode_str}"
    
    class Meta:
        ordering = ['-created_at']


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    license_number = models.CharField(max_length=50, unique=True)
    specialty = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Dr. {self.name} - {self.specialty}"


class LabTest(models.Model):
    CATEGORY_CHOICES = [
        ('hematology', 'Hematology'),
        ('biochemistry', 'Biochemistry'),
        ('microbiology', 'Microbiology'),
        ('immunology', 'Immunology'),
        ('toxicology', 'Toxicology'),
        ('endocrinology', 'Endocrinology'),
        ('hormonal', 'Hormonal'),
        ('other', 'Other'),
    ]

    SPECIMEN_TYPE_CHOICES = [
        ('blood', 'Blood'),
        ('serum', 'Serum'),
        ('plasma', 'Plasma'),
        ('urine', 'Urine'),
        ('swab', 'Swab'),
        ('tissue', 'Tissue'),
        ('csf', 'Cerebrospinal Fluid (CSF)'),
        ('sputum', 'Sputum'),
        ('stool', 'Stool'),
        ('saliva', 'Saliva'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True, help_text="LOINC code or custom code")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    specimen_type = models.CharField(max_length=100, choices=SPECIMEN_TYPE_CHOICES)
    
    # Panel support
    is_panel = models.BooleanField(default=False, help_text="If true, this is a panel containing sub-tests")
    parent_panel = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='sub_tests', help_text="Parent panel if this is a sub-test")
    
    # Reference range configuration
    normal_range_min = models.FloatField(null=True, blank=True, help_text="Minimum normal value")
    normal_range_max = models.FloatField(null=True, blank=True, help_text="Maximum normal value")
    normal_range_text = models.CharField(max_length=200, blank=True, help_text="Text-based range for non-numeric tests")
    unit = models.CharField(max_length=50, blank=True, help_text="Unit of measurement")
    
    price = models.DecimalField(max_digits=10, decimal_places=2)
    turnaround_time = models.IntegerField(help_text="Turnaround time in hours")
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
    class Meta:
        ordering = ['category', 'name']
    
    def get_reference_range_display(self):
        """Return formatted reference range for display"""
        if self.normal_range_min is not None and self.normal_range_max is not None:
            return f"{self.normal_range_min} - {self.normal_range_max} {self.unit}"
        return self.normal_range_text or "N/A"
    
    def validate_value(self, value):
        """
        Validate a value against reference range and return flag
        Returns: 'normal', 'high', 'low', or None if cannot validate
        """
        if value is None:
            return None
        
        try:
            numeric_value = float(value)
            if self.normal_range_min is not None and self.normal_range_max is not None:
                if numeric_value < self.normal_range_min:
                    return 'low'
                elif numeric_value > self.normal_range_max:
                    return 'high'
                else:
                    return 'normal'
        except (ValueError, TypeError):
            pass
        
        return None


class LabRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sample_collected', 'Sample Collected'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PRIORITY_CHOICES = [
        ('routine', 'Routine'),
        ('urgent', 'Urgent'),
        ('stat', 'STAT'),
    ]
    
    REQUEST_TYPE_CHOICES = [
        ('walk_in', 'Walk-in'),
        ('doctor_ordered', 'Doctor Ordered'),
    ]
    
    request_id = models.CharField(max_length=20, unique=True, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='lab_requests')
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, blank=True, related_name='lab_requests')
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPE_CHOICES, default='walk_in')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='routine')
    clinical_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        if not self.request_id:
            from django.utils import timezone
            year = timezone.now().year
            prefix = f"REQ-{year}-"
            latest = LabRequest.objects.filter(request_id__startswith=prefix).order_by('-request_id').first()
            if latest:
                match = re.search(r'REQ-\d{4}-(\d+)', latest.request_id)
                if match:
                    new_number = int(match.group(1)) + 1
                else:
                    new_number = 1
            else:
                new_number = 1
            self.request_id = f"{prefix}{new_number:04d}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.request_id} - {self.patient}"
    
    class Meta:
        ordering = ['-created_at']


class LabRequestItem(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]
    
    lab_request = models.ForeignKey(LabRequest, on_delete=models.CASCADE, related_name='request_items')
    lab_test = models.ForeignKey(LabTest, on_delete=models.PROTECT, related_name='request_items')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.lab_test.name} - {self.lab_request.request_id}"
    
    class Meta:
        ordering = ['id']


class Specimen(models.Model):
    SPECIMEN_TYPE_CHOICES = [
        ('blood', 'Blood'),
        ('serum', 'Serum'),
        ('plasma', 'Plasma'),
        ('urine', 'Urine'),
        ('swab', 'Swab'),
        ('tissue', 'Tissue'),
        ('csf', 'Cerebrospinal Fluid (CSF)'),
        ('sputum', 'Sputum'),
        ('stool', 'Stool'),
        ('saliva', 'Saliva'),
        ('other', 'Other'),
    ]

    lab_request = models.OneToOneField(LabRequest, on_delete=models.CASCADE, related_name='specimen')
    specimen_type = models.CharField(max_length=100, choices=SPECIMEN_TYPE_CHOICES)
    barcode = models.CharField(max_length=100, unique=True)
    collected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='collected_specimens')
    collected_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Specimen {self.barcode} - {self.lab_request.request_id}"


class LabResult(models.Model):
    FLAG_CHOICES = [
        ('normal', 'Normal'),
        ('high', 'High'),
        ('low', 'Low'),
        ('critical', 'Critical'),
    ]
    
    request_item = models.OneToOneField(LabRequestItem, on_delete=models.CASCADE, related_name='result')
    value = models.CharField(max_length=200)
    unit = models.CharField(max_length=50, blank=True)
    reference_range_used = models.CharField(max_length=200, blank=True, help_text="Snapshot of reference range at result time")
    flag = models.CharField(max_length=20, choices=FLAG_CHOICES, blank=True)
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='performed_results')
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_results')
    result_date = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"Result for {self.request_item.lab_test.name} - {self.flag or 'Pending'}"
    
    class Meta:
        ordering = ['-result_date']
