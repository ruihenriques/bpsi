from django.db import models

class Prescription(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    user = models.ForeignKey("User", on_delete=models.CASCADE)
    week = models.IntegerField()
    year = models.IntegerField()
    pickup_location = models.ForeignKey("Location", on_delete=models.CASCADE)
    med_specialty = models.ForeignKey("MedicalSpecialty", on_delete=models.CASCADE)
    prescribed_qty = models.IntegerField()
    dispensed_qty = models.IntegerField()
    regular_price = models.DecimalField(max_digits=7, decimal_places=2,null=True)
    copayment = models.DecimalField(max_digits=7, decimal_places=2, null=True)

    class Meta:
        ordering = ("user", "week", "year")

class PrescriptionDrug(models.Model):
    prescription = models.ForeignKey("Prescription", on_delete=models.CASCADE)
    drug = models.CharField(max_length=35)
    mode = models.CharField(max_length=75)
    box = models.CharField(max_length=40)
    dosage_per_unit = models.CharField(max_length=20)

    class Meta:
        ordering = ("prescription", "drug", "mode", "box", "dosage_per_unit")
        unique_together = ("prescription", "drug", "mode", "box", "dosage_per_unit")