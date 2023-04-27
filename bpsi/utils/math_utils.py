'''
@info math utils
@author Rui Henriques
@version 1.0
'''

import math, random
from scipy import stats
from shapely.geometry import Point, Polygon
#from geopandas import GeoDataFrame

def t_test(a, b):
    print(stats.ttest_ind(a,b))

def aggregate(mlist):
    agregado = set()
    for entries in mlist: 
        for entry in entries: 
            agregado.add(entry) 
    return list(agregado)

def to_int(mlist):
    result = []
    for v in mlist:
        if math.isnan(v): continue
        if type(v) is float: result.append(int(v))
        else: result.append(v)
    return result

degrees_to_radians = math.pi / 180.0

def radians(point):
    return point * degrees_to_radians

def to_radians(polygon):
    points = []
    for x,y in polygon.exterior.coords:
        points.append([radians(x),radians(y)])
    return Polygon(points)
        
def df_to_radians(df):
    df['latitude'] = radians(df['latitude'])
    df['longitude'] = radians(df['longitude'])
    return df

def generate_random(number, polygon):
    points = []
    minx, miny, maxx, maxy = polygon.bounds
    while len(points) < number:
        pnt = Point(random.uniform(minx, maxx), random.uniform(miny, maxy))
        if polygon.contains(pnt):
            points.append(pnt)
    return points

'''def pandas_to_geopandas(df, geometry_key):
    geometry = [eval(geom['type'])(geom['coordinates']) for geom in df[geometry_key]]
    crs = {'init': 'epsg:4326'}
    gdf = GeoDataFrame(df, crs=crs, geometry=geometry)
    # Projection in the metric system
    gdf.to_crs(epsg=3395, inplace=True)
    return gdf'''

def event_location_matches(coord, geojson):
    if geojson.geom_type == 'Point':
        # tolerancia de 5.62 meters
        geojson = geojson.buffer(6.449806198659062e-05)
        return geojson.intersects(coord)
    return geojson.contains(coord)

def convert_to_radians(lat, lon):
    degrees_to_radians = math.pi / 180.0
    return (90.0 - lat) * degrees_to_radians, lon * degrees_to_radians

def calculate_manathan_distance(stop1, stop2):
    lat1, lon1 = convert_to_radians(stop1.stop_lon, stop1.stop_lat)
    lat2, lon2 = convert_to_radians(stop2.stop_lon, stop2.stop_lat)
    delta_lat, delta_lon = abs(lat2 - lat1), abs(lon2 - lon1)
    
    hav_lat = (math.sin(delta_lat / 2)) ** 2
    hav_lon = math.sin(delta_lon / 2) ** 2
    a_12 = hav_lat + (math.cos(lat1) * math.cos(lat2) * hav_lon)
    atan = math.atan2(math.sqrt(a_12), math.sqrt(1 - a_12))
    return 2 * 6371000 * atan

def point_distance_radians(p1, p2):
    return distance_from_radians(p1.y, p2.y, p1.x, p2.x)

def distance_from_radians(lat1, lat2, lon1, lon2):
    delta_lat, delta_lon = abs(lat2 - lat1), abs(lon2 - lon1)
    hav_lat, hav_lon = (math.sin(delta_lat / 2)) ** 2, math.sin(delta_lon / 2) ** 2
    a_12 = hav_lat + (math.cos(lat1) * math.cos(lat2) * hav_lon)
    #Euclidean: math.sqrt((lat1 -lat2)**2 + (lon1-lon2)**2)
    return 2 * 6371000 * math.atan2(math.sqrt(a_12), math.sqrt(1 - a_12)) # radians-metros

if __name__ == '__main__':
    t_test([0.5,0.5,0.52,0.5,0.5],[0.45,0.47,0.45,0.45,0.45])
