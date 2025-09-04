from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='index'),  
    
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    path('citizen/home/', views.citizen_home, name='citizen_home'),
    path('employee/home/', views.employee_home, name='employee_home'),
    path('monitor/home/', views.monitor_home, name='monitor_home'),

    path('profile/', views.profile_view, name='profile'),

    path('citizen/household/', views.citizen_household, name='citizen_household'),
    path('citizen/know-your-panchayat/', views.know_your_panchayat, name='know_your_panchayat'),
    path('citizen/vaccinations/', views.citizen_vaccinations, name='citizen_vaccinations'),
    path('citizen/welfare-schemes/', views.citizen_welfare_schemes, name='citizen_welfare_schemes'),
    path('citizen/scheme-enrollments/', views.citizen_scheme_enrollments, name='citizen_scheme_enrollments'),
    path('citizen/certificates/', views.citizen_certificates, name='citizen_certificates'),
    path('citizen/taxes/', views.citizen_taxes, name='citizen_taxes'),
    path('citizen/land-records/', views.citizen_land_records, name='citizen_land_records'),
    path('citizen/agricultural-data/', views.citizen_agricultural_data, name='citizen_agricultural_data'),
    
    path('assets/', views.assets_modify, name='assets_modify'),
    path('assets/create/', views.asset_create, name='asset_create'),
    path('assets/update/<int:asset_id>/', views.asset_update, name='asset_update'),
    path('assets/delete/<int:asset_id>/', views.asset_delete, name='asset_delete'),

    path('welfare-schemes/', views.welfare_schemes_modify, name='welfare_schemes_modify'),
    path('welfare-schemes/update/<int:scheme_id>/', views.welfare_scheme_update, name='welfare_scheme_update'),
    path('welfare-schemes/delete/<int:scheme_id>/', views.welfare_scheme_delete, name='welfare_scheme_delete'),
    path('welfare-schemes/create/', views.welfare_scheme_create, name='welfare_scheme_create'),
    
    path('citizens/', views.citizens_modify, name='citizens_modify'),
    path('citizens/create/', views.citizen_create, name='citizen_create'),
    path('citizens/update/<int:citizen_id>/', views.citizen_update, name='citizen_update'),
    path('citizens/delete/<int:citizen_id>/', views.citizen_delete, name='citizen_delete'),

    path('land-record/', views.land_record_modify, name='land_records_modify'),
    path('land-record/create/', views.land_record_create, name='land-record-create'),
    path('land-record/update/<int:land_id>/', views.land_record_update, name='land-record-update'),
    path('land-record/delete/<int:land_id>/', views.land_record_delete, name='land-record-delete'),

    path('scheme-enrollment/', views.scheme_enrollment_modify, name='scheme_enrollment_modify'),
    path('scheme-enrollment/create/', views.scheme_enrollment_create, name='scheme_enrollment_create'),
    path('scheme-enrollment/update/<int:enrollment_id>/', views.scheme_enrollment_update, name='scheme_enrollment_update'),
    path('scheme-enrollment/delete/<int:enrollment_id>/', views.scheme_enrollment_delete, name='scheme_enrollment_delete'),

    path('household/', views.household_modify, name='household_modify'),
    path('household/create/', views.household_create, name='household_create'),
    path('household/update/<int:household_id>/', views.household_update, name='household_update'),
    path('household/delete/<int:household_id>/', views.household_delete, name='household_delete'),

    path('agriculture-data/', views.agriculture_data_modify, name='agriculture_data_modify'),
    path('agriculture-data/create/', views.agriculture_data_create, name='agriculture_data_create'),
    path('agriculture-data/update/<int:agriculture_id>/', views.agriculture_data_update, name='agriculture_data_update'),
    path('agriculture-data/delete/<int:agriculture_id>/', views.agriculture_data_delete, name='agriculture_data_delete'),

    path('census-data/', views.census_data_modify, name='census_data_modify'),
    path('census-data/create/', views.census_data_create, name='census_data_create'),
    path('census-data/update/<int:census_id>/', views.census_data_update, name='census_data_update'),
    path('census-data/delete/<int:census_id>/', views.census_data_delete, name='census_data_delete'),

    path('expenditure/', views.expenditure_modify, name='expenditure_modify'),
    path('expenditure/create/', views.expenditure_create, name='expenditure_create'),
    path('expenditure/update/<int:expenditure_id>/', views.expenditure_update, name='expenditure_update'),
    path('expenditure/delete/<int:expenditure_id>/', views.expenditure_delete, name='expenditure_delete'),

    path('income/', views.income_modify, name='income_modify'),
    path('income/create/', views.income_create, name='income_create'),
    path('income/update/<int:income_id>/', views.income_update, name='income_update'),
    path('income/delete/<int:income_id>/', views.income_delete, name='income_delete'),

    path('vaccination/', views.vaccination_modify, name='vaccination_modify'),
    path('vaccination/create/', views.vaccination_create, name='vaccination_create'),
    path('vaccination/update/<int:vaccination_id>/', views.vaccination_update, name='vaccination_update'),
    path('vaccination/delete/<int:vaccination_id>/', views.vaccination_delete, name='vaccination_delete'),

    path('environmental-data/', views.environmental_data_modify, name='environmental_data_modify'),
    path('environmental-data/create/', views.environmental_data_create, name='environmental_data_create'),
    path('environmental-data/update/<int:environmental_data_id>/', views.environmental_data_update, name='environmental_data_update'),
    path('environmental-data/delete/<int:environmental_data_id>/', views.environmental_data_delete, name='environmental_data_delete'),
    
    path('tax/', views.tax_modify, name='tax_modify'),
    path('tax/create/', views.tax_create, name='tax_create'),
    path('tax/update/<int:tax_id>/', views.tax_update, name='tax_update'),
    path('tax/delete/<int:tax_id>/', views.tax_delete, name='tax_delete'),
    
    path('monitor/generate-reports/', views.monitor_generate_reports, name='monitor_generate_reports'),
    path('monitor/report-success/', views.report_success, name='report_success'),
    path('monitor/download-report/<str:report_type>/<int:year>/', views.download_report, name='download_report'),

    path('monitor/overall-statistics/', views.monitor_overall_statistics, name='monitor_overall_statistics'),
]