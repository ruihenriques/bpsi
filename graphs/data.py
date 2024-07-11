from abc import ABC
from utils import *
from copy import deepcopy
import pandas as pd
from mappings import label_map

class BPSIData(ABC):

    root_url = "http://localhost:8000/bpsi"

    def __init__(self, metric, variables, endpoint, 
                 language="EN", filters=None, divide_by=None,
                 normalise_by=None, extra_variables=None,
                 rel_freq_bars=False, ascending=None):
        
        self.metric = metric
        self.variables = variables
        self.language = language
        self.filters = filters
        self.divide_by = divide_by
        self.normalise_by = normalise_by
        self.extra_variables = extra_variables
        self.rel_freq_bars = rel_freq_bars
        self.ascending = ascending
        self.url = self.root_url + endpoint
    
    def request_data(self, json=None):
        return request_data(self.url, json=json)
    
    def get_request_variables(self):
        return convert_to_iterable(self.variables)
    
    def get_request_metrics(self):
        return convert_to_iterable(self.metric)
    
    def customise_request(self, json):
        return json
    
    def get_dataframe(self):
        
        variables = self.get_request_variables() + \
                    convert_to_iterable(self.normalise_by) + \
                    convert_to_iterable(self.extra_variables) + \
                    convert_to_iterable(self.divide_by)
        variables = list(set(variables))
        metrics = convert_to_iterable(self.get_request_metrics())
        json = {"variables": variables, "metrics": metrics}    
        
        json = self.customise_request(json)
        
        if self.filters is not None:
            filters_copy = deepcopy(self.filters)
            for filter_ in filters_copy:
                if "__" not in filter_:
                    filters_copy[filter_] = convert_to_iterable(filters_copy[filter_])
            json["filters"] = filters_copy

        if self.ascending is not None:
            #json["order_by"] = [(metric, self.ascending) for metric in metrics]
            json["order_by"] = [("drug_class", self.ascending) for _ in variables]
            
        data = self.request_data(json=json)

        return pd.DataFrame.from_records(data)
    
    def customise_df_step1(self, df):
        return df
    
    def customise_df_step2(self, df):
        if "spec" in self.variables:
            other_specs_sum = df.iloc[2:].sum()
            df = df.iloc[:2]
            df.loc[label_map[self.variables][self.language]["Outras Especialidades"]] = other_specs_sum
        return df
    
    def reshape_dataframe(self, df):
        variables = convert_to_iterable(self.variables) + convert_to_iterable(self.extra_variables)
        divide_by = convert_to_iterable(self.divide_by)
        df = df.groupby(level=list(set(variables + divide_by))).sum().reset_index()
        
        if self.divide_by:
            df = df.pivot(index=variables, columns=divide_by)
            df.columns = df.columns.droplevel()
        else:
            df = df.set_index(self.variables)
        df = self.customise_df_step1(df)
        
        try:
            df = df.rename(index=label_map[self.variables][self.language])
        except Exception as e:
            pass
        
        if self.rel_freq_bars:
            df = df.div(df.sum(axis=1), axis=0) * 100

        # Impose a row order
        if self.ascending is None:
            df = df.sort_index()
        else:
            if len(df.columns) > 1:
                df["Total"] = df.sum(axis=1)
                df = df.sort_values(by="Total", ascending=self.ascending)
                df = df.drop(columns="Total")
            else:
                df = df.sort_values(ascending=self.ascending, by=self.metric)

        df = self.customise_df_step2(df)
        return df   
    
class PrescriptionInfo(BPSIData):
    
    def __init__(self, metric, variable,
                 language="EN", filters=None, divide_by=None, 
                 normalise_by=None, extra_variables=None,
                 rel_freq_bars=False, ascending=None):
        
        super().__init__(metric, variable, "/prescriptions",
                         language=language, filters=filters, divide_by=divide_by, 
                         normalise_by=normalise_by, extra_variables=extra_variables,
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
    def get_request_metrics(self):
        return self.metric.replace("dids", "ddds")
        
    def customise_df_step1(self, df):
        if self.divide_by is None and "dids" in self.metric:
            df.columns = [self.metric]
            
        return df
    
class PrescriptionInfoConsumptionRatio(PrescriptionInfo):
        
    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 normalise_by=None, rel_freq_bars=False, ascending=None):
        
        super().__init__("consumption_ratio", variable,
                         language=language, filters=filters, divide_by=divide_by, 
                         normalise_by=normalise_by,
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
    def get_request_metrics(self):
        return ["sum_dispensed_ddds", "sum_prescribed_ddds"]
    
    def customise_df_step1(self, df):
        df["sum_dispensed_ddds"] /= df["sum_prescribed_ddds"]
        df = df.drop(columns=["sum_prescribed_ddds"]) \
               .rename({"sum_dispensed_ddds": "consumption_ratio"})
        return df
    
class UsersInfoByDrugName(BPSIData):
    
    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("user_count", variable, "/users/prescriptions/by-drug-name",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
class UsersInfoByDrugClass(BPSIData):
    
    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("user_count", variable, "/users/prescriptions/by-drug-class",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
     
class PolypharmacyInfo(PrescriptionInfo):

    def __init__(self, metric, variable, polypharmacy_type,
                 language="EN", filters=None,
                 divide_by=None, extra_variables=None,
                 rel_freq_bars=False, ascending=None, normalise_by=None):
        
        BPSIData.__init__(self, metric, variable, "/polypharmacy/" + polypharmacy_type,
                            language=language, filters=filters, 
                            divide_by=divide_by, extra_variables=extra_variables,
                            rel_freq_bars=rel_freq_bars, ascending=ascending,
                            normalise_by=normalise_by)
    
    def customise_df_step2(self, df):
        df = super().customise_df_step2(df)
        threshold = 5
        if self.variables == "count_prescribed_drugs" \
        and df.index.get_level_values(self.variables).nunique() > threshold:
            # Works for table output
            extra = convert_to_iterable(self.extra_variables)
            if extra == []:
                df_max = df.loc[str(threshold):].sum()
                df = df.loc[:str(threshold-1)]
                df.loc[f"{threshold}+"] = df_max
            else:
                df_max = pd.concat({f"{threshold}+": df[str(threshold):].groupby(level=extra).sum()}, names=[self.variables])
                df = pd.concat([df[:str(threshold-1)], df_max])
        return df
        
class PolypharmacyUsersInfo(BPSIData):

    def __init__(self, variable, polypharmacy_type,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("user_count", variable, "/users/polypharmacy/" + polypharmacy_type,
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
    def customise_df_step2(self, df):
        df = super().customise_df_step2(df)
        threshold = 5
        if self.variables == "max_count_prescribed_drugs" \
        and df.index.get_level_values("max_count_prescribed_drugs").nunique() > threshold:
            extra = convert_to_iterable(self.extra_variables)
            if extra == []:
                df_max = df.loc[str(threshold):].sum()
                df = df.loc[:str(threshold-1)]
                df.loc[f"{threshold}+"] = df_max
            else:
                df_max = pd.concat({f"{threshold}+": df[str(threshold):].groupby(level=extra).sum()}, names=[self.variables])
                df = pd.concat([df[:str(threshold-1)], df_max])
        return df
        
class TimePolypharmacyInfo(PolypharmacyInfo):

    def __init__(self, metric, variable, polypharmacy_type,
                 language="EN", filters=None,
                 divide_by=None, extra_variables=None,
                 rel_freq_bars=False, ascending=None, normalise_by=None):
        
        BPSIData.__init__(self, metric, variable, "/time-polypharmacy/" + polypharmacy_type,
                            language=language, filters=filters, divide_by=divide_by,
                            extra_variables=extra_variables, rel_freq_bars=rel_freq_bars,
                            ascending=ascending, normalise_by=normalise_by)
        
class TimePolypharmacyUsersInfo(BPSIData):

    def __init__(self, variable, polypharmacy_type,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None,normalise_by=None):
        
        super().__init__("user_count", variable, "/users/time-polypharmacy/" + polypharmacy_type,
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending,
                         normalise_by=normalise_by)
      
class PopulationDemographicsInfo(BPSIData):
    
    def __init__(self, variable,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__("population", variable, "/demographics",
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
    
    def customise_df_step1(self, df):
        if self.divide_by == "year":
            df = df.stack("year").to_frame()
            df.columns = ["population"]
        return df

class TopPolypharmacyCombinations(BPSIData):

    def __init__(self, metric, variable, polypharmacy_type, limit,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__(metric, variable, "/top-combinations/polypharmacy/" + polypharmacy_type,
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
        self.limit = limit
        
    def customise_request(self, json):
        json["limit"] = self.limit
        return json

class TopTimePolypharmacyCombinations(BPSIData):

    def __init__(self, metric, variable, polypharmacy_type, limit,
                 language="EN", filters=None, divide_by=None, 
                 rel_freq_bars=False, ascending=None):
        
        super().__init__(metric, variable, "/top-combinations/time-polypharmacy/" + polypharmacy_type,
                         language=language, filters=filters, divide_by=divide_by, 
                         rel_freq_bars=rel_freq_bars, ascending=ascending)
        
        self.limit = limit
        
    def customise_request(self, json):
        json["limit"] = self.limit
        return json