'''
@info unit tests on managing databases
@author Rui Henriques
@version 1.0
'''

import unittest
from bpsi.database import db_prescription, db_records, db_others

class DatabaseTests(unittest.TestCase):
            
    def test_populate_prescription(self):
        db_prescription.PrescriptionDataManager().repopulate_database()
        
    def test_populate_records(self):
        db_records.RecordDataManager().repopulate_database()

    def test_populate_others(self):
        db_others.LocationDrugDataManager().repopulate_database()
        
if __name__ == '__main__':
    unittest.main()