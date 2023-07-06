# - coding: utf-8 --
'''
@info create health records table
@author Rui Henriques
@version 1.0
'''

import csv, unidecode
from bpsi.database.db_connection import Database
from bpsi.database.db_manager import DataManager

path = '../../data/'
types = {'URGencia':'URG','INTernamento':'INT','CONsulta':'CON','CuidadosSaudePrimarios':'CSP'}
head = {
    'id':'serial primary key',
    'user_id':'varchar(32)', 
    'date':'timestamp',
    'local_id':'varchar(32)', 
    'municipality':'varchar(32)',
    #'type':'varchar(8)' 
}
heads = [head for __ in types]

class RecordDataManager(DataManager):

    def __init__(self):
        DataManager.__init__(self,tables,heads)
        
    def transform_data(self):
        outfiles = [] 
        for itype in types:
            acronym = types[itype]
            outfile = path+'temp_records_'+acronym.lower()+'.csv'
            with open(outfile, 'w') as f:
                f.write(','.join(self.heads[0].keys())+'\n')
                #for year in range(2019,2020):
                for semester in range(1,3):
                    sem = '/' if itype.startswith('INT') else ('/S'+str(semester) + '_')
                    infile = path + 'Contactos_'+ itype + sem + acronym + '_' + str(year) + '.txt'
                    reader = csv.reader(open(infile, 'r', encoding="utf-8"), delimiter='|')
                    row = next(reader)
                    for row in reader:
                        f.write(row[0][:-3]+","+row[1]+","+row[2][:-3]+","+unidecode.unidecode(row[3]).lower()+'\n')
                    if itype.startswith('INT'): break
                    #break
                #break
            print("preprocessed:"+outfile)
            outfiles.append(outfile)
        print()
        return outfiles
   
def create_locals_db():
    db = Database()
    queries = ["select local_id,municipality,count(*) from records_"+entry.lower()+"_"+str(year)+" group by local_id, municipality" for entry in types.values()]
    query = "select local_id,municipality,sum(count) from\n("+"\nUNION\n".join(queries)+"\n) AS foo group by local_id, municipality order by local_id"
    db.execute_query("create table locals as ("+query+")")

if __name__ == '__main__':
    min_year, max_year = 2016, 2019
    for year in range(min_year, max_year + 1):
        tables = ["records_"+itype.lower()+"_"+str(year) for itype in types.values()]
        record_data_manager = RecordDataManager()
        record_data_manager.repopulate_database()
        #create_locals_db()