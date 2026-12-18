from django.core.management.base import BaseCommand
from demo.models import Patient, Doctor, LabTest, LabRequest, LabRequestItem, Specimen, LabResult
from django.utils import timezone
import datetime

class Command(BaseCommand):
    help = 'Seeds database with initial clinic lab catalog, master panels, sub-tests, reference ranges, and doctors.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Starting laboratory data seeding...'))

        # 1. Seed Doctors
        doc1, _ = Doctor.objects.get_or_create(
            license_number='MD-99201',
            defaults={
                'name': 'Sarah Jenkins',
                'specialty': 'Internal Medicine',
                'phone': '+1 (555) 234-5678'
            }
        )
        doc2, _ = Doctor.objects.get_or_create(
            license_number='MD-44829',
            defaults={
                'name': 'Robert Chen',
                'specialty': 'Cardiology',
                'phone': '+1 (555) 876-5432'
            }
        )

        # 2. Seed Master Panels & Sub-tests
        
        # Panel A: RFT (Renal Function Test)
        rft_panel, _ = LabTest.objects.get_or_create(
            code='PANEL-RFT',
            defaults={
                'name': 'Renal Function Test (RFT)',
                'category': 'biochemistry',
                'specimen_type': 'Venous Blood (SST Red Top)',
                'is_panel': True,
                'price': 65.00,
                'turnaround_time': 4,
                'description': 'Comprehensive evaluation of kidney function and serum electrolytes.'
            }
        )

        sub_rft = [
            ('RFT-CREAT', 'Serum Creatinine', 0.6, 1.2, 'mg/dL'),
            ('RFT-UREA', 'Blood Urea Nitrogen (BUN)', 7.0, 20.0, 'mg/dL'),
            ('RFT-URIC', 'Uric Acid', 3.5, 7.2, 'mg/dL'),
            ('RFT-SOD', 'Serum Sodium (Na+)', 135.0, 145.0, 'mmol/L'),
            ('RFT-POT', 'Serum Potassium (K+)', 3.5, 5.1, 'mmol/L'),
        ]

        for code, name, min_val, max_val, unit in sub_rft:
            LabTest.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'category': 'biochemistry',
                    'specimen_type': 'Venous Blood (SST Red Top)',
                    'is_panel': False,
                    'parent_panel': rft_panel,
                    'normal_range_min': min_val,
                    'normal_range_max': max_val,
                    'unit': unit,
                    'price': 15.00,
                    'turnaround_time': 4,
                }
            )

        # Panel B: LFT (Liver Function Test)
        lft_panel, _ = LabTest.objects.get_or_create(
            code='PANEL-LFT',
            defaults={
                'name': 'Liver Function Test (LFT)',
                'category': 'biochemistry',
                'specimen_type': 'Venous Blood (SST Red Top)',
                'is_panel': True,
                'price': 75.00,
                'turnaround_time': 6,
                'description': 'Evaluation of liver enzymes, proteins, and bilirubin levels.'
            }
        )

        sub_lft = [
            ('LFT-ALT', 'Alanine Aminotransferase (ALT/SGPT)', 7.0, 56.0, 'U/L'),
            ('LFT-AST', 'Aspartate Aminotransferase (AST/SGOT)', 10.0, 40.0, 'U/L'),
            ('LFT-ALP', 'Alkaline Phosphatase (ALP)', 44.0, 147.0, 'U/L'),
            ('LFT-TBIL', 'Total Bilirubin', 0.2, 1.2, 'mg/dL'),
            ('LFT-ALB', 'Serum Albumin', 3.4, 5.4, 'g/dL'),
        ]

        for code, name, min_val, max_val, unit in sub_lft:
            LabTest.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'category': 'biochemistry',
                    'specimen_type': 'Venous Blood (SST Red Top)',
                    'is_panel': False,
                    'parent_panel': lft_panel,
                    'normal_range_min': min_val,
                    'normal_range_max': max_val,
                    'unit': unit,
                    'price': 18.00,
                    'turnaround_time': 6,
                }
            )

        # Panel C: CBC (Complete Blood Count)
        cbc_panel, _ = LabTest.objects.get_or_create(
            code='PANEL-CBC',
            defaults={
                'name': 'Complete Blood Count (CBC)',
                'category': 'hematology',
                'specimen_type': 'Whole Blood (EDTA Purple Top)',
                'is_panel': True,
                'price': 45.00,
                'turnaround_time': 2,
                'description': 'Full hematological analysis of red cells, white cells, and platelets.'
            }
        )

        sub_cbc = [
            ('CBC-HGB', 'Hemoglobin', 12.0, 17.5, 'g/dL'),
            ('CBC-WBC', 'White Blood Cell Count (WBC)', 4.5, 11.0, '10^3/uL'),
            ('CBC-RBC', 'Red Blood Cell Count (RBC)', 4.2, 5.9, '10^6/uL'),
            ('CBC-PLT', 'Platelet Count', 150.0, 450.0, '10^3/uL'),
        ]

        for code, name, min_val, max_val, unit in sub_cbc:
            LabTest.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'category': 'hematology',
                    'specimen_type': 'Whole Blood (EDTA Purple Top)',
                    'is_panel': False,
                    'parent_panel': cbc_panel,
                    'normal_range_min': min_val,
                    'normal_range_max': max_val,
                    'unit': unit,
                    'price': 12.00,
                    'turnaround_time': 2,
                }
            )

        # Standalone Test: Fasting Blood Glucose
        LabTest.objects.get_or_create(
            code='GLU-FAST',
            defaults={
                'name': 'Fasting Blood Glucose',
                'category': 'endocrinology',
                'specimen_type': 'Fluoride Oxalate (Grey Top)',
                'is_panel': False,
                'normal_range_min': 70.0,
                'normal_range_max': 99.0,
                'unit': 'mg/dL',
                'price': 20.00,
                'turnaround_time': 2,
            }
        )

        # Standalone Test: HbA1c
        LabTest.objects.get_or_create(
            code='GLU-HBA1C',
            defaults={
                'name': 'Glycated Hemoglobin (HbA1c)',
                'category': 'endocrinology',
                'specimen_type': 'Whole Blood (EDTA Purple Top)',
                'is_panel': False,
                'normal_range_min': 4.0,
                'normal_range_max': 5.6,
                'unit': '%',
                'price': 35.00,
                'turnaround_time': 3,
            }
        )

        # 3. Seed Sample Patient
        if not Patient.objects.exists():
            Patient.objects.create(
                first_name='Eleanor',
                last_name='Vance',
                specimen_barcode='SMP-90123456',
                gender='F',
                phone='+1 (555) 901-2345',
                email='eleanor.vance@example.com',
                address='742 Evergreen Terrace, Springfield'
            )

        self.stdout.write(self.style.SUCCESS('Successfully seeded laboratory catalog, panels, and doctors!'))
