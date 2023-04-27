# - coding: utf-8 --
'''
@info major results on hospitalizations
@author Rui Henriques
@version 1.0
'''

import pandas as pd, seaborn as sns
import matplotlib.pyplot as plt
from bpsi.gui.app import db
from bpsi.gui.utils import plot_utils

def get_figures(filename):
    result = []
    dfs = []
    for ctype in [('csp',100)]:#('urg',100),('con',100)]:#,('int',40)]:#
        query = 'select records_'+ctype[0]+'_2019.user_id, drug_class.type, count(*) as value from records_'+ctype[0]+'_2019 '
        query += 'inner join prescription_2019 on prescription_2019.user_id = records_'+ctype[0]+'_2019.user_id ' 
        query += 'inner join drug_class on prescription_2019.drug = drug_class.drug '
        query += 'group by records_'+ctype[0]+'_2019.user_id, drug_class.type'
        print(query)
        for histo in [False]: #True
            df = db.get_table_from_query(query)
            df['type'] = pd.Categorical(df['type'], ['antidepressivo','antipsicotico','benzodiazepina'])
            print(df)
            if histo: fig = sns.histplot(data=df, binwidth=1, x="value", hue="type", element='step') #stat="density", element='step') #kde=True,
            else: fig = sns.kdeplot(data=df, bw=1, x="value", hue="type", common_norm=False, fill=True, multiple="layer", common_grid=True) #, element='step') #kde=True,
            #fig = sns.displot(data=df, kind="kde", x="value", hue="type", facet_kws={'xlim': (0, ctype[1])}, fill=True) #stat="density", element='step') #kde=True,
            fig.set_xlim(0, ctype[1])
            fig.set_xlabel('#entradas')
            fig.set_ylabel('#utentes' if histo else "probabilidade")
            fig.get_figure().savefig(filename+"_1_histo_"+ctype[0]+"_density="+str(not(histo))+".pdf")
            fig.get_figure().clf() 
            #plot_utils.embed(fig, xlabel='#visits', ylabel='#users')
            #fig.get_figure().savefig("output2.png")
            #fig.savefig("output.png")
            #fig = plot_utils.get_histogram(df,split='type')
            #df[['visit_type']] = ctype
            #
            #dfs.append(df)
    #dfs = pd.concat(dfs)
    return result
