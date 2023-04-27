# - coding: utf-8 --
'''
@info utilities to draw the ilu gui
@author Rui Henriques
@version 1.0
'''

import pandas as pd
import dash_core_components as dcc 
import dash_html_components as html
import dash_bootstrap_components as dbc
from enum import Enum


''' ============================== '''
''' ====== A: CREATE BUTTON ====== '''
''' ============================== '''

Button = Enum('Button','singledrop input hidden checkbox multidrop daterange years unidrop graph html text radio')

def get_button(button_id, title, values, button_type, sel_options=None):
    '''
    @function draws button
    @inputs id, label, values, button_type (boolean), options
    @returns Dash button
    '''
    button = None
    style={'width':'100%','font-size':'12px','display':'inline-block'}
    
    #A: create button
    if button_type is Button.input: 
        style['margin-bottom'], style['height']='7px', '30px'
        button = dcc.Input(id=button_id,value='0' if values is None else values,style=style)
    elif button_type is Button.hidden:
        return html.Div(dcc.Input(id=button_id,value='0' if values is None else values,style={'width':'100%','display':'none'}))
    elif button_type is Button.daterange: 
        mystyle = {'font-size':'10px','margin-bottom':"7px",'margin-left':"-8px",'padding':0,'width':'300px','display':'block'}
        button = dcc.DatePickerRange(id=button_id,start_date=pd.to_datetime(values[0]),end_date=pd.to_datetime(values[1]),style=mystyle)
    elif button_type is Button.years: 
        marks = {i:{'label':str(i), 'style':{'font-size':'9px'}} for i in range(values[0],values[1]+1,1)}
        button = dcc.RangeSlider(id=button_id,step=1,min=values[0],max=values[1],value=values,marks=marks,verticalHeight=1)
    elif button_type is Button.html:
        return html.Div(id=button_id,children=[values],style={'width':'100%','text-align':'left'})
    elif button_type is Button.text:
        style['height'], style['font-family'], style['font-size'] = '320px', 'monospace', '12px'
        return html.Div(style={'overflow':'auto','display':'flex','whiteSpace':'pre-line','margin-bottom':5},#,'flex-direction':'column-reverse'},
                          children=[dcc.Textarea(id=button_id,value=values,placeholder=values,style=style)])
    else: 
        options = []
        for v in values: 
            if type(v) is str: options.append({'value':v, 'label':' '+v.replace('_',' ').capitalize()})
            else: options.append({'value':str(v), 'label':' '+str(v)})
        if button_type is Button.radio: 
            sel_option = options[0]['value'] if sel_options is None else sel_options
            labelstyle = {'display':'inline-block','font-size':'11px','margin':5,'color':'rgb(62,62,62)'} 
            button = dcc.RadioItems(id=button_id,options=options,value=sel_option,labelStyle=labelstyle,style=style)
        elif button_type is Button.checkbox: 
            button = dcc.Checklist(id=button_id,options=options,value=[] if sel_options is None else sel_options,
                                   labelStyle={'display':'inline-block','margin':5},style=style)
            if len(values)==1: return html.Div(button)
        else:
            style['min-height'], style['max-height'] = "1px", "200px"
            multi = True if button_type is Button.multidrop else False
            sel_options = ([values[0]] if multi else values[0]) if sel_options is None else sel_options
            button = dcc.Dropdown(id=button_id,options=options,value=sel_options,multi=multi,style=style)
            
    #B: frame button
    title_style = {'margin-top':(4 if button_type is Button.radio else 8),'font-size':'11px','color':'rgb(32,32,32)'}
    titlehtml = html.Label(title.replace('_',' ').capitalize()+':', style=title_style)
    return dbc.Row([dbc.Col(titlehtml,width=4),dbc.Col(button,width=8)],no_gutters=True)

def get_null_label():
    return html.Label('None',style={'color':'gray'})
