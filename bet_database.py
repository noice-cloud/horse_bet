import mysql.connector
from mysql.connector import Error
import pandas as pd

class Database:
    def __init__(self, db_config):
        self.host = db_config['host']
        self.user = db_config['user']
        self.password = db_config['password']
        self.name = db_config['name']
        self.connection = None
        self.cursor = None
    
    # protected methods: connect, disconnect
    def _connect_db(self):
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.name
            )
            self.cursor = self.connection.cursor()
            print('connected!')
        except Error as e:
            print(f'Error connecting to mysql: {e}')
        
    def _close_db(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        
        print('disconnected!')
    
    # save_data method (df -> data to be saved; table -> data destination)
    def save_data(self, df, table):
        '''Insert df into mysql table'''

        if df.empty:
            print(f'No data in df')
            return
        
        self._connect_db()

        '''check if table exist'''
        self.cursor.execute(
            'SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = %s AND table_name = %s',
            (self.name, table)
        )
        table_exists = self.cursor.fetchone()[0] > 0

        '''create table if it does not exist'''
        if not table_exists:
            '''define 4 table schema'''
            schemas = {
                'race': [
                    'race_id INT PRIMARY KEY',
                    'date DATE',
                    '地點 VARCHAR(20)',
                    '班次 VARCHAR(20)',
                    'distance INT',
                    '場地狀況 VARCHAR(20)',
                    '地 VARCHAR(20)'
                ],
                'detail': [
                    'detail_id VARCHAR(20) PRIMARY KEY',
                    '名次 INT',
                    '馬號 INT',
                    '馬名 VARCHAR(20)',
                    '烙號 VARCHAR(20)',
                    '騎師 VARCHAR(20)',
                    '練馬師 VARCHAR(20)',
                    '實際負磅 INT',
                    '排位體重 INT',
                    '檔位 INT',
                    '頭馬距離 VARCHAR(20)',
                    '沿途走位 VARCHAR(20)',
                    '完成時間 TIMESTAMP',
                    '獨贏賠率 FLOAT'
                ],
                'reward': [
                    'reward_id VARCHAR(20) PRIMARY KEY',
                    '獨贏 VARCHAR(20)',
                    '位置 VARCHAR(20)',
                    '連驘 VARCHAR(20)',
                    '位置Q VARCHAR(20)',
                    '二重彩 VARCHAR(20)',
                    '三重彩 VARCHAR(20)',
                    '單T VARCHAR(20)',
                    '四連環 VARCHAR(20)',
                    '四重彩 VARCHAR(20)'
                ],
                'horse': [
                    '烙號 VARCHAR(20) PRIMARY KEY',
                    'age INT',
                    '父 VARCHAR(20)',
                    '母 VARCHAR(20)',
                ]
            }
            '''is the table one of the schemas?'''
            if table not in schemas:
                print(f'No schema defined for: {table}')
                return

            create_query = f'CREATE TABLE {table} ({', '.join(schemas[table])})'
            self.cursor.execute(create_query)
            self.connection.commit()
            print(f'Created table: {table}')
        


        '''data row insertion format'''
        queries = {
            'race': 'INSERT INTO race (race_id, date, 地點, 班次, distance, 場地狀況, 地) \
                        VALUES (%s, %s, %s, %s, %s, %s, %s)',
            'detail': 'INSERT INTO detail (detail_id, 名次, 馬號, 馬名, 烙號, 騎師, 練馬師, 實際負磅, 排位體重, 頭馬距離, 沿途走位, 完成時間, 獨驘賠率) \
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)',
            'reward': 'INSERT INTO reward (reward_id, 獨贏, 位置, 連贏, 位置Q, 二重彩, 三重彩, 單T, 四連環, 四重彩) \
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)',
            'horse': 'INSERT INTO horse (烙號, age, 父, 母) \
                        VALUES (%s, %s, %s, %s)'
        }
        '''is the table of the schemas (here used queries)?'''
        if table not in queries:
            print(f'Unknown table: {table}')
            return
        
        '''actual row insertion'''
        try:
            query = queries[table]
            for _,row in df.iterrows():
                values = tuple(row[col] for col in df.columns)
                self.cursor.execute(query, values)
            self.connection.commit()
            print(f'Inserted {len(df)} rows into {table}')
        except Error as e:
            print(f'Error inserting into {table}: {e}')
            self.connection.rollback
        finally:
            self._close_db()
 

    # load_data (general inquiry)
    def load_data(self, query: str, table):

        try:
            self._connect_db()

            '''fetch column names'''
            self.cursor.execute(f'SELECR COLUMN_NAME FROM information_schema.columns WHERE table_schema = %s \
                                AND table_name = %s', (self.name, table))
            columns = [row[0] for row in self.cursor.fetchall()]

            self.cursor.execute(query)
            row = self.cursor.fetchall()

            if not row:
                print(f'No data for this query: {query}')
                return pd.DataFrame(columns=columns)
            else:
                df = pd.DataFrame(row, columns=columns)
                print(f'Loaded {len(df)} rows from {table}')
                return df
        except:
            print(f'adjust the format of {query}')
            return pd.DataFrame()
        finally:
            self._close_db()
    
    # 兩個method揾個別history
    def horse_history(self, 烙號, id):
        try:
            self._connect_db()

            '''fetch detail column names'''
            self.cursor.execute(f'SELECR COLUMN_NAME FROM information_schema.columns WHERE table_schema = %s \
                                AND table_name = %s', (self.name, 'detail'))
            columns = [row[0] for row in self.cursor.fetchall()]

            '''確保歷史係喺嗰一場之前 -> 細過given id'''
            query = f'SELECT * FROM deatil WHERE 烙號 = "{烙號}" \
                    AND CAST(SUBSTRING(detail_id, 1, CHARINDEX("_", detail_id) - 1) AS INT) < {id}\
                    ORDER BY detail_id DESC'

            self.cursor.execute(query)
            row = self.cursor.fetchall()

            if not row:
                print(f'No data for this query: {query}')
                return pd.DataFrame(columns=columns)
            else:
                df = pd.DataFrame(row, columns=columns)
                print(f'Loaded {len(df)} rows from detail')
                return df
        except:
            print(f'check if {烙號} exist')
            return pd.DataFrame()
        finally:
            self._close_db()
        
    # 兩個method揾個別history
    def jockey_history(self, 騎師, id):
        try:
            self._connect_db()

            '''fetch detail column names'''
            self.cursor.execute(f'SELECR COLUMN_NAME FROM information_schema.columns WHERE table_schema = %s \
                                AND table_name = %s', (self.name, 'detail'))
            columns = [row[0] for row in self.cursor.fetchall()]

            '''same concern 見上'''
            query = f'SELECT * FROM deatil WHERE 騎師 = "{騎師}" \
                    AND CAST(SUBSTRING(detail_id, 1, CHARINDEX("_", detail_id) - 1) AS INT) < {id}\
                    ORDER BY detail_id DESC'

            self.cursor.execute(query)
            row = self.cursor.fetchall()

            if not row:
                print(f'No data for this query: {query}')
                return pd.DataFrame(columns=columns)
            else:
                df = pd.DataFrame(row, columns=columns)
                print(f'Loaded {len(df)} rows from detail')
                return df
        except:
            print(f'check if {騎師} exist')
            return pd.DataFrame()
        finally:
            self._close_db()
