from django.db import models

class PrescriptionInfo(models.Model):
    prescription_id = models.CharField(max_length=45)
    week = models.PositiveSmallIntegerField()
    year = models.PositiveSmallIntegerField()
    user_id = models.CharField(max_length=35)
    age_group = models.CharField(max_length=7) # This might change with time!
    gender = models.CharField(max_length=1) # This might change with time (transgender people)!
    location_id = models.CharField(max_length=35)
    med_specialty = models.CharField(max_length=45)

class PrescriptionDrugBox(models.Model):
    prescription_id = models.CharField(max_length=45)
    box_id = models.PositiveSmallIntegerField()
    prescribed_qty = models.PositiveSmallIntegerField()
    dispensed_qty = models.PositiveSmallIntegerField()
    regular_price = models.DecimalField(max_digits=7, decimal_places=2, null=True)
    copayment = models.DecimalField(max_digits=7, decimal_places=2, null=True)

    class Meta:
        ordering = ("prescription_id", "box_id")

class DispensationInfo(models.Model):
    prescription_id = models.CharField(max_length=45)
    dispensation_id = models.CharField(max_length=48) # prescription_id + counter for repeated dispensations
    week = models.PositiveSmallIntegerField()
    year = models.PositiveSmallIntegerField()
    user_id = models.CharField(max_length=35)
    age_group = models.CharField(max_length=7)
    gender = models.CharField(max_length=1)
    location_id = models.CharField(max_length=35)
    med_specialty = models.CharField(max_length=45)
    box_id = models.PositiveSmallIntegerField()
    dispensed_qty = models.PositiveSmallIntegerField()
    regular_price = models.DecimalField(max_digits=7, decimal_places=2, null=True)
    copayment = models.DecimalField(max_digits=7, decimal_places=2, null=True)

    class Meta:
        ordering = ("prescription_id", "dispensation_id")
        
class DrugEstimatedPeriodOfExposure(models.Model):
    drug = models.CharField(max_length=40, primary_key=True)
    drug_class = models.CharField(max_length=45)
    drug_subclass = models.CharField(max_length=25)
    quantile = models.DecimalField(max_digits=3, decimal_places=2)
    period = models.FloatField()