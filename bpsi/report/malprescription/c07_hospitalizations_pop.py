# - coding: utf-8 --
'''
@info major results on hospitalizations
@author Rui Henriques
@version 1.0
'''

import pandas as pd, seaborn as sns
from bpsi.gui.app import db
from bpsi.gui.utils import plot_utils

def get_figures(filename):
    result = []
    dfs = []
    for ctype in [('int',70),('urg',120),('con',120),('csp',120)]:
        query = 'select records_'+ctype[0]+'_2019.user_id, drug_class.type, count(*) as value from records_'+ctype[0]+'_2019 '
        query += 'inner join poliprescription on poliprescription.user_id = records_'+ctype[0]+'_2019.user_id ' 
        query += 'inner join prescription_2019 on poliprescription.user_id = prescription_2019.user_id ' 
        query += 'inner join drug_class on prescription_2019.drug = drug_class.drug '
        query += 'group by records_'+ctype[0]+'_2019.user_id, drug_class.type'
        print(query)
        df1 = db.get_table_from_query(query)
        df1[['population']]="poli"
        #df1[['percent']] = (df1['value']/df1['value'].sum())*100000
            
        query = 'select records_'+ctype[0]+'_2019.user_id, drug_class.type, count(*) as value from records_'+ctype[0]+'_2019 '
        query += 'inner join prescription_2019 on prescription_2019.user_id = records_'+ctype[0]+'_2019.user_id ' 
        query += 'inner join drug_class on prescription_2019.drug = drug_class.drug '
        query += 'group by records_'+ctype[0]+'_2019.user_id, drug_class.type'
        print(query)
        df2 = db.get_table_from_query(query)
        df2[['population']]="all"            
        #df2[['percent']] = (df2['value']/df2['value'].sum())*100000
        df = pd.concat([df1,df2])
        print(df)
        for dclass in [None,'antidepressivo','antipsicotico','benzodiazepina']:
            if dclass is not None: data = df.loc[df['type'] == dclass]
            else: data = df    
                
                if histo:
                    fig = sns.histplot(data=data, binwidth=1, x="value", hue="population", element='step', stat="probability", common_norm=False) #stat="density", element='step') #kde=True,
                    #plot_utils.embed(fig, xlabel='#visits', ylabel='#users')
                    #fig.get_figure().savefig("output2.png")
                else: #fig = sns.displot(data=df, kind="kde", x="value", hue="population", facet_kws={'xlim': (0, 40)}, fill=True) #stat="density", element='step') #kde=True,
                    fig = sns.kdeplot(data=data, bw=.1, x="value", hue="population", common_norm=False, fill=True) #bw_adjust=.1, gridsize=100 stat="density", element='step')
                fig.set_xlim(0, ctype[1])
                fig.set_xlabel('#visits')
                fig.set_ylabel("probability")
                fig.get_figure().savefig(filename+"_1_histo_"+ctype[0]+"_"+('all' if dclass is None else dclass)+"_density="+str(not(histo))+".pdf")
                fig.get_figure().clf() 
                result.append(("1_histo_"+ctype[0]+"_density="+str(not(histo)),fig)) 
            #df[['visit_type']] = ctype
            #dfs.append(df)
    #dfs = pd.concat(dfs)
    return result
