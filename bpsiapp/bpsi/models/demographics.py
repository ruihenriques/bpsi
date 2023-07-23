from django.db import models

class Municipality(models.Model):
    name = models.CharField(max_length=30, primary_key=True)
    district = models.CharField(max_length=20)
    nuts3 = models.ForeignKey("Nuts3", on_delete=models.CASCADE)
    #pop_total = models.PositiveIntegerField()
    #pop_male = models.PositiveIntegerField()
    #pop_female = models.PositiveIntegerField()
    #pop_18_29 = models.PositiveIntegerField()
    #pop_30_39 = models.PositiveIntegerField()
    #pop_40_49 = models.PositiveIntegerField()
    #pop_50_59 = models.PositiveIntegerField()
    #pop_60_69 = models.PositiveIntegerField()
    #pop_70_79 = models.PositiveIntegerField()
    #pop_80_over = models.PositiveIntegerField()

    class Meta:
        ordering = ("name", "district")

    def __str__(self):
        return self.name

class Nuts3(models.Model):
    name = models.CharField(max_length=30, primary_key=True)
    nuts2 = models.ForeignKey("Nuts2", on_delete=models.CASCADE)
    #pop_total = models.PositiveIntegerField()
    #pop_male = models.PositiveIntegerField()
    #pop_female = models.PositiveIntegerField()
    #pop_18_29 = models.PositiveIntegerField()
    #pop_30_39 = models.PositiveIntegerField()
    #pop_40_49 = models.PositiveIntegerField()
    #pop_50_59 = models.PositiveIntegerField()
    #pop_60_69 = models.PositiveIntegerField()
    #pop_70_79 = models.PositiveIntegerField()
    #pop_80_over = models.PositiveIntegerField()

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name

class Nuts2(models.Model):
    name = models.CharField(max_length=30, primary_key=True)
    nuts1 = models.ForeignKey("Nuts1", on_delete=models.CASCADE)
    #pop_total = models.PositiveIntegerField()
    #pop_male = models.PositiveIntegerField()
    #pop_female = models.PositiveIntegerField()
    #pop_18_29 = models.PositiveIntegerField()
    #pop_30_39 = models.PositiveIntegerField()
    #pop_40_49 = models.PositiveIntegerField()
    #pop_50_59 = models.PositiveIntegerField()
    #pop_60_69 = models.PositiveIntegerField()
    #pop_70_79 = models.PositiveIntegerField()
    #pop_80_over = models.PositiveIntegerField()

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name
    
class Nuts1(models.Model):
    name = models.CharField(max_length=30, primary_key=True)
    #pop_total = models.PositiveIntegerField()
    #pop_male = models.PositiveIntegerField()
    #pop_female = models.PositiveIntegerField()
    #pop_18_29 = models.PositiveIntegerField()
    #pop_30_39 = models.PositiveIntegerField()
    #pop_40_49 = models.PositiveIntegerField()
    #pop_50_59 = models.PositiveIntegerField()
    #pop_60_69 = models.PositiveIntegerField()
    #pop_70_79 = models.PositiveIntegerField()
    #pop_80_over = models.PositiveIntegerField()

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name