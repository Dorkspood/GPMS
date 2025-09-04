from django.contrib import admin
from .models import UserRegister, User, Citizen, Employee, Monitor, Household, Asset, WelfareScheme, LandRecord, Agriculture_Data, Vaccination, Tax, Income, Expenditure, CensusData, EnvironmentalData, SchemeEnrollment

admin.site.register(UserRegister)
admin.site.register(User)

admin.site.register(Citizen)
admin.site.register(Employee)
admin.site.register(Monitor)

admin.site.register(Household)
admin.site.register(Asset)
admin.site.register(WelfareScheme)
admin.site.register(LandRecord)
admin.site.register(Agriculture_Data)
admin.site.register(Vaccination)
admin.site.register(Tax)
admin.site.register(Income)
admin.site.register(Expenditure)
admin.site.register(CensusData)
admin.site.register(EnvironmentalData)
admin.site.register(SchemeEnrollment)
