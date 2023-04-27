'''
@info unit tests on db connection
@author Rui Henriques
@version 1.0
'''

import unittest
from bpsi.database import db_connection

class DatabaseTests(unittest.TestCase):
    
    def test_db_connection(self):
        try: db_connection.Database()
        except: self.fail("Exception raised while connecting to postgres db: check installation")

    def test_db_query(self):
        database = db_connection.Database()
        tables = database.get_all_tables()
        print(tables)
        self.assertIsNotNone(tables)

    def test_db_rw_rights(self):
        tablename = 'temp_table'
        header = {'id':'serial primary key','date':'timestamp','count':'int'}
        database = db_connection.Database()
        success = database.create_table(tablename, header)
        self.assertTrue(success)
        df = database.get_table(tablename)
        self.assertIsNotNone(df)
        success = database.remove_table(tablename)
        self.assertTrue(success)

if __name__ == '__main__':
    unittest.main()