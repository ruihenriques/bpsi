'''
@info utilities to draw the plots
@author Rui Henriques
@version 1.0
'''

import pandas as pd, random
import plotly.graph_objects as go
import plotly.express as px

''' ============================ '''
''' ====== A: CHART UTILS ====== '''
''' ============================ '''

def embed(figure, title=None, xlabel=None, ylabel=None, clabel=None, width=None, height=None):
    #figure.update_layout(color="red")
    #figure.update_traces(marker=dict(opacity=0))
    figure.update_layout(margin=dict(l=5,r=5,t=25,b=5),paper_bgcolor="rgba(0,0,0,0)")
    figure.update_layout(width=width, height=height)
    figure.update_layout(title=title, xaxis_title=xlabel, yaxis_title=ylabel, legend_title=clabel,font=dict(size=11))
    return figure
    #font=dict(family="Courier New, monospace",size=18,color="RebeccaPurple"))
    #return dcc.Graph(figure=figure,style={'margin':5})

def update_traces(figure):
    figure.update_traces(textfont_size=13,marker=dict(line=dict(color='#ffffff', width=1.5)))
    #figure.update_layout(uniformtext=dict(minsize=10,mode='hide'))
    return figure 

def get_box_plot(df,primary,secondary=None, points='outliers', orders={}):
    if secondary is not None: return px.box(df, x=primary, y='value', color=secondary, points=points, category_orders=orders)
    return px.box(df, x=primary, y='value', color=primary, points=points)

def get_pie_chart(df,primary,secondary=None):
    if secondary is None: return update_traces(px.pie(df, values='value', names=primary))
    return update_traces(px.sunburst(df, values='value', path=[primary,secondary]))#, color=secondary

def get_pie_hierarchy(first_layer,second_layer,values):
    return go.Figure(go.Sunburst(labels=first_layer,parents=second_layer,values=values))

def get_histogram(df,split=None,log=False,xlim=20,color=None,x=None,y=None):
    if x!=None: return px.histogram(df,x=x, y=y, color=split, barmode="overlay", log_y=log, text_auto=True, range_x=[0,xlim], color_discrete_sequence=color, histfunc='sum')
    return px.histogram(df,x='value', color=split, barmode="overlay", log_y=log, text_auto=True, range_x=[0,xlim], color_discrete_sequence=color)

def get_bar_chart(df,primary,secondary=None,log=False,horizontal=False,stacked=False,fully_stacked=False):
    print(df.head())
    mode = 'stack' if stacked else 'group'
    if fully_stacked:
        df[['value']]=df.groupby([primary]).value.apply(lambda x:100 * x/float(x.sum())).values
        print(df)
    if log:
        if secondary is None: fig = px.bar(df, x=primary, y='value', barmode=mode, hover_data=df.columns, log_y=log)
        else: fig = px.bar(df, x=primary, y="value", color=secondary, barmode=mode, log_y=log)
    else:
        if secondary is None: fig = px.bar(df, x=primary, y='value', barmode=mode, hover_data=df.columns, orientation='h' if horizontal else 'v')
        
        else: fig = px.bar(df, x=primary, y="value", color=secondary, barmode=mode, hover_data=df.columns, orientation='h' if horizontal else 'v')
        
    #fig.update_layout(margin=dict(l=5,r=5,t=5,b=5),paper_bgcolor="rgba(0,0,0,0)")#,plot_bgcolor='rgba(0,0,0,1)')
    fig.update_traces(textfont_size=11)
    return fig

def get_line_chart(df,primary,secondary=None):
    if secondary is None: return update_traces(px.line(df, x="date", y="value", color=primary))
    return update_traces(px.line(df, x="date", y="value", color=primary, line_group=secondary, line_dash=secondary, hover_name=secondary))

def get_violin_chart(df,primary,secondary=None,yval="value"):
    if secondary is None: return px.violin(df, y=yval, x=primary, box=True, points="all", hover_data=df.columns)
    else: return px.violin(df, y=yval, x=primary, color=secondary, box=True, points="all", hover_data=df.columns)

def get_strip_chart(df,primary,secondary=None,yval="value"):
    return px.strip(df, y=yval, x=primary, color=secondary, hover_data=df.columns)

''' ===================== '''
''' ====== B: MAIN ====== '''
''' ===================== '''

if __name__ == '__main__':
    data = []
    '''for i in range(100):
        data.append(['u'+str(i),random.randint(0, 30),'M' if random.choice([True, False]) else 'F'])
    df = pd.DataFrame(data, columns=['user','value','gender'])
    fig = get_histogram(df,'user')
    data = [['Brotizolam','F',119195],['Brotizolam','M',48469],['Escitalopram','F',484450],['Escitalopram','M',162433]]
    df = pd.DataFrame(data, columns=['drug','gender','value'])
    fig = get_pie_chart(df,'drug','gender')'''
    '''data = [['tom','M',10,'2010'],['tom','M',20,'2011'],['nick','M',17,'2010'],['nick','M',15,'2011'], ['juli','F',14,'2010'],['juli','F',14,'2011']]
    df = pd.DataFrame(data, columns=['name','gender','value','date'])
    df = df.pivot(index=['name','gender'], columns='date', values='value')
    df = df.stack(dropna=False).to_frame().reset_index()
    df.rename(columns={0:'value'},inplace=True)'''
    '''data = [['tom','M',10,'2010','1'],['tom','M',20,'2010','2'],['nick','M',17,'2010','1'],['nick','M',15,'2010','2'], ['juli','F',14,'2010','1'],['juli','F',14,'2010','2']]
    df = pd.DataFrame(data, columns=['name','gender','value','year','semester'])
    df['date'] = df['year'] + df['semester'] #pd.to_datetime()
    print(df)
    fig = get_line_chart(df,'gender','name')
    fig.show()
    data = [['tom','M','A',100],['tom','M','B',200],['nick','M','A',80],['nick','M','B',120],['juli','F','A',300],['juli','F','B',40],['juli2','F','A',200],['juli2','F','B',60]]
    df = pd.DataFrame(data, columns=['name','gender','class','value'])
    fig = get_violin_chart(df,'gender','class')
    db = db_connection.Database()
    df = db.get_table_from_query("select * from prescription_2019 inner join drug_class on prescription_2019.drug=drug_class.drug where prescription_2019.user_id in ('000F5C391DEBB1E10127F33496455BF6')")
    df = df.loc[:, ~df.columns.duplicated()]
    pd.set_option('display.max_columns', None)
    print(df.head(10))
    print(df.columns)
    #fig = get_strip_chart(df,'type',secondary="drug",yval="price")
    df[['value']]=1
    fig = get_bar_chart(df,'type', 'drug')'''
    df = pd.DataFrame(data=[['A',2],['A',3],['A',3],['B',2],['B',4],['B',1]], columns=['district','value'])
    df[['percentage']] = df.groupby(['district']).value.apply(lambda x:100 * x/float(x.sum())).values
    print(df.head())
    '''fig = get_box_plot(df,"district")
    fig.show()'''
    '''fig =go.Figure(go.Sunburst(
        labels=["A", "B", "C", "A ", "B ", "C "],
        parents=["", "", "", "A", "B", "C"],
        values=[10, 14, 12, 10, 2, 6],
    ))
    fig.update_layout(margin = dict(t=0, l=0, r=0, b=0))
    fig.show()'''
    
