# - coding: utf-8 --
'''
@info summary table
@author Rui Henriques
@version 1.0
'''

import pandas as pd
from datetime import datetime
from bpsi.gui.app import db
from bpsi.database import query_prescription

def summary_table():
    result = []
    groups = ['age','nuts']
    for drugclass in ['antipsicotico','antidepressivo','benzodiazepina']:
        dclass = [drugclass] if drugclass is not None else None  
        data = query_prescription.get_prescription_data(db, groupby=groups, criteria="ddds_package", 
                                                        drug_class=dclass, granularity="annual") #idate=datetime(2018,1,1))
        data[['drug_class']] = 'all' if drugclass is None else drugclass                 
        print(data)
        result.append(data)
        data.rename(columns={'nivel2':'region'}, inplace=True)
        
        if False: 
            for i, row in data.iterrows():
                if groups==None: pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
                else:
                    if 'nuts' in groups:
                        mwhere = 'where name = \''+row['population']+'\' and category=\'nuts ii\''
                        pop = db.get_table('municipality_population', None, mwhere)['total'][0]
                    elif 'district' in groups: 
                        #print(row['population'])
                        rows = db.get_table('district_density', None, 'where name = \''+row['population']+'\'')['population']
                        pop = -1 if rows.empty else rows[0]
                    else:
                        column = None
                        dic = {'F':'feminino','M':'masculino','[+80]':'yp80'}
                        if '-' in row['population']: column = 'y'+row['population'][1:-1].replace('-','_')
                        elif row['population'] in dic: column = dic[row['population']]
                        pop = pop = db.get_table('municipality_population', None, 'where name = \'continente\'')[column][0]
                    data.at[i,'value'] = (row['value']*1000)/(365.0*pop)
                    #print(data)
                #data[['value']]=data[['value']]/(365.0*10500)    
                result.append(data)
                
    result = pd.concat(result)
    pivot = result.pivot(index=['age','region'], columns=['drug_class','year']) 
    #return result.groupby(['grouping','population','year','drug_class'])['value'].first().unstack()
    print(pivot)
    return pivot
        

if __name__ == '__main__':
    df = summary_table()
    df.to_csv('../data/00_decomposed_dhd.csv')
    