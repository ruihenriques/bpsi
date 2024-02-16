from django.contrib import admin
from .models import *

admin.site.register(MedicalSpecialty)
admin.site.register(MedicalSpecialtyGroup)

admin.site.register(Municipality)
admin.site.register(Nuts3)
admin.site.register(Nuts2)

admin.site.register(Location)

admin.site.register(Drug)
admin.site.register(DrugSubtype)
admin.site.register(DrugBox)

admin.site.register(PrescriptionInfo)
admin.site.register(PrescriptionDrugBox)

admin.site.register(AppointmentContact)
admin.site.register(PrimaryHealthcareContact)
admin.site.register(EmergencyContact)
admin.site.register(HospitalisationContact)

admin.site.register(PrescriptionMetricsView)
admin.site.register(PrescriptionUsersByDrugTypeView)
admin.site.register(PrescriptionUsersByDrugNameView)

admin.site.register(SameClassPolypharmacyView)
admin.site.register(MultiClassPolypharmacyView)
admin.site.register(TotalPolypharmacyView)

admin.site.register(SameClassPolypharmacyUsersView)
admin.site.register(MultiClassPolypharmacyUsersView)
admin.site.register(TotalPolypharmacyUsersView)

admin.site.register(AggregatedPrescriptionsByUserView)

admin.site.register(PopulationDemographicsView)

admin.site.register(FullDispensationMetrics)