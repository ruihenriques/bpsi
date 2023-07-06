# - coding: utf-8 --
'''
@info create location tables
@author Rui Henriques
@version 1.0
'''

import csv, unidecode
from bpsi.database.db_manager import DataManager

path_zone, path_drug = '../../data/Zonamento/', '../../data/Dominio/'
tables = ["locations", "municipality_density", "district_density", "drug_class", "specialty_group", "municipality_economy", "locations_nuts", "municipality_population", "drug_box"]
heads = [{
    'id':'serial primary key',
    'municipality':'varchar(32)',
    'district':'varchar(32)'
},{
    'id':'serial primary key',
    'name':'varchar(32)',
    'density':'numeric',
    'population':'int',
    'area':'numeric'
},{
    'id':'serial primary key',
    'name':'varchar(32)',
    'density':'numeric',
    'population':'int',
    'area':'numeric'
},{
    'id':'serial primary key',
    'drug':'varchar(32)',
    'type':'varchar(16)',
    'subtype':'varchar(32)',
    'note':'varchar(64)'
},{
    'id':'serial primary key',
    'specialty':'varchar(32)',
    'specialty_group':'varchar(32)',
    'specialty_major':'varchar(32)'
},{
    'id':'serial primary key',
    'name':'varchar(32)',
    'value_m2':'numeric',
},{
    'id':'serial primary key',
    'nivel1':'varchar(32)',
    'nivel2':'varchar(32)',
    'nivel3':'varchar(32)',
    'district':'varchar(32)',
    'municipality':'varchar(32)'
},{
    'id':'serial primary key',
    'category':'varchar(32)',
    'name':'varchar(32)',
    'total':'integer',
    'masculino':'integer',
    'feminino':'integer',
    'y18_29':'integer','y30_39':'integer','y40_49':'integer','y50_59':'integer',
    'y60_69':'integer','y70_79':'integer','yp80':'integer'
},{
    'id':'serial primary key',
    'drug':'varchar(32)',
    'mode':'varchar(64)',
    'box':'varchar(32)',
    'dosage_per_unit':'varchar(16)',
    'total_dosage':'numeric',
    'ATC_code':'varchar(16)',
    'ddd':'varchar(16)',
    'ddds_package':'numeric'
}]
    

class LocationDrugDataManager(DataManager):

    def __init__(self):
        DataManager.__init__(self,tables,heads)
        
    def write_densities(self, filename):
        outfile, infile = path_zone+"temp_"+filename+".csv", path_zone+filename+".csv" 
        with open(outfile, 'w') as f:
            f.write(','.join(self.heads[1].keys())+'\n')
            reader = csv.reader(open(infile, 'r', encoding="utf-8"), delimiter=',')
            next(reader)
            for row in reader:
                f.write(unidecode.unidecode(row[0]).lower()+','+row[1]+','+row[3]+','+row[4]+'\n')
        return outfile

    def process_locations(self):
        outfile, infile = path_zone+"temp_"+tables[0]+".csv", path_zone+tables[0]+".csv" 
        with open(outfile, 'w') as f:
            f.write(','.join(self.heads[0].keys())+'\n')
            reader = csv.reader(open(infile, 'r', encoding="utf-8"), delimiter=',')
            next(reader)
            for row in reader:
                f.write(unidecode.unidecode(row[1]).lower()+','+unidecode.unidecode(row[0]).lower()+'\n')
        return outfile

    def process_nuts(self):
        outfile, infile = path_zone+"temp_"+tables[6]+".csv", path_zone+tables[6]+".csv" 
        with open(outfile, 'w') as f:
            f.write(','.join(self.heads[6].keys())+'\n')
            reader = csv.reader(open(infile, 'r', encoding="utf-8"), delimiter=',')
            next(reader)
            for row in reader:
                norm_row = []
                for i in range(0,5): norm_row.append(unidecode.unidecode(row[i]).lower())  
                f.write(','.join(norm_row)+'\n')
        return outfile

    def process_all_densities(self):
        outfile, infile = path_zone+"temp_"+tables[7]+".csv", path_zone+tables[7]+".txt" 
        with open(outfile, 'w') as f:
            f.write(','.join(self.heads[7].keys())+'\n')
            reader = csv.reader(open(infile, 'r', encoding="utf-8"), delimiter='\t')
            next(reader)
            for row in reader:
                norm_row = []
                for i in range(0,2): norm_row.append(unidecode.unidecode(row[i]).lower())  
                for i in range(2,12): norm_row.append(str(row[i]))
                print(norm_row)
                f.write(','.join(norm_row)+'\n')
        return outfile
    
    def process_drugs(self):
        outfile, infile = path_drug+"temp_"+tables[3]+".csv", path_drug+tables[3]+".txt" 
        with open(outfile, 'w') as f:
            f.write(','.join(self.heads[3].keys())+'\n')
            reader = csv.reader(open(infile, 'r', encoding="utf-8"), delimiter=',')
            next(reader)
            for row in reader:
                f.write(row[0]+','+unidecode.unidecode(row[1])+','+unidecode.unidecode(row[2])+','+row[3]+'\n')
        return outfile

    def process_specialties(self):
        outfile, infile = path_drug+"temp_"+tables[4]+".csv", path_drug+tables[4]+".txt" 
        with open(outfile, 'w') as f:
            f.write(','.join(self.heads[4].keys())+'\n')
            reader = csv.reader(open(infile, 'r', encoding="utf-8"), delimiter=',')
            next(reader)
            for row in reader:
                f.write(row[0]+','+row[1]+','+row[2]+'\n')
        return outfile

    def process_muneco(self):
        outfile, infile = path_drug+"temp_"+tables[5]+".csv", path_zone+tables[5]+".txt" 
        with open(outfile, 'w') as f:
            f.write(','.join(self.heads[5].keys())+'\n')
            reader = csv.reader(open(infile, 'r', encoding="utf-8"), delimiter=',')
            next(reader)
            for row in reader:
                f.write(unidecode.unidecode(row[0]).lower()+','+row[1]+'\n')
        return outfile

    def process_DDDs(self):
        outfile, infile = path_drug+"temp_"+tables[8]+".csv", path_drug+"ddds.txt" 
        with open(outfile, 'w') as f:
            f.write(','.join(self.heads[8].keys())+'\n')
            reader = csv.reader(open(infile, 'r', encoding="utf-8"), delimiter='\t')
            next(reader)
            for row in reader:
                f.write(row[0]+','+row[1]+','+row[2]+','+row[3]+','+row[4]+','+row[5]+','+row[6]+','+row[7]+'\n')
        return outfile

    def transform_data(self):
        print('processing densities')
        densities_outfile = self.process_all_densities()
        print('processing nuts')
        nuts_outfile = self.process_nuts()
        print('processing locations')
        map_outfile = self.process_locations()
        print('processing municipalities')
        mun_outfile = self.write_densities(tables[1])
        print('processing districts')
        dis_outfile = self.write_densities(tables[2])
        print('processing drugs')
        drug_outfile = self.process_drugs()
        print('processing specs')
        spec_outfile = self.process_specialties()
        print('processing municipality ecoindicators')
        muneco_outfile = self.process_muneco()
        print('processing DDDs')
        ddds_outfile = self.process_DDDs()
        return [map_outfile, mun_outfile, dis_outfile, drug_outfile, spec_outfile, muneco_outfile, nuts_outfile, densities_outfile, ddds_outfile]

if __name__ == '__main__':
    local_data_manager = LocationDrugDataManager()
    local_data_manager.repopulate_database()