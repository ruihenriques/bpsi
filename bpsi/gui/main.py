# - coding: utf-8 --
'''
@info GUI main
@author Rui Henriques
@version 1.0
'''

import dash
from bpsi.gui.app import app
from dash.dependencies import Input, Output
from dash.exceptions import PreventUpdate
import dash_bootstrap_components as dbc
import dash_html_components as html

''' =========================== '''
''' ====== A: PARAMETERS ====== '''
''' =========================== '''

language = "EN"
active_page = 'home'

flag = {'EN':'Português','PT':'English'}
home = {'EN':'HOME','PT':'HOME'}
pagetitle = {'EN':'PoliPrescription: Actionable Learning from SNS Data',
             'PT':'PoliPrescrição: Diretrizes para a Saúde Mental centradas nos Dados'}
footnote = '@acknowledgments Luis Madeira (unknownplace AT gmail.com) and Rui Henriques (rmch AT tecnico.ulisboa.pt)'

menu = [{'EN':'statistical_exploration','PT':'análise_exploratória','color':'primary'},
        {'EN':'poliprescription','PT':'poliprescrição','color':'secondary'},
        {'EN':'emerging_patterns','PT':'padrões_emergentes','color':'info'}]

''' ======================= '''
''' ====== B: LAYOUT ====== '''
''' ======================= '''

from bpsi.gui.pages import statistical_exploration, poliprescription, emerging_patterns

def get_main_page():
    menu_buttons = []
    button_style = {'margin':'5px','font-size':'10px','fontWeight':'bold'}
    for index, entry in enumerate(menu, start=0):
        button = dbc.Button(entry[language].replace("_"," "), id="button_"+str(index), color=entry['color'], className="mr-1", style=button_style)
        menu_buttons.append(dbc.Row(dbc.Col(button)))
    return dbc.Card(menu_buttons,id="main_page",style={'display':'block','padding':5}) 

def get_pages():
    pages = []
    for index, entry in enumerate(menu, start=0):
        pages.append(html.Div(eval(entry['EN']+'.get_layout(\''+language+'\')'),id="page_"+str(index),style={'display':'none'}))
    return html.Div(pages,id="page")

def get_layout():
    clean_style = {'font-size':'11px','color':'gray','fontWeight':'bold','textAlign':'right','margin-top':'-20px'}
    language_sel = html.Header(dbc.Button(flag[language],id="flag_button",color="light",className="mr-1"),style=clean_style)
    header = html.H6(pagetitle[language],style={'color':'rgb(66,104,124)','fontWeight':'bold','margin':5,'textAlign':'center'})
    home_button = html.Div(dbc.Button(home[language],color="light",className="mr-1",style=clean_style),id="home_button",style={'display':'none'})
    body = html.Div([get_main_page(),home_button,get_pages()],style={'margin':'25px 90px 25px 100px','padding':'10px',"text-align":"center"}) 
    footer = html.Footer(footnote,style={'font-size':'11px','color':'gray','textAlign':'center'})
    return [language_sel,header,body,footer]

''' ================================= '''
''' ====== D: PAGE TRANSITIONS ====== '''
''' ================================= '''

@app.callback([Output('page_'+str(i),'style') for i in range(len(menu))]+[Output('home_button','style'),Output('main_page','style')],
              [Input('button_'+str(i),'n_clicks') for i in range(len(menu))]+[Input('home_button','n_clicks')])
def click_page(*inp):
    if not dash.callback_context.triggered: raise PreventUpdate
    res = [{'display':'none'}]*(len(menu)+2)
    active_page = dash.callback_context.triggered[0]['prop_id'][:-9]
    if active_page.startswith('home'): res[-1] = {'display':'block'}
    else: res[int(active_page[7:])], res[-2] = {'display':'block'}, {'display':'block'}
    return res

@app.callback(Output('layout','children'),Input('flag_button','n_clicks'))
def change_language(*inp):
    if not dash.callback_context.triggered: raise PreventUpdate
    global language
    language = 'PT' if language=='EN' else 'EN'
    return get_layout()

''' ===================== '''
''' ====== E: MAIN ====== '''
''' ===================== '''
    
if __name__ == "__main__":
    app.layout = html.Div(get_layout(),id="layout",style={'width':'83%','margin-top':'40px'}) 
    app.run_server(debug=True, port=8050)
