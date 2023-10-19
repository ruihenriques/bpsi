from django.db import models

class Prescription(models.Model):
    prescription_id = models.CharField(max_length=35)
    user = models.CharField(max_length=35)
    week = models.PositiveSmallIntegerField()
    year = models.PositiveSmallIntegerField()
    age_group = models.CharField(max_length=7) # This might change with time!
    gender = models.CharField(max_length=1) # This might change with time (transgender people)!
    prescription_location_id = models.CharField(max_length=35)
    #prescription_location = models.ForeignKey("Location", on_delete=models.CASCADE)
    med_specialty = models.CharField(max_length=45)
    #med_specialty = models.ForeignKey("MedicalSpecialty", on_delete=models.CASCADE)

    class Meta:
        ordering = ("user", "week", "year")

class PrescriptionDrug(models.Model):
    prescription_id = models.CharField(max_length=45)
    #prescription = models.ForeignKey("Prescription", on_delete=models.CASCADE)
    box_id = models.PositiveSmallIntegerField()
    prescribed_qty = models.PositiveSmallIntegerField()
    dispensed_qty = models.PositiveSmallIntegerField()
    regular_price = models.DecimalField(max_digits=7, decimal_places=2, null=True)
    copayment = models.DecimalField(max_digits=7, decimal_places=2, null=True)

    class Meta:
        ordering = ("prescription_id", "box_id")