'''
@info abstract class to support database operations of urban data sources
@author Rui Henriques
@version 1.0
'''

import csv, abc
from bpsi.database import db_connection

class DataManager():
    
    def __init__(self,tablenames,heads):
        self.db = db_connection.Database()
        self.tables = tablenames
        self.heads = heads
        
    @abc.abstractmethod    
    def transform_data(self):
        return

    def populate_database(self):
        success = True
        temp_files = self.transform_data()
        for i in range(0,len(self.tables)):
            if temp_files[i] is None: continue
            reader = csv.reader(open(temp_files[i], 'r'), delimiter=',')
            print(self.tables[i])
            isuccess = self.db.populate_from_file(self.tables[i],self.heads[i],reader)
            if isuccess is False: break
            success = success and isuccess 
        return success

    def repopulate_database(self):
        
        #A: drop and recreate tables in database
        for i in range(0,len(self.tables)):
            self.db.remove_table(self.tables[i])
            self.db.create_table(self.tables[i],self.heads[i])
    
        #B: populate table
        return self.populate_database()