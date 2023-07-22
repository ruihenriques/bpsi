# - coding: utf-8 --
'''
@info summary table
@author Rui Henriques
@version 1.0
'''

import pandas as pd
from bpsi.gui.app import db
from bpsi.database import query_prescription

def summary_table(criteria):
    result = []
    for criterion in criteria:
        for drugclass in ['antidepressivo','antipsicotico','benzodiazepina']:
            dclass = [drugclass] if drugclass is not None else None  
            for group in [None]:#,'nuts','gender','age']: #None,'drug_class','gender','age','district',
                data = query_prescription.get_prescription_data(db, groupby=[group], criteria=criterion, drug_class=dclass, granularity="annual")
                data[['criterion']] = criterion                
                data[['drug_class']] = 'all' if drugclass is None else drugclass
                                 
                if group==None: 
                    data[['population']]='all'
                    data[['grouping']]=''
                else: 
                    data[['grouping']]=data.columns[0]
                    data.rename(columns={data.columns[0]:'population'}, inplace=True)
                    
                if "ddds" in criterion:
                    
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
                     
                else: data[['value']]=data[['value']].round(0).astype(int)
                    
                result.append(data)
    result = pd.concat(result)
    print(result)
    #return result.pivot(index=['grouping','population'], columns=['drug_class','year']) 
    return result.groupby(['criterion','grouping','drug_class','population','year'])['value'].first().unstack()
    print(result)
        

if __name__ == '__main__':
    df = summary_table(["ddds_package","sales","copayment"]) #"#prescriptions","#users","#boxes"
    df.to_csv('../data/summary.csv')
    