# - coding: utf-8 --
'''
@info major results on drug profiling
@author Rui Henriques
@version 1.0
'''

import pandas as pd
from datetime import datetime
from bpsi.gui.app import db
from bpsi.database import query_prescription
from bpsi.gui.utils import plot_utils

idate, fdate, district = datetime(2016,1,1), datetime(2019,12,31), None

def drugs_per_year():
    result = []
    dmap = {"#prescriptions":"#prescrições","#users":"#utentes","#boxes":"#caixas","sales":"volume gastos (Eur)"}
    for criteria in [["#prescriptions"],["#users"],["#boxes"],["sales","copayment"]]: #["ddds_presc"]]:#,
        dataresult = []
        for criterion in criteria:
            data = query_prescription.get_prescription_data(db, groupby=["drug_class"], criteria=criterion, granularity="annual", 
                                                            idate=idate, fdate=fdate, district=district, poli=True)
            data = data[data.type != 'outros']
            data.rename(columns={'year':'date'}, inplace=True)
            data[['criterion']]="total" if criterion=="sales" else ("copay" if criterion=="copayment" else criterion)
            
            if criterion.startswith("ddds"):
                pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
                data[['value']]=(data[['value']]*1000)/(365.0*pop)
                
            dataresult.append(data)
        data = pd.concat(dataresult)
        print(data)
        if len(dataresult)==1: fig = plot_utils.get_line_chart(data, primary='type')
        else: fig = plot_utils.get_line_chart(data, primary='type', secondary='criterion')
        fig.update_layout(xaxis=dict(dtick=1,range=[2015.5,2019.5]))
        fig.update_yaxes(rangemode="tozero")
        ylabel = "DIDs" if criterion.startswith("ddds") else criteria[0]
        result.append(('1_drugclassyear_'+criteria[0],plot_utils.embed(fig, ylabel=ylabel, width=500, height=250)))
    return result

def drugs_per_class_bar():
    result = []
    for dclass in ['antidepressivo','antipsicotico','benzodiazepina']:
        for criterion in ["#users"]:#"ddds_presc"]:#,"#prescriptions","#users"]:
            data = query_prescription.get_prescription_data(db, groupby=["drug_class","drug"], criteria=criterion, granularity="annual", 
                                                            idate=idate, fdate=fdate, drug_class=[dclass], district=district, poli=True)
            data['year'] = data['year'].astype(str)
            if criterion.startswith("ddds"):
                pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
                data[['value']]=(data[['value']]*1000)/(365.0*pop)
            fig = plot_utils.get_bar_chart(data, primary='drug',secondary="year")
            fig.update_layout(barmode='group',xaxis={'categoryorder':'total descending'})
            filename = '2_drugyearbar_'+criterion+'_'+dclass
            ylabel = "DIDs" if criterion.startswith("ddds") else criterion
            result.append((filename,plot_utils.embed(fig, ylabel=ylabel, width=1200, height=250))) #title="Top "+dclass+"s",
        #charts.append(dbc.Col(plot_utils.get_bar_chart(data, primary='drug')))
    return result

def get_figures(speed = False):
    if speed: 
        global idate, district
        idate, district = datetime(2019,1,1), ['beja']
    return drugs_per_year()#+drugs_per_class_bar()
