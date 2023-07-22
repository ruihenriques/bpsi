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
from bpsi.utils import tmaps

idate, fdate, district = datetime(2016,1,1), datetime(2019,12,31), None

def drugs_per_year():
    result = []
    pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
    for criteria in [["#users"]]:#['ddds_taken'],["#prescriptions"],["#boxes"],["sales","copayment"]]:
        dataresult = []
        for criterion in criteria:
            data = query_prescription.get_prescription_data(db, groupby=["drug_class"], criteria=criterion, granularity="annual", idate=idate, fdate=fdate, district=district)
            data = data[data.type != 'outros']
            data['type'].replace(tmaps.drug_class_map, inplace=True)
            data.rename(columns={'year':'date'}, inplace=True)
            if 'ddds' in criterion: data['value'] = (data['value']*1000)/(365.0*pop)
            data[['criterion']]=tmaps.criterion_map_en[criterion]
            dataresult.append(data)
        data = pd.concat(dataresult)
        print(data)
        if len(dataresult)==1: fig = plot_utils.get_line_chart(data, primary='type')
        else: fig = plot_utils.get_line_chart(data, primary='type', secondary='criterion')
        fig.update_layout(xaxis=dict(dtick=1,range=[2015.5,2019.5]))
        fig.update_yaxes(rangemode="tozero")
        ylabel = tmaps.criterion_map_en[criteria[0]]
        result.append(('1_drugclassyear_'+criteria[0],plot_utils.embed(fig, ylabel=ylabel, width=500, height=250)))
    return result

def drugs_per_class_bar():
    result = []
    criteria = ["#prescriptions"]#"ddds_taken","#users"
    pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
    for dclass in ['antidepressivo','antipsicotico','benzodiazepina']:
        for criterion in criteria: #prescription in [False]:#,True]:
            data = query_prescription.get_prescription_data(db, groupby=["drug"], criteria=criterion, granularity="annual", idate=idate, fdate=fdate, drug_class=[dclass], district=district)
            data['year'] = data['year'].astype(str)
            if 'ddds' in criterion:        
                data['value'] = (data['value']*1000)/(365.0*pop)
            data['drug'].replace(tmaps.drug_map, inplace=True)
            #data.rename(columns=dmap, inplace=True)
            fig = plot_utils.get_bar_chart(data, primary='drug',secondary="year")
            fig.update_layout(barmode='group',xaxis={'categoryorder':'total descending'})
            filename = '2_drugyearbar_'+tmaps.criterion_map_en[criterion]+'_'+tmaps.drug_class_map[dclass]
            result.append((filename,plot_utils.embed(fig, ylabel=tmaps.criterion_map_en[criterion], width=1200, height=250))) #title="Top "+dclass+"s",
        #charts.append(dbc.Col(plot_utils.get_bar_chart(data, primary='drug')))
    return result

def get_figures(speed = False):
    if speed: 
        global idate, district
        idate, district = datetime(2018,1,1), ['beja']
    return drugs_per_class_bar() #drugs_per_year()
