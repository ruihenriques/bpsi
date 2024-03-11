from django.db import models

class MedicalSpecialty(models.Model):
    name = models.CharField(max_length=45, primary_key=True)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)

    class Meta:
        ordering = ("name",)