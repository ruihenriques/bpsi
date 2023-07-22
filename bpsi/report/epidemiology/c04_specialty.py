# - coding: utf-8 --
'''
@info major results on prescribing specialty
@author Rui Henriques
@version 1.0
'''

from datetime import datetime
from bpsi.gui.app import db
from bpsi.database import query_prescription
from bpsi.gui.utils import plot_utils
from bpsi.utils import tmaps

idate, fdate, district = datetime(2018,1,1), datetime(2019,12,31), None

def double_pie_chart_spec():
    result = []
    pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
    for criterion in ['ddds_taken','#prescriptions']: #"#users"
        data = query_prescription.get_prescription_data(db, groupby=["drug_class","specialty_group"], criteria=criterion, 
                                                        granularity="overall", idate=idate, fdate=fdate, district=district)
        #data["specialty"].replace({"-1": "NA"}, inplace=True)
        data['type'].replace(tmaps.drug_class_map, inplace=True)
        if 'ddds' in criterion:
            data['value'] = (data['value']*1000)/(365.0*pop)
        data.to_csv("specpie_"+criterion+".csv", sep='\t')
        print(data)
        fig = plot_utils.get_pie_chart(data, primary="type", secondary="specialty_group")
        fname = '1_piedspec_'+criterion
        result.append((fname,plot_utils.embed(fig))) #title=title
    return result 

def class_spec_bar():
    result = []
    pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
    for criterion in ['ddds_taken','#prescriptions']: #"#users"
        fname = '2_barspec_'+criterion
        data = query_prescription.get_prescription_data(db, groupby=["specialty","drug_class"], criteria=criterion, granularity="overall", idate=idate, fdate=fdate, district=district)
        data['type'].replace(tmaps.drug_class_map, inplace=True)
        data['specialty'].replace(tmaps.spec_map, inplace=True)
        if 'ddds' in criterion:
            data['value'] = (data['value']*1000)/(365.0*pop)
        print(data)
        fig = plot_utils.get_bar_chart(data, primary="specialty", secondary="type", stacked=True, fully_stacked=True)
        fig.update_layout(barmode='stack',xaxis={'categoryorder':'category ascending'})
        result.append((fname,plot_utils.embed(fig, ylabel=tmaps.criterion_map_en[criterion], width=1000, height=450))) #title=title
    return result

def spec_drug_distribution():
    result = []
    pop = db.get_table('municipality_population', None, 'where name = \'continente\'')['total'][0]
    for dclass in ['antidepressivo','antipsicotico','benzodiazepina']:#None
        drugclass = None if dclass is None else [dclass]
        for criterion in ['ddds_taken','#prescriptions']: #"#users"
            fname = '3_barspec_'+criterion+"_"+('all' if dclass is None else dclass)
            specg, dclassg = "specialty_group" if dclass else "specialty","drug" if dclass else "type"
            data = query_prescription.get_prescription_data(db, groupby=[specg, "drug" if dclass else "drug_class"], criteria=criterion, 
                                                            granularity="overall", idate=idate, fdate=fdate, drug_class=drugclass, district=district)
            state_spec = data.groupby([specg, dclassg]).agg({'value': 'sum'})
            data = state_spec.groupby(level=0).apply(lambda x: 100 * x / float(x.sum()))
            data = data.reset_index()
            #data['percentage']=data['value']/data.groupby('specialty_major')['value'].transform('sum')
            if dclass is None: data["specialty"].replace({"-1": "NA"}, inplace=True)
            if dclass == None: data['type'].replace(tmaps.drug_class_map, inplace=True)
            data["specialty_group"].replace(tmaps.spec_group_map, inplace=True)
            data['drug'].replace(tmaps.drug_map, inplace=True)
            if 'ddds' in criterion:
                data['value'] = (data['value']*1000)/(365.0*pop)
            print(data)
            fig = plot_utils.get_bar_chart(data, primary=specg, secondary=dclassg, stacked=True)
            fig.update_layout(barmode="relative")
            result.append((fname,plot_utils.embed(fig, ylabel=tmaps.criterion_map_en[criterion], width=1200, height=500))) #title=title
    return result


def get_figures(speed = False):
    if speed: 
        global idate, district
        idate, district = datetime(2019,1,1), ['beja']
    return class_spec_bar()+spec_drug_distribution()#+double_pie_chart_spec()    