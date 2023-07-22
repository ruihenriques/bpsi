# - coding: utf-8 --
'''
@info major results on poliprescription
@author Rui Henriques
@version 1.0
'''

import numpy as np, pandas as pd
from datetime import datetime
from bpsi.gui.app import db
from bpsi.database import query_prescription
from bpsi.gui.utils import plot_utils

idate, fdate, district = datetime(2019,1,1), datetime(2019,12,31), None
colors = ['#636EFA', '#EF553B', '#00CC96', '#AB63FA', '#FFA15A', '#19D3F3', '#FF6692', '#B6E880', '#FF97FF', '#FECB52']

def drugs_per_prescription_histo():
    result = []
    for criteria in [('#drugs','#fármacos',True)]: #('#boxes','#caixas',False)]:
        title = criteria[1]+" por prescrição (log="+str(criteria[2])+")"
        data = query_prescription.get_prescription_data(db, groupby=["presc_id","drug_class"], criteria=criteria[0],granularity="overall", idate=idate, fdate=fdate, district=district)
        print(data)
        for dclass in ['antidepressivo','antipsicotico','benzodiazepina']:
            xlim = 5
            data.loc[data['value']>=xlim,'value'] = xlim-1
            data[['color']] = "standard"
            data.loc[data['value']>=3,'color'] = "poliprescription"
            if dclass is not None: mdata = data.loc[data['type'].isin([dclass])]
            else: mdata = data
            fig = plot_utils.get_histogram(mdata,log=True,xlim=xlim,split='color',color=[colors[2],colors[1]])
            myrange = range(1,xlim+1)
            myrange = [str(x) for x in myrange]
            myrange[xlim-1], myrange[xlim-2] = "", ">"+myrange[xlim-2]
            print(myrange)
            print(np.arange(1,xlim+1))
            #fig.update_traces(texttemplate='%{y:.3f}')
            fig.update_xaxes(type='linear', ticktext=myrange, tickvals=np.arange(1,xlim+1))
            #fig = plot_utils.get_histogram(data,log=criteria[2], color=[colors[3]])
            fname = '1_histopresc_'+criteria[0]+"_log="+dclass
            result.append((fname,plot_utils.embed(fig,xlabel="#drugs",ylabel="#prescriptions (log scale)",width=500,height=350))) #title=title
    return result 

def users_histo():
    result=[]
    for criteria in [('#drugs',True)]:#('#prescriptions','#prescrições',False),('#boxes','#caixas',False),('#drugs','#fármacos',True)]:
        #('sales','volume gastos total (Eur)',False),('#drugs','comparticipação (Eur)',False)]:
        data = query_prescription.get_prescription_data(db, groupby=["user_id","drug_class"], criteria=criteria[0], granularity="overall", 
                                                        idate=idate, fdate=fdate, drug_class=None, district=district)
        print(data)
        xlim = 0
        for dclass in ['antidepressivo','antipsicotico','benzodiazepina']:
            if criteria[0]=='#boxes': xlim=40 if dclass else 50
            if criteria[0]=='#prescriptions': xlim=20 if dclass else 30
            if criteria[0]=='#drugs': xlim=11 if dclass else 11
            data.loc[data['value']>=xlim,'value'] = xlim-1
            data[['color']] = "standard"
            data.loc[data['value']>=4,'color'] = "poliprescriptiion"
            print(data)
            fig = plot_utils.get_histogram(data,log=criteria[1],xlim=xlim,split='color',color=[colors[2],colors[1]])#[dclass[1]])
            myrange = range(1,xlim+1)
            print(myrange)
            myrange = [str(x) for x in myrange]
            myrange[xlim-1], myrange[xlim-2] = "", ">"+myrange[xlim-2]
            print(myrange)
            print(np.arange(1,xlim+1))
            fig.update_xaxes(type='linear', ticktext=myrange, tickvals=np.arange(1,xlim+1))
            fname = '2_histousers_'+criteria[0]+"_"+('all' if dclass is None else dclass)
            result.append((fname,plot_utils.embed(fig,xlabel=criteria[0],ylabel="#users"+(' (log scale)' if criteria[1] else ''),width=500,height=350))) #title=title
    return result

def dhd_histo():
    result=[]
    #('sales','volume gastos total (Eur)',False),('#drugs','comparticipação (Eur)',False)]:
    data = query_prescription.get_prescription_data(db, groupby=["presc_id","drug_class"], criteria="#drugs", granularity="overall", 
                                                    drug_class=None, idate=idate, fdate=fdate, district=district)
    data.rename(columns={'value':'count'}, inplace=True)
    data2 = query_prescription.get_prescription_data(db, groupby=["presc_id","drug_class"], criteria="ddds_presc", granularity="overall", 
                                                     drug_class=None, idate=idate, fdate=fdate, district=district)
    data = pd.merge(data, data2, on="presc_id")
    print(data)
    pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]                   
    data[['value']]=(data[['value']]*1000)/(365.0*pop)
    print(data)
    print(data)
    for dclass in ['antidepressivo','antipsicotico','benzodiazepina']:
        xlim = 5 if dclass else 11
        data.loc[data['count']>=xlim,'count'] = xlim-1
        data[['color']] = "standard"
        data.loc[data['count']>=3,'color'] = "poliprescription"
        if dclass is not None: mdata = data.loc[data['type_x'].isin([dclass])]
        else: mdata = data
        fig = plot_utils.get_histogram(mdata,x="count",y="value",log=True,xlim=xlim,split='color',color=[colors[2],colors[1]])
        myrange = range(1,xlim+1)
        print(myrange)
        myrange = [str(x) for x in myrange]
        myrange[xlim-1], myrange[xlim-2] = "", ">"+myrange[xlim-2]
        print(myrange)
        print(np.arange(1,xlim+1))
        fig.update_traces(texttemplate='%{y:.3f}')
        fig.update_xaxes(type='linear', ticktext=myrange, tickvals=np.arange(1,xlim+1))
        fname = '2_histousers_'+('all' if dclass is None else dclass)
        result.append((fname,plot_utils.embed(fig,xlabel="#drugs",ylabel="DIDs (log scale)",width=500,height=350))) #title=title
        #break
    return result

def get_figures(speed = False):
    if speed: 
        global idate, district
        idate, district = datetime(2019,1,1), ['beja']
    return drugs_per_prescription_histo() #users_histo()#dhd_histo()
