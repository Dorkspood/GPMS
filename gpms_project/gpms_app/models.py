from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db.models import Sum, Q
from django.utils import timezone

class UserRegister(models.Model):
    ROLE_CHOICES = (
        ('citizen', 'Citizen'),
        ('employee', 'Employee'),
        ('monitor', 'Monitor'),
        ('admin', 'Admin'),
    )
    user_id = models.AutoField(primary_key=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user_id} - {self.role}"

class CustomUserManager(BaseUserManager):
    def create_user(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError('The Username field must be set')
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        
        # Create a UserRegister entry for the superuser if not provided
        if 'user_id' not in extra_fields:
            user_register = UserRegister.objects.create(role='admin')  
            extra_fields['user_id'] = user_register

        return self.create_user(username, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    username = models.CharField(max_length=100, unique=True, primary_key=True)
    user_id = models.ForeignKey(UserRegister, on_delete=models.CASCADE)
    role = models.CharField(max_length=10)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.username
    
class Household(models.Model):
    household_id = models.AutoField(primary_key=True)
    address = models.TextField()

    def total_income(self):
        return self.citizen_set.aggregate(Sum('income'))['income__sum'] or 0

    def __str__(self):
        return f"Household {self.household_id}"

class Citizen(models.Model):
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]

    EDUCATION_CHOICES = (
        ('illiterate', 'Illiterate'),
        ('primary', 'Primary'),
        ('secondary', 'Secondary'),
        ('10th', '10th Class'),
        ('12th', '12th Class'),
        ('graduate', 'Graduate'),
        ('post_graduate', 'Post-Graduate'),
        ('other', 'Other'),
    )

    citizen_id = models.OneToOneField(UserRegister, on_delete=models.CASCADE, primary_key=True, limit_choices_to=Q(role='citizen'))
    name = models.CharField(max_length=100)
    gender = models.CharField(max_length=15, choices=GENDER_CHOICES)
    dob = models.DateField(default=timezone.now)
    household = models.ForeignKey(Household, on_delete=models.SET_NULL, null=True)
    educational_qualification = models.CharField(max_length=100, default='Not specified', choices=EDUCATION_CHOICES)
    income = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.citizen_id.user_id} - {self.name}"


class Employee(models.Model):
    ROLE_CHOICES = [
        ('Pradhan', 'Pradhan'),
        ('Secretary', 'Secretary'),
        ('Member', 'Member'),
        ('clerk', 'Clerk'),
        ('other', 'Other'),
    ]

    employee_id = models.OneToOneField(
        UserRegister, 
        on_delete=models.CASCADE, 
        primary_key=True,
        limit_choices_to=Q(role='employee')
    )
    citizen = models.ForeignKey(Citizen, on_delete=models.CASCADE, null=True, blank=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='Member')

    def __str__(self):
        return f"{self.employee_id.user_id} - {self.citizen.name if self.citizen else 'Unknown'} - {self.role}"


class Monitor(models.Model):
    monitor_id = models.OneToOneField(UserRegister, on_delete=models.CASCADE, primary_key=True, limit_choices_to=Q(role='monitor'))
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
    
class Asset(models.Model):
    ASSET_TYPES = (
        ('street light', 'Street Light'),
        ('building', 'Building'),
        ('road', 'Road'),
        ('park', 'Park'),
        ('water pump', 'Water Pump'),
        ('other', 'Other'),
    )
    asset_id = models.AutoField(primary_key=True)
    type = models.CharField(max_length=100, choices=ASSET_TYPES)
    location = models.TextField()
    installation_date = models.DateField()

    def __str__(self):
        return f"{self.type} at {self.location}"

class WelfareScheme(models.Model):
    scheme_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField()
    budget_allocation = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return self.name
    
class LandRecord(models.Model):

    LAND_TYPES = (
        ('agricultural', 'Agricultural'),
        ('non_agricultural', 'Non-Agricultural'),
        ('other', 'Other'),
    )
    
    land_id = models.AutoField(primary_key=True)
    citizen = models.ForeignKey(Citizen, on_delete=models.CASCADE, related_name='land_records')
    area_acres = models.DecimalField(max_digits=10, decimal_places=2)
    land_type = models.CharField(max_length=20, choices=LAND_TYPES)

    def __str__(self):
        return f"Land {self.land_id} - {self.citizen.name}"
    
class SchemeEnrollment(models.Model):
    enrollment_id = models.AutoField(primary_key=True)
    citizen = models.ForeignKey(Citizen, on_delete=models.CASCADE, related_name='scheme_enrollments')
    scheme = models.ForeignKey(WelfareScheme, on_delete=models.CASCADE, related_name='enrollments')
    enrollment_date = models.DateField()

    def __str__(self):
        return f"{self.citizen.name} - {self.scheme.name}"

class Agriculture_Data(models.Model):
    """Model for agriculture data based on schema"""

    CROP_CHOICES = (
        ('rice', 'Rice'),
        ('wheat', 'Wheat'),
        ('cotton', 'Cotton'),
        ('vegetables', 'Vegetables'),
        ('fruits', 'Fruits'),
        ('other', 'Other'),
    )

    SEASON_CHOICES = (
        ('kharif', 'Kharif'),
        ('rabi', 'Rabi'),
        ('other', 'Other'),
    )

    data_id = models.AutoField(primary_key=True)
    land_record = models.ForeignKey(LandRecord, on_delete=models.CASCADE, related_name='agriculture_data', limit_choices_to=Q(land_type='agricultural'))
    crop_type = models.CharField(max_length=20, choices=CROP_CHOICES)
    yield_kg = models.DecimalField(max_digits=8, decimal_places=2)
    revenue = models.DecimalField(max_digits=12, decimal_places=2)
    season = models.CharField(max_length=20, choices=SEASON_CHOICES)
    year = models.IntegerField()

    def __str__(self):
        return f"{self.land_record.citizen.name}'s {self.crop_type} - {self.year} - {self.season}"

class Vaccination(models.Model):
    VACCINE_TYPES = (
        ('covid19', 'Covid-19'),
        ('polio', 'Polio'),
        ('hepatitis', 'Hepatitis'),
        ('tetanus', 'Tetanus'),
        ('mmr', 'MMR'),
        ('other', 'Other'),
    )
    
    vaccination_id = models.AutoField(primary_key=True)
    citizen = models.ForeignKey(Citizen, on_delete=models.CASCADE, related_name='vaccinations')
    vaccine_type = models.CharField(max_length=20, choices=VACCINE_TYPES)
    date_administered = models.DateField()
    
    def __str__(self):
        return f"{self.citizen.name} - {self.get_vaccine_type_display()} on {self.date_administered}"
    
class Tax(models.Model):
    TAX_TYPES = (
        ('property', 'Property Tax'),
        ('water', 'Water Tax'),
        ('sanitation', 'Sanitation Tax'),
        ('land', 'Land Tax'),
        ('other', 'Other Tax'),
    )

    TAX_PAYMENT_STATUS = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
    )
    
    tax_id = models.AutoField(primary_key=True)
    citizen = models.ForeignKey(Citizen, on_delete=models.CASCADE, related_name='taxes')
    tax_type = models.CharField(max_length=20, choices=TAX_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    assessment_year = models.IntegerField()  # Format: 2023-24
    payment_status = models.CharField(max_length=20, default='Pending', choices=TAX_PAYMENT_STATUS)
    
    def __str__(self):
        return f"{self.citizen.name} - {self.get_tax_type_display()} ({self.assessment_year})"


class Income(models.Model):
    INCOME_SOURCES = (
        ('tax', 'Tax Collection'),
        ('grant', 'Government Grant'),
        ('donation', 'Donation'),
        ('fee', 'Service Fee'),
        ('other', 'Other'),
    )
    
    income_id = models.AutoField(primary_key=True)
    source = models.CharField(max_length=20, choices=INCOME_SOURCES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date_received = models.DateField()
    description = models.TextField()
    received_by = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='incomes_recorded')
    reference_number = models.CharField(max_length=50, blank=True)
    
    def __str__(self):
        return f"{self.get_source_display()} - ₹{self.amount} on {self.date_received}"

class Expenditure(models.Model):
    EXPENDITURE_TYPES = (
        ('development', 'Development Work'),
        ('salary', 'Salary'),
        ('maintenance', 'Maintenance'),
        ('welfare', 'Welfare Scheme'),
        ('administrative', 'Administrative Expense'),
        ('other', 'Other'),
    )
    
    expenditure_id = models.AutoField(primary_key=True)
    type = models.CharField(max_length=20, choices=EXPENDITURE_TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    description = models.TextField()
    approved_by = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='expenditures_approved')
    bill_number = models.CharField(max_length=50, blank=True)
    
    def __str__(self):
        return f"{self.get_type_display()} - ₹{self.amount} on {self.date}"

class CensusData(models.Model):
    """Model for census data based on schema"""
    EVENT_TYPES = (
        ('birth', 'Birth'),
        ('death', 'Death'),
        ('marriage', 'Marriage'),
        ('divorce', 'Divorce'),
        ('migration_in', 'Migration In'),
        ('migration_out', 'Migration Out'),
    )
    
    id = models.AutoField(primary_key=True)
    citizen = models.ForeignKey(Citizen, on_delete=models.CASCADE, related_name='census_events', null=True, blank=True)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES)
    event_date = models.DateField()
    details = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.get_event_type_display()} on {self.event_date}"

class EnvironmentalData(models.Model):
    """Model for environmental data"""
    DATA_TYPES = (
        ('rainfall', 'Rainfall'),
        ('temperature', 'Temperature'),
        ('air_quality', 'Air Quality'),
        ('water_quality', 'Water Quality'),
        ('other', 'Other'),
    )
    
    UNIT_CHOICES = (
        ('mm', 'mm'),
        ('C', 'C'),
        ('ppm', 'ppm'),
        ('other', 'Other'),
    )
    
    data_id = models.AutoField(primary_key=True)
    data_type = models.CharField(max_length=20, choices=DATA_TYPES)
    value = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES)
    year = models.IntegerField()
    
    def __str__(self):
        return f"{self.get_data_type_display()} at {self.location}: {self.value} {self.unit}"
Report
College Festival Management Web
Application Development
Sampreeth ke Trophies
Sourodeep Datta (21CS10064)
Yash Kumar (21CS30059)
Ashwin Prasanth (21CS30009)
Sampreeth R S (21CS30038)
Yash Sirvi (21CS10083)
1 Overview
The College Cultural Festival Management Web Application aims to provide a comprehensive platform
for managing various aspects of a university cultural festival. The system caters to different user roles
including external participants, students, volunteers, organizers, and database administrators. The system
facilitates event browsing, registration, volunteer management, logistics handling, and real-time updates
on event winners. This report outlines the design and implementation details of the system.
2 Technology Stack
• Backend: PostgreSQL database with Django framework
• Frontend: Django templates using HTML and CSS
• Language: Python for backend development
3 Schema Design
The schema designed for the system includes tables to store information about events, participants, volunteers,
organizers, logistics, and user accounts. Additional tables are included as necessary to support
specific functionalities. Below are all the entities used and their attributes:
• Events
• External Participants
• Students
• Users
• Venues
• Volunteers
• Accommodations
• Event results
• Organizer keys
• Participant accommodations
2
Figure 1: ER diagram
4 Forms
Front-end form interfaces are designed using Django templates with HTML and CSS. Forms are provided
for user registration, login, creation of an event, addition of winners by organizers. The forms
are intuitive and user-friendly, facilitating seamless interaction with the system. CSRF tokens have been
used to authenticate forms whenever necessary to prevent cross site forgery attempts by malicious users.
This token is included in forms to verify that the request is coming from the authenticated user on a form
meant for that user itself and not from a malicious source.
5 Roles
• Student: Used by students belonging to our organization. They may volunteer or register for events as
long as slots are available.
• Organizer: Used by organizers assigned to the events. They need to obtain a unique organizer key from
the database administrator before registering on the website. They can view the logistics of the events
they are managing, add/modify the results of events, and create new events.
• External Participant: Used by students of other organizations, they can view events, register for them,
and view details of events they have already registered for.
• Database administrator: Has absolute control over the database, can add/delete various users, events
and modify their details, also needs to manage organizer keys to provide keys to only trusted organizers
to maintain website security.
3
6 Access Control
Each page on our website requires the user to be logged in before he can access the page. Before any page
is rendered, the role of the currently logged-in user is checked in order to make sure they have rights to
access the page. Accessing any page using cross site requests redirects the user to their home page.
7 Triggers/Queries
We have used Django backend processing to process SQL queries and set up triggers, no explicit SQL
queries or triggers have been used. The implementations of triggers are functionality dependent. For
example:
• In admin, When creating and saving models (objects), we have overridden the save function in order to
implement appropriate constraint checks and allocate resources (such as accommodation) when required.
• During OTP authentication, we have a separate thread running, that validates the OTP and deletes
unverified accounts.
• We have also used signals to handle necessary updates when particular models are saved / deleted.
These get mapped to triggers in the database.
Figure 2: Snippet of code used to define a signal
8 Features provided
External Participant
• Register with OTP
• View Events
• Register for event (if slots available)
• View details of registered events
• View Accommodation details
Student
• Register with OTP
• View Events
• Register for event (if slots available)
• Volunteer for events (if not registered for that event)
• View details of registered and volunteered events
Organizer
• Register with unique Organizer key only known to database administrator
4
• View events organized by the current organizer
• Add results for events
• View logistics of events
Database Administrator
• Access the entire database and its relations
• Can create / modify / delete entities
• Can filter / sort / search in different relations by appropriate attributes
9 Extra Features
• Organizer keys to prevent any user from registering as organizers.
• OTP-based registration employing multi-threading for OTP authentication and user deletion upon timeout,
thereby enhancing security measures and mitigating bot-driven spam.
• CSRF tokens to prevent cross site forgery
• Dynamic views on all pages.
• Dynamic constraint checking, such as closing registration after maximum participants are registered.
• Storing passwords using sha256 encryption for added security.
10 Screenshots
Figure 3: External Participant Homepage
5
Figure 4: External Participant Homepage after Registering
6
Figure 5: Logistics Page for External Participant
7
Figure 6: Event Details page
Figure 7: External Participant Profile page
8
Figure 8: Student’s Homepage
Figure 9: Search filter in action
9
Figure 10: Student’s Volunteering Page
Figure 11: Student’s Profile Page
10
Figure 12: Organizer’s Home page
Figure 13: Organizer’s Event detail page
11
Figure 14: Organizer’s Add result page
Figure 15: Admin’s Home page
