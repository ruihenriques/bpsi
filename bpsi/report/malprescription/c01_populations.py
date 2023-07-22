# - coding: utf-8 --
'''
@info major results on poliprescription
@author Rui Henriques
@version 1.0
'''

import pandas as pd
from datetime import datetime
from bpsi.gui.app import db
from bpsi.database import query_prescription
from bpsi.gui.utils import plot_utils

idate, fdate, district = datetime(2016,1,1), datetime(2019,12,31), None
drug_classes = db.get_table_from_query("select distinct type from drug_class")['type'].tolist()
print(drug_classes)

def get_pop_poliperprescription(n):
    result=[]
    for drug_class in drug_classes:
        #title = "Número de "+("prescrições" if criterion=='prescription_id' else 'utentes')+" com 3 ou mais "+drug_class+("s" if criterion=='prescription_id' else 's numa prescrição')
        data = query_prescription.get_prescription_data(db, groupby=['presc_id','user_id'], criteria='#drugs', granularity="overall", 
                                                        idate=idate, fdate=fdate, district=district, drug_class=[drug_class])
        case_pop = data[data.value >= n]
        control_pop = data[data.value < n]        
        print(drug_class,len(data),len(case_pop),len(control_pop),len(case_pop)/len(data))
        case_pop_user = case_pop.groupby(["user_id"]).count().max(level=0)
        print(">",len(case_pop_user))
        #fig = plot_utils.get_histogram(data)
        #result.append(plot_utils.embed(fig, title=title))
    return result

def get_pop_poliperperiod(n):
    result=[]
    for drug_class in drug_classes:
        #title = "Número de "+("prescrições" if criterion=='prescription_id' else 'utentes')+" com 3 ou mais "+drug_class+("s" if criterion=='prescription_id' else 's numa prescrição')
        data = query_prescription.get_prescription_data(db, groupby=['user_id'], criteria='#drugs', granularity="annual", 
                                                        idate=idate, fdate=fdate, district=district, drug_class=[drug_class])
        case_pop = data[data.value >= n]
        control_pop = data[data.value < n]
        print(drug_class,len(data),len(case_pop),len(control_pop),len(case_pop)/len(data))
        print(case_pop)
        #fig = plot_utils.get_histogram(data)
        #result.append(plot_utils.embed(fig, title=title))
    return result

def get_figures(speed = False):
    if speed: 
        global idate, district
        idate, district = datetime(2016,1,1), ['beja']
    #return get_pop_poliperprescription(3)
    return get_pop_poliperperiod(4)

def summary_table(criteria):
    result = []
    idate, fdate = datetime(2016,1,1), datetime(2019,1,1)
    for criterion in criteria:
        for drug_class in drug_classes:
            for group in [None,'gender','age','nuts']:
                data = query_prescription.get_prescription_data(db,groupby=[group],criteria=criterion,drug_class=[drug_class],
                                                                idate=idate,fdate=fdate,granularity="annual", poli=True)
                if not criterion.startswith("ddds"): 
                    data[['value']]=data[['value']].round(0).astype(int)
                data[['criterion']] = criterion
                data[['drug class']] = drug_class
                if group==None: 
                    data[['population']]='all'
                    data[['grouping']]=''
                else: 
                    data[['grouping']]=data.columns[0]
                    data.rename(columns={data.columns[0]:'population'}, inplace=True)
                
                if criterion.startswith("ddds"):
                    for i, row in data.iterrows():
                        if group==None: pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
                        else:
                            if group=='nuts':
                                mwhere = 'where name = \''+row['population']+'\' and category=\'nuts ii\''
                                pop = db.get_table('municipality_population', None, mwhere)['total'][0]
                            elif group=='district': 
                                #print(row['population'])
                                rows = db.get_table('district_density', None, 'where name = \''+row['population']+'\'')['population']
                                pop = -1 if rows.empty else rows[0]
                            else:
                                column = None
                                dic = {'F':'feminino','M':'masculino','[+80]':'yp80'}
                                if '-' in row['population']: column = 'y'+row['population'][1:-1].replace('-','_')
                                elif row['population'] in dic: column = dic[row['population']]
                                pop = pop = db.get_table('municipality_population', None, 'where name = \'continente\'')[column][0]
                         
                        #print(row['population'],pop)
                        data.at[i,'value'] = (row['value']*1000)/(365.0*pop)
                    
                result.append(data)
            #break
    result = pd.concat(result)
    print(result)
    return result.groupby(['criterion','grouping','drug class','population','year'])['value'].first().unstack()
    print(result)
        

if __name__ == '__main__':
    df = summary_table(["#users"]) #"ddds_presc"
    df.to_csv('../data/summary_poli.csv')