from django.db import models

class TimeTotalPolypharmacyDispensation(models.Model):
    dispensation_id = models.CharField(max_length=48)
    
    class Meta:
        db_table = "bpsi_time_total_polypharmacy_dispensation"
        
class TimeSameClassPolypharmacyDispensation(models.Model):
    drug_class = models.CharField(max_length=25)
    dispensation_id = models.CharField(max_length=48)
    
    class Meta:
        db_table = "bpsi_time_same_class_polypharmacy_dispensation"
        
class TimeMultiClassPolypharmacyDispensation(models.Model):
    dispensation_id = models.CharField(max_length=48)
    
    class Meta:
        db_table = "bpsi_time_multi_class_polypharmacy_dispensation"