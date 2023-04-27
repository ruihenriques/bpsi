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


''' ============================== '''
''' ====== A: DISTRICT DIST ====== '''
''' ============================== '''

district, municipality = None, None
idate, fdate = datetime(2016,1,1), datetime(2019,12,31)

def box_plot_district():
    result = []
    for criteria in ["#users","#prescriptions"]:
        data = query_prescription.get_prescription_data(db, groupby=["district"], criteria=criteria, granularity="quarter", 
                                                        idate=datetime(2018,1,1), fdate=fdate, municipality=municipality,poli=True)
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
                ylabel = "#prescrições por residente por trimestre" if criteria=="#prescriptions" else "%residentes prescritos por trimestre"
            else: ylabel = "#prescrições por trimestre" if normalized else "residentes prescritos por trimestre"
            title="Prevalência por distrito ("+ylabel+")"
            filename = '1_boxdistrict_'+criteria+'_norm'+str(normalized)            
            result += [(filename,plot_utils.embed(fig, xlabel="distrito", ylabel=ylabel, clabel="distrito", width=800, height=490))]
    return result

def double_bar_chart_district_fin():
    #note = "Double pie chart with payment and participation volumes per class"
    criterion = "#prescriptions" #"ddds_presc" #
    data_poli = query_prescription.get_prescription_data(db, groupby=["district"], criteria=criterion, granularity="overall", 
                                                         idate=idate, fdate=fdate, municipality=municipality, poli=True)
    data_poli = data_poli.groupby(['district','year']).agg({'value':'sum'})
    print(data_poli)
    data_all = query_prescription.get_prescription_data(db, groupby=["district"], criteria=criterion, granularity="overall", 
                                                         idate=idate, fdate=fdate, municipality=municipality, poli=False)
    data_all = data_all.groupby(['district','year']).agg({'value':'sum'})
    data_all.rename(columns={'value':'value_all'}, inplace=True)
    print(data_all)
    data = pd.merge(data_poli, data_all, on=["district",'year'])
    #data[['percentage']]=0
    data.value = (data.value/data.value_all)*100
    print(data)
    data = data.reset_index()        
    data["year"] = data["year"].astype(str)
    bar_fig = plot_utils.get_bar_chart(data, primary="district", secondary="year")
    ylabel = "%DIDs" if criterion == "ddds_presc" else "%prescriptions"
    return [('2_relativepresc',plot_utils.embed(bar_fig, xlabel="distrito", ylabel=ylabel, width=800, height=400))]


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
        idate, district, municipality = datetime(2019,1,1), ['beja'], ['beja','cadaval']
    result = []
    result += box_plot_district()
    #result += double_bar_chart_district_fin()
    #result.append(municipality_map())
    #result.append(municipality_participation_map())
    return result
