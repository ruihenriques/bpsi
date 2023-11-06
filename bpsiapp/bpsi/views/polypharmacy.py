from .utils import get_table_content
from bpsi.models import PolypharmacyView

possible_polypharmacy_variables = set(["year", "drug_name", "drug_type", "district", "municipality", "nuts3", "nuts2", "nuts1", "med_specialty", "spec_group", "spec_major", "age_group", "gender", "presc_details"])
possible_polypharmacy_metrics = set(["count_presc_details"])

def get_polypharmacy_info(request):
    """Returns a list of dictionaries containing polypharmacy-related information.
    Possible variables: [year, drug_name, drug_type, district, 
                         municipality (only when combined with district),
                         nuts3, nuts2, nuts1,
                         med_specialty, spec_group, spec_major,
                         age_group, gender, presc_details]
    Possible metrics: [count_presc_details]"""
    
    return get_table_content(request,
                             PolypharmacyView,
                             possible_polypharmacy_variables,
                             possible_polypharmacy_metrics,
                             aggregate=True)