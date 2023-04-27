# - coding: utf-8 --
'''
@info illustrative queries to rerieve carris data
@author Rui Henriques
@version 1.0
'''

import pandas as pd
from datetime import datetime
from bpsi.database import db_connection, db_records

def get_record_data(db_psi, groupby, criteria, granularity, idate=None, fdate=None, 
                    types=None, entities=None, district=None, municipality=None, age=None, gender=None, users=None):
    
    '''A: FILTERING, CRITERIA and GROUPBY'''
    type_in_groupby = 'type' in groupby
    if type_in_groupby: groupby.remove('type')
    mfilter = ""
    if idate is not None:
        mfilter = "date>='"+str(idate.date())+"' and date<='"+str(fdate.date())+"'"
    if entities is not None:
        if mfilter: mfilter += " and "
        mfilter += "local_id in ("+str(entities)[1:-1]+")"
    if municipality is not None:
        if mfilter: mfilter += " and "
        mfilter += "records_HERE.municipality in ("+str(municipality)[1:-1]+")"
    if district is not None:
        if mfilter: mfilter += " and "
        mfilter += "locations.district in ("+str(district)[1:-1]+")"
    if users is not None:
        if mfilter: mfilter += " and "
        mfilter += "records_HERE.user_id in ("+str(users)[1:-1]+")"
    if age is not None:
        if mfilter: mfilter += " and "
        mfilter += "users_2019.age in ("+str(age)[1:-1]+")"
    if gender is not None:
        if mfilter: mfilter += " and "
        mfilter += "users_2019.gender in ("+str(gender)[1:-1]+")"
    if mfilter: mfilter = "where "+mfilter

    rgroupby = []
    for entry in groupby:
        if entry=='municiplaity': rgroupby.append("records_HERE.municipality")
        elif entry=='users': rgroupby.append("records_HERE.user_id")
        else: rgroupby.append(entry)
    selects = [x for x in rgroupby]
    if granularity!='overall':
        if granularity=='day':
            selects.append('date(date) as day')
            rgroupby.append('day')
        else:
            selects.append("extract(year from date) as year") 
            rgroupby.append('year')
            if granularity=='semester': 
                selects.append("extract(quarter from date) as quarter") 
                rgroupby.append('quarter')
            if granularity=='quarter': 
                selects.append("extract(quarter from date) as quarter") 
                rgroupby.append('quarter')
            if granularity=='month': 
                selects.append("extract(month from date) as month") 
                rgroupby.append('month')

    '''B: CRITERIA, JOIN and RETRIEVE DATASET'''
    dfs = []
    print(criteria)
    if types is None: types=[x for x in db_records.types]
    for itype in types:
        mjoin, mcriteria = "", ""
        mtype = "csp" if itype.lower().startswith('cuidados') else itype[:3].lower()

        if criteria=="#records": mcriteria="count(*)"
        elif criteria=="#users": mcriteria="count(distinct(records_HERE.user_id))"
        elif criteria=="#locals": mcriteria="count(distinct(records_HERE.local_id))"
        mcriteria = mcriteria+" as value" if len(mcriteria)>0 else "*" 
        
        if age is not None or 'age' in rgroupby or gender is not None or 'gender' in rgroupby: 
            mjoin += "inner join users_2019 on records_"+mtype+".user_id = users_2019.user_id "
        if district is not None or 'district' in rgroupby: 
            mjoin += "inner join locations on records_"+mtype+".municipality = locations.municipality "
        
        #mselects = ["records_"+mtype+"."+entry for entry in selects]    
        mselects, mgroupby = ",".join(selects), ",".join(rgroupby)
        if len(selects)>0: mselects += ","

        query = "select "+mselects+mcriteria+" from records_"+mtype+" "+mjoin+mfilter
        if len(rgroupby)>0: query += " group by "+mgroupby;
        query = query.replace("HERE",mtype)
        print(query)
        idf = db_psi.get_table_from_query(query)
        idf[['type']]=itype
        #print(idf.head())
        dfs.append(idf)
        
    df = pd.concat(dfs)
    
    if not type_in_groupby and len(users)==0:
        rgroupby = [entry.replace("records_HERE.","") for entry in rgroupby]
        df = df.groupby(rgroupby, as_index=False)['value'].sum()

    if granularity=="month": 
        df['date'] = pd.to_datetime(df.year*10000+df.month*100+1,format='%Y%m%d')
        df.drop(['year','month'], axis=1, inplace=True)
        df.set_index('date')
    elif granularity=="quarter": 
        df['date'] = pd.to_datetime(df.year*10000+(df.quarter*3-2)*100+1,format='%Y%m%d')
        df.drop(['year','quarter'], axis=1, inplace=True)
    elif granularity=="semester":
        df["quarter"].replace({2:1,3:2,4:2},inplace=True)
        df['date'] = pd.to_datetime(df.year*10000+(df.quarter*6-5)*100+1,format='%Y%m%d')
        df.drop(['year','quarter'], axis=1, inplace=True)
     
    #df['date'] = df['year']*100+df['quarter']
    print(df.head(20))
    return df

if __name__ == '__main__':
    db_psi = db_connection.Database()
    get_record_data(db_psi,
                    groupby=['gender','district'],
                    criteria="#users",
                    types=['urgencia'],#'consulta'],# 
                    entities=None, #['AD351DE97BA98EBF8FE00F620BF132F7'],
                    granularity="semester",
                    idate=datetime(2019,1,1), 
                    fdate=datetime(2019,12,31), 
                    district=['evora','aveiro'], 
                    municipality=None,
                    age=['[50-59]'],
                    gender=['F','M'])
