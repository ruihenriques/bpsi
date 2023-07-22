# - coding: utf-8 --
'''
@info major results on demography profiling
@author Rui Henriques
@version 1.0
'''

import pandas as pd
from datetime import datetime
from bpsi.gui.app import db
from bpsi.database import query_prescription
from bpsi.gui.utils import plot_utils

idate, fdate, district = datetime(2018,1,1), datetime(2019,12,31), None

def double_pie_chart_demographic():
    result = []
    for dclass in ['antidepressivo','antipsicotico','benzodiazepina']: #None
        drugclass = None if dclass is None else [dclass]
        for criterion in ["#prescriptions","#users","sales","copayment"]: #"ddds_presc"]:#,
            data = query_prescription.get_prescription_data(db, groupby=["age","gender"], criteria=criterion, granularity="overall", 
                                                            idate=idate, fdate=fdate, drug_class=drugclass,district=district,poli=True)
            data.replace("[+80]","[80+]",inplace=True)
            if criterion.startswith("ddds"):
                pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
                data[['value']]=(data[['value']]*1000)/(365.0*pop)
            data['gender'] = pd.Categorical(data['gender'], ['F','M'])
            print(data)
            fig = plot_utils.get_pie_chart(data, primary="gender", secondary="age")
            filename = '1_pie_'+criterion+'_'+('all' if dclass is None else dclass)
            result.append((filename, plot_utils.embed(fig, width=400, height=400))) #title=title))
    return result 

def drug_gender_age_bar():
    result = []
    for dclass in ['antidepressivo','antipsicotico','benzodiazepina']: #None,
        drugclass = None if dclass is None else [dclass]
        for criterion in ["ddds_presc","#prescriptions","#users"]:
            data = query_prescription.get_prescription_data(db, groupby=["drug","gender","age"], criteria=criterion, granularity="overall", 
                                                            drug_class=drugclass, idate=idate, fdate=fdate,district=district,poli=True)
            if criterion.startswith("ddds"):
                pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
                data[['value']]=(data[['value']]*1000)/(365.0*pop)
            print(data)
            fig = plot_utils.get_bar_chart(data, primary="drug", secondary="gender", horizontal=False)
            filename = '2_drugbar_'+criterion+'_'+('all' if dclass is None else dclass)
            ylabel = "DIDs" if criterion.startswith("ddds") else criterion
            result.append((filename, plot_utils.embed(fig, ylabel=ylabel, width=700, height=300))) #title=title))
    return result 

def age_class_drug_bar():
    result = []
    for criterion in ["#prescriptions","#users"]:#"ddds_presc"]
        title = "Age - psychotropic drug class"
        data = query_prescription.get_prescription_data(db, groupby=["age","drug_class","drug"], criteria=criterion, granularity="overall", 
                                                        idate=idate, fdate=fdate,district=district,poli=True)
        data.replace("[+80]","[80+]",inplace=True)
        if criterion.startswith("ddds"):
            pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
            data[['value']]=(data[['value']]*1000)/(365.0*pop)
        print(data)
        fig = plot_utils.get_bar_chart(data, primary="age", secondary="type")
        ylabel = "DIDs" if criterion.startswith("ddds") else criterion
        result.append(('3_classbar_'+criterion, plot_utils.embed(fig, ylabel=ylabel, width=700, height=300))) #title=title))
    return result 

def comp_age_drug_bar():
    result = []
    for criterion in ["ddds_presc"]:#,"#prescriptions","#users"]:
        title = "Age - psychotropic drug class"
        for var in ['gender','age']: #[False,True]:
            data_poli = query_prescription.get_prescription_data(db, groupby=[var,"drug_class"], criteria=criterion, granularity="overall", 
                                                            idate=idate, fdate=fdate,district=district,poli=True)
            data_poli.type=data_poli.type+' poliprescribed'
            data_all = query_prescription.get_prescription_data(db, groupby=[var,"drug_class"], criteria=criterion, granularity="overall", 
                                                            idate=idate, fdate=fdate,district=district)
            data_all.type=data_all.type+' all'
            data = pd.concat([data_poli,data_all])
            data.replace("[+80]","[80+]",inplace=True)
            print(data)
            state_spec = data.groupby(['type',var]).agg({'value': 'sum'})
            data = state_spec.groupby(level=0).apply(lambda x: 100 * x / float(x.sum()))
            data = data.reset_index()        
            print(data)
            fig = plot_utils.get_bar_chart(data, primary="type", secondary=var, stacked=True)
            ylabel = "DIDs" if criterion.startswith("ddds") else criterion
            result.append(('4_compbar_'+criterion+"_"+var, plot_utils.embed(fig, ylabel=ylabel, width=700, height=300))) #title=title))
    return result 

def get_figures(speed = False):
    if speed: 
        global idate, district
        idate, district = datetime(2019,1,1), ['beja']
    return age_class_drug_bar()#+double_pie_chart_demographic()+drug_gender_age_bar()+comp_age_drug_bar()
