from .utils import get_table_content
from bpsi.models import PopulationDemographicsView

possible_demographics_variables = set(["year", "district", "municipality", "nuts3", "nuts2", "nuts1", "age_group", "gender"])
possible_demographics_metrics = set(["population"])

def get_demographics_info(request):
    """Returns a list of dictionaries containing demographics-related information.
    Possible variables: [year, district, municipality, nuts3, nuts2, nuts1, age_group, gender
    Possible metrics: [population]"""
    
    return get_table_content(request,
                             PopulationDemographicsView,
                             possible_demographics_variables,
                             possible_demographics_metrics,
                             aggregate=True)