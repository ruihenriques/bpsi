from django.db import models, NotSupportedError

class PrescriptionMetricsView(models.Model):
    year = models.IntegerField()
    drug_name = models.CharField(max_length=35)
    drug_type = models.CharField(max_length=25)
    municipality = models.CharField(max_length=30, null=True)
    district = models.CharField(max_length=20, null=True)
    nuts3 = models.CharField(max_length=30, null=True)
    nuts2 = models.CharField(max_length=30, null=True)
    nuts1 = models.CharField(max_length=30, null=True)
    age_group = models.CharField(max_length=7, null=True) # This might change with time!
    gender = models.CharField(max_length=1, null=True) # This might change with time (transgender people)!
    user_count = models.IntegerField()
    sum_prescribed_qty = models.IntegerField()
    sum_dispensed_qty = models.IntegerField()
    sum_prescribed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_dispensed_ddds = models.DecimalField(max_digits=9, decimal_places=3)
    sum_regular_price = models.DecimalField(max_digits=12, decimal_places=2, null=True)
    sum_copayment = models.DecimalField(max_digits=12, decimal_places=2, null=True)
    prescription_count = models.IntegerField()

    def save(self, *args, **kwargs):
        raise NotSupportedError('This model is tied to a view, it cannot be saved.')
    
    class Meta:
        managed = False
        db_table = "bpsi_prescriptionmetrics_view"