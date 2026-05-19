import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
parent_directory = os.path.dirname(current_directory)
grand_parent_directory = os.path.dirname(parent_directory)
sys.path.insert(1, parent_directory)
dict_of_media = {"Anime": "anime", "Comic": "comic", "Film": "film", "Manga": "manga", "Novel": "novel", "TV_Series": "tv_series", "Video_Game": "video_game"}

import sqlite3
from typing import Dict, List, Tuple, Union

class DB:
    def __init__(self, db_path: str, current_timestamp=None):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.save_changes_db_file_path = os.path.join(os.path.dirname(db_path), "save_changes_db_file.txt")
        self.current_timestamp = current_timestamp
        # Connect immediately upon initialization
        self.connect()

    def __enter__(self):
        if not self.conn:
            self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def connect(self):
        """Establish database connection and cursor"""
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            self.conn = self.cursor = None

    def execute_query(self, query: str, params: Union[Tuple, Dict] = None):
        """Execute a query with optional parameters"""
        if not self.conn or not self.cursor:
            self.connect()
        self.cursor.execute(query, params or ())
        self.conn.commit()

    def fetch_all(self, query: str, params: Union[Tuple, Dict] = None) -> List[Tuple]:
        """Execute query and fetch all results"""
        if not self.conn or not self.cursor:
            self.connect()
        self.cursor.execute(query, params or ())
        return self.cursor.fetchall()
    
    def fetchone(self, query: str, params: Union[Tuple, Dict] = None) -> Tuple:
        """Execute query and fetch one result"""
        if not self.conn or not self.cursor:
            self.connect()
        self.cursor.execute(query, params or ())
        return self.cursor.fetchone()

    def get_table_names(self) -> List[str]:
        """Get all table names from the database"""
        if not self.conn or not self.cursor:
            self.connect()
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        return [row[0] for row in self.cursor.fetchall()]
    
    def is_primary_key(self, table: str, column: str) -> bool:
        """Check if a column is a primary key"""
        if not self.conn or not self.cursor:
            self.connect()
        self.cursor.execute(f"PRAGMA table_info({table})")
        columns_info = self.cursor.fetchall()
        for col in columns_info:
            if col[1] == column and col[5] == 1:  # col[5] is the pk flag
                return True
        return False

    def is_foreign_key(self, table: str, column: str) -> bool:
        """Check if a column is a foreign key"""
        if not self.conn or not self.cursor:
            self.connect()
        self.cursor.execute(f"PRAGMA foreign_key_list({table})")
        foreign_keys = self.cursor.fetchall()
        return any(fk[3] == column for fk in foreign_keys)
    
    def create_blank_values(self):
        """Create blank values for all tables"""
        if not self.conn or not self.cursor:
            self.connect()
            
        schema = {}
        tables = self.get_table_names()
        
        # Build schema information
        for table in tables:
            self.cursor.execute(f"PRAGMA table_info({table})")
            columns_info = self.cursor.fetchall()
            schema[table] = {col[1]: col[0] for col in columns_info}

        # Insert blank values
        for table_name in schema.keys():
            column_names = list(schema[table_name].keys())
            values = []
            
            for field in column_names:
                if self.is_primary_key(table_name, field) or self.is_foreign_key(table_name, field):
                    values.append(1)
                else:
                    values.append("")

            placeholders = ','.join(['?' for _ in values])
            insert_sql = f"INSERT OR IGNORE INTO {table_name} ({','.join(column_names)}) VALUES ({placeholders})"
            
            try:
                print(f"Executing: {insert_sql}")
                print(f"Values: {values}")
                self.cursor.execute(insert_sql, values)
                self.conn.commit()
            except sqlite3.Error as e:
                print(f"Error inserting blank value into {table_name}: {e}")

    def delete_value_from_field_everywhere(self, field_name, value):
        # Enable foreign key support (optional, for safety)
        self.cursor.execute("PRAGMA foreign_keys = ON")

        # Step 1: Find all tables with the given field/column
        self.cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
        """)
        tables = [row[0] for row in self.cursor.fetchall()]

        tables_with_field = []

        for table in tables:
            self.cursor.execute(f"PRAGMA table_info({table})")
            columns = [col[1] for col in self.cursor.fetchall()]
            if field_name in columns:
                tables_with_field.append(table)

        # Step 2: Delete from all those tables where field_name = ?
        for table in tables_with_field:
            print(f"Deleting from {table} where {field_name} = {value}")
            self.cursor.execute(f"DELETE FROM {table} WHERE {field_name} = ?", (value,))

        self.conn.commit()

class Table(DB):
    def __init__(self, db_path: str, table_name: str, current_timestamp=None):
        super().__init__(db_path)
        self.table_name = table_name
        self.current_timestamp = current_timestamp

    def insert(self, data: Union[Dict, List], no_save=False, or_ignore=True):
        if isinstance(data, dict): #si pas toutes les colonnes (notamment pas l'id)
            columns = ", ".join(data.keys())
            placeholders = ", ".join(["?"] * len(data))
            query = f"INSERT {'OR IGNORE' if or_ignore else ''} INTO {self.table_name} ({columns}) VALUES ({placeholders})"
            params = tuple(data.values())
        else: #si toutes les colonnes
            placeholders = ", ".join(["?"] * len(data))
            query = f"INSERT {'OR IGNORE' if or_ignore else ''} INTO {self.table_name} VALUES ({placeholders})"
            params = tuple(data)
        print(query, params)
        if not no_save:
            with open(self.save_changes_db_file_path, "a", encoding="utf-8") as f:
                if self.current_timestamp: f.write(f"Files : {self.current_timestamp} \n")
                f.write(query)
                f.write(f"{params}")
                f.write("\n"+"\n")
        self.execute_query(query, params)
        # print("lastrowid", self.cursor.lastrowid)
        
        return(self.cursor.lastrowid)
    
    def update(self, data: Dict, conditions: Dict = None):
        # Build WHERE clause and params
        if conditions:
            where_clause = " AND ".join([f"{col} = ?" for col in conditions.keys()])
            where_params = tuple(conditions.values())
            select_query = f"SELECT {', '.join(data.keys())} FROM {self.table_name} WHERE {where_clause}"
            current = self.cursor.execute(select_query, where_params).fetchone()
        else:
            select_query = f"SELECT {', '.join(data.keys())} FROM {self.table_name}"
            current = self.cursor.execute(select_query).fetchone()
        
        # Check if update is needed
        if not current or dict(zip(data.keys(), current)) == data:
            return
        
        # Execute update
        set_clause = ", ".join([f"{col} = ?" for col in data.keys()])
        if conditions:
            query = f"UPDATE {self.table_name} SET {set_clause} WHERE {where_clause}"
            params = tuple(data.values()) + where_params
        else:
            query = f"UPDATE {self.table_name} SET {set_clause}"
            params = tuple(data.values())
        
        self.execute_query(query, params)
        
        with open(self.save_changes_db_file_path, "a", encoding="utf-8") as f:
            if self.current_timestamp : f.write(f"Files : {self.current_timestamp} \n")
            f.write(f"Existing: {dict(zip(data.keys(), current))}\nQuery: {query}\nParams: {params}\n\n")
        
        print(query, params)
        

    def delete(self, conditions: Dict, no_save=False):
        where_clause = " AND ".join([f"{col} = ?" for col in conditions.keys()])
        query = f"DELETE FROM {self.table_name} WHERE {where_clause}"
        self.execute_query(query, tuple(conditions.values()))
        print(query, tuple(conditions.values()))
        if not no_save:
            with open(self.save_changes_db_file_path, "a", encoding="utf-8") as f:
                if self.current_timestamp : f.write(f"Files : {self.current_timestamp} \n")
                f.write(query)
                f.write(f"{tuple(conditions.values())}")
                f.write("\n"+"\n")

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
        # Get existing foreign keys
        foreign_keys = self._get_foreign_keys()
        column_order = list(old_columns.keys())

        for op in operations:
            op_type, *args = op
            if op_type == 'rename':
                old_name, new_name = args
                if old_name in new_columns:
                    self.execute_query(f"ALTER TABLE {self.table_name} RENAME COLUMN {old_name} TO {new_name}")
                else:
                    print(f"Column '{old_name}' does not exist in table '{self.table_name}'.")
            else : 
                if op_type == 'add':
                    _, new_name, col_type = args
                    new_columns[new_name] = {'type': col_type, 'pk': 0}
                    column_order.append(new_name)
                elif op_type == 'delete':
                    old_name = args[0]
                    if old_name in new_columns:
                        del new_columns[old_name]
                        column_order.remove(old_name)
                        # Remove any foreign keys associated with deleted column
                        foreign_keys = [fk for fk in foreign_keys if fk[0] != old_name]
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
                elif op_type == 'foreign key':
                    col_name, ref_table, ref_col = args
                    if col_name in new_columns:
                        # Check if this foreign key already exists
                        fk_exists = any(
                            fk[0] == col_name and fk[1] == ref_table and fk[2] == ref_col 
                            for fk in foreign_keys
                        )
                        if not fk_exists:
                            foreign_keys.append((col_name, ref_table, ref_col))
                    else:
                        print(f"Column '{col_name}' does not exist in table '{self.table_name}'.")

                self.__create_new_table(new_columns, foreign_keys, column_order)
                self._copy_data(old_columns.keys(), column_order)
                self._replace_old_table()

            self.conn.commit()
            print(f"Table '{self.table_name}' has been modified.")

    def _get_foreign_keys(self) -> List[Tuple[str, str, str]]:
        """
        Get existing foreign keys from the table.
        Returns list of tuples (column_name, referenced_table, referenced_column)
        """
        query = f"""
        SELECT 
            p."from",
            p."table", 
            p."to"
        FROM pragma_foreign_key_list('{self.table_name}') p
        """
        try:
            self.cursor.execute(query)
            return [(row[0], row[1], row[2]) for row in self.cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Error getting foreign keys: {e}")
            return []
        
    def __create_new_table(self, new_columns: Dict, foreign_keys: List[Tuple], column_order: List[str]):
        # Collect primary key columns
        pk_columns = [col_name for col_name, info in new_columns.items() if info['pk']]
        
        # Define columns with types and constraints
        columns_definitions = []
        for col_name in column_order:
            col_def = f'"{col_name}" {new_columns[col_name]["type"]}'
            columns_definitions.append(col_def)

        # Add the composite PRIMARY KEY if there are multiple PK columns
        if pk_columns:
            pk_constraint = f'PRIMARY KEY ({", ".join(pk_columns)})'
            columns_definitions.append(pk_constraint)

        # Add foreign key constraints
        fk_constraints = [f'FOREIGN KEY({fk_col}) REFERENCES {ref_table}({ref_col})'
                        for fk_col, ref_table, ref_col in foreign_keys]

        # Combine all SQL parts
        columns_str = ", ".join(columns_definitions + fk_constraints)
        create_table_sql = f'CREATE TABLE new_{self.table_name} ({columns_str})'
        
        self.execute_query(create_table_sql)

    def create_new_table(self, text: str):
        create_table_sql = f"CREATE TABLE IF NOT EXISTS {self.table_name} ({text})"
        self.execute_query(create_table_sql)

    def _copy_data(self, old_columns: List[str], new_column_order: List[str]):
        new_columns_str = ", ".join(new_column_order)
        select_columns = [f"NULL AS {col}" if col not in old_columns else col for col in new_column_order]
        print('select_columns', select_columns)
        print('old_columns', old_columns)
        print('new_column_order', new_column_order)
        select_columns_str = ", ".join(select_columns)
        insert_sql = f"INSERT INTO new_{self.table_name} ({new_columns_str}) SELECT {select_columns_str} FROM '{self.table_name}'"
        print('insert_sql', insert_sql)
        self.execute_query(insert_sql)

    def _replace_old_table(self):
        self.execute_query(f"DROP TABLE IF EXISTS '{self.table_name}'")
        self.execute_query(f"ALTER TABLE new_{self.table_name} RENAME TO '{self.table_name}'")
    
    def get_all_table_ids(self):
        try:
            self.cursor.execute(f"SELECT id_{self.table_name} FROM {self.table_name}")
            return [row[0] for row in self.cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"An error occurred: {e}")
            return []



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
            skip = False
            table_name = table.table_name
            
            # Always use brackets for Access table names to handle special characters
            table_name_safe = f"[{table_name}]"
            
            print(f"\nTable: {table_name}")
            
            # Retrieve the list of columns for the current table
            columns = cursor.columns(table=table_name)
            
            column_names = [column.column_name for column in columns]
            print(f"Colonnes: {', '.join(column_names)}")
            
            # Skip tables that start with ~ (temporary tables) or other system tables
            if table_name.startswith('~') or table_name.startswith('MSys'):
                print("Skipping system/temporary table")
                skip = True
            
            if skip == False:
                result[table_name] = []
                
                # Fetch all rows from the table
                for row in cursor.execute(f"SELECT * FROM {table_name_safe}"):
                    # Initialize an empty dictionary for each row
                    d = {}
                    
                    # Fill the dictionary with column names as keys and row values as values
                    for index, column_name in enumerate(column_names):
                        d[column_name] = row[index]
                    
                    # print(d)
                    # Append the dictionary (representing a row) to the result list for the current table
                    result[table_name].append(d)
            
        # Print the result dictionary
        return(result)

# if __name__ == "__main__":
#     # Modify {db_name}__press table to add auto-incrementing primary key
#     for (subdirectory, db_name) in dict_of_media.items():
#         db_path = os.path.join(grand_parent_directory, "Ressources", subdirectory, f"{db_name}.db")
#         old_table_name = f"{db_name}__press"
#         temp_table_name = f"{db_name}__press_temp"
#         backup_table_name = f"{old_table_name}_backup"
        
#         old_table = Table(db_path, old_table_name)
#         temp_table = Table(db_path, temp_table_name)
        
#         try:
#             # --- get old table schema ---
#             old_table_info = old_table._get_table_info()
#             cols = list(old_table_info.keys())
            
#             # build column definitions for new table
#             col_defs = []
            
#             # add the new auto-incrementing primary key first
#             col_defs.append(f"id_{db_name}__press INTEGER PRIMARY KEY AUTOINCREMENT")
            
#             # add all existing columns (except any existing primary key)
#             for col, info in old_table_info.items():
#                 # skip if this column was previously a primary key
#                 if info.get('pk') == 1:
#                     # convert it to a regular column (foreign key)
#                     col_defs.append(f"{col} {info['type']}")
#                 else:
#                     col_defs.append(f"{col} {info['type']}")
            
#             # add foreign key constraints
#             col_defs.append(f"FOREIGN KEY (id_{db_name}) REFERENCES {db_name}(id_{db_name})")
#             col_defs.append("FOREIGN KEY (id_press) REFERENCES press(id_press)")
            
#             print(f"New schema for {old_table_name}:")
#             print(col_defs)
            
#             # create temporary table with new schema
#             temp_table.create_new_table(", ".join(col_defs))
            
#             # --- copy all data from old table to temp table ---
#             rows = old_table.select("*")
#             print(f"Found {len(rows)} rows to migrate from {old_table_name}")
            
#             for row in rows:
#                 row_dict = dict(zip(cols, row))
                
#                 # prepare data for insertion (exclude the new auto-incrementing PK)
#                 insert_data = {}
#                 for col in cols:
#                     if col in row_dict:
#                         # Handle None values properly for SQL
#                         value = row_dict[col]
#                         if value == 'None' or value == '':
#                             value = None
#                         insert_data[col] = value
                
#                 print(f"Inserting row: {insert_data}")
                
#                 # Use direct SQL insertion to avoid issues with your Table class
#                 try:
#                     # Build the INSERT statement manually
#                     columns = list(insert_data.keys())
#                     placeholders = ['?' for _ in columns]
#                     values = [insert_data[col] for col in columns]
                    
#                     insert_sql = f"INSERT INTO {temp_table_name} ({', '.join(columns)}) VALUES ({', '.join(placeholders)})"
                    
#                     # Use direct sqlite connection for insertion
#                     import sqlite3
#                     conn = sqlite3.connect(db_path)
#                     cursor = conn.cursor()
#                     cursor.execute(insert_sql, values)
#                     conn.commit()
#                     cursor.close()
#                     conn.close()
                    
#                 except Exception as insert_error:
#                     print(f"Error inserting row {insert_data}: {insert_error}")
#                     # Try using your Table class as fallback
#                     try:
#                         temp_table.insert(insert_data)
#                     except Exception as fallback_error:
#                         print(f"Fallback insertion also failed: {fallback_error}")
            
#             # Verify data was copied
#             import sqlite3
#             conn = sqlite3.connect(db_path)
#             cursor = conn.cursor()
#             cursor.execute(f"SELECT COUNT(*) FROM {temp_table_name}")
#             temp_count = cursor.fetchone()[0]
#             cursor.execute(f"SELECT COUNT(*) FROM {old_table_name}")
#             old_count = cursor.fetchone()[0]
#             cursor.close()
#             conn.close()
            
#             print(f"Data migration check: {old_count} rows in original table, {temp_count} rows in temp table")
            
#             # --- replace old table with new table ---
#             print(f"Starting table replacement process for {old_table_name}")
            
#             # Check if tables exist using a different approach
#             # Use direct SQL execution instead of execute_query for SELECT statements
#             import sqlite3
#             conn = sqlite3.connect(db_path)
#             cursor = conn.cursor()
            
#             check_query = "SELECT name FROM sqlite_master WHERE type='table' AND name IN (?, ?, ?)"
#             cursor.execute(check_query, (old_table_name, temp_table_name, backup_table_name))
#             existing_tables = cursor.fetchall()
#             existing_table_names = [table[0] for table in existing_tables]
#             print(f"Existing tables before rename: {existing_table_names}")
            
#             # Step 1: Rename old table to backup
#             if old_table_name in existing_table_names:
#                 print(f"Renaming {old_table_name} to {backup_table_name}")
#                 cursor.execute(f"ALTER TABLE {old_table_name} RENAME TO {backup_table_name}")
#                 conn.commit()
            
#             # Step 2: Rename temp table to original name
#             if temp_table_name in existing_table_names:
#                 print(f"Renaming {temp_table_name} to {old_table_name}")
#                 cursor.execute(f"ALTER TABLE {temp_table_name} RENAME TO {old_table_name}")
#                 conn.commit()
            
#             # Step 3: Drop the backup table
#             print(f"Dropping backup table {backup_table_name}")
#             cursor.execute(f"DROP TABLE IF EXISTS {backup_table_name}")
#             conn.commit()
            
#             cursor.close()
#             conn.close()
            
#             print(f"Successfully modified {old_table_name} with new auto-incrementing primary key")
            
#         except Exception as e:
            # print(f"Error during table modification for {db_name}: {e}")
            
            # # Cleanup and recovery
            # try:
            #     import sqlite3
            #     conn = sqlite3.connect(db_path)
            #     cursor = conn.cursor()
                
            #     # Check what tables exist after error
            #     check_query = "SELECT name FROM sqlite_master WHERE type='table' AND name IN (?, ?, ?)"
            #     cursor.execute(check_query, (old_table_name, temp_table_name, backup_table_name))
            #     existing_tables = cursor.fetchall()
            #     existing_table_names = [table[0] for table in existing_tables]
            #     print(f"Tables after error: {existing_table_names}")
                
            #     # If backup exists but original doesn't, restore from backup
            #     if backup_table_name in existing_table_names and old_table_name not in existing_table_names:
            #         print(f"Restoring {old_table_name} from backup")
            #         cursor.execute(f"ALTER TABLE {backup_table_name} RENAME TO {old_table_name}")
            #         conn.commit()
                
            #     # Clean up temp table if it still exists
            #     if temp_table_name in existing_table_names:
            #         print(f"Cleaning up temp table {temp_table_name}")
            #         cursor.execute(f"DROP TABLE IF EXISTS {temp_table_name}")
            #         conn.commit()
                
            #     cursor.close()
            #     conn.close()
                    
            # except Exception as cleanup_error:
            #     print(f"Error during cleanup: {cleanup_error}")
            
            # print(f"Skipping {db_name} due to error, continuing with next database...")
            # continue  # Continue with the next database instead of raising
        
# if __name__ == "__main__": # from bitable to tritable (the field becomes a table)
#     for (subdirectory, db_name) in dict_of_media.items():
#         db_path = os.path.join(grand_parent_directory, "Ressources", subdirectory, f"{db_name}.db")
#         bitable_name = f"{db_name}__experienced_date"
#         bitable = Table(db_path, bitable_name)
#         tritable_name = f"{db_name}__experienced_date__person"
#         tritable = Table(db_path, tritable_name)
        
#         # --- get bitable schema ---
#         bitable_info = bitable._get_table_info()
#         cols = list(bitable_info.keys())
        
#         # build column definitions for new table
#         col_defs = []
#         for col, info in bitable_info.items():
#             if col == "with_mom":
#                 continue  # we will handle this differently
#             col_defs.append(f"{col} {info['type']}")
        
#         # add new columns and constraints
#         col_defs.insert(0, f"id_{db_name}__experienced_date__person INTEGER PRIMARY KEY AUTOINCREMENT")
#         col_defs.insert(3, "id_person INTEGER DEFAULT 1")
#         col_defs.append(f"FOREIGN KEY (id_{db_name}) REFERENCES {db_name}(id_{db_name})")
#         col_defs.append("FOREIGN KEY (id_experienced_date) REFERENCES person(id_experienced_date)")
#         col_defs.append("FOREIGN KEY (id_person) REFERENCES person(id_person)")
        
#         print(col_defs)
        
#         # create person reference table
#         foreign_table = Table(db_path, "person")
#         foreign_table.create_new_table('''
#             id_person INTEGER PRIMARY KEY,
#             person TEXT UNIQUE
#         ''')
#         foreign_table.insert({'id_person': 1, 'person': ''})
#         foreign_table.insert({'id_person': 2, 'person': 'Mom'})
#         foreign_table.insert({'id_person': 3, 'person': 'Cyrille'})
#         foreign_table.insert({'id_person': 4, 'person': 'Dad'})
#         foreign_table.insert({'id_person': 5, 'person': 'Elea'})
        
#         # create tritable
#         tritable.create_new_table(", ".join(col_defs))
        
#         # --- copy data from bitable into tritable ---
#         rows = bitable.select("*")
#         for row in rows:
#             row_dict = dict(zip(cols, row))
            
#             # prepare base data (all fields except with_mom and auto-generated PK)
#             base_data = {}
#             for col in cols:
#                 if col == "with_mom":
#                     continue  # handle separately
#                 if col == f"id_{db_name}__experienced_date":
#                     continue  # this will be auto-generated in new table
#                 if col in row_dict:
#                     base_data[col] = row_dict[col]
            
#             # ensure we keep the foreign key reference
#             base_data[f"id_{db_name}"] = row_dict[f"id_{db_name}"]
            
#             # handle the with_mom logic
#             if "with_mom" in row_dict and row_dict["with_mom"] == 1:
#                 # insert record with Mom as person
#                 mom_data = base_data.copy()
#                 mom_data["id_person"] = 2
#                 tritable.insert(mom_data)
#             else:
#                 # insert record with default person (id=1, empty string)
#                 default_data = base_data.copy()
#                 default_data["id_person"] = 1
#                 tritable.insert(default_data)
        
#         # --- delete old bitable ---
#         bitable.execute_query(f"DROP TABLE IF EXISTS {bitable_name}")




# if __name__ == "__main__": # modify work.numerotation to make it a decimal
#     # Initialize the work table
#     table = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "work")
    
#     # Method 1: Simple approach - just add a temporary column, copy data, then rebuild
#     print("Starting numerotation column type conversion...")
    
#     try:
#         # Step 1: Add a temporary column to store the current data
#         print("Step 1: Adding temporary column...")
#         table.execute_query("ALTER TABLE work ADD COLUMN numerotation_backup TEXT")
        
#         # Step 2: Copy existing numerotation data to backup
#         print("Step 2: Backing up existing data...")
#         table.execute_query("UPDATE work SET numerotation_backup = numerotation")
        
#         # Step 3: Create a completely new table with the correct schema
#         print("Step 3: Creating new table with DECIMAL type...")
#         table.execute_query("CREATE TABLE work_new AS SELECT * FROM work")
#         table.execute_query("DROP TABLE work_new")  # Just to clear it
        
#         # Get the current table structure
#         table.cursor.execute("PRAGMA table_info(work)")
#         columns = table.cursor.fetchall()
        
#         # Build the new table creation SQL with DECIMAL for numerotation
#         column_defs = []
#         for col in columns:
#             col_name = col[1]
#             col_type = col[2]
#             not_null = "NOT NULL" if col[3] else ""
#             default_val = f"DEFAULT {col[4]}" if col[4] is not None else ""
#             pk = "PRIMARY KEY" if col[5] else ""
            
#             # Change numerotation type to DECIMAL
#             if col_name == "numerotation":
#                 col_type = "DECIMAL"
#             elif col_name == "numerotation_backup":
#                 continue  # Skip the backup column in new table
                
#             col_def = f"{col_name} {col_type} {not_null} {default_val} {pk}".strip()
#             column_defs.append(col_def)
        
#         create_sql = f"CREATE TABLE work_new ({', '.join(column_defs)})"
#         print(f"Creating new table with: {create_sql}")
#         table.execute_query(create_sql)
        
#         # Step 4: Copy data from old table to new table, converting numerotation
#         print("Step 4: Copying data to new table...")
        
#         # Get column names excluding the backup column
#         original_columns = [col[1] for col in columns if col[1] != "numerotation_backup"]
#         columns_str = ", ".join(original_columns)
        
#         # Build the SELECT statement, casting numerotation_backup to DECIMAL
#         select_columns = []
#         for col_name in original_columns:
#             if col_name == "numerotation":
#                 select_columns.append("CAST(numerotation_backup AS DECIMAL) AS numerotation")
#             else:
#                 select_columns.append(col_name)
        
#         select_str = ", ".join(select_columns)
        
#         copy_sql = f"INSERT INTO work_new ({columns_str}) SELECT {select_str} FROM work"
#         print(f"Copying data with: {copy_sql}")
#         table.execute_query(copy_sql)
        
#         # Step 5: Replace the old table with the new one
#         print("Step 5: Replacing old table...")
#         table.execute_query("DROP TABLE work")
#         table.execute_query("ALTER TABLE work_new RENAME TO work")
        
#         print("Successfully converted numerotation column to DECIMAL type!")
        
#         # Verify the change
#         table.cursor.execute("PRAGMA table_info(work)")
#         columns = table.cursor.fetchall()
#         for col in columns:
#             if col[1] == "numerotation":
#                 print(f"numerotation column type is now: {col[2]}")
#                 break
        
#     except Exception as e:
#         print(f"Error occurred: {e}")
#         print("Attempting to rollback...")
#         try:
#             # Try to clean up if something went wrong
#             table.execute_query("DROP TABLE IF EXISTS work_new")
#             table.execute_query("ALTER TABLE work DROP COLUMN numerotation_backup")
#         except:
#             pass
#         print("You may need to restore from backup if the operation failed partway through.")
#         raise
    
# if __name__ == "__main__": # modify field 
#     table = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "artist__site")
#     # table.execute_query("UPDATE artist__site SET id_site = 3 WHERE id_site = 16")
    
#     # View the table structure
#     constraints_info = table.execute_query("PRAGMA table_info(artist__site)")
#     print("Table structure:", constraints_info)

#     # View indexes (including unique constraints)
#     indexes = table.execute_query("PRAGMA index_list(artist__site)")
#     print("Indexes:", indexes)

#     # View foreign keys
#     foreign_keys = table.execute_query("PRAGMA foreign_key_list(artist__site)")
#     print("Foreign keys:", foreign_keys)


# if __name__ == "__main__": # modify field
#     table = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "convention")
#     operations = [
#         ('rename', 'convention_name', 'convention'), 
#     ]
#     table.modify_columns(operations)

# if __name__ == "__main__": # add or modify field
#     table = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "work__album")
#     operations = [
#         ('add', None, 'order_index', 'INTEGER'),
#         ('add', None, 'is_front', 'BOOLEAN DEFAULT 0')
#     ]
#     table.modify_columns(operations)
    
# if __name__ == "__main__": # Foreign table
#     foreign_table = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "production")
#     foreign_table.create_new_table('''
#         id_production INTEGER PRIMARY KEY,
#         production TEXT UNIQUE
#     ''')

#     table = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "artist")
#     operations = [
#         ('add', None, 'id_production', 'INTEGER'),
#         ('foreign key', 'id_production', 'production', 'id_production')
#     ]
#     table.modify_columns(operations)
#     foreign_table.insert({'id_production': 1, 'production': ''})
#     foreign_table.insert({'id_production': 2, 'production': 'Drawing'})
#     foreign_table.insert({'id_production': 3, 'production': 'Cosplay'})
#     table.update({'id_production': 2})
    
    
# if __name__ == "__main__": # turn a n-1 relation into a n-n
#     artist_table = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "artist")
    
#     bitable = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "artist__work")  
#     bitable.create_new_table('''
#                     id_artist INTEGER,
#                     id_work INTEGER,
#                     PRIMARY KEY (id_artist, id_work),
#                     FOREIGN KEY (id_artist) REFERENCES artist(id_artist),
#                     FOREIGN KEY (id_work) REFERENCES work(id_work)
#                     ''')
    
#     work_table = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "work")
#     work_ids = work_table.get_all_table_ids()
    
#     for work_id in work_ids:
#         artist_id = artist_table.cursor.execute(f"SELECT id_artist FROM work WHERE id_work={work_id}")
#         artist_id = artist_table.cursor.fetchone()
#         bitable.insert({
#             'id_work': work_id, 
#             'id_artist': artist_id[0]
#         })
    
    
# if __name__ == "__main__": # Add Bitable
#     foreign_table = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "production")
#     foreign_table.create_new_table('''
#         id_production INTEGER PRIMARY KEY,
#         production TEXT UNIQUE
#     ''')
#     bitable = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "artist__production")
#     bitable.create_new_table('''
#                     id_artist INTEGER,
#                     id_production INTEGER,
#                     PRIMARY KEY (id_artist, id_production),
#                     FOREIGN KEY (id_artist) REFERENCES artist(id_artist),
#                     FOREIGN KEY (id_production) REFERENCES production(id_production)''')
    
#     foreign_table.insert({'id_production': 1, 'production': ''})
#     foreign_table.insert({'id_production': 2, 'production': 'Drawing'})
#     foreign_table.insert({'id_production': 3, 'production': 'Cosplay'})
    
#     artist_table = Table(os.path.join(grand_parent_directory, "Ressources", "Work", "work.db"), "artist")
#     artist_ids = artist_table.get_all_table_ids()
    
#     # Insert artist__production entries with id_production set to 2
#     for artist_id in artist_ids:
#         bitable.insert({
#             'id_artist': artist_id, 
#             'id_production': 2
#         })