'''
@info database connector for query execution
@author Rui Henriques
@version 1.1
'''

import psycopg2, pandas.io.sql as psql
from itertools import zip_longest
from dotenv import load_dotenv
from os import environ

# Run this from root folder
load_dotenv("/home/funky/tese/.env")

class Database(object):

    def __init__(self):
        
        #A: connection details
        user = environ["DB_USER"]
        password = environ["DB_PASSWORD"]
        host = environ["DB_HOST"]
        port = environ["DB_PORT"]
        database = environ["DB_NAME"]
        
        #B: database connection
        self.conn = psycopg2.connect(user=user, password=password, host=host, port=port, database=database)

    def __end__(self):
        if(self.conn): self.conn.close()
        
    def execute_query(self, query):
        success = True
        try:
            cursor = self.conn.cursor()
            cursor.execute(query)
            self.conn.commit()
        except Exception as error: 
            print('Error while executing a query to PostgreSQL:', query, '\nError:', error)
            success = False
        finally: 
            if(self.conn): cursor.close()
        if success: print("Query executed!")
        return success

    def remove_table(self, tablename):
        try:
            cursor = self.conn.cursor()
            cursor.execute("select exists(select * from information_schema.tables where table_name='%s')"%tablename)
            exists = cursor.fetchone()[0]
            if exists:
                success = self.execute_query('DROP TABLE '+ tablename)
                if success: print('Drop query successful executed')
                return success
            else: print('Non-existing table')
        except Exception as error: 
            print('Error while executing a query to PostgreSQL', error)
        return False
        
    def create_table(self, tablename, head_dic):
        print(tablename)
        create_table_query = 'CREATE TABLE '+ tablename +' ('
        if head_dic != {}:
            for key in head_dic: create_table_query += key + ' ' + head_dic[key] + ','
            create_table_query = create_table_query[:-1]
        success = self.execute_query(create_table_query + ')')
        if success: print('Create query successful executed')
        return success
    
    def get_table(self, tablename, columns=None, where=None):
        cols = "*" if columns == None else "(" + ','.join(columns) + ")"
        query = "SELECT " + cols + " FROM " + tablename
        if where is not None: query = query + " " + where
        return psql.read_sql(query, self.conn)

    def get_table_from_query(self, query):
        return psql.read_sql(query, self.conn)
    
    def get_all_tables(self):
        result = []
        cursor = self.conn.cursor()
        cursor.execute("select relname from pg_class where relkind='r' and relname !~ '^(pg_|sql_)';")
        for entry in cursor.fetchall():
            result.append(entry[0])
        return result

    def populate_from_df(self, tablename, head_dic, df):
        N = 100000
        for i in range(int(len(df)/N)+1):
            insertTableQuery = 'INSERT INTO '+ tablename + ' (' + ','.join(list(head_dic)) + ')\nVALUES\n'
            insertTableQuery = insertTableQuery.replace('(id,','(')
            for j in range(i*N, min(len(df), (i+1)*N)):
                row = df.iloc[[j]].values[0]
                row = [str(entry) for entry in row]
                values = '(\'' + '\',\''.join(row)+'\'),\n'
                insertTableQuery += values.replace('\'nan\'','null').replace('.0\'','\'')
            success = self.execute_query(insertTableQuery[:-2]+';')
            if not(success): return success
        print('Populate queries executed successfully')
        return True
    
    def populate_from_file(self, tablename, head_dic, data_reader):
        N = 100000
        next(data_reader)
        for next_n_lines in zip_longest(*[data_reader] * N):
            insertTableQuery = 'INSERT INTO ' + tablename+' (' + ','.join(list(head_dic)) + ')\nVALUES\n'
            insertTableQuery = insertTableQuery.replace('(id,','(')
            for row in next_n_lines:
                if row is None : break
                values = '(\''+('\',\''.join(row)) + '\'),\n'
                insertTableQuery += values.replace('\'\'','null').replace('\'None\'','null').replace(';',',')
            success = self.execute_query(insertTableQuery[:-2] + ';')
            if not(success): return success
        print('Populate queries executed successfully')
        return True     

    def repopulate_table(self, tablename, head_dic, reader):
        self.remove_table(tablename)
        self.create_table(tablename, head_dic)
        self.populate_table(tablename, head_dic, reader)    

if __name__ == '__main__':
    db_psi = Database()
    db_psi.create_table('ola', {})
    db_psi.remove_table('ola')