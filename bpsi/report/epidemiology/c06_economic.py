# - coding: utf-8 --
'''
@info major results on demography profiling
@author Rui Henriques
@version 1.0
'''

import pandas as pd, numpy as np
from datetime import datetime
from bpsi.gui.app import db
from bpsi.database import query_prescription
from bpsi.gui.utils import plot_utils

idate, fdate, district = datetime(2019,1,1), datetime(2019,12,31), None

def copay_distribution():
    result = []
    #A: get dataframe with total and copayed
    vars = ["gender","age","district"]
    data_total = query_prescription.get_prescription_data(db, groupby=['user_id',"drug_class"]+vars, criteria="sales", 
                                                          granularity="overall", idate=idate, fdate=fdate, district=district, poli=True)
    print(data_total)
    data_copay = query_prescription.get_prescription_data(db, groupby=['user_id',"drug_class"]+vars, criteria="copayment", 
                                                          granularity="overall", idate=idate, fdate=fdate, district=district, poli=True)
    print(data_copay)
    data_total.rename(columns={'value':'total'}, inplace=True)
    data = pd.merge(data_total, data_copay, on=["user_id","type","year"]+vars)
    data.value = (data.value/data.total)*100
    data.value = np.where(data.value>100, 100, data.value)
    data = data.reset_index()        
    data.age.replace({"[+80]": "[80+]"}, inplace=True)
    orders={"age":sorted(data.age.unique()),"district":sorted(data.district.unique())}
    data["year"] = data["year"].astype(str)
    print(data)
    for var in ["gender","age"]:
        fig = plot_utils.get_box_plot(df=data,primary="type",secondary=var,points=False, orders=orders)
        result += [("1_boxplot_"+var,plot_utils.embed(fig, xlabel=var, ylabel="% participação", width=800, height=490))]
        print("complete:",var)
    fig = plot_utils.get_box_plot(df=data,primary="district",points=False, orders=orders)
    result += [("1_boxplot_district",plot_utils.embed(fig, xlabel=var, ylabel="% participação", width=800, height=490))]
    print("complete: district")
    return result 

def get_figures(speed = True):
    if speed: 
        global idate, district
        idate, district = datetime(2019,1,1), ['beja']
    return copay_distribution()
