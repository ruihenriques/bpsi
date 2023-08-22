from django.db import models

class Prescription(models.Model):
    prescription_id = models.CharField(max_length=35, unique=True)
    user = models.CharField(max_length=35)
    week = models.IntegerField()
    year = models.IntegerField()
    age_group = models.CharField(max_length=7, null=True) # This might change with time!
    gender = models.CharField(max_length=1, null=True) # This might change with time (transgender people)!
    prescription_location_id = models.CharField(max_length=35)
    #prescription_location = models.ForeignKey("Location", on_delete=models.CASCADE)
    med_specialty = models.CharField(max_length=35)
    #med_specialty = models.ForeignKey("MedicalSpecialty", on_delete=models.CASCADE)

    class Meta:
        ordering = ("user", "week", "year")

class PrescriptionDrug(models.Model):
    prescription_id = models.CharField(max_length=35)
    #prescription = models.ForeignKey("Prescription", on_delete=models.CASCADE)
    drug = models.CharField(max_length=35)
    mode = models.CharField(max_length=75)
    box = models.CharField(max_length=40)
    dosage_per_unit = models.CharField(max_length=20)
    prescribed_qty = models.IntegerField()
    dispensed_qty = models.IntegerField()
    regular_price = models.DecimalField(max_digits=7, decimal_places=2, null=True)
    copayment = models.DecimalField(max_digits=7, decimal_places=2, null=True)

    class Meta:
        ordering = ("prescription_id", "drug", "mode", "box", "dosage_per_unit")