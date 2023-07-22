# - coding: utf-8 --
'''
@info major results on demography profiling
@author Rui Henriques
@version 1.0
'''

from datetime import datetime
from bpsi.gui.app import db
from bpsi.database import query_prescription
from bpsi.gui.utils import plot_utils
from bpsi.utils import tmaps

idate, fdate, district = datetime(2018,1,1), datetime(2019,12,31), None

def double_pie_chart_demographic():
    result = []
    for dclass in [None]:#'antidepressivo','antipsicotico','benzodiazepina']:
        drugclass = None if dclass is None else [dclass]
        for criterion in ['ddds_taken','ddds_presc']: #"sales", "copayment" ....
            data = query_prescription.get_prescription_data(db, groupby=["age","gender"], criteria=criterion, granularity="overall", 
                                                            idate=idate, fdate=fdate, drug_class=drugclass, district=district)
            print(data)
            fig = plot_utils.get_pie_chart(data, primary="gender", secondary="age")
            filename = '1_pie_'+tmaps.criterion_map_en[criterion]+'_'+('all' if dclass is None else dclass)
            result.append((filename, plot_utils.embed(fig, width=400, height=400))) #title=title))
    return result 

def drug_gender_bar():
    result = []
    for dclass in ['antidepressivo','antipsicotico','benzodiazepina']:
        drugclass = None if dclass is None else [dclass]
        for criterion in ['ddds_taken','#prescriptions']: #"#users"
            data = query_prescription.get_prescription_data(db, groupby=["drug","gender"], criteria=criterion, granularity="overall", drug_class=drugclass, idate=idate, fdate=fdate,district=district)
            data['drug'].replace(tmaps.drug_map, inplace=True)
            dic = {'F':'feminino','M':'masculino'}
            if 'ddds' in criterion:
                for i, row in data.iterrows():
                    column = dic[row['gender']]
                    pop = pop = db.get_table('municipality_population', None, 'where name = \'continente\'')[column][0]
                    data.at[i,'value'] = ((row['value']*1000)/(365.0*pop))/2
            print(data)
            fig = plot_utils.get_bar_chart(data, primary="drug", secondary="gender", horizontal=False)
            filename = '2_drugbar_'+tmaps.criterion_map_en[criterion]+'_'+('all' if dclass is None else dclass)
            result.append((filename, plot_utils.embed(fig, ylabel=tmaps.criterion_map_en[criterion], width=700, height=240))) #title=title))
    return result 

def age_class_drug_bar():
    result = []
    for criterion in ['ddds_taken','#prescriptions']: #"#users"
        data = query_prescription.get_prescription_data(db, groupby=["age","drug_class"], criteria=criterion, granularity="overall", idate=idate, fdate=fdate,district=district)
        data['type'].replace(tmaps.drug_class_map, inplace=True)
        if 'ddds' in criterion:
            for i, row in data.iterrows():
                dic = {'[+80]':'yp80'}
                if '-' in row['age']: column = 'y'+row['age'][1:-1].replace('-','_')
                elif row['age'] in dic: column = dic[row['age']]
                pop = pop = db.get_table('municipality_population', None, 'where name = \'continente\'')[column][0]
                data.at[i,'value'] = (row['value']*1000)/(365.0*pop)
        print(data)
        fig = plot_utils.get_bar_chart(data, primary="age", secondary="type")
        crit = tmaps.criterion_map_en[criterion]
        result.append(('3_classbar_'+crit, plot_utils.embed(fig, ylabel=crit, width=700, height=300))) #title=title))
    return result 


def get_figures(speed = False):
    if speed: 
        global idate, district
        idate, district = datetime(2018,1,1), ['beja']
    return drug_gender_bar()+age_class_drug_bar() #double_pie_chart_demographic()
