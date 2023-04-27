# - coding: utf-8 --
'''
@info webpage to retrieve traffic data
@author Rui Henriques
@version 1.0
'''

import dash
from bpsi.gui.app import app
from bpsi.gui import utils
import dash_html_components as html
from dash.dependencies import Input, Output
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc


''' ============================ '''
''' ====== A: PAGE PARAMS ====== '''
''' ============================ '''

qprefix = "epat_"
tabmenu = [{'EN':'prescriptions','PT':'receitas médicas','ID':'drug'},
           {'EN':'visits','PT':'registos clínicos','ID':'recs'},
           {'EN':'user view','PT':'vista utilizador','ID':'user'}]

drug_layout = html.Div('Ola1')
recs_layout = html.Div('Ola2')
user_layout = html.Div('Ola3')

'''goal = {('estrutura',['time series','eventos'],utils.Button.radio)}
main_parameters = []
filtering_parameters = [
    ('modalidade',['1','2'],utils.Button.multidrop,[]),
    ('estrutura',['time series','eventos'],utils.Button.radio),
    ('granularidade_em_minutos','15',utils.Button.input),
    ('formato',['CSV','html'],utils.Button.radio)]

charts = [('files',utils.get_null_label(),utils.Button.html,True),
          ('preview','Select parameters and run...',utils.Button.text)]'''

def get_layout(language):
    tab_buttons = [dbc.Tab(label=entry[language],id=qprefix+entry['ID']) for entry in tabmenu]
    tabs = dbc.Tabs(tab_buttons,id=qprefix+"tabs",style={'margin':20,'margin-bottom':0})
    return html.Div([tabs,html.Div(id=qprefix+"tabcontent")])

@app.callback(Output(qprefix+"tabcontent", "children"),Input(qprefix+"tabs", "active_tab"))
def switch_tab(at):
    print("0SWITCH",dash.callback_context.triggered)
    if not dash.callback_context.triggered: raise PreventUpdate
    print("SWITCH:",at[4:])
    tab = tabmenu[int(at[4:])]['ID']
    return dbc.Card(eval(tab+"_layout"),className="mt-3",style={'margin':20})

''' ===================== '''
''' ====== C: MAIN ====== '''
''' ====================== '''

if __name__ == '__main__':
    app.layout = get_layout('EN')
    app.run_server(debug=True, port=8050)
