# - coding: utf-8 --
'''
@info create prescription tables
@author Rui Henriques
@version 1.0
'''

import csv, unidecode
from bpsi.database.db_manager import DataManager

path = '../../data/Prescricao_Dispensa/'

heads = [{
    'id':'serial primary key',
    'user_id':'varchar(32)', 
    'presc_id':'varchar(32)',
    'specialty':'varchar(32)',
    'drug':'varchar(32)',
    'local_id':'varchar(32)', 
    'municipality':'varchar(32)',
    'box_id':'integer',
    'quantity_presc':'integer',
    'quantity_taken':'integer',
    'price':'numeric',
    'participation':'numeric',
    'week':'smallint',
    'year':'smallint'
},{
    'box_id':'integer',
    'drug':'varchar(32)',
    'mode':'varchar(64)',
    'box':'varchar(32)',
    'dosage':'varchar(16)'    
},{
    'user_id':'varchar(32)', 
    'age':'varchar(8)', 
    'gender':'char', 
}]

class PrescriptionDataManager(DataManager):

    def __init__(self):
        DataManager.__init__(self,tables,heads)
    
    def repopulate_database(self):
        self.boxes, self.users_set = {}, set()
        try:
            df = self.db.get_table_from_query("select * from drug_box")
            for __,row in df.iterrows(): 
                self.boxes[",".join(row[1:5])]=row[0]
        except: print("drug_box not previously populated")
        '''try:
            df = self.db.get_table_from_query("select * from users")
            for __,row in df.iterrows(): 
                self.users_set.add(",".join(row[0:3]))
        except: print("users not previously populated")'''
        return DataManager.repopulate_database(self)
        
    def transform_data(self):
        presc_outfile, box_outfile, user_outfile = path+'temp_presc.csv', path+'temp_box.csv', path+'temp_user.csv'
        fpresc, fbox, fuser = open(presc_outfile, 'w'), open(box_outfile, 'w'), open(user_outfile, 'w')
        
        fpresc.write(','.join(self.heads[0].keys())+'\n')
        fbox.write(','.join(self.heads[1].keys())+'\n')
        fuser.write(','.join(self.heads[2].keys())+'\n')

        self.write_records([fbox,fuser])    
        self.write_records(fpresc)    
        
        return [presc_outfile, box_outfile, user_outfile]
    
    def write_records(self, files):
        box_count = len(self.boxes)
        for week in range(1,53):
            infile = path + str(year) + '/w' + ('0' if week<10 else '') + str(week) + '-' + str(year) + '.txt'
            reader = csv.reader(open(infile, 'r', encoding="utf-8"), delimiter='|')
            row = next(reader)
            for row in reader:
                if type(files) is list:
                    box_str = self.get_box(row)
                    if box_str not in self.boxes:
                        self.boxes[box_str]=box_count
                        box_count = box_count+1
                    self.users_set.add(row[1][:-3]+","+row[6]+","+row[7])
                else: files.write(self.write_line(row)+","+str(week)+","+str(year)+'\n')
            #break
        if type(files) is list:
            for user in self.users_set: files[1].write(user+'\n')
            for boxpair in self.boxes.items():
                files[0].write(str(boxpair[1])+","+boxpair[0]+'\n')
        
    def get_box(self,row):
        box_str = row[11].replace(" - "," ").replace("1 unidade(s)","1x").replace("Recipiente unidose","Unidose")
        box_str = box_str.replace(" (6 comp. pêssego + 3 comp. amarelos + 1 comp. branco)","")
        return self.process_drug(row[9])+","+row[10].replace(","," -")+","+box_str+","+row[12].replace("(25 mg) + (100 mg) + (200 mg)","25mg+100mg+200mg")
    
    def process_drug(self,drug_str):
        return "Clorodiazepóxido + Brometo" if drug_str.startswith('Clorodiazepóxido + Brometo') else drug_str
    
    def write_line(self,row):
        box = str(self.boxes[self.get_box(row)])
        demographics = row[3][:-3]+","+unidecode.unidecode(row[5]).lower()
        quantities_price = row[13]+","+row[14]+","+('None,None' if len(row)<16 else (row[15].replace(',','.')+","+row[16].replace(',','.')))
        spec = row[8]
        if row[8].startswith('DOENÇAS INFECCIOSAS'): spec = "INFECCIOLOGIA"
        elif row[8].startswith('CIRURGIA PLÁSTICA'): spec = "PlÁSTICA E RECONSTRUTIVA"
        elif row[8].startswith('PSIQUIATRIA DA INFÂNCIA'): spec = 'PSIQUIATRIA INFANCIA ADOLESC'
        return row[1][:-3]+","+row[2][:-3]+","+spec+","+self.process_drug(row[9])+","+demographics+","+box+","+quantities_price

if __name__ == '__main__':
    min_year, max_year = 2016, 2019
    for year in range(min_year, max_year + 1):
        tables = ["prescription_"+str(year),"drug_box_"+str(year),"users_"+str(year)]
        presc_data_manager = PrescriptionDataManager()
        presc_data_manager.repopulate_database()
        #presc_data_manager.db.execute_query("UPDATE drug_box SET box_id=347 WHERE box_id=2 and drug='Triazolam'")