from django.db import models

class TimeTotalPolypharmacyEvent(models.Model):
    event_id = models.PositiveIntegerField()
    year = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1)
    age_group = models.CharField(max_length=7)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    dispensation_id = models.CharField(max_length=48)
    prescription_count = models.PositiveSmallIntegerField()
    
    class Meta:
        db_table = "bpsi_time_total_polypharmacy_event"
        
class TimeSameClassPolypharmacyEvent(models.Model):
    event_id = models.PositiveIntegerField()
    year = models.PositiveSmallIntegerField()
    drug_class = models.CharField(max_length=25)
    gender = models.CharField(max_length=1) 
    age_group = models.CharField(max_length=7)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    dispensation_id = models.CharField(max_length=48)
    prescription_count = models.PositiveSmallIntegerField()
    
    class Meta:
        db_table = "bpsi_time_same_class_polypharmacy_event"
        
class TimeMultiClassPolypharmacyEvent(models.Model):
    event_id = models.PositiveIntegerField()
    year = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1) 
    age_group = models.CharField(max_length=7)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    dispensation_id = models.CharField(max_length=48)
    prescription_count = models.PositiveSmallIntegerField()
    
    class Meta:
        db_table = "bpsi_time_multi_class_polypharmacy_event"