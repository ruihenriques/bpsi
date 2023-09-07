from django.db import models

class Municipality(models.Model):
    name = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.ForeignKey("Nuts3", on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ("name", "district")
        ordering = ("name", "district")
        
class MunicipalityPopulation(models.Model):
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    year = models.PositiveIntegerField()
    gender = models.CharField(max_length=1)
    age_group = models.CharField(max_length=7)
    population = models.PositiveIntegerField()
    
    class Meta:
        unique_together = ("year", "municipality", "district", "age_group", "gender")
        ordering = ("year", "municipality", "district", "age_group", "gender")

class Nuts3(models.Model):
    name = models.CharField(max_length=30, primary_key=True)
    nuts2 = models.ForeignKey("Nuts2", on_delete=models.CASCADE)

    class Meta:
        ordering = ("name",)

class Nuts2(models.Model):
    name = models.CharField(max_length=30, primary_key=True)
    nuts1 = models.CharField(max_length=30)

    class Meta:
        ordering = ("name",)