from django import forms
from .models import Patient, Doctor, LabTest, LabRequest, LabRequestItem, Specimen, LabResult


class PatientRegistrationForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['first_name', 'last_name', 'specimen_barcode', 'gender', 'phone', 'email', 'address']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'specimen_barcode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter or scan specimen tube barcode (e.g. SMP-10293847)'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'license_number', 'specialty', 'phone']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'license_number': forms.TextInput(attrs={'class': 'form-control'}),
            'specialty': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }


class LabTestForm(forms.ModelForm):
    class Meta:
        model = LabTest
        fields = ['name', 'code', 'category', 'specimen_type', 'is_panel', 'parent_panel',
                  'normal_range_min', 'normal_range_max', 'normal_range_text', 'unit',
                  'price', 'turnaround_time', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'specimen_type': forms.Select(attrs={'class': 'form-select'}),
            'is_panel': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'parent_panel': forms.Select(attrs={'class': 'form-select'}),
            'normal_range_min': forms.NumberInput(attrs={'class': 'form-control'}),
            'normal_range_max': forms.NumberInput(attrs={'class': 'form-control'}),
            'normal_range_text': forms.TextInput(attrs={'class': 'form-control'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'turnaround_time': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class LabRequestForm(forms.ModelForm):
    class Meta:
        model = LabRequest
        fields = ['doctor', 'request_type', 'priority', 'clinical_notes']
        widgets = {
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'request_type': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
            'clinical_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class SpecimenForm(forms.ModelForm):
    class Meta:
        model = Specimen
        fields = ['specimen_type', 'barcode', 'collected_at', 'notes']
        widgets = {
            'specimen_type': forms.Select(attrs={'class': 'form-select'}),
            'barcode': forms.TextInput(attrs={'class': 'form-control'}),
            'collected_at': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class LabResultForm(forms.ModelForm):
    class Meta:
        model = LabResult
        fields = ['value', 'unit', 'reference_range_used', 'flag', 'notes']
        widgets = {
            'value': forms.TextInput(attrs={'class': 'form-control'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'reference_range_used': forms.TextInput(attrs={'class': 'form-control'}),
            'flag': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
