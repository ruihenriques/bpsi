# - coding: utf-8 --
'''
@info webpage to retrieve traffic data
@author Rui Henriques
@version 1.0
'''

from pathlib import Path
import dash, flask
import pandas as pd, tabulate 
from bpsi.gui.app import app, db
from bpsi.database import query_utils, query_prescription, query_records
from bpsi.gui.utils import gui_utils, plot_utils
import dash_html_components as html
import dash_bootstrap_components as dbc
import dash_core_components as dcc
from dash.exceptions import PreventUpdate
from dash.dependencies import Input, Output, State


''' ========================== '''
''' ====== A: VARIABLES ====== '''
''' ========================== '''

qprefix = "stat_"
stat_language = "EN"
path = str(Path(__file__).parent.parent.parent.parent)+'/data/temp/'

tabmenu = [{'EN':'prescriptions','PT':'receitas médicas','ID':'drug'},
           {'EN':'visits','PT':'registos clínicos','ID':'recs'},
           {'EN':'users view','PT':'vista utilizador','ID':'user'},
           {'EN':'single user','PT':'utilizador único','ID':'uniq'}]

one_way_dictionary = {'drug':'fármaco','default (if applicable)':'default (se aplicável)'}
language_dictionary = {'to':one_way_dictionary,'from':{v: k for k, v in one_way_dictionary.items()}}

variable = {
    'drug':['drug_class','drug','users','specialty','age','gender','district','municipality'],
    'recs':['type','users','age','gender','district','municipality'],
    'user':['age','gender','type','drug_class','drug','specialty','district','municipality'],
    'uniq':[]}
criteria = {
    'drug':['#prescriptions','#users','#boxes','#drugs','sales','copayment'],
    'recs':['#records','#users','#locals'],
    'user':['#prescriptions','#records','#locals','#boxes','#drugs','sales','copayment'],
    'uniq':[]}

bins = ['default'] #+[str(i) for i in [4,8,12,16,20]]
granularity = ['overall','annual','semester','quarter','month']

main_parameters = {'EN':'targets','PT':'fim',
    'all':[],
    'drug':
        [({'EN':'primary','PT':'variável alvo'},variable['drug'],gui_utils.Button.singledrop,None),
         ({'EN':'criteria','PT':'critério'},criteria['drug'],gui_utils.Button.singledrop,None),
         ({'EN':'combined with','PT':'combinada com'},['none']+variable['drug'],gui_utils.Button.singledrop,None),
         ({'EN':'bins','PT':'categorias'},bins,gui_utils.Button.singledrop,None)],
    'recs':
        [({'EN':'primary','PT':'variável alvo'},variable['recs'],gui_utils.Button.singledrop,None),
         ({'EN':'criteria','PT':'critério'},criteria['recs'],gui_utils.Button.singledrop,None),
         ({'EN':'combined with','PT':'combinada com'},['none']+variable['recs'],gui_utils.Button.singledrop,None),
         ({'EN':'bins','PT':'categorias'},bins,gui_utils.Button.singledrop,None)],
    'user':
        [({'EN':'criteria','PT':'critério'},criteria['user'],gui_utils.Button.singledrop,None),
         ({'EN':'primary','PT':'variável alvo'},variable['user'],gui_utils.Button.singledrop,None),
         ({'EN':'secondary','PT':'variável alvo'},['none']+variable['user'],gui_utils.Button.singledrop,None)],
    'uniq':[({'EN':'identifier','PT':'identificador'},'000F5C391DEBB1E10127F33496455BF6',gui_utils.Button.input)]}

filter_parameters = {'EN':'filters','PT':'filtros',
    'all':[],
    'drug':
        [({'EN':'specialties','PT':'especialidades'},['all']+query_utils.get_specialties(db),gui_utils.Button.multidrop),
         ({'EN':'drug classes','PT':'classe fármacos'},['all']+query_utils.get_drug_classes(db),gui_utils.Button.multidrop),
         ({'EN':'drugs','PT':'fármacos'},['all']+query_utils.get_drugs(db),gui_utils.Button.multidrop),
         ({'EN':'gender','PT':'género'},['all','male','female'],gui_utils.Button.multidrop),
         ({'EN':'ages','PT':'idades'},['all']+query_utils.get_ages(db),gui_utils.Button.multidrop)],
    'recs':
        [({'EN':'types','PT':'tipos'},['all']+query_utils.get_record_types(),gui_utils.Button.multidrop),
         ({'EN':'entities','PT':'entidades'},['all']+query_utils.get_record_locations(db),gui_utils.Button.multidrop),
         ({'EN':'gender','PT':'género'},['all','male','female'],gui_utils.Button.multidrop),
         ({'EN':'ages','PT':'idades'},['all']+query_utils.get_ages(db),gui_utils.Button.multidrop)],
    'user':
        [({'EN':'gender','PT':'género'},['all','male','female'],gui_utils.Button.multidrop),
         ({'EN':'ages','PT':'idades'},['all']+query_utils.get_ages(db),gui_utils.Button.multidrop),
         ({'EN':'specialties','PT':'especialidades'},['all']+query_utils.get_specialties(db),gui_utils.Button.multidrop),
         ({'EN':'drug classes','PT':'classe fármacos'},['all']+query_utils.get_drug_classes(db),gui_utils.Button.multidrop),
         ({'EN':'drugs','PT':'fármacos'},['all']+query_utils.get_drugs(db),gui_utils.Button.multidrop),
         ({'EN':'record types','PT':'tipos'},['all']+query_utils.get_record_types(),gui_utils.Button.multidrop),
         ({'EN':'entities','PT':'entidades'},['all']+query_utils.get_record_locations(db),gui_utils.Button.multidrop)],
    'uniq':[({'EN':'variables','PT':'variáveis'},['all'],gui_utils.Button.multidrop)]}

spatiotemporal_parameters = {'EN':'spatiotemporal','PT':'espaçotemporal',
    'all':
        [({'EN':'years','PT':'anos'},[2016,2019],gui_utils.Button.years),
         ({'EN':'dates','PT':'datas'},['1-1-2019','31-12-2019'],gui_utils.Button.daterange)],
    'drug':[({'EN':'granularity','PT':'granularidade'},granularity,gui_utils.Button.singledrop),
            ({'EN':'districts','PT':'distritos'},['all']+query_utils.get_districts(db),gui_utils.Button.multidrop),
            ({'EN':'municipalities','PT':'concelhos'},['all']+query_utils.get_municipalities(db),gui_utils.Button.multidrop)],
    'recs':[({'EN':'granularity','PT':'granularidade'},granularity,gui_utils.Button.singledrop),
            ({'EN':'districts','PT':'distritos'},['all']+query_utils.get_districts(db),gui_utils.Button.multidrop),
            ({'EN':'municipalities','PT':'concelhos'},['all']+query_utils.get_municipalities(db),gui_utils.Button.multidrop)],
    'user':[({'EN':'districts','PT':'distritos'},['all']+query_utils.get_districts(db),gui_utils.Button.multidrop),
            ({'EN':'municipalities','PT':'concelhos'},['all']+query_utils.get_municipalities(db),gui_utils.Button.multidrop)],
    'uniq':[({'EN':'granularity','PT':'granularidade'},granularity,gui_utils.Button.singledrop)]}

chart_parameters = {'EN':'results','PT':'resultados',
    'all':
        [({'EN':'files','PT':'ficheiros'},html.Div(),gui_utils.Button.html,True),
         ({'EN':'figure','PT':'visualização'},html.Div(),gui_utils.Button.html),
         ({'EN':'preview','PT':'preview'},'Select parameters and run...',gui_utils.Button.text)],
    'drug':[],'recs':[],'user':[],'uniq':[]}


''' ================================= '''
''' ====== B: LAYOUT RENDERING ====== '''
''' ================================= '''

def get_param_box(tab,params):
    cardstyle = {'padding':'7px 6px 1px 6px','background-color':'rgba(120,194,173,0.1)','margin':5} 
    titlestyle = {'font-size':'10px','fontWeight':'bold','color':'rgba(120,194,173,0.8)','text-align':'left','margin':'-4px 0px 4px 0px'}
    buttons = [html.Div(params[stat_language].upper(),style=titlestyle)]
    for entry in [tab,'all']:
        for button in params[entry]:
            button_id, label = button[0]['EN'], button[0][stat_language]
            buttons.append(gui_utils.get_button(qprefix+button_id+tab, label, button[1], button[2], sel_options=None))
    return dbc.Col(dbc.Card(buttons,color="primary",outline=True,style=cardstyle))

def get_page_layout(tab):
    left_menu = get_param_box(tab,main_parameters)
    mid_menu = get_param_box(tab,filter_parameters)
    right_menu = get_param_box(tab,spatiotemporal_parameters)
    menus = dbc.Row([left_menu, mid_menu, right_menu],no_gutters=True,style={'margin-top':10})
    run_label = 'RUN' if stat_language == 'EN' else 'SUBMETER'
    run_style = {'font-size':'11px','fontWeight':'bold','height':'30px','margin-bottom':5}
    run_button = dbc.Button(run_label,id=qprefix+"run_"+tab,color="primary",outline=False,className="mr-1",block=True,style=run_style)
    run_menu = dbc.Row(run_button,style={'margin':-2,'margin-top':14})
    chart_menu = dbc.Row(get_param_box(tab,chart_parameters), style={'margin-top':10})
    return [menus,run_menu,chart_menu]
    
def get_layout(language):
    global stat_language
    stat_language = language
    tab_buttons = [dbc.Tab(label=entry[stat_language].upper(),id=qprefix+entry['ID']) for entry in tabmenu]
    tabs = dbc.Tabs(tab_buttons,id=qprefix+"tabs",style={'font-size':'11px'})
    tab_contents = [html.Div(get_page_layout(entry['ID']),id=qprefix+"page"+entry['ID'],style={'display':'none'}) for entry in tabmenu]
    return html.Div([tabs,html.Div(tab_contents)])

@app.callback([Output(qprefix+"page"+entry['ID'], "style") for entry in tabmenu],Input(qprefix+"tabs", "active_tab"))
def switch_tab(at):
    if not dash.callback_context.triggered: raise PreventUpdate
    res = [{'display':'none'}]*len(tabmenu)
    res[int(at[4:])] = {'display':'block'}
    return res

''' ================================= '''
''' ====== B: LAYOUT RENDERING ====== '''
''' ================================= '''

def get_outputs(tab):
    return [Output(qprefix+"files"+tab,"children"),Output(qprefix+"figure"+tab,"children"),Output(qprefix+"preview"+tab,"value")]

def get_states(tab):
    result = []
    for param_menu in [main_parameters,filter_parameters,spatiotemporal_parameters]:
        for select in ['all',tab]:
            for param in param_menu[select]:
                button_id = qprefix+param[0]['EN']+tab 
                if param[0]['EN']=='dates': result += [State(button_id,'start_date'),State(button_id,'end_date')]
                else: result.append(State(button_id,'value'))
    return result

def process_states(rawstates):
    states = {}
    for state in rawstates: 
        if state.endswith('value'): states[state[len(qprefix):-10]]=rawstates[state]
        else: states[state[len(qprefix):]]=rawstates[state]
    print("STATES:",states)
    return states

def get_results(df,primary,secondary,granularity):
    
    '''A: plot dataframe'''
    charts = []
    if primary=="users": charts.append(dbc.Col(plot_utils.get_histogram(df,primary,secondary)))
    else:
        if granularity=="user":
            charts.append(dbc.Col(plot_utils.get_violin_chart(df,primary,secondary)))
        elif granularity=="overall":
            charts.append(dbc.Col(plot_utils.get_pie_chart(df,primary,secondary)))
            charts.append(dbc.Col(plot_utils.get_bar_chart(df,primary,secondary)))
        else: charts.append(dbc.Col(plot_utils.get_line_chart(df,primary,secondary)))

    '''B: save and preview dataframe'''
    df.name = "results.csv"
    df.to_csv(path+df.name)
    link = dcc.Link(df.name,href='/'+qprefix+'/'+df.name,refresh=True,style={'text-align':'left'})
    file_link = [dbc.Row([html.Div("Download file:",style={'margin-left':15,'margin-right':6,'color':'gray'}),link])]
    preview = "Preview of first lines of \""+df.name+"\":\n"+tabulate.tabulate(df.head(100), headers='keys', tablefmt='psql', numalign="right")
    return file_link, dbc.Row(charts), preview


@app.callback(get_outputs('drug'),Input(qprefix+"run_drug",'n_clicks'),get_states('drug'))
def run_drug(inp,*args):
    if not dash.callback_context.triggered: raise PreventUpdate
    states = process_states(dash.callback_context.states)
    primary, secondary = states['primary'], states['combined with']
    if secondary=="none" or primary==secondary: secondary = None
    df = query_prescription.get_prescription_data(db,
            groupby = [primary] if secondary is None else [primary, secondary], 
            criteria = states['criteria'], 
            granularity = states['granularity'],
            idate = pd.to_datetime(states['datesdrug.start_date']), 
            fdate = pd.to_datetime(states['datesdrug.end_date']), 
            district = None if 'all' in states['districts'] else states['districts'], 
            municipality = None if 'all' in states['municipalities'] else states['municipalities'],
            specialty = None if 'all' in states['specialties'] else states['specialties'], 
            age = None if 'all' in states['ages'] else states['ages'], 
            gender = None if 'all' in states['gender'] else [entry[0].upper() for entry in states['gender']], 
            drug_class=None if 'all' in states['drug classes'] else states['drug classes'], 
            drug=None if 'all' in states['drugs'] else states['drugs'])
    print(df.head())
    df.rename(columns={'type':'drug_class'},inplace=True)
    return get_results(df,primary,secondary,states['granularity'])

@app.callback(get_outputs('recs'),Input(qprefix+"run_recs",'n_clicks'),get_states('recs'))
def run_recs(inp,*args):
    if not dash.callback_context.triggered: raise PreventUpdate
    states = process_states(dash.callback_context.states)
    primary, secondary = states['primary'], states['combined with']
    if secondary=="none" or primary==secondary: secondary = None
    print("PRIMARY",primary,secondary)
    df = query_records.get_record_data(db,
            groupby = [primary] if secondary is None else [primary, secondary], 
            criteria = states['criteria'], 
            granularity = states['granularity'],
            idate = pd.to_datetime(states['datesrecs.start_date']), 
            fdate = pd.to_datetime(states['datesrecs.end_date']), 
            types = None if 'all' in states['types'] else states['types'], 
            district = None if 'all' in states['districts'] else states['districts'], 
            municipality = None if 'all' in states['municipalities'] else states['municipalities'],
            age = None if 'all' in states['ages'] else states['ages'], 
            gender = None if 'all' in states['gender'] else [entry[0].upper() for entry in states['gender']])
    print(df.head())
    return get_results(df,primary,secondary,states['granularity'])

@app.callback(get_outputs('user'),Input(qprefix+"run_user",'n_clicks'),get_states('user'))
def run_user(inp,*args):
    if not dash.callback_context.triggered: raise PreventUpdate
    states = process_states(dash.callback_context.states)
    primary, secondary = states['primary'], states['secondary']
    if secondary=="none" or primary==secondary: secondary = None
    print("PRIMARY",primary,secondary)
    groupby = ["users",primary]
    if secondary is not None: groupby.append(secondary)
    states['municipalities'] = ['beja'] #TO COMMENT
    print(states['criteria'])
    if '#records' in states['criteria'] or '#locals' in states['criteria']:
        df = query_records.get_record_data(db,
            groupby = groupby, 
            criteria = states['criteria'], 
            granularity = 'overall',
            idate = pd.to_datetime(states['datesuser.start_date']), 
            fdate = pd.to_datetime(states['datesuser.end_date']), 
            types = None if 'all' in states['record types'] else states['record types'], 
            district = None if 'all' in states['districts'] else states['districts'], 
            municipality = None if 'all' in states['municipalities'] else states['municipalities'],
            age = None if 'all' in states['ages'] else states['ages'], 
            gender = None if 'all' in states['gender'] else [entry[0].upper() for entry in states['gender']])
    else:
        df = query_prescription.get_prescription_data(db,
            groupby = groupby, 
            criteria = states['criteria'], 
            granularity = 'overall',
            idate = pd.to_datetime(states['datesuser.start_date']), 
            fdate = pd.to_datetime(states['datesuser.end_date']), 
            district = None if 'all' in states['districts'] else states['districts'], 
            municipality = None if 'all' in states['municipalities'] else states['municipalities'],
            specialty = None if 'all' in states['specialties'] else states['specialties'], 
            age = None if 'all' in states['ages'] else states['ages'], 
            gender = None if 'all' in states['gender'] else [entry[0].upper() for entry in states['gender']], 
            drug_class=None if 'all' in states['drug classes'] else states['drug classes'], 
            drug=None if 'all' in states['drugs'] else states['drugs'])
    print(df.head())
    return get_results(df,primary,secondary,'user')

@app.callback(get_outputs('uniq'),Input(qprefix+"run_uniq",'n_clicks'),get_states('uniq'))
def run_uniq(inp,*args):
    if not dash.callback_context.triggered: raise PreventUpdate
    states = process_states(dash.callback_context.states)
    user_id = states['identifier']
    
    '''A: collect dataframes'''
    df1 = query_prescription.get_prescription_data(db,
            groupby = [], 
            criteria = ['*'], 
            granularity = states['granularity'],
            idate = pd.to_datetime(states['datesuniq.start_date']), 
            fdate = pd.to_datetime(states['datesuniq.end_date']),
            users = [user_id])
    df2 = query_records.get_record_data(db,
            groupby = [], 
            criteria = ['*'], 
            granularity = states['granularity'],
            idate = pd.to_datetime(states['datesuniq.start_date']), 
            fdate = pd.to_datetime(states['datesuniq.end_date']),
            users = [user_id])

    '''B: produce outputs'''
    print("chart1:")
    df1 = df1.loc[:, ~df1.columns.duplicated()]
    chart1 = plot_utils.get_strip_chart(df1,primary="type", secondary="drug", yval="price")
    print("chart2:")
    df2[["value"]] = 1
    chart2 = plot_utils.get_bar_chart(df2, "type", "local_id")
    print("endchart")
    df1.name, df2.name = "prescriptions.csv", "visits.csv"
    df1.to_csv(path+df1.name)
    df2.to_csv(path+df2.name)
    link1 = dcc.Link(df1.name,href='/'+qprefix+'/'+df1.name,refresh=True,style={'text-align':'left','margin-right':10})
    link2 = dcc.Link(df2.name,href='/'+qprefix+'/'+df2.name,refresh=True,style={'text-align':'left','margin-right':10})
    links = [dbc.Row([html.Div("Download files:",style={'margin-left':15,'margin-right':6,'color':'gray'}),link1,link2])]
    preview = "Preview of first lines of \""+df1.name+"\":\n"+tabulate.tabulate(df1.head(20), headers='keys', tablefmt='psql', numalign="right")
    preview += "\n\nPreview of first lines of \""+df2.name+"\":\n"+tabulate.tabulate(df2.head(20), headers='keys', tablefmt='psql', numalign="right")
    return links, dbc.Row([dbc.Col(chart1),dbc.Col(chart2)]), preview

@app.server.route('/'+qprefix+'/<path:fname>')
def serve_files_exploration(fname):
    return flask.send_from_directory(path,fname)


''' ===================== '''
''' ====== C: MAIN ====== '''
''' ====================== '''

if __name__ == '__main__':
    app.layout = html.Div(get_layout('EN'),id="layout",style={'width':'80%','margin-top':'40px'}) 
    app.run_server(debug=True, port=8050)
