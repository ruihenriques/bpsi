'''
@info utilities for map design
@author Rui Henriques
@version 1.0
'''

import numpy as np, pandas as pd
from unidecode import unidecode
import geopandas, pandas
import folium, dash_html_components as html

def hex_to_RGB(hex):
    return np.array([int(hex[i:i + 2], 16) for i in range(1, 6, 2)])

def RGB_to_hex(RGB):
    RGB = [int(x) for x in RGB]
    return "#" + "".join(["0{0:x}".format(v) if v < 16 else "{0:x}".format(v) for v in RGB])

def get_color(value, gradient): 
    interval = len(gradient)
    for i in range(len(gradient)):
        if value < gradient[i][0]:
            interval = i
            break
    if interval == 0: final_color = gradient[interval][1]
    elif interval == len(gradient): final_color = gradient[interval - 1][1]
    else:
        interval_start = gradient[interval - 1]
        interval_end = gradient[interval]
        delta = (value - interval_start[0]) / (interval_end[0] - interval_start[0])
        start_RGB = hex_to_RGB(interval_start[1])
        end_RGB = hex_to_RGB(interval_end[1])
        final_color = RGB_to_hex(np.add(start_RGB, np.multiply(delta, np.subtract(end_RGB, start_RGB))))
    return final_color

def get_painted_map(df,primary,label="temp_map"):
    min_value, max_value = df['value'].min(), df['value'].nlargest(2).values[1]
    start_color, end_color ='#00ff00', '#ff0000'
    filename = "districts" if primary=="district" else "municipalities"
    varname = "NAME_1" if primary=="district" else "NAME_2"
    geodf = geopandas.read_file('../../data/Zonamento/'+filename+'.geojson')#[['NAME_1','geometry']]
    pandas.set_option('display.max_columns', None)
    print(geodf)
    geodf[[primary]]=geodf[varname].apply(lambda x:unidecode(x.lower()))
    df = pd.merge(geodf, df, on=primary, how='inner')
    df[['color']]='#bbbbbb'
    for i, row in df.iterrows():
        df.at[i,'color'] = get_color(row['value'], [[min_value, start_color], [max_value, end_color]]) 
    #df.to_json()
    print(df)
    my_map = get_portugal_map()
    folium.GeoJson(data=df,style_function=lambda x:{'fillColor':x['properties']['color'],'color':'#bbbbbb','weight':2},
                   tooltip=folium.GeoJsonTooltip(fields=('municipality','value'),aliases=('Municipality','Value',)),show=True).add_to(my_map)
    return embed_map(my_map,label=label)

def get_lisbon_map():
    return folium.Map(location=[38.74,-9.14],zoom_start=8,tiles="cartodbpositron")

def get_portugal_map():
    return folium.Map(location=[39.74,-8.14],zoom_start=7,tiles="cartodbpositron")

def embed_map(fmap, prefix='', height='700', label="temp_map"):
    map_url = prefix + label + ".html"
    fmap.save(map_url)
    iframe = html.Iframe(id=prefix + 'map', srcDoc=open(map_url, 'r').read(), width='100%', height=height)
    return html.Div(iframe, style={'margin-top': '20px'}), map_url

def csv_to_geojson():
    from shapely import wkt
    df = pandas.read_csv('../../../data/Zonamento/municipios.csv', encoding='utf-8', quotechar='"', delimiter=',')
    df['geometry'] = df.geometry2.apply(wkt.loads)
    df = geopandas.GeoDataFrame(df, crs="EPSG:4326", geometry='geometry')
    df = df[['NAME_2','geometry']]
    df.to_file("../../../data/Zonamento/municipalities.geojson", driver='GeoJSON')

if __name__ == '__main__':
    df = pd.DataFrame(data=[['lisboa',2],['bombarral',1],['cadaval',4],['porto',3],['beja',1]], columns=['municipality','value'])
    #print(df['value'].nlargest(2).values[1])
    component = get_painted_map(df,'municipality')
    from bpsi.gui.app import app
    app.layout = component 
    app.run_server(debug=True, port=8050)

