# - coding: utf-8 --
'''
@info utilities to draw the ilu gui
@author Rui Henriques
@version 1.0
'''

import pandas as pd
from datetime import datetime, timedelta
from enum import Enum
from time import gmtime, strftime

Granularity = Enum('Granularity','day week month quarter semester annual')
week_days = {'segunda':1,'terca':2,'quarta':3,'quinta':4,'sexta':5,'sabado':6,'domingo':7}
calendar = {'todos_dias':range(1,8),'dias_uteis':range(1,6),'fim_de_semana':range(6,8)}

def get_day_partitions(gran,idate,fdate):
    year=2019
    ndays = datetime(year,12,31).timetuple().tm_yday
    mask = None
    if gran is Granularity.day: 
        day_partitions = [(i,i+1) for i in range(0,ndays)]
        dates = pd.date_range(idate,fdate, freq='d')
    if gran is Granularity.week: 
        day_partitions = [(i,i+8) for i in range(0,ndays,8)]
        dates = pd.date_range('2014-01-01','2016-12-31', freq='w')
    if gran is Granularity.annual: 
        day_partitions = [(0,365)]
        dates = pd.date_range(idate,fdate, freq='YS')
    if gran is Granularity.month: 
        mask=list(range(0,13))
        dates = pd.date_range(idate,fdate, freq='MS')
    if gran is Granularity.quarter: 
        mask=list(range(0,13,3))
        dates = pd.date_range(idate,fdate, freq='QS')
    if gran is Granularity.semester: 
        mask=list(range(0,13,6))
        dates, qdates = [], pd.date_range(idate,fdate, freq='QS')
        for i in range(0,len(qdates),2): dates.append(qdates[i])

    if mask:
        day_partitions = []
        prev = mask.pop(0)
        for month in mask:
            iday = datetime(year,prev+1,1).timetuple().tm_yday 
            fday = ndays if month==12 else datetime(year,month+1,1).timetuple().tm_yday-1
            day_partitions.append((iday,fday)) 
            prev = month
    return day_partitions, dates


def get_calendar_days(calendario):
    dias = set()
    for entry in calendario:
        if entry in week_days: dias.add(week_days[entry])
        elif entry in calendar: dias.update(calendar[entry])
    if len(dias)==7: return "all"
    return list(dias)

def convert_to_seconds(dt):
    return (dt.hour * 60 + dt.minute) * 60 + dt.second

def convert_to_time(secs):
    return datetime.datetime.strptime(strftime("%H:%M:%S", gmtime(secs)), '%H:%M:%S').time()

def remove_inexistent_days_from_series(original, series, attributes):
    unique_days = original['date'].map(pd.Timestamp.date).unique()
    for attr in attributes:
        series.loc[~series.index.normalize().isin(unique_days), attr] = 'day to drop'
    series = series[series[attr] != 'day to drop']
    return series

def round_date(dt, minutes):
    delta = timedelta(minutes=minutes)
    dat = (datetime(dt.year,dt.month,dt.day,0,0,0) - dt) % delta
    if dat==timedelta(0): return dt
    return dt + dat - delta

def fill_time_series(dataframes,name,idate,fdate,minutes,handledate = False):
    freq = "%dmin" % minutes
    if minutes%60 == 0: freq = "%dH" % (minutes/60)
    series = pd.DataFrame(index=pd.date_range(idate, fdate+timedelta(days=1), freq=freq)) #
    series.name = name
    for df in dataframes:
        for col in df.columns:
            if col=="date": continue
            newcol = df.name+":"+col
            series[newcol] = 0
            for __, row in df.iterrows():
                if handledate: date = round_date(row["date"],minutes)
                else: date = row["date"]
                series[newcol][date] += row[col]
    return series
