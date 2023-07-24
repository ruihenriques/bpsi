from django.db import models

class User(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    age_group = models.CharField(max_length=7, null=True) # This might change with time!
    gender = models.CharField(max_length=1, null=True)

    class Meta:
        ordering = ("id",)