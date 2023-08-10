from django.db import models

class Location(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    municipality = models.CharField(max_length=30, null=True)
    district = models.CharField(max_length=20, null=True)

    class Meta:
        ordering = ("municipality", "id")