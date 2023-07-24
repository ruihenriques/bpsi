from django.db import models

class Prescription(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    user = models.ForeignKey("User", on_delete=models.CASCADE)
    pickup_location = models.ForeignKey("Location", on_delete=models.CASCADE)
    week = models.IntegerField()
    year = models.IntegerField()

    class Meta:
        ordering = ("user", "week", "year")

class PrescriptionDrug(models.Model):
    pass # TODO