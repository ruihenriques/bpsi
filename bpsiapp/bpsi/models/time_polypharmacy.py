from django.db import models

class TimeTotalPolypharmacyEvent(models.Model):
    event_id = models.PositiveSmallIntegerField()
    drug = models.CharField(max_length=40)
    prescription_id = models.CharField(max_length=45)
    dispensation_id = models.CharField(max_length=48) # prescription_id + counter for repeated dispensations
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    user_id = models.CharField(max_length=35)
    age_group = models.CharField(max_length=7)
    gender = models.CharField(max_length=1)
    
    class Meta:
        db_table = "bpsi_time_total_polypharmacy_event"
    
class TimeSameClassPolypharmacyEvent(models.Model):
    event_id = models.PositiveSmallIntegerField()
    drug = models.CharField(max_length=40)
    drug_class = models.CharField(max_length=45)
    prescription_id = models.CharField(max_length=45)
    dispensation_id = models.CharField(max_length=48) # prescription_id + counter for repeated dispensations
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    user_id = models.CharField(max_length=35)
    age_group = models.CharField(max_length=7)
    gender = models.CharField(max_length=1)
    
    class Meta:
        db_table = "bpsi_same_class_polypharmacy_event"
    
class TimeMultiClassPolypharmacyEvent(models.Model):
    event_id = models.PositiveSmallIntegerField()
    drug_class = models.CharField(max_length=45)
    prescription_id = models.CharField(max_length=45)
    dispensation_id = models.CharField(max_length=48) # prescription_id + counter for repeated dispensations
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    user_id = models.CharField(max_length=35)
    age_group = models.CharField(max_length=7)
    gender = models.CharField(max_length=1)
    
    class Meta:
        db_table = "bpsi_multi_class_polypharmacy_event"