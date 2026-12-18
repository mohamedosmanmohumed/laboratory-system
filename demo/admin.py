from django.contrib import admin
from .models import Patient, Doctor, LabTest, LabRequest, LabRequestItem, Specimen, LabResult


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('patient_id', 'first_name', 'last_name', 'gender', 'phone', 'created_at')
    search_fields = ('patient_id', 'first_name', 'last_name', 'phone')
    list_filter = ('gender', 'created_at')
    readonly_fields = ('patient_id', 'created_at', 'updated_at')


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'license_number', 'specialty', 'phone', 'created_at')
    search_fields = ('name', 'license_number', 'specialty')
    list_filter = ('specialty',)


class LabRequestItemInline(admin.TabularInline):
    model = LabRequestItem
    extra = 0
    readonly_fields = ('created_at',)


@admin.register(LabRequest)
class LabRequestAdmin(admin.ModelAdmin):
    list_display = ('request_id', 'patient', 'doctor', 'request_type', 'status', 'priority', 'created_at')
    search_fields = ('request_id', 'patient__first_name', 'patient__last_name', 'patient__patient_id')
    list_filter = ('status', 'priority', 'request_type', 'created_at')
    date_hierarchy = 'created_at'
    inlines = [LabRequestItemInline]
    readonly_fields = ('request_id', 'created_at', 'updated_at')


class LabTestSubTestInline(admin.TabularInline):
    model = LabTest
    fk_name = 'parent_panel'
    extra = 0
    fields = ('name', 'code', 'normal_range_min', 'normal_range_max', 'unit', 'price')


@admin.register(LabTest)
class LabTestAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'category', 'is_panel', 'specimen_type', 'price', 'turnaround_time', 'is_active')
    search_fields = ('name', 'code')
    list_filter = ('category', 'is_panel', 'specimen_type', 'is_active')
    inlines = [LabTestSubTestInline]
    readonly_fields = ('created_at', 'updated_at')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('parent_panel')


@admin.register(LabRequestItem)
class LabRequestItemAdmin(admin.ModelAdmin):
    list_display = ('lab_request', 'lab_test', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('lab_test__name', 'lab_request__request_id')


@admin.register(Specimen)
class SpecimenAdmin(admin.ModelAdmin):
    list_display = ('barcode', 'lab_request', 'specimen_type', 'collected_by', 'collected_at')
    search_fields = ('barcode', 'lab_request__request_id')
    list_filter = ('specimen_type', 'collected_at')


@admin.register(LabResult)
class LabResultAdmin(admin.ModelAdmin):
    list_display = ('request_item', 'value', 'unit', 'flag', 'performed_by', 'verified_by', 'result_date')
    list_filter = ('flag', 'result_date')
    search_fields = ('request_item__lab_test__name', 'value')
    readonly_fields = ('result_date',)
