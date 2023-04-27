# - coding: utf-8 --
'''
@info charts for first general article
@author Rui Henriques
@version 1.0
'''

import pandas as pd
from datetime import datetime
from bpsi.gui.app import app, db
from bpsi.database import query_prescription, query_records
from bpsi.gui.utils import gui_utils, plot_utils, map_utils
import dash_core_components as dcc
import dash_bootstrap_components as dbc
import dash_html_components as html


''' ============================== '''
''' ====== A: DISTRICT DIST ====== '''
''' ============================== '''

idate, fdate = datetime(2019,1,1), datetime(2019,12,31)

def figures_to_html(figs, filename="dashboard", maps=False):
    dashboard = open(filename+".html", 'w')
    dashboard.write("<html><head><style>.myDiv{width:90%;margin:30}.mTop{margin-top:40}</style></head>")
    dashboard.write("<body><div class=\"myDiv\">\n")
    for fig in figs:
        if maps: inner_html = fig
        else: inner_html = fig.to_html().split('<body>')[1].split('</body>')[0]
        dashboard.write("<div class=\"mTop\">"+inner_html+"</div>")
    dashboard.write("</div></body></html>\n")

def box_plot_district():
    result = []
    for criteria in ["#prescriptions","#users"]:
        data = query_prescription.get_prescription_data(db, groupby=["district"], criteria=criteria, granularity="quarter", idate=datetime(2018,1,1), fdate=fdate) #municipality=['beja','cadaval'])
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
            result += [plot_utils.embed(fig, title="Prevalência por distrito ("+ylabel+")", xlabel="distrito", ylabel=ylabel, clabel="distrito")]
    return result

def double_pie_chart_district_fin():
    #note = "Double pie chart with payment and participation volumes per class"
    result = []
    vol_data = query_prescription.get_prescription_data(db, groupby=["district"], criteria="sales", granularity="overall", idate=idate, fdate=fdate)#municipality=['beja','cadaval','bombarral'])
    vol_data[['volumes']] = "payment"
    part_data = query_prescription.get_prescription_data(db, groupby=["district"], criteria="copayment", granularity="overall", idate=idate, fdate=fdate)#municipality=['beja','cadaval','bombarral'])
    part_data[['volumes']] = "copayment"
    data = pd.concat([vol_data,part_data])
    print(">>>",data)
    for normalized in [False,True]:
        if normalized:
            density = db.get_table_from_query("select * from district_density")
            density[['district']] = density[['name']]
            data = pd.merge(data, density, on='district', how='inner')
            data[["value"]] = data.value/data.population
            data.value = data.value.round(4)
        print(data)
        bar_fig = plot_utils.get_bar_chart(data, primary="district", secondary="volumes")
        if normalized: ylabel = "volume de (co)pagamentos por residente"
        else: ylabel = "volume total de (co)pagamentos"
        result += [plot_utils.embed(bar_fig, title="Investimento por distrito (2019)", xlabel="distrito", ylabel=ylabel, clabel="distrito")]
        
    part_data.rename(columns={'value':'copayment'})
    labels = vol_data['district'].tolist()+[entry+" " for entry in part_data['district'].tolist()]
    parents = ["" for entry in vol_data['district'].tolist()] + [entry for entry in part_data['district'].tolist()]
    values = vol_data['value'].tolist()+part_data['value'].tolist()
    fig = plot_utils.get_pie_hierarchy(labels,parents,values)
    return [plot_utils.embed(fig, title="Investimento por distrito (2019): volumes de pagamento (camada central) e participação (camada externa)")]+result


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
            data = query_prescription.get_prescription_data(db, groupby=["municipality"], criteria=criteria, granularity="overall", idate=idate, fdate=fdate, drug_class=drugclass) #district=['beja'])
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
        data = query_prescription.get_prescription_data(db, groupby=["municipality"], criteria=criteria[0], granularity="overall", idate=idate, fdate=fdate) #district=['beja'])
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


''' ========================== '''
''' ====== C: DRUG DIST ====== '''
''' ========================== '''

def drugs_per_class_bar():
    result = []
    i = 1
    for dclass in ['antidepressivo','antipsicotico','benzodiazepina']:
        for prescription in [False,True]:
            criteria = "#prescriptions" if prescription else "#users"
            data = query_prescription.get_prescription_data(db, groupby=["drug"], criteria=criteria, granularity="annual", idate=datetime(2018,1,1), fdate=fdate, drug_class=[dclass]) #district=['beja'])
            data['year'] = data['year'].astype(str)
            fig = plot_utils.get_bar_chart(data, primary='drug',secondary="year")
            fig.update_layout(barmode='group',xaxis={'categoryorder':'total descending'})
            ylabel = "#prescrições" if prescription else "#utentes"
            result.append(plot_utils.embed(fig, title="Top "+dclass+"s",ylabel=ylabel))
        #charts.append(dbc.Col(plot_utils.get_bar_chart(data, primary='drug')))
    return result

''' ================================= '''
''' ====== D: DEMOGRAPHIC DIST ====== '''
''' ================================= '''

def double_pie_chart_demographic():
    result = []
    for dclass in [None,'antidepressivo','antipsicotico','benzodiazepina']:
        drugclass = None if dclass is None else [dclass]
        for prescription in [False,True]:
            title = "Distribuição demográfica do número de "+("prescrições" if prescription else "utentes prescritos")
            if dclass is not None: title += " classe="+dclass+"s"
            criteria = "#prescriptions" if prescription else "#users"
            data = query_prescription.get_prescription_data(db, groupby=["age","gender"], criteria=criteria, granularity="overall", idate=idate, fdate=fdate, drug_class=drugclass)#district=['beja'])
            print(data)
            fig = plot_utils.get_pie_chart(data, primary="gender", secondary="age")
            result.append(plot_utils.embed(fig, title=title))
    return result 

def drug_gender_age_bar():
    result = []
    for prescription in [False,True]:
        criteria = "#prescriptions" if prescription else "#users"
        title = "Distribuição demográfica do número de "+("prescrições" if prescription else "utentes prescritos")+" por fármaco"
        data = query_prescription.get_prescription_data(db, groupby=["drug","gender","age"], criteria=criteria, granularity="overall", idate=idate, fdate=fdate) #district=['beja'])
        print(data)
        fig = plot_utils.get_bar_chart(data, primary="drug", secondary="gender", horizontal=False)
        result.append(plot_utils.embed(fig, title=title))
    return result 

def age_class_drug_bar():
    result = []
    for prescription in [False,True]:
        title = "Idade - class - fármaco"
        criteria = "#prescriptions" if prescription else "#users"
        data = query_prescription.get_prescription_data(db, groupby=["age","drug_class","drug"], criteria=criteria, granularity="overall", idate=idate, fdate=fdate) #district=['beja'])
        print(data)
        fig = plot_utils.get_bar_chart(data, primary="age", secondary="type")
        result.append(plot_utils.embed(fig, title=title))
    return result 


''' ========================== '''
''' ====== E: SPEC DIST ====== '''
''' ========================== '''

def double_pie_chart_spec():
    result = []
    for prescription in [False,True]:
        title = "Distribuição do número de "+("prescrições" if prescription else "utentes prescritos")+" por especialidade"
        criteria = "#prescriptions" if prescription else "#users"
        data = query_prescription.get_prescription_data(db, groupby=["drug_class","specialty"], criteria=criteria, granularity="overall", idate=idate, fdate=fdate) #district=['beja'])
        print(data)
        fig = plot_utils.get_pie_chart(data, primary="type", secondary="specialty")
        result.append(plot_utils.embed(fig, title=title))
    return result 

def class_spec_bar():
    result = []
    for prescription in [False,True]:
        title = "Distribuição do número de "+("prescrições" if prescription else "utentes prescritos")+" por especialidade (log bar)"
        criteria = "#prescriptions" if prescription else "#users"
        data = query_prescription.get_prescription_data(db, groupby=["drug_class","specialty"], criteria=criteria, granularity="overall", idate=idate, fdate=fdate) #district=['beja'])
        print(data)
        fig = plot_utils.get_bar_chart(data, primary="type", secondary="specialty", log=True, horizontal=False, stacked=True)
        result.append(plot_utils.embed(fig, title=title))
    return result 

def spec_drug_distribution():
    result = []
    for dclass in [None,'antidepressivo','antipsicotico','benzodiazepina']:
        drugclass = None if dclass is None else [dclass]
        for prescription in [False,True]:
            criteria = "#prescriptions" if prescription else "#users"
            title = "Distribuição do número de "+("prescrições" if prescription else "utentes prescritos")+" por especialidade"
            if dclass is not None: title += " [classe="+dclass+"s]"
            data = query_prescription.get_prescription_data(db, groupby=["specialty","drug" if dclass else "drug_class"], criteria=criteria, granularity="overall", idate=idate, fdate=fdate, drug_class=drugclass)
            print(data)
            fig = plot_utils.get_bar_chart(data, primary="specialty", secondary="drug" if dclass else "type", stacked=True, fully_stacked=True)
            result.append(plot_utils.embed(fig, title=title))
    return result


''' =========================== '''
''' ====== F: PRESC DIST ====== '''
''' =========================== '''

def drugs_per_prescription_histo():
    result = []
    for criteria in [('#drugs','#fármacos'),('#boxes','#caixas')]:
        for log in [True,False]:
            title = criteria[1]+" por prescrição (log="+str(log)+")"
            data = query_prescription.get_prescription_data(db, groupby=["presc_id"], criteria=criteria[0],granularity="overall", idate=idate, fdate=fdate) #district=['beja'])
            print(data)
            fig = plot_utils.get_histogram(data,log=log)
            result.append(plot_utils.embed(fig, title=title))
    return result 

def number_doubtful_prescriptions_bar():
    note = "Doubtful prescriptions chart"
    #data = query_prescription.get_prescription_data(db, groupby=["specialty","drug"], criteria=criteria, granularity="overall", idate=idate, fdate=fdate, drug_class=drug_class, district=['beja'])
    return note, html.Div()


''' ========================== '''
''' ====== G: USER DIST ====== '''
''' ========================== '''

def users_histo():
    result=[]
    for criteria in [('#prescriptions','#prescrições'),('#boxes','#caixas'),('#drugs','#fármacos')]:
        for dclass in [None,'antidepressivo','antipsicotico','benzodiazepina']:
            drugclass = None if dclass is None else [dclass]
            title = "Distribuições de utentes por consumo em 2019: critério="+criteria[1]+("" if dclass is None else " [classe="+dclass+"]")
            data = query_prescription.get_prescription_data(db, groupby=["user_id"], criteria=criteria[0], granularity="overall", idate=idate, fdate=fdate, drug_class=drugclass) #district=['beja'])
            print(data)
            fig = plot_utils.get_histogram(data)
            result.append(plot_utils.embed(fig, title=title))
    return result

''' ===================== '''
''' ====== H: MAIN ====== '''
''' ===================== '''

import dash
from dash.exceptions import PreventUpdate
from dash.dependencies import Input, Output, State

@app.callback(Output("result_ola","children"),Input("run_result",'n_clicks'))
def run_drug(inp,*args):
    if not dash.callback_context.triggered: raise PreventUpdate
    result =[]
    #figures_to_html(box_plot_district(),filename="district_box_plots") #YES
    #figures_to_html(double_pie_chart_district_fin(),filename="district_pie_bars") #YES
    #figures_to_html(drugs_per_class_bar(),filename="drugs_per_class_bar") #YES
    #figures_to_html(double_pie_chart_demographic(),filename="demographics_1") #YES
    #figures_to_html(age_class_drug_bar()+drug_gender_age_bar(),filename="demographics_primary") #YES
    figures_to_html(municipality_map(),filename="municipality_map_charts",maps=True) #YES
    #figures_to_html(municipality_participation_map(),filename="municipality_map_participation",maps=True) #YES
    #figures_to_html(double_pie_chart_spec()+class_spec_bar(),filename="specialties") #YES
    #figures_to_html(spec_drug_distribution(),filename="specialties_2") #YES
    #figures_to_html(drugs_per_prescription_histo(),filename="histo_prescriptions")
    #figures_to_html(users_histo(),filename="histo_users") #YES
    
    #figures_to_html(number_doubtful_prescriptions_bar(),filename="doubtful_prescriptions")
    return [html.Div([dcc.Graph(figure=entry,style={'margin':5}),html.Br()]) for entry in result] 

if __name__ == '__main__':
    app.layout = html.Div([dbc.Button("run",id="run_result",color="primary",outline=False,className="mr-1",block=True),
                           html.Div([],id="result_ola",style={"width":"80%","margin":40})])
    app.run_server(debug=True, port=8050)
    #print("OLA")
    