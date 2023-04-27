# - coding: utf-8 --
'''
@info major results on hospitalizations
@author Rui Henriques
@version 1.0
'''

import pandas as pd
from datetime import datetime
from bpsi.gui.app import db
from bpsi.database import query_prescription
from bpsi.gui.utils import plot_utils, map_utils
from bpsi.utils import tmaps

''' ============================== '''
''' ====== A: DISTRICT DIST ====== '''
''' ============================== '''

district, municipality = None, None
idate, fdate = datetime(2018,1,1), datetime(2019,12,31)

def district_class_drug_bar():
    mdistrict = False
    result = []
    density = db.get_table_from_query("select * from district_density")
    density[['district']] = density[['name']]
    for criterion in ['ddds_taken','#prescriptions']: #"#users"
        title = "Idade - class - fármaco"
        data = query_prescription.get_prescription_data(db, groupby=["district" if mdistrict else "nuts","drug_class"], 
                                                        criteria=criterion, granularity="overall", idate=idate, fdate=fdate, district=district)
        data['type'].replace(tmaps.drug_class_map, inplace=True)
        print(data)
        if 'ddds' in criterion:
            data = pd.merge(data, density, on="district" if mdistrict else "nivel2", how='inner')
            data[['value']] = (data.value*1000)/(365.0*data.population)
            data.value = data.value.round(4)
        #else: data = pd.merge(data, density, on=region, how='inner')
        fig = plot_utils.get_bar_chart(data, primary="district" if mdistrict else "nivel2", secondary="type")
        crit = tmaps.criterion_map_en[criterion]
        result.append(('3_classbar_'+("district" if mdistrict else "nuts")+"_"+crit, plot_utils.embed(fig, ylabel=crit, width=700, height=300))) #title=title))
    return result 

def box_plot_district():
    result = []
    for criterion in ["#users","#prescriptions"]:
        data = query_prescription.get_prescription_data(db, groupby=["district"], criteria=criterion, granularity="quarter", idate=idate, fdate=fdate, municipality=municipality)
        data[['value']]=data[['value']].round(0).astype(int)
        print(data)
        for normalized in [False,True]:
            if normalized:
                density = db.get_table_from_query("select * from district_density")
                density[['district']] = density[['name']]
                data = pd.merge(data, density, on='district', how='inner')
                data[["value"]] = data.value/data.population
                data.value = data.value.round(4)
            print(data)
            fig = plot_utils.get_box_plot(data,"district")
            if normalized:
                ylabel = "#prescrições por residente por trimestre" if criterion=="#prescriptions" else "%residentes prescritos por trimestre"
            else: ylabel = "#prescrições por trimestre" if normalized else "residentes prescritos por trimestre"
            title="Prevalência por distrito ("+ylabel+")"
            filename = '1_boxdistrict_'+criterion+'_norm'+str(normalized)            
            result += [(filename,plot_utils.embed(fig, xlabel="distrito", ylabel=ylabel, clabel="distrito", width=800, height=490))]
    return result

def double_pie_chart_district_fin():
    #note = "Double pie chart with payment and participation volumes per class"
    mdistrict = True
    result = []
    vol_data = query_prescription.get_prescription_data(db, groupby=["district"], criteria="sales", granularity="overall", idate=idate, fdate=fdate, municipality=municipality)
    vol_data[['volumes']] = "total expenditure" #"valor total"
    part_data = query_prescription.get_prescription_data(db, groupby=["district"], criteria="copayment", granularity="overall", idate=idate, fdate=fdate, municipality=municipality)
    part_data[['volumes']] = "state-funded copayment" #comparticipação"
    data = pd.concat([vol_data,part_data])
    for normalized in [True]: #False
        region = "district" if mdistrict else "nuts"
        if normalized:
            density = db.get_table_from_query("select * from district_density")
            density[['district']] = density[['name']]
            data = pd.merge(data, density, on='district', how='inner')
            data[["value"]] = data.value/data.population
            data.value = data.value.round(4)
        print(data)
        bar_fig = plot_utils.get_bar_chart(data, primary=region, secondary="volumes")
        if normalized: ylabel = "(co)payment volume per citizen (Eur)" #"volume de (co)pagamentos por residente (Eur)"
        else: ylabel = "volume total de (co)pagamentos (Eur)"
        title="Investimento por distrito (2019)"
        fname = '2_piedistrict_indiv='+str(normalized)
        result += [(fname,plot_utils.embed(bar_fig, xlabel=region, ylabel=ylabel, clabel=region, width=800, height=400))]

    #part_data.rename(columns={'value':'copayment'})
    labels = vol_data['district'].tolist()+[entry+" " for entry in part_data['district'].tolist()]
    parents = ["" for entry in vol_data['district'].tolist()] + [entry for entry in part_data['district'].tolist()]
    values = vol_data['value'].tolist()+part_data['value'].tolist()
    fig = plot_utils.get_pie_hierarchy(labels,parents,values)
    title="Investimento por distrito (2019): volumes de pagamento (camada central) e participação (camada externa)"
    return [('2_piedistrict_combined',plot_utils.embed(fig))]+result


''' ================================== '''
''' ====== B: MUNICIPALITY MAPS ====== '''
''' ================================== '''

def municipality_map():
    result = []
    i = 1
    for dclass in [None,'antidepressivo','antipsicotico','benzodiazepina']:
        drugclass = None if dclass is None else [dclass]
        for prescription in [False,True]:
            title = "Distribuição da densidade de "+("prescrições" if prescription else "utentes prescritos")+" por residente"
            if dclass is not None: title += " [classe="+dclass+"s]"
            criteria = "#prescriptions" if prescription else "#users"
            data = query_prescription.get_prescription_data(db, groupby=["municipality"], criteria=criteria, granularity="overall", idate=idate, fdate=fdate, drug_class=drugclass, district=district)
            print(data)
            density = db.get_table_from_query("select * from municipality_density")
            density[['municipality']] = density[['name']]
            df = pd.merge(data, density, on='municipality', how='inner')
            df[["value"]] = df.value/df.population
            print(df)
            __, map_url = map_utils.get_painted_map(df,primary="municipality",label="others/temp_fmap_"+str(i))
            i = i+1
            result.append("<h3>"+title+"</h3><iframe src=\""+map_url+"\" height=\"700\" width=\"400\"></iframe>")
            #break
        #break 
    return result

def municipality_participation_map():
    result = []
    i = 1
    for criteria in [("sales","volume de gastos"),("copayment","participação")]:
        title = "Distribuição do "+criteria[1]+" investido por município"
        data = query_prescription.get_prescription_data(db, groupby=["municipality"], criteria=criteria[0], granularity="overall", idate=idate, fdate=fdate, district=['beja'])
        print(data)
        density = db.get_table_from_query("select * from municipality_density")
        density[['municipality']] = density[['name']]
        df = pd.merge(data, density, on='municipality', how='inner')
        df[["value"]] = df.value/df.population
        print(df)
        __, map_url = map_utils.get_painted_map(df,primary="municipality",label="others/temp_pmap_"+str(i))
        i = i+1
        result.append("<h3>"+title+"</h3><iframe src=\""+map_url+"\" height=\"700\" width=\"400\"></iframe>")
        #break 
    return result


''' ===================== '''
''' ====== C: MAIN ====== '''
''' ===================== '''

def get_figures(speed = False):
    if speed: 
        global idate, district
        idate, district, municipality = datetime(2018,1,1), ['beja'], ['beja','cadaval']
    result = []
    #result += district_class_drug_bar()
    #result += box_plot_district()
    result += double_pie_chart_district_fin()
    #result.append(municipality_map())
    #result.append(municipality_participation_map())
    return result
