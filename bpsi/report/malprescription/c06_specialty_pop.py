# - coding: utf-8 --
'''
@info major results on prescribing specialty
@author Rui Henriques
@version 1.0
'''

import pandas as pd
from datetime import datetime
from bpsi.gui.app import db
from bpsi.database import query_prescription
from bpsi.gui.utils import plot_utils, map_utils

idate, fdate, district = datetime(2018,1,1), datetime(2019,12,31), None

def double_pie_chart_spec():
    result = []
    for criterion in ["#prescriptions","#users"]: #"ddds_presc"
        #title = "Distribuição do número de "+("prescrições" if prescription else "utentes prescritos")+" por especialidade"
        data = query_prescription.get_prescription_data(db, groupby=["drug_class","specialty_group"], criteria=criterion, 
                                                        granularity="overall", idate=idate, fdate=fdate, district=district, poli=True)
        #data["specialty"].replace({"-1": "NA"}, inplace=True)
        print(data)
        fig = plot_utils.get_pie_chart(data, primary="type", secondary="specialty_group")
        fname = '1_piedspec_'+criterion
        result.append((fname,plot_utils.embed(fig))) #title=title
    return result 

def class_spec_bar():
    result = []
    for criterion in ["#prescriptions","#users"]: #"ddds_presc"
        #title = "Distribuição do número de "+("prescrições" if prescription else "utentes prescritos")+" por especialidade"
        data = query_prescription.get_prescription_data(db, groupby=["specialty_group","drug_class"], criteria=criterion, granularity="overall", 
                                                        idate=idate, fdate=fdate, district=district, poli=True)
        #data["specialty"].replace({"-1": "NA"}, inplace=True)
        print(data)
        if criterion.startswith("ddds"):
            pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
            data[['value']]=(data[['value']]*1000)/(365.0*pop)
        fig = plot_utils.get_bar_chart(data, primary="specialty_group", secondary="type", stacked=False)
        fig.update_layout(barmode='group',xaxis={'categoryorder':'total descending'})
        ylabel = "DIDs" if criterion.startswith("ddds") else criterion
        result.append(('2_barspec_'+criterion,plot_utils.embed(fig, ylabel=ylabel, width=800, height=380)))
    return result

def spec_drug_distribution():
    result = []
    for dclass in ['antidepressivo','antipsicotico','benzodiazepina']:
        drugclass = None if dclass is None else [dclass]
        for criterion in ["#prescriptions","#users"]:#"ddds_presc"]:
            #title = "Distribuição do número de "+("prescrições" if prescription else "utentes prescritos")+" por especialidade"
            fname = '3_barspec_'+criterion+"_"+('all' if dclass is None else dclass)
            #if dclass is not None: title += " [classe="+dclass+"s]"
            data = query_prescription.get_prescription_data(db, groupby=["specialty_group","drug" if dclass else "drug_class"], criteria=criterion, 
                                                            granularity="overall", idate=idate, fdate=fdate, drug_class=drugclass, district=district, poli=True)
            state_spec = data.groupby(['specialty_group','drug']).agg({'value': 'sum'})
            data = state_spec.groupby(level=0).apply(lambda x: 100 * x / float(x.sum()))
            data = data.reset_index()
            print(data)
            fig = plot_utils.get_bar_chart(data, primary="specialty_group", secondary="drug" if dclass else "type", stacked=True)
            fig.update_layout(barmode="relative")
            ylabel = "DIDs" if criterion.startswith("ddds") else criterion
            result.append((fname,plot_utils.embed(fig, ylabel=ylabel, width=900, height=550))) #title=title
    return result


def get_figures(speed = False):
    if speed: 
        global idate, district
        idate, district = datetime(2019,1,1), ['beja']
    return class_spec_bar() #double_pie_chart_spec()#spec_drug_distribution()
    