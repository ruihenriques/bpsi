# - coding: utf-8 --
'''
@info create prescription tables
@author Rui Henriques
@version 1.0
'''

import csv, unidecode, pandas as pd
from datetime import datetime
from bpsi.database import query_prescription
from bpsi.database.db_manager import DataManager

path = '../../data/Prescricao_Dispensa/'
tables = ["poliprescription"]

heads = [{
    'id':'serial primary key',
    'presc_id':'varchar(32)',
    'user_id':'varchar(32)', 
    'year':'smallint',
    'count':'smallint',
    'drug_class':'varchar(16)'
}]

class PoliPrescriptionDataManager(DataManager):

    def __init__(self):
        DataManager.__init__(self,tables,heads)
    
    def transform_data(self):
        n = 3
        drug_classes = self.db.get_table_from_query("select distinct type from drug_class")['type'].tolist()
        dfs = []
        for drug_class in drug_classes:
            data = query_prescription.get_prescription_data(self.db, groupby=['presc_id','user_id'], criteria='#drugs', granularity="annual", drug_class=[drug_class])
                                                            #idate=datetime(2019,1,1), fdate=datetime(2019,12,31), district=['beja'])
            data = data[data.value >= n]
            data[['drug_class']]=drug_class
            dfs.append(data)
        print(dfs)
        df = pd.concat(dfs)
        df.rename(columns={'value':'count'}, inplace=True)
        print(df)
        presc_outfile = path+'temp_polipresc.csv'
        df.to_csv(presc_outfile,index=False)
        return [presc_outfile]

if __name__ == '__main__':
    presc_data_manager = PoliPrescriptionDataManager()
    presc_data_manager.repopulate_database()
    
    