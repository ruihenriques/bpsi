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
    pop_male_18_to_29 = models.PositiveIntegerField()
    pop_male_30_to_39 = models.PositiveIntegerField()
    pop_male_40_to_49 = models.PositiveIntegerField()
    pop_male_50_to_59 = models.PositiveIntegerField()
    pop_male_60_to_69 = models.PositiveIntegerField()
    pop_male_70_to_79 = models.PositiveIntegerField()
    pop_male_80_plus = models.PositiveIntegerField()
    pop_female_18_to_29 = models.PositiveIntegerField()
    pop_female_30_to_39 = models.PositiveIntegerField()
    pop_female_40_to_49 = models.PositiveIntegerField()
    pop_female_50_to_59 = models.PositiveIntegerField()
    pop_female_60_to_69 = models.PositiveIntegerField()
    pop_female_70_to_79 = models.PositiveIntegerField()
    pop_female_80_plus = models.PositiveIntegerField()
    
    class Meta:
        unique_together = ("municipality", "district", "year")
        ordering = ("year", "municipality", "district")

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