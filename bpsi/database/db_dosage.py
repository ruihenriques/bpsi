# - coding: utf-8 --
'''
@info create location tables
@author Rui Henriques
@version 1.0
'''

from bpsi.database.db_manager import DataManager

min_year, max_year = 2016, 2019

heads = {
    'box_id':'integer',
    'drug':'varchar(32)',
    'mode':'varchar(64)',
    'box':'varchar(32)',
    'dosage':'varchar(16)',
    'quantity':'real'
}
    

class DosageDataManager(DataManager):

    def __init__(self):
        DataManager.__init__(self,['drug_box_' + str(y) for y in range(min_year, max_year + 1)], [heads, heads, heads, heads])
        
    def transform_data(self):
        outfiles = []
        for year in range(min_year, max_year + 1):
            tablename = 'drug_box_'+str(year)
            df = self.db.get_table(tablename)
            outfile = '../../data/temp_'+tablename+".csv" 
            with open(outfile, 'w') as f:
                f.write(','.join(self.heads[1].keys())+'\n')
                for __, row in df.iterrows():
                    quantity, dose = 0, 0
                    print(row[4])
                    if '25mg+100mg+200mg' == row[4]: dose = 100 
                    else: dose = float(row[4].split(' ')[0]) 
                    if 'unidade' in row[3]:
                        pos = 2 if 'Fita' in row[3] else 1
                        quantity = int(row[3].split(' ')[pos])
                    elif row[3] in ['Frasco para injetáveis 1x 2 ml','Seringa pré-cheia 1x']: quantity = 1
                    else: 
                        try: 
                            quantity = int(row[3].split('1x ')[1].split(' ')[0])
                        except: print(row[3])
                    f.write(str(row[0])+','+row[1]+','+row[2]+','+row[3]+','+row[4]+','+str((quantity*dose)/1000.0)+'\n')
            outfiles.append(outfile)
        return outfiles

if __name__ == '__main__':
    dosage_data_manager = DosageDataManager()
    dosage_data_manager.repopulate_database()