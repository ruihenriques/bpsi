from abc import ABC
from utils import *
from copy import deepcopy
import pandas as pd
from mappings import label_map

class BPSIData(ABC):

    root_url = "http://localhost:8000/bpsi"

    def __init__(self, metric, variable, endpoint, 
                 language="EN", filters=None, divide_by=None,
                 rel_freq_bars=False, ascending=None):
        
        self.metric = metric
        self.variable = variable
        self.language = language
        self.filters = filters
        self.divide_by = divide_by
        self.rel_freq_bars = rel_freq_bars
        self.ascending = ascending
        self.url = self.root_url + endpoint
    
    def request_data(self, json=None):
        return request_data(self.url, json=json)
    
    def get_request_variables(self):
        return convert_to_iterable(self.variable)
    
    def get_request_metrics(self):
        return convert_to_iterable(self.metric)
    
    def get_data(self):
        
        variables = self.get_request_variables()
        if self.divide_by is not None:
            variables = convert_to_iterable(self.divide_by) + variables
        metrics = convert_to_iterable(self.get_request_metrics())
        json = {"variables": variables, "metrics": metrics}    

        if self.filters is not None:
            filters_copy = deepcopy(self.filters)
            print(filters_copy)
            for filter_ in filters_copy:
                filters_copy[filter_] = convert_to_iterable(filters_copy[filter_])
            json["filters"] = filters_copy

        if self.ascending is not None:
            json["order_by"] = [(metric, self.ascending) for metric in metrics]

        return self.request_data(json=json)
    
    def process_data_entry(self, entry):
        # There must be a better way to do this using Pandas (pivoting?)
        if self.divide_by:
            label = entry[self.divide_by]
            entry[label] = entry[self.metric]
            del entry[self.metric]
            del entry[self.divide_by]
        return entry
    
    def get_dataframe(self, data):
        new_data = [self.process_data_entry(entry) for entry in deepcopy(data)]
        print(new_data)
        # Collapse duplicate rows
        df = pd.DataFrame.from_records(new_data, index=self.variable).groupby(self.variable).sum()

        try:
            df.rename(index=label_map[self.variable][self.language], inplace=True)
        except KeyError:
            pass
        
        if self.rel_freq_bars:
            df = df.div(df.sum(axis=1), axis=0) * 100

        # Impose a row order
        if self.ascending is None:
            df = df.sort_index()

        return df   
    
class PrescriptionInfo(BPSIData):
    
    def __init__(self, metric, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__(metric, variable, "/prescriptions",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
    def get_request_metrics(self):
        return self.metric.replace("dids", "ddds")
        
    def process_data_entry(self, entry):
        entry = super().process_data_entry(entry)
        entry[self.metric] = entry[self.get_request_metrics()]
        del entry[self.get_request_metrics()]
        return entry
        
    # TODO: Create out-of-class function that takes DDDs and population metrics
    # and converts into DIDs
    
class PrescriptionInfoConsumptionRatio(PrescriptionInfo):
        
    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("consumption_ratio", variable,
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
    def get_request_metrics(self):
        return ["sum_dispensed_ddds", "sum_prescribed_ddds"]
    
    def process_data_entry(self, entry):
        entry[self.metric] = entry["sum_dispensed_ddds"] / entry["sum_prescribed_ddds"]
        entry = super().process_data_entry(entry)
        del entry["sum_dispensed_ddds"]
        del entry["sum_prescribed_ddds"]
        return entry
        
class UsersInfoByDrugName(BPSIData):
    
    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("user_count", variable, "/users/prescriptions/by-drug-name",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
class UsersInfoByDrugType(BPSIData):
    
    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("user_count", variable, "/users/prescriptions/by-drug-type",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
     
class SameClassPolypharmacyInfo(BPSIData):

    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("count_presc_details", variable, "/polypharmacy/same-class",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
      
class MultiClassPolypharmacyInfo(BPSIData):

    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("count_presc_details", variable, "/polypharmacy/multi-class",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
class TotalPolypharmacyInfo(BPSIData):

    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("count_presc_details", variable, "/polypharmacy/total",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
class SameClassPolypharmacyUsersInfo(BPSIData):

    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("user_count", variable, "/users/polypharmacy/same-class",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
      
class MultiClassPolypharmacyUsersInfo(BPSIData):

    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("user_count", variable, "/users/polypharmacy/multi-class",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
class TotalPolypharmacyUsersInfo(BPSIData):

    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("user_count", variable, "/users/polypharmacy/total",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
class PopulationDemographicsInfo(BPSIData):
    
    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("population", variable, "/demographics",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)