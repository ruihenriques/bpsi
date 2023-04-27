# - coding: utf-8 --
'''
@author Rui Henriques
@version 1.0
'''

import dash
from bpsi.database import db_connection

db = db_connection.Database()
app = dash.Dash(__name__, assets_folder='assets', include_assets_files=True) 