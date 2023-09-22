from django.db import models

class MedicalSpecialty(models.Model):
    name = models.CharField(max_length=45, primary_key=True)
    spec_group = models.ForeignKey("MedicalSpecialtyGroup", on_delete=models.CASCADE)

    class Meta:
        ordering = ("name",)

class MedicalSpecialtyGroup(models.Model):
    name = models.CharField(max_length=30, primary_key=True)
    spec_major = models.CharField(max_length=30)

    class Meta:
        ordering = ("name",)