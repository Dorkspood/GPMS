from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegistrationForm, LoginForm, AssetForm, WelfareSchemeForm, CitizenForm, LandRecordForm, SchemeEnrollmentForm, HouseholdForm
from .forms import AgricultureDataForm, CensusDataForm, VaccinationForm, TaxForm, IncomeForm, ExpenditureForm, EnvironmentalDataForm
from .models import UserRegister, Citizen, Employee, Monitor, Household, Asset, WelfareScheme, LandRecord, SchemeEnrollment
from .models import Vaccination, Agriculture_Data, CensusData, Expenditure, Income, Tax, EnvironmentalData
from .forms import RegistrationForm, LoginForm, AssetForm, WelfareSchemeForm, CitizenForm, LandRecordForm
from .models import User, UserRegister, Citizen, Employee, Monitor, Household, Asset, WelfareScheme, LandRecord, Agriculture_Data
from .models import Vaccination, SchemeEnrollment
from io import BytesIO
from reportlab.pdfgen import canvas 
from django.http import FileResponse, HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime
from django.db.models import Count, Prefetch, Q
from django.db.models.functions import ExtractMonth
from datetime import datetime, timedelta

def register_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            
            # Create the user
            user = form.save(commit=False)
            user.user_id = form.cleaned_data['user_id']
            user.role = form.cleaned_data['role']
            user.save()
            
            # No need to create profile records as they already exist
            
            messages.success(request, "Registration successful. Please log in.")
            return redirect('login')
    else:
        form = RegistrationForm()
    
    return render(request, 'login_register/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                
                # Redirect based on role
                if user.role == 'citizen':
                    return redirect('citizen_home')
                elif user.role == 'employee':
                    return redirect('employee_home')
                elif user.role == 'monitor':
                    return redirect('monitor_home')
            else:
                messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()
    
    return render(request, 'login_register/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')

@login_required
def home_view(request):
    if request.user.is_superuser:
        return redirect('admin:index')
    elif request.user.role == 'citizen':
        return redirect('citizen_home')
    elif request.user.role == 'employee':
        return redirect('employee_home')
    elif request.user.role == 'monitor':
        return redirect('monitor_home')
    else:
        return redirect('login')

@login_required
def citizen_home(request):
    if request.user.role != 'citizen':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    return render(request, 'citizen_home/citizen_home.html')

@login_required
def citizen_household(request):
    if request.user.role != 'citizen':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    citizen = Citizen.objects.get(citizen_id=request.user.user_id)
    household = citizen.household
    household_members = Citizen.objects.filter(household=household)
    
    context = {
        'citizen': citizen,
        'household': household,
        'household_members': household_members,
    }
    
    return render(request, 'citizen_home/citizen_household.html', context)

@login_required
def know_your_panchayat(request):
    if request.user.role != 'citizen':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    panchayat_members = Employee.objects.all()
    return render(request, 'citizen_home/know_your_panchayat.html', {'panchayat_members': panchayat_members})

@login_required
def citizen_vaccinations(request):
    if request.user.role != 'citizen':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    citizen = Citizen.objects.get(citizen_id=request.user.user_id)
    vaccinations = Vaccination.objects.filter(citizen=citizen).order_by('-date_administered')
    return render(request, 'citizen_home/citizen_vaccinations.html', {'vaccinations': vaccinations})

@login_required
def citizen_welfare_schemes(request):
    if request.user.role != 'citizen':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    welfare_schemes = WelfareScheme.objects.all().order_by('name')
    return render(request, 'citizen_home/citizen_welfare_schemes.html', {'welfare_schemes': welfare_schemes})

@login_required
def citizen_scheme_enrollments(request):
    if request.user.role != 'citizen':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    citizen = Citizen.objects.get(citizen_id=request.user.user_id)
    enrollments = SchemeEnrollment.objects.filter(citizen=citizen).select_related('scheme').order_by('-enrollment_date')
    return render(request, 'citizen_home/citizen_scheme_enrollments.html', {'enrollments': enrollments})

@login_required
def citizen_certificates(request):
    if request.user.role != 'citizen':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    citizen = Citizen.objects.get(citizen_id=request.user.user_id)
    certificates = CensusData.objects.filter(citizen=citizen)
    return render(request, 'citizen_home/citizen_certificates.html', {'certificates': certificates})

@login_required
def citizen_taxes(request):
    if request.user.role != 'citizen':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    citizen = Citizen.objects.get(citizen_id=request.user.user_id)
    taxes = Tax.objects.filter(citizen=citizen).order_by('-payment_status', '-assessment_year')
    
    return render(request, 'citizen_home/citizen_taxes.html', {'taxes': taxes})

@login_required
def citizen_land_records(request):
    if request.user.role != 'citizen':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    citizen = Citizen.objects.get(citizen_id=request.user.user_id)
    land_id = request.GET.get('land_id', '')
    area_acres = request.GET.get('area_acres', '')
    land_type = request.GET.get('land_type', '')
    
    land_records = LandRecord.objects.filter(citizen=citizen)
    
    if land_id:
        land_records = land_records.filter(land_id=land_id)
    if area_acres:
        land_records = land_records.filter(area_acres__gte=area_acres)
    if land_type:
        land_records = land_records.filter(land_type=land_type)
    
    context = {
        'land_records': land_records,
        'land_id': land_id,
        'area_acres': area_acres,
        'land_type': land_type,
        'land_type_choices': LandRecord.LAND_TYPES,
    }
    return render(request, 'citizen_home/citizen_land_records.html', context)

@login_required
def citizen_agricultural_data(request):
    if request.user.role != 'citizen':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    citizen = Citizen.objects.get(citizen_id=request.user.user_id)
    
    land_id = request.GET.get('land_id', '')
    crop_type = request.GET.get('crop_type', '')
    season = request.GET.get('season', '')
    year = request.GET.get('year', '')
    yield_kg = request.GET.get('yield_kg', '')
    revenue = request.GET.get('revenue', '')
    
    agricultural_data = Agriculture_Data.objects.filter(land_record__citizen=citizen)
    
    if land_id:
        agricultural_data = agricultural_data.filter(land_record__land_id=land_id)
    if crop_type:
        agricultural_data = agricultural_data.filter(crop_type=crop_type)
    if season:
        agricultural_data = agricultural_data.filter(season=season)
    if year:
        agricultural_data = agricultural_data.filter(year=year)
    if yield_kg:
        agricultural_data = agricultural_data.filter(yield_kg__gte=yield_kg)
    if revenue:
        agricultural_data = agricultural_data.filter(revenue__gte=revenue)
    
    context = {
        'agricultural_data': agricultural_data,
        'land_id': land_id,
        'crop_type': crop_type,
        'season': season,
        'year': year,
        'yield_kg': yield_kg,
        'revenue': revenue,
        'crop_choices': Agriculture_Data.CROP_CHOICES,
        'season_choices': Agriculture_Data.SEASON_CHOICES,
    }
    return render(request, 'citizen_home/citizen_agricultural_data.html', context)


@login_required
def employee_home(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    user = request.user
    username = Citizen.objects.get(citizen_id=(Employee.objects.get(employee_id=user.user_id).citizen)).name
    return render(request, 'employee_home.html', {'username': username})

@login_required
def monitor_home(request):
    if request.user.role != 'monitor':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    return render(request, 'monitor_home.html')

@login_required
def profile_view(request):
    user = request.user
    profile_data = None
    
    if user.role == 'citizen':
        profile_data = Citizen.objects.get(citizen_id=user.user_id)
    elif user.role == 'employee':
        profile_data = Employee.objects.get(employee_id=user.user_id)
    elif user.role == 'monitor':
        profile_data = Monitor.objects.get(monitor_id=user.user_id)
    
    context = {
        'user': user,
        'profile': profile_data
    }
    
    return render(request, 'profile.html', context)

@login_required
def assets_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    asset_id = request.GET.get('search_asset_id')
    asset_type = request.GET.get('search_asset_type')
    asset_location = request.GET.get('search_asset_location')
    installation_date = request.GET.get('search_installation_date')

    assets = Asset.objects.all()
    if asset_id:
        assets = assets.filter(asset_id=asset_id)
    if asset_type:
        assets = assets.filter(asset_type=asset_type)
    if asset_location:
        assets = assets.filter(asset_location=asset_location)
    if installation_date:
        assets = assets.filter(installation_date=installation_date)

    return render(request, 'assets/assets_modify.html', {'assets': assets})

@login_required
def asset_update(request, asset_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    asset = get_object_or_404(Asset, pk=asset_id)
    if request.method == 'POST':
        form = AssetForm(request.POST, instance=asset)
        if form.is_valid():
            form.save()
            messages.success(request, "Asset updated successfully.")
            return redirect('assets_modify')
    else:
        form = AssetForm(instance=asset)
    
    return render(request, 'assets/asset_form.html', {'form': form, 'action': 'Update'})

@login_required
def asset_delete(request, asset_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    asset = get_object_or_404(Asset, pk=asset_id)
    if request.method == 'POST':
        asset.delete()
        messages.success(request, "Asset deleted successfully.")
        return redirect('assets_modify')
    
    return render(request, 'assets/asset_confirm_delete.html', {'asset': asset})

@login_required
def asset_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    if request.method == 'POST':
        form = AssetForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Asset created successfully.")
            return redirect('assets_modify')
        else:
            print(form.errors)
    else:
        form = AssetForm()
    
    return render(request, 'assets/asset_form.html', {'form': form, 'action': 'Create'})

@login_required
def welfare_schemes_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    scheme_id = request.GET.get('search_scheme_id')
    scheme_name = request.GET.get('search_scheme_name')
    scheme_description = request.GET.get('search_scheme_description')
    scheme_budget_allocation = request.GET.get('search_scheme_budget_allocation')   
    
    schemes = WelfareScheme.objects.all()
    if scheme_id:
        schemes = schemes.filter(scheme_id=scheme_id)
    if scheme_name:
        schemes = schemes.filter(name__icontains=scheme_name)
    if scheme_description:
        schemes = schemes.filter(description__icontains=scheme_description)
    if scheme_budget_allocation:
        schemes = schemes.filter(budget_allocation=scheme_budget_allocation)
    return render(request, 'welfare_scheme/welfare_schemes_modify.html', {'schemes': schemes})

@login_required
def welfare_scheme_update(request, scheme_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    scheme = get_object_or_404(WelfareScheme, pk=scheme_id)
    if request.method == 'POST':
        form = WelfareSchemeForm(request.POST, instance=scheme)
        if form.is_valid():
            form.save()
            messages.success(request, "Welfare scheme updated successfully.")
            return redirect('welfare_schemes_modify')
    else:
        form = WelfareSchemeForm(instance=scheme)
    
    return render(request, 'welfare_scheme/welfare_scheme_form.html', {'form': form, 'action': 'Update'})

@login_required
def welfare_scheme_delete(request, scheme_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    scheme = get_object_or_404(WelfareScheme, pk=scheme_id)
    if request.method == 'POST':
        scheme.delete()
        messages.success(request, "Welfare scheme deleted successfully.")
        return redirect('welfare_schemes_modify')
    
    return render(request, 'welfare_scheme/welfare_scheme_confirm_delete.html', {'scheme': scheme})

@login_required
def welfare_scheme_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    if request.method == 'POST':
        form = WelfareSchemeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Welfare scheme created successfully.")
            return redirect('welfare_schemes_modify')
    else:
        form = WelfareSchemeForm()
    
    return render(request, 'welfare_scheme/welfare_scheme_form.html', {'form': form, 'action': 'Create'})

@login_required
def citizens_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    citizen_id = request.GET.get('search_citizen_id')
    name = request.GET.get('search_name')
    gender = request.GET.get('search_gender')
    dob = request.GET.get('search_dob')
    education = request.GET.get('search_education')
    income = request.GET.get('search_income')
    household = request.GET.get('search_household')

    citizens = Citizen.objects.all()
    if citizen_id:
        citizens = citizens.filter(citizen_id=citizen_id)
    if name:
        citizens = citizens.filter(name__icontains=name)
    if gender:
        citizens = citizens.filter(gender=gender)
    if dob:
        citizens = citizens.filter(dob=dob)
    if education:
        citizens = citizens.filter(educational_qualification=education)
    if income:
        citizens = citizens.filter(income=income)
    if household:
        citizens = citizens.filter(household=household)
    return render(request, 'citizens/citizens_modify.html', {'citizens': citizens})

@login_required
def citizen_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    if request.method == 'POST':
        form = CitizenForm(request.POST)
        if form.is_valid():
            # Create UserRegister entry
            user_register = UserRegister.objects.create(role='citizen')
            
            # Create Citizen
            citizen = form.save(commit=False)
            citizen.citizen_id = user_register
            citizen.save()
            
            messages.success(request, "Citizen created successfully.")
            return redirect('citizens_modify')
    else:
        form = CitizenForm()
    
    return render(request, 'citizens/citizen_form.html', {'form': form, 'action': 'Create'})

@login_required
def citizen_update(request, citizen_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    citizen = get_object_or_404(Citizen, pk=citizen_id)
    if request.method == 'POST':
        form = CitizenForm(request.POST, instance=citizen)
        if form.is_valid():
            form.save()
            messages.success(request, "Citizen updated successfully.")
            return redirect('citizens_modify')
    else:
        form = CitizenForm(instance=citizen)
    
    return render(request, 'citizens/citizen_form.html', {'form': form, 'action': 'Update'})

@login_required
def citizen_delete(request, citizen_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    citizen = get_object_or_404(Citizen, pk=citizen_id)
    if request.method == 'POST':
        user_register = citizen.citizen_id
        citizen.delete()
        user_register.delete()
        messages.success(request, "Citizen deleted successfully.")
        return redirect('citizens_modify')
    
    return render(request, 'citizens/citizen_confirm_delete.html', {'citizen': citizen})

@login_required
def land_record_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')

    land_id = request.GET.get('search_land_id')
    land_owner = request.GET.get('search_citizen')  
    land_area = request.GET.get('search_area')
    land_type = request.GET.get('search_land_type')
    
    land_records = LandRecord.objects.all()
    if land_id:
        land_records = land_records.filter(land_id=land_id)
    if land_owner:
        land_records = land_records.filter(land_owner=land_owner)
    if land_area:
        land_records = land_records.filter(land_area=land_area)
    if land_type:
        land_records = land_records.filter(land_type=land_type)

    return render(request, 'land_record/land_records_modify.html', {'land_records': land_records})

@login_required
def land_record_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    if request.method == 'POST':
        form = LandRecordForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Land record created successfully.")
            return redirect('land_records_modify')
    else:
        form = LandRecordForm()
    return render(request, 'land_record/land_record_form.html', {'form': form, 'action': 'Create'})

@login_required
def land_record_update(request, land_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    land_record = get_object_or_404(LandRecord, pk=land_id)
    if request.method == 'POST':
        form = LandRecordForm(request.POST, instance=land_record)
        if form.is_valid():
            form.save()
            messages.success(request, "Land record updated successfully.")
            return redirect('land_records_modify')
    else:
        form = LandRecordForm(instance=land_record)
    return render(request, 'land_record/land_record_form.html', {'form': form, 'action': 'Update'})

@login_required
def land_record_delete(request, land_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    land_record = get_object_or_404(LandRecord, pk=land_id)
    if request.method == 'POST':
        land_record.delete()
        messages.success(request, "Land record deleted successfully.")
        return redirect('land_records_modify')
    return render(request, 'land_record/land_record_confirm_delete.html', {'land_record': land_record})

@login_required
def scheme_enrollment_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    enrollment_id = request.GET.get('search_enrollment_id')
    citizen = request.GET.get('search_citizen')
    scheme = request.GET.get('search_scheme')
    enrollment_date = request.GET.get('search_enrollment_date')
    
    enrollments = SchemeEnrollment.objects.all()
    if enrollment_id:
        enrollments = enrollments.filter(enrollment_id=enrollment_id)
    if citizen:
        enrollments = enrollments.filter(citizen=citizen)
    if scheme:
        enrollments = enrollments.filter(scheme=scheme)
    if enrollment_date:
        enrollments = enrollments.filter(enrollment_date=enrollment_date)
    return render(request, 'scheme_enrollment/scheme_enrollment_modify.html', {'enrollments': enrollments})

@login_required
def scheme_enrollment_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    if request.method == 'POST':
        form = SchemeEnrollmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Scheme Enrollment created successfully.")
            return redirect('scheme_enrollment_modify')
    else:
        form = SchemeEnrollmentForm()
    return render(request, 'scheme_enrollment/scheme_enrollment_form.html', {'form': form, 'action': 'Create'})

@login_required
def scheme_enrollment_update(request, enrollment_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    enrollment = get_object_or_404(SchemeEnrollment, pk=enrollment_id)
    if request.method == 'POST':
        form = SchemeEnrollmentForm(request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            messages.success(request, "Scheme Enrollment updated successfully.")
            return redirect('scheme_enrollment_modify')
    else:
        form = SchemeEnrollmentForm(instance=enrollment)
    return render(request, 'scheme_enrollment/scheme_enrollment_form.html', {'form': form, 'action': 'Update'})

@login_required
def scheme_enrollment_delete(request, enrollment_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    enrollment = get_object_or_404(SchemeEnrollment, pk=enrollment_id)
    if request.method == 'POST':
        enrollment.delete()
        messages.success(request, "Scheme Enrollment deleted successfully.")
        return redirect('scheme_enrollment_modify')
    return render(request, 'scheme_enrollment/scheme_enrollment_confirm_delete.html', {'enrollment': enrollment})

@login_required
def agriculture_data_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    agriculture_id = request.GET.get('search_agriculture_id')
    land_record = request.GET.get('search_land_record_id')
    crop_type = request.GET.get('search_crop_type')
    yield_kg = request.GET.get('search_yield_kg')
    revenue = request.GET.get('search_revenue')
    season = request.GET.get('search_season')
    year = request.GET.get('search_year')

    agriculture_data = Agriculture_Data.objects.all()
    if agriculture_id:
        agriculture_data = agriculture_data.filter(agriculture_id=agriculture_id)
    if land_record:
        agriculture_data = agriculture_data.filter(land_record=land_record)
    if crop_type:
        agriculture_data = agriculture_data.filter(crop_type__icontains=crop_type)
    if yield_kg:
        agriculture_data = agriculture_data.filter(yield_kg=yield_kg)
    if revenue:
        agriculture_data = agriculture_data.filter(revenue=revenue)
    if season:
        agriculture_data = agriculture_data.filter(season=season)
    if year:
        agriculture_data = agriculture_data.filter(year=year)

    return render(request, 'agriculture_data/agriculture_data_modify.html', {'agriculture_data': agriculture_data})

@login_required
def agriculture_data_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    if request.method == 'POST':
        form = AgricultureDataForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Agriculture data created successfully.")
            return redirect('agriculture_data_modify')
    else:
        form = AgricultureDataForm()
    return render(request, 'agriculture_data/agriculture_data_form.html', {'form': form, 'action': 'Create'})

@login_required
def agriculture_data_update(request, agriculture_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    agriculture_data = get_object_or_404(Agriculture_Data, pk=agriculture_id)
    if request.method == 'POST':
        form = AgricultureDataForm(request.POST, instance=agriculture_data)
        if form.is_valid():
            form.save()
            messages.success(request, "Agriculture data updated successfully.")
            return redirect('agriculture_data_modify')
    else:
        form = AgricultureDataForm(instance=agriculture_data)
    return render(request, 'agriculture_data/agriculture_data_form.html', {'form': form, 'action': 'Update'})

@login_required
def agriculture_data_delete(request, agriculture_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    agriculture_data = get_object_or_404(Agriculture_Data, pk=agriculture_id)
    if request.method == 'POST':
        agriculture_data.delete()
        messages.success(request, "Agriculture data deleted successfully.")
        return redirect('agriculture_data_modify')
    return render(request, 'agriculture_data/agriculture_data_confirm_delete.html', {'agriculture_data': agriculture_data})

@login_required
def census_data_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    census_id = request.GET.get('search_census_id')
    citizen = request.GET.get('search_citizen')
    event_type = request.GET.get('search_event_type')
    event_date = request.GET.get('search_event_date')
    details = request.GET.get('search_details')
    
    census_data = CensusData.objects.all()
    if census_id:
        census_data = census_data.filter(census_id=census_id)
    if citizen:
        census_data = census_data.filter(citizen=citizen)
    if event_type:
        census_data = census_data.filter(event_type=event_type)
    if event_date:
        census_data = census_data.filter(event_date=event_date)
    if details:
        census_data = census_data.filter(details__icontains=details)
    return render(request, 'census_data/census_data_modify.html', {'census_data': census_data})

@login_required
def census_data_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    if request.method == 'POST':
        form = CensusDataForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Census data created successfully.")
            return redirect('census_data_modify')
    else:
        form = CensusDataForm()
    return render(request, 'census_data/census_data_form.html', {'form': form, 'action': 'Create'})

@login_required
def census_data_update(request, census_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    census_data = get_object_or_404(CensusData, pk=census_id)
    if request.method == 'POST':
        form = CensusDataForm(request.POST, instance=census_data)
        if form.is_valid():
            form.save()
            messages.success(request, "Census data updated successfully.")
            return redirect('census_data_modify')
    else:
        form = CensusDataForm(instance=census_data)
    return render(request, 'census_data/census_data_form.html', {'form': form, 'action': 'Update'})

@login_required
def census_data_delete(request, census_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    census_data = get_object_or_404(CensusData, pk=census_id)
    if request.method == 'POST':
        census_data.delete()
        messages.success(request, "Census data deleted successfully.")
        return redirect('census_data_modify')
    return render(request, 'census_data/census_data_confirm_delete.html', {'census_data': census_data})

@login_required
def expenditure_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')

    expenditure_id = request.GET.get('search_expenditure_id')
    type = request.GET.get('search_type')
    amount = request.GET.get('search_amount')
    date = request.GET.get('search_date')
    description = request.GET.get('search_description')
    approved_by = request.GET.get('search_approved_by')
    bill_number = request.GET.get('search_bill_number')
    
    expenditures = Expenditure.objects.all()
    if expenditure_id:
        expenditures = expenditures.filter(expenditure_id=expenditure_id)
    if type:
        expenditures = expenditures.filter(type=type)
    if amount:
        expenditures = expenditures.filter(amount=amount)
    if date:
        expenditures = expenditures.filter(date=date)
    if description:
        expenditures = expenditures.filter(description__icontains=description)
    if approved_by:
        expenditures = expenditures.filter(approved_by=approved_by)
    if bill_number:
        expenditures = expenditures.filter(bill_number__icontains=bill_number)
        
    return render(request, 'expenditure/expenditure_modify.html', {'expenditures': expenditures})

@login_required
def expenditure_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    if request.method == 'POST':
        form = ExpenditureForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Expenditure created successfully.")
            return redirect('expenditure_modify')
    else:
        form = ExpenditureForm()
    return render(request, 'expenditure/expenditure_form.html', {'form': form, 'action': 'Create'})

@login_required
def expenditure_update(request, expenditure_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    expenditure = get_object_or_404(Expenditure, pk=expenditure_id)
    if request.method == 'POST':
        form = ExpenditureForm(request.POST, instance=expenditure)
        if form.is_valid():
            form.save()
            messages.success(request, "Expenditure updated successfully.")
            return redirect('expenditure_modify')
    else:
        form = ExpenditureForm(instance=expenditure)
    return render(request, 'expenditure/expenditure_form.html', {'form': form, 'action': 'Update'})

@login_required
def expenditure_delete(request, expenditure_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    expenditure = get_object_or_404(Expenditure, pk=expenditure_id)
    if request.method == 'POST':
        expenditure.delete()
        messages.success(request, "Expenditure deleted successfully.")
        return redirect('expenditure_modify')
    return render(request, 'expenditure/expenditure_confirm_delete.html', {'expenditure': expenditure})

@login_required
def income_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')

    income_id = request.GET.get('search_income_id')
    source = request.GET.get('search_source')
    amount = request.GET.get('search_amount')
    date_received = request.GET.get('search_date_received')
    description = request.GET.get('search_description')
    received_by = request.GET.get('search_received_by')
    reference_number = request.GET.get('search_reference_number')
    
    incomes = Income.objects.all()
    if income_id:
        incomes = incomes.filter(income_id=income_id)
    if source:
        incomes = incomes.filter(source=source)
    if amount:
        incomes = incomes.filter(amount=amount)
    if date_received:
        incomes = incomes.filter(date_received=date_received)
    if description:
        incomes = incomes.filter(description__icontains=description)
    if received_by:
        incomes = incomes.filter(received_by=received_by)
    if reference_number:
        incomes = incomes.filter(reference_number__icontains=reference_number)
        
    return render(request, 'income/income_modify.html', {'incomes': incomes})

@login_required
def income_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    if request.method == 'POST':
        form = IncomeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Income created successfully.")
            return redirect('income_modify')
    else:
        form = IncomeForm()
    return render(request, 'income/income_form.html', {'form': form, 'action': 'Create'})

@login_required
def income_update(request, income_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    income = get_object_or_404(Income, pk=income_id)
    if request.method == 'POST':
        form = IncomeForm(request.POST, instance=income)
        if form.is_valid():
            form.save()
            messages.success(request, "Income updated successfully.")
            return redirect('income_modify')
    else:
        form = IncomeForm(instance=income)
    return render(request, 'income/income_form.html', {'form': form, 'action': 'Update'})

@login_required
def income_delete(request, income_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    income = get_object_or_404(Income, pk=income_id)
    if request.method == 'POST':
        income.delete()
        messages.success(request, "Income deleted successfully.")
        return redirect('income_modify')
    return render(request, 'income/income_confirm_delete.html', {'income': income})

@login_required
def vaccination_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')

    vaccination_id = request.GET.get('search_vaccination_id')
    citizen = request.GET.get('search_citizen')
    vaccine_type = request.GET.get('search_vaccine_type')
    date_administered = request.GET.get('search_date_administered')
    
    vaccinations = Vaccination.objects.all()
    if vaccination_id:
        vaccinations = vaccinations.filter(vaccination_id=vaccination_id)
    if citizen:
        vaccinations = vaccinations.filter(citizen=citizen)
    if vaccine_type:
        vaccinations = vaccinations.filter(vaccine_type=vaccine_type)
    if date_administered:
        vaccinations = vaccinations.filter(date_administered=date_administered)
        
    return render(request, 'vaccination/vaccination_modify.html', {'vaccinations': vaccinations})

@login_required
def vaccination_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    if request.method == 'POST':
        form = VaccinationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Vaccination created successfully.")
            return redirect('vaccination_modify')
    else:
        form = VaccinationForm()
    return render(request, 'vaccination/vaccination_form.html', {'form': form, 'action': 'Create'})

@login_required
def vaccination_update(request, vaccination_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    vaccination = get_object_or_404(Vaccination, pk=vaccination_id)
    if request.method == 'POST':
        form = VaccinationForm(request.POST, instance=vaccination)
        if form.is_valid():
            form.save()
            messages.success(request, "Vaccination updated successfully.")
            return redirect('vaccination_modify')
    else:
        form = VaccinationForm(instance=vaccination)
    return render(request, 'vaccination/vaccination_form.html', {'form': form, 'action': 'Update'})

@login_required
def vaccination_delete(request, vaccination_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    vaccination = get_object_or_404(Vaccination, pk=vaccination_id)
    if request.method == 'POST':
        vaccination.delete()
        messages.success(request, "Vaccination deleted successfully.")
        return redirect('vaccination_modify')
    return render(request, 'vaccination/vaccination_confirm_delete.html', {'vaccination': vaccination})

@login_required
def tax_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')

    tax_id = request.GET.get('search_tax_id')
    citizen = request.GET.get('search_citizen')
    tax_type = request.GET.get('search_tax_type')
    amount = request.GET.get('search_amount')
    assessment_year = request.GET.get('search_assessment_year')
    payment_status = request.GET.get('search_payment_status')

    taxes = Tax.objects.all()
    if tax_id:
        taxes = taxes.filter(tax_id=tax_id)
    if citizen:
        taxes = taxes.filter(citizen=citizen)
    if tax_type:
        taxes = taxes.filter(tax_type=tax_type)
    if amount:
        taxes = taxes.filter(amount=amount)
    if assessment_year:
        taxes = taxes.filter(assessment_year=assessment_year)
    if payment_status:
        taxes = taxes.filter(payment_status=payment_status)
        
    return render(request, 'tax/tax_modify.html', {'taxes': taxes})

@login_required
def tax_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    if request.method == 'POST':
        form = TaxForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Tax created successfully.")
            return redirect('tax_modify')
    else:
        form = TaxForm()
    return render(request, 'tax/tax_form.html', {'form': form, 'action': 'Create'})

@login_required
def tax_update(request, tax_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    tax = get_object_or_404(Tax, pk=tax_id)
    if request.method == 'POST':
        form = TaxForm(request.POST, instance=tax)
        if form.is_valid():
            form.save()
            messages.success(request, "Tax updated successfully.")
            return redirect('tax_modify')
    else:
        form = TaxForm(instance=tax)
    return render(request, 'tax/tax_form.html', {'form': form, 'action': 'Update'})

@login_required
def tax_delete(request, tax_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    tax = get_object_or_404(Tax, pk=tax_id)
    if request.method == 'POST':
        tax.delete()
        messages.success(request, "Tax deleted successfully.")
        return redirect('tax_modify')
    return render(request, 'tax/tax_confirm_delete.html', {'tax': tax})

@login_required
def environmental_data_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')

    data_id = request.GET.get('search_data_id')
    data_type = request.GET.get('search_data_type')
    value = request.GET.get('search_value')
    unit = request.GET.get('search_unit')
    year = request.GET.get('search_year')
    
    environmental_data = EnvironmentalData.objects.all()
    if data_id:
        environmental_data = environmental_data.filter(data_id=data_id)
    if data_type:
        environmental_data = environmental_data.filter(data_type=data_type)
    if value:
        environmental_data = environmental_data.filter(value=value)
    if unit:
        environmental_data = environmental_data.filter(unit=unit)
    if year:
        environmental_data = environmental_data.filter(year=year)
        
    return render(request, 'environmental_data/environmental_data_modify.html', {'environmental_data': environmental_data})

@login_required
def environmental_data_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    if request.method == 'POST':
        form = EnvironmentalDataForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Environmental data created successfully.")
            return redirect('environmental_data_modify')
    else:
        form = EnvironmentalDataForm()
    return render(request, 'environmental_data/environmental_data_form.html', {'form': form, 'action': 'Create'})

@login_required
def environmental_data_update(request, environmental_data_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    environmental_data = get_object_or_404(EnvironmentalData, pk=environmental_data_id)
    if request.method == 'POST':
        form = EnvironmentalDataForm(request.POST, instance=environmental_data)
        if form.is_valid():
            form.save()
            messages.success(request, "Environmental data updated successfully.")
            return redirect('environmental_data_modify')
    else:
        form = EnvironmentalDataForm(instance=environmental_data)
    return render(request, 'environmental_data/environmental_data_form.html', {'form': form, 'action': 'Update'})

@login_required
def environmental_data_delete(request, environmental_data_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    environmental_data = get_object_or_404(EnvironmentalData, pk=environmental_data_id)
    if request.method == 'POST':
        environmental_data.delete()
        messages.success(request, "Environmental data deleted successfully.")
        return redirect('environmental_data_modify')
    return render(request, 'environmental_data/environmental_data_confirm_delete.html', {'environmental_data': environmental_data})

@login_required
def household_modify(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')

    household_id = request.GET.get('search_household_id')
    address = request.GET.get('search_address')
    
    households = Household.objects.all()
    if household_id:
        households = households.filter(household_id=household_id)
    if address:
        households = households.filter(address__icontains=address)
        
    return render(request, 'households/household_modify.html', {'households': households})

@login_required
def household_create(request):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    if request.method == 'POST':
        form = HouseholdForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Household created successfully.")
            return redirect('household_modify')
    else:
        form = HouseholdForm()
    return render(request, 'households/household_form.html', {'form': form, 'action': 'Create'})

@login_required
def household_update(request, household_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    household = get_object_or_404(Household, pk=household_id)
    if request.method == 'POST':
        form = HouseholdForm(request.POST, instance=household)
        if form.is_valid():
            form.save()
            messages.success(request, "Household updated successfully.")
            return redirect('household_modify')
    else:
        form = HouseholdForm(instance=household)
    return render(request, 'households/household_form.html', {'form': form, 'action': 'Update'})

@login_required
def household_delete(request, household_id):
    if request.user.role != 'employee':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    household = get_object_or_404(Household, pk=household_id)
    if request.method == 'POST':
        household.delete()
        messages.success(request, "Household deleted successfully.")
        return redirect('household_modify')
    return render(request, 'households/household_confirm_delete.html', {'household': household})

@login_required
def monitor_generate_reports(request):
    if request.user.role != 'monitor':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    years = range(2020, 2025)
    if request.method == 'POST':
        report_type = request.POST.get('report_type')
        year = request.POST.get('year')
        return render(request, 'report_success.html', {'report_type': report_type, 'year': year})
    return render(request, 'monitor_generate_reports.html', {'years': years})

@login_required
def download_report(request, report_type, year):
    if request.user.role != 'monitor':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    buffer = BytesIO()
    pdf = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    # Styles
    styles = getSampleStyleSheet()
    title_style = styles['Title']
    normal_style = styles['Normal']
    normal_style.alignment = 1 

    # Report Title
    title_text = f"GPMS | {report_type.replace('_', ' ').title()} Report - {year}"
    title = Paragraph(title_text, title_style)
    date_info = Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", normal_style)
    elements.extend([title, date_info])

    datatables = []

    if report_type == 'agriculture':
        agriculture_data = Agriculture_Data.objects.filter(year=year)
        # Table 1 - Group by crop type
        data1 = []
        data1.append(["Crop Type", "Total Area (Acres)", "Total Yield (KG)", "Total Revenue (in Rs)"])
        crop_types = set(entry.crop_type for entry in agriculture_data)
        for crop_type in crop_types:
            entries = agriculture_data.filter(crop_type=crop_type)
            total_area = sum(entry.land_record.area_acres for entry in entries)
            total_yield = sum(entry.yield_kg for entry in entries)
            total_revenue = sum(entry.revenue for entry in entries)
            data1.append([crop_type, total_area, total_yield, total_revenue])
        datatables.append(data1)

        # Table 2 - Group by season
        data2 = []
        data2.append(["Season", "Total Area (Acres)", "Total Yield (KG)", "Total Revenue (in Rs)"])
        seasons = set(entry.season for entry in agriculture_data)
        for season in seasons:
            entries = agriculture_data.filter(season=season)
            total_area = sum(entry.land_record.area_acres for entry in entries)
            total_yield = sum(entry.yield_kg for entry in entries)
            total_revenue = sum(entry.revenue for entry in entries)
            data2.append([season, total_area, total_yield, total_revenue])        
        datatables.append(data2)

    elif report_type == 'health':
        vaccination_data = Vaccination.objects.filter(date_administered__year=year)
        # Table 1 - Group by vaccine type
        data1 = []
        data1.append(["Vaccine Type", "Total Vaccinations"])
        vaccine_types = set(entry.vaccine_type for entry in vaccination_data)
        for vaccine_type in vaccine_types:
            entries = vaccination_data.filter(vaccine_type=vaccine_type)
            data1.append([vaccine_type, entries.count()])
        datatables.append(data1)

        # Table 2 - Month wise vaccination
        data2 = [["Month", "Total Vaccinations"]]

        # Get month-wise vaccination counts in a single query
        month_counts = (
            vaccination_data
            .annotate(month=ExtractMonth('date_administered'))
            .values('month')
            .annotate(total=Count('vaccination_id'))
            .order_by('month')
        )

        # Define month names
        months = {
            1: 'January', 2: 'February', 3: 'March', 4: 'April',
            5: 'May', 6: 'June', 7: 'July', 8: 'August',
            9: 'September', 10: 'October', 11: 'November', 12: 'December'
        }

        # Add data to the list
        for month in month_counts:
            month_name = months.get(month["month"], "Unknown")
            data2.append([month_name, month["total"]])

        # Append to datatables
        datatables.append(data2)

        # Table 3 - Vaccination by gender
        data3 = []
        data3.append(["Gender", "Total Vaccinations"])
        #Gender based on citizen.gender
        genders = set(entry.citizen.gender for entry in vaccination_data)
        for gender in genders:
            entries = vaccination_data.filter(citizen__gender=gender)
            data3.append([gender, entries.count()])
        datatables.append(data3)

        #Table 4 - Vaccination by age group
        # Age Groups 0-20, 21-40, 41-60, >60
        age_wise = []
        #Based on citizen.dob calculate age then group into age groups
        for entry in vaccination_data:
            age = datetime.now().date() - entry.citizen.dob
            age = age.days // 365
            if age < 20:
                age_wise.append(1)
            elif age < 40:
                age_wise.append(2)
            elif age < 60:
                age_wise.append(3)
            else:
                age_wise.append(4)
        
        #Count the number of people in each age group
        data4 = []
        data4.append(["Age Group", "Total Vaccinations"])
        data4.append(["0-20", age_wise.count(1)])
        data4.append(["21-40", age_wise.count(2)])
        data4.append(["41-60", age_wise.count(3)])
        data4.append([">60", age_wise.count(4)])
        datatables.append(data4)
        
    elif report_type == 'welfare_schemes':
        scheme_enrollments = SchemeEnrollment.objects.filter(enrollment_date__year=year)
        #Table 1 - Group by scheme name
        data1 = []
        data1.append(["Scheme Name", "Total Enrollments"])
        scheme_names = set(entry.scheme.name for entry in scheme_enrollments)
        for scheme_name in scheme_names:
            entries = scheme_enrollments.filter(scheme__name=scheme_name)
            data1.append([scheme_name, entries.count()])
        datatables.append(data1)

        #Table 2 - Group by Gender
        data2 = []
        data2.append(["Gender", "Total Enrollments"])
        genders = set(entry.citizen.gender for entry in scheme_enrollments)
        for gender in genders:
            entries = scheme_enrollments.filter(citizen__gender=gender)
            data2.append([gender, entries.count()])
        datatables.append(data2)

        #Table 3 - Group by Age Group
        age_wise = []
        age_wise.append(["Age Group", "Total Enrollments"])
        for entry in scheme_enrollments:
            age = datetime.now().date() - entry.citizen.dob
            age = age.days // 365
            if age < 20:
                age_wise.append(1)
            elif age < 40:
                age_wise.append(2)
            elif age < 60:
                age_wise.append(3)
            else:
                age_wise.append(4)

        data3 = []
        data3.append(["Age Group", "Total Enrollments"])
        data3.append(["0-20", age_wise.count(1)])
        data3.append(["21-40", age_wise.count(2)])
        data3.append(["41-60", age_wise.count(3)])
        data3.append([">60", age_wise.count(4)])
        datatables.append(data3)
    else:
        return HttpResponse("Invalid report type", status=400)
    
    
    # Space before all tables
    elements.append(Spacer(1, 12))

    # Create Tables for each data
    for data in datatables:
        # Create Table
        if len(data) >= 1:
            table = Table(data, colWidths=[140] * len(data[0])) 
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.green),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey)
            ]))
            elements.append(table)

            if len(data) == 1:
                elements.append(Paragraph("No data available", normal_style))

        # Space after each table
        elements.append(Spacer(1, 12))

    # Set PDF Metadata Title
    pdf.title = title_text
    pdf.build(elements)

    buffer.seek(0)

    # Return Response
    filename = f'{report_type}_report_{year}.pdf'
    return FileResponse(buffer, as_attachment=True, filename=filename)

@login_required
def report_success(request):
    if request.user.role != 'monitor':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    report_type = request.GET.get('report_type')
    year = request.GET.get('year')

    return render(request, 'report_success.html')
    
@login_required
def monitor_overall_statistics(request):
    if request.user.role != 'monitor':
        messages.error(request, "You don't have permission to access this page.")
        return redirect('login')
    
    # number of male, female
    total_count = Citizen.objects.count()
    male_count = Citizen.objects.filter(gender='male').count()
    female_count = Citizen.objects.filter(gender='female').count()
    other_count = Citizen.objects.filter(gender='other').count()

    # number of households
    household_count = Household.objects.count()
    
    # number of children below 18
    children_count = Citizen.objects.filter(dob__gt=datetime.now().date() - timedelta(days=18*365)).count()

    # number of elderly above 60
    elderly_count = Citizen.objects.filter(dob__lt=datetime.now().date() - timedelta(days=60*365)).count()

    # number of households with more than 5 members
    households_more_than_5_members = 0

    # number of households with less than 3 members
    households_less_than_3_members = 0

    all_households = Household.objects.all()
    for household in all_households:
        citizens = Citizen.objects.filter(household=household)
        if len(citizens) > 5:
            households_more_than_5_members += 1
        if len(citizens) < 3:
            households_less_than_3_members += 1
    
    #education split
    illiterate_count = Citizen.objects.filter(educational_qualification='illiterate').count()
    primary_count = Citizen.objects.filter(educational_qualification='primary').count()
    secondary_count = Citizen.objects.filter(educational_qualification='secondary').count()
    graduate_count = Citizen.objects.filter(educational_qualification='graduate').count()
    post_graduate_count = Citizen.objects.filter(educational_qualification='post_graduate').count()
    class_10_count = Citizen.objects.filter(educational_qualification='10th').count()
    class_12_count = Citizen.objects.filter(educational_qualification='12th').count()
    
    # income split
    income_less_than_10000 = Citizen.objects.filter(income__lt=10000).count()
    income_10000_to_50000 = Citizen.objects.filter(income__gte=10000, income__lt=50000).count()
    income_50000_to_100000 = Citizen.objects.filter(income__gte=50000, income__lt=100000).count()
    income_100000_to_500000 = Citizen.objects.filter(income__gte=100000, income__lt=500000).count()
    income_above_500000 = Citizen.objects.filter(income__gte=500000).count()

    return render(request, 'monitor_overall_statistics.html', {
        'total_count': total_count,
        'male_count': male_count,
        'female_count': female_count,
        'other_count': other_count,
        'household_count': household_count,
        'children_count': children_count,
        'elderly_count': elderly_count,
        'households_more_than_5_members': households_more_than_5_members,
        'households_less_than_3_members': households_less_than_3_members,
        'illiterate_count': illiterate_count,
        'primary_count': primary_count,
        'secondary_count': secondary_count,
        'graduate_count': graduate_count,
        'post_graduate_count': post_graduate_count,
        'class_10_count': class_10_count,
        'class_12_count': class_12_count,
        'income_less_than_10000': income_less_than_10000,
        'income_10000_to_50000': income_10000_to_50000,
        'income_50000_to_100000': income_50000_to_100000,
        'income_100000_to_500000': income_100000_to_500000,
        'income_above_500000': income_above_500000,
    })