from django.db import models

class AppointmentContact(models.Model):
    user_id = models.CharField(max_length=35)
    date = models.DateTimeField()
    location_id = models.CharField(max_length=35)
    #location = models.ForeignKey("Location", on_delete=models.CASCADE)

    class Meta:
        ordering = ("date",)

class PrimaryHealthcareContact(models.Model):
    user_id = models.CharField(max_length=35)
    date = models.DateTimeField()
    location_id = models.CharField(max_length=35)
    #location = models.ForeignKey("Location", on_delete=models.CASCADE)

    class Meta:
        ordering = ("date",)

class EmergencyContact(models.Model):
    user_id = models.CharField(max_length=35)
    date = models.DateTimeField()
    location_id = models.CharField(max_length=35)
    #location = models.ForeignKey("Location", on_delete=models.CASCADE)

    class Meta:
        ordering = ("date",)

class HospitalisationContact(models.Model):
    user_id = models.CharField(max_length=35)
    date = models.DateTimeField()
    location_id = models.CharField(max_length=35)
    #location = models.ForeignKey("Location", on_delete=models.CASCADE)

    class Meta:
        ordering = ("date",)