from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, UserRegister, Asset, WelfareScheme, Citizen, Household, LandRecord, SchemeEnrollment, Agriculture_Data
from .models import CensusData, EnvironmentalData, Vaccination, Tax, Income, Expenditure, Employee

class RegistrationForm(UserCreationForm):
    user_id = forms.IntegerField(required=True)
    role = forms.CharField(widget=forms.HiddenInput(), required=False)

    class Meta:
        model = User
        fields = ('username', 'password1', 'password2', 'user_id', 'role')

    def clean(self):
        cleaned_data = super().clean()
        user_id = cleaned_data.get('user_id')
        
        try:
            user_register = UserRegister.objects.get(user_id=user_id)
            cleaned_data['user_id'] = user_register
            cleaned_data['role'] = user_register.role
        except UserRegister.DoesNotExist:
            raise forms.ValidationError("User ID does not exist in our records. Please contact admin.")
        
        # Check if user_id is already registered
        try:
            User.objects.get(user_id=user_register)
            raise forms.ValidationError("This User ID is already registered.")
        except User.DoesNotExist:
            pass
            
        return cleaned_data


class LoginForm(AuthenticationForm):
    class Meta:
        model = User
        fields = ('username', 'password')

class CitizenForm(forms.ModelForm):
    class Meta:
        model = Citizen
        fields = ['name', 'gender', 'dob', 'household', 'educational_qualification', 'income']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'dob': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'household': forms.Select(attrs={'class': 'form-control'}),
            'educational_qualification': forms.TextInput(attrs={'class': 'form-control'}),
            'income': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['household'].queryset = Household.objects.all()
        self.fields['household'].empty_label = "Select a household"

class AssetForm(forms.ModelForm):
    installation_date = forms.DateField(
        widget=forms.DateInput(
            attrs={
                'type': 'date',
                'placeholder': 'YYYY-MM-DD',
                'class': 'form-control'
            }
        )
    )

    class Meta:
        model = Asset
        fields = ['type', 'location', 'installation_date']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['type'].widget.attrs.update({'class': 'form-control'})
        self.fields['location'].widget.attrs.update({'class': 'form-control'})

class WelfareSchemeForm(forms.ModelForm):
    class Meta:
        model = WelfareScheme
        fields = ['name', 'description', 'budget_allocation']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].widget.attrs.update({'class': 'form-control'})
        self.fields['description'].widget.attrs.update({'class': 'form-control'})
        self.fields['budget_allocation'].widget.attrs.update({'class': 'form-control'})

class LandRecordForm(forms.ModelForm):
    class Meta:
        model = LandRecord
        fields = ['citizen', 'area_acres', 'land_type']
        widgets = {
            'citizen': forms.Select(attrs={'class': 'form-control'}),
            'area_acres': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'land_type': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['citizen'].queryset = Citizen.objects.all()
        self.fields['citizen'].empty_label = "Select a citizen"
        self.fields['land_type'].queryset = LandRecord.LAND_TYPES
        self.fields['land_type'].empty_label = "Select a land type"

class SchemeEnrollmentForm(forms.ModelForm):
    class Meta:
        model = SchemeEnrollment
        fields = ['citizen', 'scheme', 'enrollment_date']
        widgets = {
            'citizen': forms.Select(attrs={'class': 'form-control'}),
            'scheme': forms.Select(attrs={'class': 'form-control'}),
            'enrollment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['citizen'].queryset = Citizen.objects.all()
        self.fields['citizen'].empty_label = "Select a citizen"
        self.fields['scheme'].queryset = WelfareScheme.objects.all()
        self.fields['scheme'].empty_label = "Select a scheme"

class AgricultureDataForm(forms.ModelForm):
    class Meta:
        model = Agriculture_Data
        fields = ['land_record', 'crop_type', 'yield_kg', 'revenue', 'season', 'year']
        widgets = {
            'land_record': forms.Select(attrs={'class': 'form-control'}),
            'crop_type': forms.Select(attrs={'class': 'form-control'}),
            'season': forms.Select(attrs={'class': 'form-control'}),
            'year': forms.NumberInput(attrs={'class': 'form-control'}),
            'yield_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
            'revenue': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['land_record'].queryset = LandRecord.objects.filter(land_type='agricultural')   
        self.fields['land_record'].empty_label = "Select a land record"
        self.fields['season'].queryset = Agriculture_Data.SEASON_CHOICES
        self.fields['season'].empty_label = "Select a season"
        self.fields['crop_type'].queryset = Agriculture_Data.CROP_CHOICES
        self.fields['crop_type'].empty_label = "Select a crop type"

class CensusDataForm(forms.ModelForm):
    class Meta:
        model = CensusData
        fields = ['citizen', 'event_type', 'event_date', 'details']
        widgets = {
            'citizen': forms.Select(attrs={'class': 'form-control'}),
            'event_type': forms.Select(attrs={'class': 'form-control'}),
            'event_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'details': forms.Textarea(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['citizen'].queryset = Citizen.objects.all()
        self.fields['citizen'].empty_label = "Select a citizen"
        self.fields['event_type'].queryset = CensusData.EVENT_TYPES
        self.fields['event_type'].empty_label = "Select an event type"

class EnvironmentalDataForm(forms.ModelForm):
    class Meta:
        model = EnvironmentalData
        fields = ['data_type', 'value', 'unit', 'year']
        widgets = {
            'data_type': forms.Select(attrs={'class': 'form-control'}),
            'value': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
            'unit': forms.Select(attrs={'class': 'form-control'}),
            'year': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['data_type'].queryset = EnvironmentalData.DATA_TYPES
        self.fields['data_type'].empty_label = "Select a data type"
        self.fields['unit'].queryset = EnvironmentalData.UNIT_CHOICES
        self.fields['unit'].empty_label = "Select a unit"

class VaccinationForm(forms.ModelForm):
    class Meta:
        model = Vaccination
        fields = ['citizen', 'vaccine_type', 'date_administered']
        widgets = {
            'citizen': forms.Select(attrs={'class': 'form-control'}),
            'vaccine_type': forms.Select(attrs={'class': 'form-control'}),
            'date_administered': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['citizen'].queryset = Citizen.objects.all()
        self.fields['citizen'].empty_label = "Select a citizen"
        self.fields['vaccine_type'].queryset = Vaccination.VACCINE_TYPES
        self.fields['vaccine_type'].empty_label = "Select a vaccine type"
    
class TaxForm(forms.ModelForm):
    class Meta:
        model = Tax
        fields = ['citizen', 'tax_type', 'amount', 'assessment_year', 'payment_status']
        widgets = {
            'citizen': forms.Select(attrs={'class': 'form-control'}),
            'tax_type': forms.Select(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
            'assessment_year': forms.TextInput(attrs={'class': 'form-control'}),
            'payment_status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['citizen'].queryset = Citizen.objects.all()
        self.fields['citizen'].empty_label = "Select a citizen"
        self.fields['tax_type'].queryset = Tax.TAX_TYPES
        self.fields['tax_type'].empty_label = "Select a tax type"
        self.fields['payment_status'].queryset = Tax.TAX_PAYMENT_STATUS
        self.fields['payment_status'].empty_label = "Select a payment status"

class IncomeForm(forms.ModelForm):
    class Meta:
        model = Income
        fields = ['source', 'amount', 'date_received', 'description', 'received_by', 'reference_number']
        widgets = {
            'source': forms.Select(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
            'date_received': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control'}),
            'received_by': forms.Select(attrs={'class': 'form-control'}),
            'reference_number': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['received_by'].queryset = Employee.objects.all()
        self.fields['received_by'].empty_label = "Select an employee"
        self.fields['source'].queryset = Income.INCOME_SOURCES
        self.fields['source'].empty_label = "Select an income source"

class ExpenditureForm(forms.ModelForm):
    class Meta:
        model = Expenditure
        fields = ['type', 'amount', 'date', 'description', 'approved_by', 'bill_number']
        widgets = {
            'type': forms.Select(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '1'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'form-control'}),
            'approved_by': forms.Select(attrs={'class': 'form-control'}),
            'bill_number': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['approved_by'].queryset = Employee.objects.all()
        self.fields['approved_by'].empty_label = "Select an employee"
        self.fields['type'].queryset = Expenditure.EXPENDITURE_TYPES
        self.fields['type'].empty_label = "Select an expenditure type"

class HouseholdForm(forms.ModelForm):
    class Meta:
        model = Household
        fields = ['address']
        widgets = {
            'address': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['address'].widget.attrs.update({'class': 'form-control'})

