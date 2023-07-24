from django.db import models

class Location(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    municipality = models.ForeignKey("Municipality", on_delete=models.CASCADE)

    class Meta:
        ordering = ("municipality", "id")