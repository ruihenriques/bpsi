from django.db import models

class PrescriptionDetails(models.Model):
    id = models.CharField(max_length=40, primary_key=True)
    week = models.PositiveSmallIntegerField()
    year = models.PositiveSmallIntegerField()
    age_group = models.CharField(max_length=7) # This might change with time!
    gender = models.CharField(max_length=1) # This might change with time (transgender people)!
    location_id = models.CharField(max_length=35)

    class Meta:
        ordering = ("user_id", "week", "year")

class Prescription(models.Model):
    prescription_id = models.CharField(max_length=45)
    original_details_id = models.CharField(max_length=40)
    real_details_id = models.CharField(max_length=40)
    user_id = models.CharField(max_length=35)
    med_specialty = models.CharField(max_length=45)
    box_id = models.PositiveSmallIntegerField()
    prescribed_qty = models.PositiveSmallIntegerField()
    dispensed_qty = models.PositiveSmallIntegerField()
    regular_price = models.DecimalField(max_digits=7, decimal_places=2, null=True)
    copayment = models.DecimalField(max_digits=7, decimal_places=2, null=True)

    class Meta:
        ordering = ("prescription_id", "box_id")