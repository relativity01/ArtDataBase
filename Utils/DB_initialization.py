import sqlite3
import os
import sys
from pathlib import Path
from typing import List, Dict
from natsort import natsorted
import time 
import matplotlib
import myjdapi
current_directory = Path(__file__).parent.resolve()
utils_directory = current_directory / "Utils"
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
parent_directory = os.path.dirname(current_directory)
grand_parent_directory = os.path.dirname(parent_directory)
sys.path.extend([str(utils_directory), str(current_directory)])

from DB_utils import Table
from Access import export_from_access

from contextlib import contextmanager




class DB_initialization:
    def __init__(self, db_path: str, import_values_from_jbdownloader_instagram=False):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        
        def initialize_the_class(class_):
            # class_.create_tables()
            db_name = db_path.split(".")[0]
            table = Table (db_path, "work")
            if not table.value_exists(): 
                self.helper.create_blank_values()
                class_.import_values()
            self.get_column_positions = class_.get_column_positions()
        
        self.helper = helper(db_path)
        class_ = artist(db_path, self.helper)
        initialize_the_class(class_)
        if import_values_from_jbdownloader_instagram : self.import_values_from_jbdownloader_instagram = class_.import_values_from_jbdownloader_instagram()
        # class_ = film(db_path, self.helper)
        # initialize(class_)
        






class artist:
    def __init__(self, db_path: str, helper):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper

    def get_column_positions(self):
        """Creates a dictionary that returns the position of columns for each table."""
        schema = {}
        types = {}
        conditions = {}
        tables = self.helper.get_table_names()

        for table in tables:
            self.cursor.execute(f"PRAGMA table_info({table})")
            columns_info = self.cursor.fetchall()
            schema[table] = {col[1]: col[0] for col in columns_info}
            types[table] = {col[1]: col[2] for col in columns_info}
            conditions[table] = {col[1]: "" for col in columns_info}

        conditions["work"]["rating"] = "(1-6)"
        conditions["work"]["rating_to_draw"] = "(1-3)"
        conditions["artist"]["artist"] = "(!)"
        conditions["convention_name"]["convention_name"] = "(!)"
        conditions["ambiance"]["ambiance"] = "(!)"
        conditions["aesthetic"]["aesthetic"] = "(!)"
        conditions["subject"]["subject"] = "(!)"
        conditions["scene"]["scene"] = "(!)"
        conditions["tag"]["tag"] = "(!)"
        conditions["PG"]["PG"] = "(!)"
        conditions["size"]["size"] = "(!)"
        conditions["site"]["site"] = "(!)"
        conditions["to_draw"]["to_draw"] = "(!)"
        conditions["fanart"]["fanart"] = "(!)"
        conditions["other_use"]["other_use"] = "(!)"
        conditions["production"]["production"] = "(!)"
        conditions["album"]["album"] = "(!)"
        conditions["work"]["work"] = "(path)"
        conditions["work"]["url"] = "(url)"
        conditions["convention"]["url"] = "(url)"
        conditions["artist__site"]["url"] = "(url)"
        conditions["artist"]["linktree"] = "(url)"
        conditions["artist"]["to_buy"] = "(url)"
        conditions["convention"]["date"] = "(YYYY-MM-DD)"
        # print(schema)
        return [schema, conditions, types]

    def import_values_from_jbdownloader_instagram(self):
        def table_name_to_name(table_name):
            name = table_name.replace("_"," ")
            name = name.split(" ")
            for index, caracter in enumerate(name):
                if caracter!="":
                    break
            return (" ".join(name[index:])).title()
        matplotlib.use('Agg')  # Set non-interactive backend
        
        # Path to artwork folder
        artwork_path = os.path.join(grand_parent_directory, 'Image', 'Instagram', 'Mysteriousgentlemann')
        
        # Create database handler
        db_handler = DatabaseHandler(self.db_path)
        
        # Process files
        for index, filename in enumerate(os.listdir(artwork_path)):
            if index < 100000:
                print(f"Processing file {index}: {filename}")
                
                if filename.endswith('.txt'):
                    continue
                    
                # Process each file in a new database connection
                with db_handler.get_connection() as conn:
                    cursor = conn.cursor()
                    
                    try:
                        # Split filename
                        artist_name, shortcode, date, number, site = filename.split('---')
                        artist_name_to_name = table_name_to_name(artist_name)
                        instagram_profile = f"https://www.instagram.com/{artist_name}/"
                        instagram_profile_no_slash = instagram_profile[:-1]
                        # Check if artist exists
                        cursor.execute("""
                                       SELECT artist.id_artist 
                                       FROM artist 
                                       JOIN artist__site ON artist.id_artist = artist__site.id_artist 
                                       WHERE artist__site.url IN (?, ?)
                                       GROUP BY artist.id_artist""", (instagram_profile_no_slash, instagram_profile))
                        
                        artist_result = cursor.fetchone()
                        
                        if artist_result is None:
                            # Create new artist
                            cursor.execute("""
                                INSERT OR IGNORE INTO artist (artist, see_in_convention, linktree, rating, id_production)
                                VALUES (?, NULL, NULL, NULL, 2)
                            """, (artist_name_to_name,))
                            artist_id = cursor.lastrowid
                            cursor.execute("""
                                INSERT OR IGNORE INTO artist__site (id_artist, id_site, url, importance)
                                VALUES (?, 2, ?, NULL)
                            """, (artist_id, instagram_profile))
                        else:
                            artist_id = artist_result[0]
                        
                        # Full file path and Instagram URL
                        full_file_path = os.path.join(artwork_path, filename)
                        relative_path = os.path.relpath(full_file_path, current_directory)
                        instagram_url = f"https://www.instagram.com/p/{shortcode}"
                        
                        cursor.execute("SELECT id_work FROM work WHERE url = ?", (instagram_url,))
                        id_work = cursor.fetchone()
                        if id_work: 
                            id_work = id_work[0]
                            for i in range (2,14):
                                cursor.execute(f"SELECT work{i} FROM work WHERE url = ?", (instagram_url,))
                                work_i = cursor.fetchone()
                                work_i = work_i[0]
                                if work_i is None or work_i=="" : 
                                    work_table = Table(os.path.join(grand_parent_directory, "Ressources", "Work","work.db"), "work")
                                    work_table.update({f"work{i}": relative_path}, {f"id_work": id_work})
                                    break
                            
                        else : 
                            # Insert work
                            cursor.execute(f"""
                                INSERT INTO work 
                                (id_artist, id_convention, id_work_type, id_PG, id_size, id_other_use, rating, work, url)
                                VALUES (?, 1, 4, 1, 1, 1, NULL, ?, ?)
                            """, (artist_id, relative_path, instagram_url))
                        
                        # Commit each file individually
                        conn.commit()
                        print(f"Successfully processed file {index}")
                        
                    except ValueError as e:
                        print(f"Error processing file {filename}: {str(e)}")
                        continue
                    except sqlite3.Error as e:
                        print(f"Database error processing file {filename}: {str(e)}")
                        continue
                    except Exception as e:
                        print(f"Unexpected error processing file {filename}: {str(e)}")
                        continue


class DatabaseHandler:
    def __init__(self, db_path):
        self.db_path = db_path
        
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path, timeout=20)  # Added timeout
            yield conn
        finally:
            if conn:
                conn.close()

class helper:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        
    def get_table_names(self):
        """Récupère dynamiquement les noms des tables dans la base de données."""
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        tables = [row[0] for row in self.cursor.fetchall()]
        return tables
    
    def create_blank_values(self):
        schema = {}
        tables = self.get_table_names()
        for table in tables:
            self.cursor.execute(f"PRAGMA table_info({table})")
            columns_info = self.cursor.fetchall()
            schema[table] = {col[1]: col[0] for col in columns_info}

        
        for table_name in schema.keys():
            column_names = []
            values = []
            for field in schema[table_name]:
                column_names.append(field)  # col[1] is the column name
                if self.is_primary_key(table_name, field) or self.is_foreign_key(table_name, field):  # Primary key or foreign key (assuming 'id_' prefix)
                    values.append(1)
                else:  
                    values.append("")

            placeholders = ','.join(['?' for _ in values])
            insert_sql = f"INSERT OR IGNORE INTO {table_name} ({','.join(column_names)}) VALUES ({placeholders})"
            
            try:
                print(insert_sql, values)
                self.cursor.execute(insert_sql, values)
                self.conn.commit()
            except sqlite3.Error as e:
                print(f"Error inserting blank value into {table_name}: {e}")

        print("Blank values created for all tables.")

                
    def is_primary_key(self, table_name, field):
        return "id_" in field and table_name == field.replace("id_", "")
    
    def is_bitable_key(self, table_name, field):
        return "id_" in field and "__" in table_name
    
    def is_foreign_key(self, table_name, field):
        return "id_" in field and table_name!=field.replace("id_", "")

    def loop_insert(self, path, table_name, dictio):
        table = Table(path, table_name)
        for index in range (len(dictio[list(dictio.keys())[0]])):
            dict_to_insert={}
            for key in dictio.keys(): 
                dict_to_insert[key] = dictio[key][index]
            table.insert(dict_to_insert)