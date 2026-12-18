from django.urls import path
from . import views

app_name = 'demo'

urlpatterns = [
    # Home
    path('', views.home, name='home'),
    
    # Patient Management
    path('patients/register/', views.register_patient, name='register_patient'),
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/<str:patient_id>/', views.patient_detail, name='patient_detail'),
    
    # Doctor Management
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/create/', views.create_doctor, name='create_doctor'),
    
    # Lab Test Management
    path('lab-tests/', views.lab_test_list, name='lab_test_list'),
    path('lab-tests/create/', views.create_lab_test, name='create_lab_test'),
    path('lab-tests/<int:test_id>/edit/', views.edit_lab_test, name='edit_lab_test'),
    path('lab-tests/<int:test_id>/', views.lab_test_detail, name='lab_test_detail'),
    
    # Lab Request Management
    path('requests/create/', views.create_lab_request, name='create_lab_request'),
    path('requests/patient/<str:patient_id>/', views.create_lab_request, name='create_lab_request_for_patient'),
    path('requests/', views.lab_request_list, name='lab_request_list'),
    path('requests/<str:request_id>/', views.lab_request_detail, name='lab_request_detail'),
    
    # Sample Collection
    path('requests/<str:request_id>/collect/', views.collect_specimen, name='collect_specimen'),
    
    # Result Entry & Print Report
    path('requests/<str:request_id>/start/', views.start_processing, name='start_processing'),
    path('requests/<str:request_id>/enter-results/', views.enter_results, name='enter_results'),
    path('requests/<str:request_id>/print/', views.print_report, name='print_report'),
    
    # Validation API
    path('api/validate/<int:test_id>/<str:value>/', views.validate_result_api, name='validate_result_api'),
]
