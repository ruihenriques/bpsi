from django.db import models

class Drug(models.Model):
    name = models.CharField(max_length=40, primary_key=True)
    atc_code = models.CharField(max_length=7, unique=True)
    drug_class = models.CharField(max_length=45)
    drug_subclass = models.CharField(max_length=25)
    notes = models.TextField(null=True)
    ddd = models.CharField(max_length=20)

    class Meta:
        ordering = ("name",)

class DrugBox(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True)
    drug = models.ForeignKey("Drug", on_delete=models.CASCADE)
    mode = models.CharField(max_length=75)
    box = models.CharField(max_length=50)
    dosage_per_unit = models.CharField(max_length=20)
    total_dosage = models.DecimalField(max_digits=6, decimal_places=4) # Dosage in grams
    ddds_per_box = models.DecimalField(max_digits=6, decimal_places=3) # Might transform into a derived field

    class Meta:
        ordering = ("drug", "mode", "dosage_per_unit")
        unique_together = ("drug", "mode", "box", "dosage_per_unit")