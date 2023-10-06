from django.db import models

class Location(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    municipality_id = models.PositiveIntegerField()

    class Meta:
        ordering = ("municipality_id", "id")