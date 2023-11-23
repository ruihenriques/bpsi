from django.db import models

class Drug(models.Model):
    name = models.CharField(max_length=40, primary_key=True)
    atc_code = models.CharField(max_length=7, unique=True)
    drug_subtype = models.ForeignKey("DrugSubtype", on_delete=models.CASCADE)
    notes = models.TextField(null=True)
    ddd = models.CharField(max_length=10)

    class Meta:
        ordering = ("name",)

class DrugSubtype(models.Model):
    name = models.CharField(max_length=25, primary_key=True)
    drug_type = models.CharField(max_length=25)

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