from django.db import models, NotSupportedError

class PrescriptionMetricsView(models.Model):
    """This view generates an overview of the prescribed and dispensed drugs
    in the database, which can be used to collect metrics regarding drug
    prescription and dispensation by year, drug type, district, age group, gender, etc."""
    
    id = models.CharField(max_length=35, primary_key=True)
    year = models.IntegerField()
    drug_name = models.CharField(max_length=35)
    drug_type = models.CharField(max_length=25)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    med_specialty = models.CharField(max_length=35)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    age_group = models.CharField(max_length=7) # This might change with time!
    gender = models.CharField(max_length=1) # This might change with time (transgender people)!
    population = models.IntegerField()
    user_count = models.IntegerField()
    sum_prescribed_qty = models.IntegerField()
    sum_dispensed_qty = models.IntegerField()
    sum_prescribed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_regular_price = models.DecimalField(max_digits=12, decimal_places=2)
    sum_copayment = models.DecimalField(max_digits=12, decimal_places=2)
    prescription_count = models.IntegerField()

    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_prescriptionmetrics_view"

class PrescriptionUsersByDrugTypeView(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    year = models.IntegerField()
    drug_type = models.CharField(max_length=25)
    gender = models.CharField(max_length=2)
    user_count = models.IntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_users_drugtype_view"
             
class PrescriptionUsersByDrugNameView(models.Model):
    id = models.CharField(max_length=35, primary_key=True)
    year = models.IntegerField()
    drug_type = models.CharField(max_length=25)
    drug_name = models.CharField(max_length=35)
    gender = models.CharField(max_length=2)
    user_count = models.IntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_users_drugname_view"
        
class PolipharmacyView(models.Model):
    """This view shows how many drugs of each type are prescribed to each patient,
    which can be used to collect metrics regarding polipharmacy by year, drug type,
    district, age group, gender, etc."""
    
    id = models.CharField(max_length=35, primary_key=True)
    year = models.IntegerField()
    drug_type = models.CharField(max_length=25)
    municipality = models.CharField(max_length=30)
    district = models.CharField(max_length=20)
    nuts3 = models.CharField(max_length=30)
    nuts2 = models.CharField(max_length=30)
    nuts1 = models.CharField(max_length=30)
    med_specialty = models.CharField(max_length=35)
    spec_group = models.CharField(max_length=30)
    spec_major = models.CharField(max_length=30)
    age_group = models.CharField(max_length=7) # This might change with time!
    gender = models.CharField(max_length=1) # This might change with time (transgender people)!
    drug_count = models.IntegerField()

    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_polipharmacy_view"

class PolipharmacyDrugsView(models.Model):
    """This view shows how many drugs of each type are prescribed to each patient,
    along with the corresponding drug names, allowing a more detailed analysis of
    drugs that are more commonly involved in polypharmacy."""
    
    id = models.CharField(max_length=35, primary_key=True)
    year = models.IntegerField()
    drug_name = models.CharField(max_length=35)
    drug_count = models.IntegerField()
    
    def save(self, *args, **kwargs):
        raise NotSupportedError("This model is tied to a view, it cannot be saved.")
    
    class Meta:
        managed = False
        db_table = "bpsi_polipharmacy_drugs_view"