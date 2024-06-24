from django.db import models, NotSupportedError
from django.contrib.postgres.fields import ArrayField

class PrescriptionMetricsView(models.Model):
    """This view generates an overview of the prescribed and dispensed drugs
    in the database, which can be used to collect metrics regarding drug
    prescription and dispensation by year, drug class, district, age group, gender, etc."""
    
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    drug_name = models.CharField(max_length=40)
    drug_subclass = models.CharField(max_length=25)
    drug_class = models.CharField(max_length=25)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    gender = models.CharField(max_length=1) # This might change with time (transgender people)!
    age_group = models.CharField(max_length=7) # This might change with time!
    sum_prescribed_qty = models.PositiveIntegerField()
    sum_dispensed_qty = models.PositiveIntegerField()
    sum_prescribed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_regular_price = models.DecimalField(max_digits=12, decimal_places=2)
    sum_copayment = models.DecimalField(max_digits=12, decimal_places=2)
    prescription_count = models.PositiveIntegerField()

    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_prescription_metrics_view"

class PrescriptionUsersByDrugClassView(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    drug_class = models.CharField(max_length=25)
    gender = models.CharField(max_length=1)
    user_count = models.PositiveIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_users_drugclass_view"
             
class PrescriptionUsersByDrugNameView(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    drug_class = models.CharField(max_length=25)
    drug_name = models.CharField(max_length=40)
    gender = models.CharField(max_length=1)
    user_count = models.PositiveIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_users_drugname_view"

class SameClassPolypharmacyView(models.Model):
    
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    drug_class = models.CharField(max_length=25)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    gender = models.CharField(max_length=1)
    age_group = models.CharField(max_length=7)
    prescribed_drugs = models.CharField()
    count_prescribed_drugs = models.PositiveIntegerField()
    sum_prescribed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_regular_price = models.DecimalField(max_digits=7, decimal_places=2)
    sum_copayment = models.DecimalField(max_digits=7, decimal_places=2)
    event_count = models.PositiveIntegerField()

    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_same_class_polypharmacy_view"
        
class MultiClassPolypharmacyView(models.Model):
    
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    gender = models.CharField(max_length=1)
    age_group = models.CharField(max_length=7)
    prescribed_drug_classes = models.CharField()
    prescribed_drugs = models.CharField()
    count_prescribed_drug_classes = models.PositiveIntegerField()
    sum_prescribed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_regular_price = models.DecimalField(max_digits=7, decimal_places=2)
    sum_copayment = models.DecimalField(max_digits=7, decimal_places=2)
    event_count = models.PositiveIntegerField()

    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_multi_class_polypharmacy_view"
        
class TotalPolypharmacyView(models.Model):
    
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    gender = models.CharField(max_length=1)
    age_group = models.CharField(max_length=7)
    prescribed_drugs = models.CharField()
    count_prescribed_drugs = models.PositiveIntegerField()
    sum_prescribed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_regular_price = models.DecimalField(max_digits=7, decimal_places=2)
    sum_copayment = models.DecimalField(max_digits=7, decimal_places=2)
    event_count = models.PositiveIntegerField()

    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_total_polypharmacy_view"
        
class SameClassPolypharmacyUsersView(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    drug_class = models.CharField(max_length=25)
    gender = models.CharField(max_length=1)
    max_count_prescribed_drugs = models.PositiveSmallIntegerField()
    user_count = models.PositiveIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_same_class_polypharmacy_users_view"
        
class MultiClassPolypharmacyUsersView(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1)
    max_count_prescribed_drug_classes = models.PositiveSmallIntegerField()
    user_count = models.PositiveIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_multi_class_polypharmacy_users_view"
        
class TotalPolypharmacyUsersView(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1)
    max_count_prescribed_drugs = models.PositiveSmallIntegerField()
    user_count = models.PositiveIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_total_polypharmacy_users_view"
        
class BasicAggregatedDispensationsByUserView(models.Model):
    id = models.PositiveIntegerField(primary_key=True)
    user_id = models.CharField(max_length=35)
    dispensations = ArrayField(models.CharField())
    
    class Meta:
        managed = False
        db_table = "bpsi_basic_aggregated_dispensations_by_user_view"
        
class FullAggregatedDispensationsByUserView(models.Model):
    id = models.PositiveIntegerField(primary_key=True)
    user_id = models.CharField(max_length=35)
    dispensations = ArrayField(models.CharField())
    
    class Meta:
        managed = False
        db_table = "bpsi_full_aggregated_dispensations_by_user_view"
    
class PopulationDemographicsView(models.Model):
    year = models.PositiveSmallIntegerField()
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    gender = models.CharField(max_length=1)
    age_group = models.CharField(max_length=7)
    population = models.PositiveIntegerField()
    
    class Meta:
        managed = False
        db_table = "bpsi_population_demographics_view"
        
class FullDispensationMetrics(models.Model):
    
    prescription_id = models.CharField(max_length=45)
    dispensation_id = models.CharField(max_length=48) # prescription_id + counter for repeated dispensations
    user_id = models.CharField(max_length=35)
    year = models.PositiveSmallIntegerField()
    week = models.PositiveSmallIntegerField()
    drug_name = models.CharField(max_length=40)
    drug_subclass = models.CharField(max_length=25)
    drug_class = models.CharField(max_length=25)
    dispensed_qty = models.PositiveSmallIntegerField()
    ddds_per_box = models.DecimalField(max_digits=6, decimal_places=3)
    regular_price = models.DecimalField(max_digits=7, decimal_places=2, null=True)
    copayment = models.DecimalField(max_digits=7, decimal_places=2, null=True)
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    age_group = models.CharField(max_length=7)
    gender = models.CharField(max_length=1)
    
    class Meta:
        managed = False
        db_table = "bpsi_full_dispensation_metrics_data_view"
        
class TimeTotalPolypharmacyView(models.Model):
    year = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1) 
    age_group = models.CharField(max_length=7)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    dispensed_drugs = models.CharField()
    count_dispensed_drugs = models.PositiveIntegerField()
    med_specialties = models.CharField()
    spec_groups = models.CharField()
    spec_majors = models.CharField()
    event_count = models.PositiveSmallIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_time_total_polypharmacy_view"
        
class TimeSameClassPolypharmacyView(models.Model):
    year = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1) 
    age_group = models.CharField(max_length=7)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    drug_class = models.CharField(max_length=25)
    dispensed_drugs = models.CharField()
    count_dispensed_drugs = models.PositiveIntegerField()
    med_specialties = models.CharField()
    spec_groups = models.CharField()
    spec_majors = models.CharField()
    event_count = models.PositiveSmallIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_time_same_class_polypharmacy_view"
        
class TimeMultiClassPolypharmacyView(models.Model):
    year = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1) 
    age_group = models.CharField(max_length=7)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    dispensed_drug_classes = models.CharField()
    count_dispensed_drug_classes = models.PositiveIntegerField()
    med_specialties = models.CharField()
    spec_groups = models.CharField()
    spec_majors = models.CharField()
    event_count = models.PositiveSmallIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_time_multi_class_polypharmacy_view"
        
class TimeSameClassPolypharmacyUsersView(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    drug_class = models.CharField(max_length=25)
    gender = models.CharField(max_length=1)
    max_count_dispensed_drugs = models.PositiveSmallIntegerField()
    user_count = models.PositiveIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_time_same_class_polypharmacy_users_view"
        
class TimeMultiClassPolypharmacyUsersView(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1)
    max_count_dispensed_drug_classes = models.PositiveSmallIntegerField()
    user_count = models.PositiveIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_time_multi_class_polypharmacy_users_view"
        
class TimeTotalPolypharmacyUsersView(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    year = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=1)
    max_count_dispensed_drug_classes = models.PositiveSmallIntegerField()
    user_count = models.PositiveIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_time_total_polypharmacy_users_view"
        
class TimeTotalPolypharmacyDispensationsView(models.Model):
    year = models.PositiveSmallIntegerField()
    drug_name = models.CharField(max_length=40)
    drug_subclass = models.CharField(max_length=25)
    drug_class = models.CharField(max_length=25)
    gender = models.CharField(max_length=1) # This might change with time (transgender people)!
    age_group = models.CharField(max_length=7) # This might change with time!
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    disp_occurences = models.PositiveSmallIntegerField()
    sum_prescribed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_regular_price = models.DecimalField(max_digits=12, decimal_places=2)
    sum_copayment = models.DecimalField(max_digits=12, decimal_places=2)
    event_count = models.PositiveSmallIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_time_total_polypharmacy_disps_view"
        
class TimeSameClassPolypharmacyDispensationsView(models.Model):
    year = models.PositiveSmallIntegerField()
    drug_name = models.CharField(max_length=40)
    drug_subclass = models.CharField(max_length=25)
    drug_class = models.CharField(max_length=25)
    gender = models.CharField(max_length=1) # This might change with time (transgender people)!
    age_group = models.CharField(max_length=7) # This might change with time!
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    disp_occurences = models.PositiveSmallIntegerField()
    sum_prescribed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_regular_price = models.DecimalField(max_digits=12, decimal_places=2)
    sum_copayment = models.DecimalField(max_digits=12, decimal_places=2)
    event_count = models.PositiveSmallIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_time_same_class_polypharmacy_disps_view"
        
class TimeMultiClassPolypharmacyDispensationsView(models.Model):
    year = models.PositiveSmallIntegerField()
    drug_name = models.CharField(max_length=40)
    drug_subclass = models.CharField(max_length=25)
    drug_class = models.CharField(max_length=25)
    gender = models.CharField(max_length=1) # This might change with time (transgender people)!
    age_group = models.CharField(max_length=7) # This might change with time!
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    med_specialty = models.CharField(max_length=45)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    disp_occurences = models.PositiveSmallIntegerField()
    sum_prescribed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_regular_price = models.DecimalField(max_digits=12, decimal_places=2)
    sum_copayment = models.DecimalField(max_digits=12, decimal_places=2)
    event_count = models.PositiveSmallIntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_time_multi_class_polypharmacy_disps_view"