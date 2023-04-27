'''
@info service layer for retrieving data from the database
@author Rui Henriques
@version 1.0
'''

import math, pandas as pd
from datetime import datetime
from bpsi.database import db_connection
from bpsi.utils import time_utils

def get_prescription_data(db_psi, groupby, criteria, granularity, 
                          idate=datetime(2016,1,1), fdate=datetime(2019,12,31), 
                          district=None, municipality=None,
                          specialty=None, age=None, gender=None, 
                          drug_class=None, drug=None, users=None, poli=False):
    
    '''A: FILTERING'''
    mfilter, mcriteria, mseries, mjoin, mgroupby = "", "", "", "", ""
    iyear, fyear = idate.year, fdate.year
    if idate is not None:
        if idate.year==fdate.year: mfilter = "year="+str(idate.year)
        else: mfilter = "year>="+str(idate.year)+" and year<="+str(fdate.year)
    if mfilter: mfilter += " and "
    mfilter += "locations_nuts.nivel1 = 'continente'"
    if municipality is not None:
        if mfilter: mfilter += " and "
        mfilter += "locations_nuts.municipality in ("+str(municipality)[1:-1]+")"
    if district is not None:
        if mfilter: mfilter += " and "
        mfilter += "locations_nuts.district in ("+str(district)[1:-1]+")"
    if specialty is not None:
        if mfilter: mfilter += " and "
        mfilter += "specialty in ("+str(specialty)[1:-1]+")"
    if age is not None:
        if mfilter: mfilter += " and "
        mfilter += "users.age in ("+str(age)[1:-1]+")"
    if gender is not None:
        if mfilter: mfilter += " and "
        mfilter += "users.gender in ("+str(gender)[1:-1]+")"
    if drug is not None:
        if mfilter: mfilter += " and "
        mfilter += "prescription.drug in ("+str(drug)[1:-1]+")"
    if drug_class is not None:
        if mfilter: mfilter += " and "
        mfilter += "drug_class.type in ("+str(drug_class)[1:-1]+")"
    if users is not None:
        if mfilter: mfilter += " and "
        mfilter += "prescription.user_id in ("+str(users)[1:-1]+")"
    if mfilter: mfilter = "where "+mfilter
    
    '''B: JOIN, CRITERIA and GROUP BY'''
    mjoin += "inner join users on prescription.user_id = users.user_id "
    mjoin += "inner join locations_nuts on users.municipality = locations_nuts.municipality "
    if poli: #and ('drug' in groupby or 'specialty' in groupby):
        mjoin += "inner join prescription_ryear on prescription.presc_id = prescription_ryear.presc_id "
    #if district is not None or 'district' in groupby or municipality is not None or 'municipality' in groupby or 'nuts' in groupby or 'nuts1' in groupby: 
        #mjoin += "inner join users on prescription.user_id = users.user_id "
    #elif age is not None or 'age' in groupby or gender is not None or 'gender' in groupby or poli: 
        #mjoin += "inner join users on prescription.user_id = users.user_id "
    if drug_class is not None or 'drug_class' in groupby or users is not None:
        #if poli: mjoin += "inner join drug_class on prescription.drug_class = drug_class.type "
        mjoin += "inner join drug_class on prescription.drug = drug_class.drug "
    if 'specialty_group' in groupby or 'specialty_major' in groupby:
        mjoin += "inner join specialty_group on prescription.specialty = specialty_group.specialty "
    if criteria.startswith("ddds_"):
        mjoin += "inner join drug_box_ryear_ddds on prescription.box_id = drug_box_ryear_ddds.box_id "
        
    if granularity=="annual": groupby.append('year')
    if not(granularity=="overall" or granularity=="annual"): mseries=",week"
    disambiguated_groupby = []
    for i in range(len(groupby)): 
        if groupby[i]==None: continue 
        if groupby[i]=="district": disambiguated_groupby.append('locations_nuts.district') 
        elif groupby[i]=="nuts": disambiguated_groupby.append('locations_nuts.nivel2')
        elif groupby[i]=="nuts1": disambiguated_groupby.append('locations_nuts.nivel1')
        elif groupby[i]=="gender": disambiguated_groupby.append('users.gender') 
        elif groupby[i]=="age": disambiguated_groupby.append('users.age') 
        elif groupby[i]=="users": disambiguated_groupby.append('prescription.user_id') 
        elif groupby[i]=="drug_class": disambiguated_groupby.append('drug_class.type') 
        elif groupby[i]=="specialty_group": disambiguated_groupby.append('specialty_group.specialty_group') 
        elif groupby[i]=="specialty_major": disambiguated_groupby.append('specialty_group.specialty_major') 
        else: disambiguated_groupby.append("prescription."+groupby[i])
    mfields = ",".join(disambiguated_groupby)+mseries
    if len(mfields)>0: 
        mgroupby = " group by "+mfields
        mfields = mfields+","
    
    if criteria=="#prescriptions": mcriteria="count(*)"
    elif criteria=="#users": mcriteria="count(distinct(prescription.user_id))"
    elif criteria=="#boxes": mcriteria="sum(quantity_taken)"
    elif criteria=="#drugs": mcriteria="count(distinct(prescription.drug))"
    elif criteria=="sales": mcriteria="sum(price)"
    elif criteria=="copayment": mcriteria="sum(participation)"
    elif criteria=="ddds_taken": mcriteria="sum(ddds_package*quantity_taken)"
    elif criteria=="ddds_presc": mcriteria="sum(ddds_package*quantity_presc)"
    mcriteria = mcriteria+" as value" if len(mcriteria)>0 else "*" 
    print("MCriteria",mcriteria)
                
    '''C: RETRIEVE DATASET'''
    dfs = []
    query = "select "+mfields+mcriteria+" from "+("poli" if poli else "")+"prescription "+mjoin
    for year in range(iyear,fyear+1):
        iquery = query+mfilter+(" and year="+str(year) if poli else "")+mgroupby
        if poli: iquery = iquery.replace("prescription.specialty","prescription_"+str(year)+".specialty")
        iquery = iquery.replace("prescription.","poliprescription.") if poli else iquery.replace("prescription","prescription_"+str(year))
        iquery = iquery.replace("drug_box_ryear","drug_box_"+str(year))
        if poli: 
            iquery = iquery.replace('poliprescription.municipality','users.municipality')
            iquery = iquery.replace(" year"," poliprescription.year").replace('ryear',str(year))
            iquery = iquery.replace('poliprescription.drug','prescription_'+str(year)+'.drug').replace('prescription_'+str(year)+'.drug_class','poliprescription.drug_class')
            if 'drug' in groupby or 'specialty' in groupby or 'drug_class' in groupby: 
                iquery = iquery.replace('poliprescription.specialty','prescription_'+str(year)+'.specialty')
        iquery = iquery.replace("users.municipality","users.estimated_municipality").replace("users","users_"+str(year)+'_municipality_unique')
        iquery = iquery.replace("poliprescription.box_id","prescription_"+str(year)+".box_id")
        print(iquery)
        idf = db_psi.get_table_from_query(iquery)
        idf[['year']]=year
        
        '''D: PROCESS DATES'''
        if not(granularity=="overall" or granularity=="annual"):
            idf.rename(columns={'week':'date','type':'drug_class'},inplace=True)
            idf = idf.pivot(index=groupby, columns='date', values='value')
            idf.fillna(value=0, inplace=True)
            colnames = {i:"W"+str(i) for i in range(1,54)}
            idf.rename(columns=colnames, inplace=True)
            for col in colnames.values():
                if col not in idf: idf[col]=0
            partitions, dates = time_utils.get_day_partitions(time_utils.Granularity[granularity],idate,fdate)
            print("B>",partitions,dates)
            p=0
            columns=[]
            for entry in partitions:
                init, end = entry[0]-1, entry[1]
                iweek, imod = math.floor(init/7)+1, 7-init%7
                fweek, fmod = math.floor(end/7)+1, end%7
                formula="{:.4f}*idf.W{}+{:.4f}*idf.W{}".format(imod/7,iweek,1 if fweek==53 else (fmod/7),fweek)
                for i in range(iweek+1,fweek):
                    formula+="+idf.W"+str(i)
                col=dates[p]
                columns.append(col)
                idf[col]=pd.eval(formula)
                p = p+1
            idf = idf[columns]
            idf = idf.stack(dropna=False).to_frame().reset_index()
            idf.rename(columns={0:'value'},inplace=True)
        
        #print(idf.head())
        dfs.append(idf)
    df = pd.concat(dfs, ignore_index=True)    
    #print(df.head(100))    
    return df

if __name__ == '__main__':
    db_psi = db_connection.Database()
    df = get_prescription_data(db_psi,
                          groupby=['drug','gender'], 
                          criteria="#prescriptions", 
                          granularity="quarter",
                          idate=datetime(2018,1,1), 
                          fdate=datetime(2019,12,31), 
                          district=['evora','aveiro'], 
                          municipality=None, #['vila nova de gaia'],
                          specialty=['MEDICINA GERAL E FAMILIAR'], 
                          age=['[50-59]'],
                          gender=['F','M'], 
                          drug_class=['psicotropico','antidepressivo'], 
                          drug=['Brotizolam'])#'Escitalopram',
    print(df.head(100))
