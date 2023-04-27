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

def get_mun_population(poli):
    pop = "poliprescription" if poli else "prescription_2019"
    query = "select "+pop+".user_id, age, gender, value_m2 as value "
    query += "from "+pop+" inner join users_2019_municipality on "+pop+".user_id = users_2019_municipality.user_id "
    query += "inner join municipality_economy on users_2019_municipality.estimated_municipality = municipality_economy.name "
    query += "group by "+pop+".user_id, value_m2, age, gender"
    return db.get_table_from_query(query)

def muneco_distribution():
    result = []
    data_all = get_mun_population(poli=False)
    data_all["pop"]="todos"
    print(data_all)
    data_poli = get_mun_population(poli=True)
    data_poli["pop"]="polipescritos"
    data = pd.concat([data_all,data_poli])
    print(data)
    data.age.replace({"[+80]": "[80+]"}, inplace=True)
    orders={"age":sorted(data.age.unique())}
    for var in ["gender","age"]:
        fig = plot_utils.get_box_plot(df=data, primary=var, secondary="pop", points=False, orders=orders)
        result += [("2_muneco_"+var,plot_utils.embed(fig, xlabel=var, ylabel="valor m2 (municipio origem)", width=800, height=490))]
    return result

def get_tax_population(poli):
    vars = ["gender","age","district"]
    data_total = query_prescription.get_prescription_data(db, groupby=['user_id',"drug_class"]+vars, criteria="sales", 
                                                          granularity="overall", idate=idate, fdate=fdate, district=district, poli=poli)
    #print(data_total)
    data_copay = query_prescription.get_prescription_data(db, groupby=['user_id',"drug_class"]+vars, criteria="copayment", 
                                                          granularity="overall", idate=idate, fdate=fdate, district=district, poli=poli)
    #print(data_copay)
    data_total.rename(columns={'value':'total'}, inplace=True)
    data = pd.merge(data_total, data_copay, on=["user_id","type","year"]+vars)
    data.value = (data.value/data.total)*100
    data.value = np.where(data.value>100, 100, data.value)
    data = data.reset_index()        
    data["year"] = data["year"].astype(str)
    print(data)
    return data

def copay_distribution():
    result = []
    data_all = get_tax_population(poli=False)
    data_all["pop"]="todos"
    data_poli = get_tax_population(poli=True)
    data_poli["pop"]="polipescritos"
    data = pd.concat([data_all,data_poli])
    data.age.replace({"[+80]": "[80+]"}, inplace=True)
    orders={"age":sorted(data.age.unique()),"district":sorted(data.district.unique())}
    for var in ["gender","age"]:
        fig = plot_utils.get_box_plot(df=data, primary=var, secondary="pop", points=False, orders=orders)
        result += [("1_boxplot_"+var,plot_utils.embed(fig, xlabel=var, ylabel="% participação", width=800, height=490))]
    data = data.sort_values(by="district",ascending=True)
    fig = plot_utils.get_box_plot(df=data, primary="district", secondary="pop", points=False, orders=orders)
    result += [("1_boxplot_district",plot_utils.embed(fig, xlabel=var, ylabel="% participação", width=1000, height=490))]
    return result 

def get_figures(speed = False):
    if speed: 
        global idate, district
        idate, district = datetime(2019,1,1), ['beja']
    return copay_distribution() #muneco_distribution()
