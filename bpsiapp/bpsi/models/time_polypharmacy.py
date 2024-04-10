from django.db import models
from django.contrib.postgres.fields import ArrayField

class TimeTotalPolypharmacyEvent(models.Model):
    user_id = models.CharField(max_length=35)
    gender = models.CharField(max_length=1) 
    age_group = models.CharField(max_length=7)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    dispensed_drugs = ArrayField(models.CharField(max_length=40))
    prescription_ids = ArrayField(models.CharField(max_length=45))
    dispensation_ids = ArrayField(models.CharField(max_length=48))
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    regular_price = models.DecimalField(max_digits=7, decimal_places=2)
    copayment = models.DecimalField(max_digits=7, decimal_places=2)
    med_specialties = ArrayField(models.CharField(max_length=45))
    spec_groups = ArrayField(models.CharField(max_length=30))
    spec_majors = ArrayField(models.CharField(max_length=30))
    
    class Meta:
        db_table = "bpsi_time_total_polypharmacy_event"
        
class TimeSameClassPolypharmacyEvent(models.Model):
    user_id = models.CharField(max_length=35)
    gender = models.CharField(max_length=1) 
    age_group = models.CharField(max_length=7)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    drug_class = models.CharField(max_length=25)
    dispensed_drugs = ArrayField(models.CharField(max_length=40))
    prescription_ids = ArrayField(models.CharField(max_length=45))
    dispensation_ids = ArrayField(models.CharField(max_length=48))
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    regular_price = models.DecimalField(max_digits=7, decimal_places=2)
    copayment = models.DecimalField(max_digits=7, decimal_places=2)
    med_specialties = ArrayField(models.CharField(max_length=45))
    spec_groups = ArrayField(models.CharField(max_length=30))
    spec_majors = ArrayField(models.CharField(max_length=30))
    
    class Meta:
        db_table = "bpsi_time_same_class_polypharmacy_event"
        
class TimeMultiClassPolypharmacyEvent(models.Model):
    user_id = models.CharField(max_length=35)
    gender = models.CharField(max_length=1) 
    age_group = models.CharField(max_length=7)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    dispensed_drug_classes = ArrayField(models.CharField(max_length=25))
    prescription_ids = ArrayField(models.CharField(max_length=45))
    dispensation_ids = ArrayField(models.CharField(max_length=48))
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    regular_price = models.DecimalField(max_digits=7, decimal_places=2)
    copayment = models.DecimalField(max_digits=7, decimal_places=2)
    med_specialties = ArrayField(models.CharField(max_length=45))
    spec_groups = ArrayField(models.CharField(max_length=30))
    spec_majors = ArrayField(models.CharField(max_length=30))
    
    class Meta:
        db_table = "bpsi_time_multi_class_polypharmacy_event"