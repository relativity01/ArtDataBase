import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
parent_directory = os.path.dirname(current_directory)
sys.path.insert(1, parent_directory)
import sqlite3
from typing import Dict, List, Tuple, Union

class DB:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None
        self.cursor = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def connect(self):
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()

    def close(self):
        if self.conn:
            self.conn.close()
            self.conn = self.cursor = None

    def execute_query(self, query: str, params: Union[Tuple, Dict] = None):
        if not self.conn:
            self.connect()
        self.cursor.execute(query, params or ())
        self.conn.commit()

    def fetch_all(self, query: str, params: Union[Tuple, Dict] = None) -> List[Tuple]:
        self.execute_query(query, params)
        return self.cursor.fetchall()
    
    def fetchone(self, query: str, params: Union[Tuple, Dict] = None) -> List[Tuple]:
        self.execute_query(query, params)
        return self.cursor.fetchone()


class Table(DB):
    def __init__(self, db_path: str, table_name: str):
        super().__init__(db_path)
        self.table_name = table_name

    def insert(self, data: Union[Dict, List]):
        if isinstance(data, dict): #si pas toutes les colonnes (notamment pas l'id)
            columns = ", ".join(data.keys())
            placeholders = ", ".join(["?"] * len(data))
            query = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})"
            params = tuple(data.values())
        else: #si toutes les colonnes
            placeholders = ", ".join(["?"] * len(data))
            query = f"INSERT INTO {self.table_name} VALUES ({placeholders})"
            params = tuple(data)
        self.execute_query(query, params)
    
    def update(self, data: Dict, conditions: Dict):
        set_clause = ", ".join([f"{col} = ?" for col in data.keys()])
        where_clause = " AND ".join([f"{col} = ?" for col in conditions.keys()])
        query = f"UPDATE {self.table_name} SET {set_clause} WHERE {where_clause}"
        params = tuple(data.values()) + tuple(conditions.values())
        self.execute_query(query, params)

    def delete(self, conditions: Dict):
        where_clause = " AND ".join([f"{col} = ?" for col in conditions.keys()])
        query = f"DELETE FROM {self.table_name} WHERE {where_clause}"
        self.execute_query(query, tuple(conditions.values()))

    def select(self, columns: str = '*', conditions: Dict = None) -> List[Tuple]:
        query = f"SELECT {columns} FROM {self.table_name}"
        if conditions:
            where_clause = " AND ".join([f"{col} = ?" for col in conditions.keys()])
            query += f" WHERE {where_clause}"
            return self.fetch_all(query, tuple(conditions.values()))
        return self.fetch_all(query)

    def _get_table_info(self) -> Dict:
        return {col[1]: {'type': col[2], 'pk': col[5]} for col in 
                self.fetch_all(f"PRAGMA table_info('{self.table_name}')")}

    def _table_exists(self) -> bool:
        return bool(self.fetch_all("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (self.table_name,)))
    
    def value_exists(self):
        return self.fetchone(f"SELECT 1 FROM {self.table_name}") is not None

    def modify_columns(self, operations: List[Tuple]):
        if not self._table_exists():
            print(f"Table '{self.table_name}' does not exist.")
            return

        old_columns = self._get_table_info()
        new_columns = old_columns.copy()
        foreign_keys = []
        column_order = list(old_columns.keys())

        for op in operations:
            op_type, *args = op
            if op_type == 'rename':
                old_name, new_name = args
                if old_name in new_columns:
                    new_columns[new_name] = new_columns.pop(old_name)
                    column_order[column_order.index(old_name)] = new_name
                else:
                    print(f"Column '{old_name}' does not exist in table '{self.table_name}'.")
            elif op_type == 'add':
                _, new_name, col_type, *fk_info = args
                new_columns[new_name] = {'type': col_type, 'pk': 0}
                column_order.append(new_name)
                if fk_info and fk_info[0] == 'foreign key':
                    foreign_keys.append((new_name, fk_info[1], fk_info[2]))
            elif op_type == 'delete':
                old_name = args[0]
                if old_name in new_columns:
                    del new_columns[old_name]
                    column_order.remove(old_name)
                else:
                    print(f"Column '{old_name}' does not exist in table '{self.table_name}'.")
            elif op_type == 'key':
                _, col_name, action = args
                if col_name in new_columns:
                    new_columns[col_name]['pk'] = int(action == 'add')
                else:
                    print(f"Column '{col_name}' does not exist in table '{self.table_name}'.")
            elif op_type == 'move':
                col_name, new_position = args
                if col_name in column_order:
                    column_order.remove(col_name)
                    column_order.insert(new_position, col_name)
                else:
                    print(f"Column '{col_name}' does not exist in table '{self.table_name}'.")

        # Ensure only one primary key
        pk_columns = [col for col, info in new_columns.items() if info['pk']]
        if len(pk_columns) > 1:
            print(f"Warning: Multiple primary keys detected. Only the first one will be set as primary key.")
            for col in pk_columns[1:]:
                new_columns[col]['pk'] = 0

        self.__create_new_table(new_columns, foreign_keys, column_order)
        self._copy_data(old_columns.keys(), column_order)
        self._replace_old_table()

        self.conn.commit()
        print(f"Table '{self.table_name}' has been modified.")

    def __create_new_table(self, new_columns: Dict, foreign_keys: List[Tuple], column_order: List[str]):
        columns_str = ", ".join([f'"{col_name}" {new_columns[col_name]["type"]} {"PRIMARY KEY" if new_columns[col_name]["pk"] else ""}'
                                 for col_name in column_order])
        fk_constraints = ", ".join([f"FOREIGN KEY({fk_col}) REFERENCES {ref_table}({ref_col})"
                                    for fk_col, ref_table, ref_col in foreign_keys])
        if fk_constraints:
            columns_str += ", " + fk_constraints
        create_table_sql = f"CREATE TABLE new_{self.table_name} ({columns_str})"
        self.execute_query(create_table_sql)

    def create_new_table(self, text: str):
        create_table_sql = f"CREATE TABLE IF NOT EXISTS {self.table_name} ({text})"
        self.execute_query(create_table_sql)

    def _copy_data(self, old_columns: List[str], new_column_order: List[str]):
        common_columns = [col for col in old_columns if col in new_column_order]
        new_columns_str = ", ".join(new_column_order)
        select_columns = [f"NULL AS {col}" if col not in old_columns else col for col in new_column_order]
        select_columns_str = ", ".join(select_columns)
        
        insert_sql = f"INSERT INTO new_{self.table_name} ({new_columns_str}) SELECT {select_columns_str} FROM '{self.table_name}'"
        self.execute_query(insert_sql)

    def _replace_old_table(self):
        self.execute_query(f"DROP TABLE IF EXISTS '{self.table_name}'")
        self.execute_query(f"ALTER TABLE new_{self.table_name} RENAME TO '{self.table_name}'")




def print_all_tables_and_columns(db_path, conn=None):
    """
    Affiche toutes les tables d'une base de données SQLite, 
    ainsi que leurs colonnes et les données associées.
    
    Paramètre:
    db_path (str): Le chemin vers le fichier de la base de données SQLite.
    """
    # Se connecter à la base de données SQLite
    if not conn : 
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        # Récupérer la liste de toutes les tables dans la base de données
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        

        # Parcourir toutes les tables
        for table in tables:
            table_name = table[0]
            print(f"\nTable: {table_name}")
            
            # Récupérer la liste des colonnes de la table actuelle
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            column_names = [column[1] for column in columns]
            print(f"Colonnes: {', '.join(column_names)}")
            
            for row in cursor.execute(f"SELECT * FROM {table_name}"):
                print(row)
            

    else : 
        cursor = conn.cursor()

        # Fetch all table names
        tables_and_more = cursor.tables()
        tables = []

        # Filter tables (only keep real tables, not system tables)
        for table in tables_and_more:
            if table.table_type == 'TABLE':
                tables.append(table)

        result = {}              
        for table in tables:
            table_name = table.table_name
            result[table_name] = []
            
            # Entourer les noms de tables avec des crochets s'ils contiennent des espaces ou des caractères spéciaux
            table_name_safe = f"[{table_name}]" if ' ' in table_name or '-' in table_name else table_name
            
            print(f"\nTable: {table_name}")
            
            # Retrieve the list of columns for the current table
            columns = cursor.columns(table=table_name)
            
            column_names = [column.column_name for column in columns]
            print(f"Colonnes: {', '.join(column_names)}")
            
            # Fetch all rows from the table
            for row in cursor.execute(f"SELECT * FROM {table_name_safe}"):
                # Initialize an empty dictionary for each row
                d = {}
                
                # Fill the dictionary with column names as keys and row values as values
                for index, column_name in enumerate(column_names):
                    d[column_name] = row[index]
                
                # Append the dictionary (representing a row) to the result list for the current table
                result[table_name].append(d)
                
        # Print the result dictionary
        return(result)
    

# if __name__ == "__main__":# Utilisation
    # table = Table(os.path.join(parent_directory, "work.db"), "fanart")
    # table.create_new_table('''
    #                 id_fanart INTEGER PRIMARY KEY,
    #                 fanart TEXT''')
    # table = Table(os.path.join(parent_directory, "work.db"), "work__fanart")
    # table.create_new_table('''
    #                 id_work INTEGER,
    #                 id_fanart INTEGER,
    #                 PRIMARY KEY (id_work, id_fanart),
    #                 FOREIGN KEY (id_work) REFERENCES work(id_work),
    #                 FOREIGN KEY (id_fanart) REFERENCES fanart(id_fanart)''')
            