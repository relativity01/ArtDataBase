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
        conditions["work"]["work"] = "(path)"
        for i in range (2,14):
            conditions["work"][f"work{i}"] = "(path)"
        conditions["work"]["website"] = "(url)"
        conditions["convention"]["website"] = "(url)"
        conditions["artist__site"]["website"] = "(url)"
        conditions["artist"]["linktree"] = "(url)"
        conditions["artist"]["to_buy"] = "(url)"
        conditions["convention"]["date"] = "(YYYY-MM-DD)"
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
        artwork_path = os.path.join(current_directory, 'Image', 'Instagram', 'Mysteriousgentlemann')
        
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
                                       WHERE artist__site.website IN (?, ?)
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
                                INSERT OR IGNORE INTO artist__site (id_artist, id_site, website, importance)
                                VALUES (?, 2, ?, NULL)
                            """, (artist_id, instagram_profile))
                        else:
                            artist_id = artist_result[0]
                        
                        # Full file path and Instagram URL
                        full_file_path = os.path.join(artwork_path, filename)
                        relative_path = os.path.relpath(full_file_path, current_directory)
                        instagram_url = f"https://www.instagram.com/p/{shortcode}"
                        
                        cursor.execute("SELECT id_work FROM work WHERE website = ?", (instagram_url,))
                        id_work = cursor.fetchone()
                        if id_work: 
                            id_work = id_work[0]
                            for i in range (2,14):
                                cursor.execute(f"SELECT work{i} FROM work WHERE website = ?", (instagram_url,))
                                work_i = cursor.fetchone()
                                work_i = work_i[0]
                                if work_i is None or work_i=="" : 
                                    work_table = Table(os.path.join(current_directory, "work.db"), "work")
                                    work_table.update({f"work{i}": relative_path}, {f"id_work": id_work})
                                    break
                            
                        else : 
                            # Insert work
                            cursor.execute(f"""
                                INSERT INTO work 
                                (id_artist, id_convention, id_work_type, id_PG, id_size, id_other_use, rating, work, website)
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















# class film:
#     def __init__(self, db_path: str, helper):
#         self.db_path = db_path
#         self.conn = sqlite3.connect(db_path)
#         self.cursor = self.conn.cursor()
#         self.helper = helper
        
#     def create_tables(self):# DEFAULT 'unknown_artist'
#         tables = {
#             'press': '''
#                 CREATE TABLE IF NOT EXISTS press (
#                     id_press INTEGER PRIMARY KEY,
#                     press TEXT UNIQUE,
#                     public_rating INTEGER,
#                     rating_description TEXT,
#                     max_rating INTEGER
#                 )
#             ''',
#             'genre': '''
#                 CREATE TABLE IF NOT EXISTS genre (
#                     id_genre INTEGER PRIMARY KEY,
#                     genre TEXT UNIQUE
#                 )
#             ''',
#             'watched_date': '''
#                 CREATE TABLE IF NOT EXISTS watched_date (
#                     id_watched_date INTEGER PRIMARY KEY,
#                     watched_date TEXT UNIQUE
#                 )
#             ''',
#             'recommendation': '''
#                 CREATE TABLE IF NOT EXISTS recommendation (
#                     id_recommendation INTEGER PRIMARY KEY,
#                     recommendation TEXT UNIQUE
#                 )
#             ''',
#             'employee': '''
#                 CREATE TABLE IF NOT EXISTS employee (
#                     id_employee INTEGER PRIMARY KEY,
#                     employee TEXT UNIQUE
#                 )
#             ''',
#             'job': '''
#                 CREATE TABLE IF NOT EXISTS job (
#                     id_job INTEGER PRIMARY KEY,
#                     job TEXT UNIQUE
#                 )
#             ''',
#             'film': '''
#                 CREATE TABLE IF NOT EXISTS film (
#                     id_film INTEGER PRIMARY KEY,
#                     id_watched_date INTEGER DEFAULT 1,
#                     film TEXT UNIQUE,
#                     work TEXT UNIQUE,
#                     release_date TEXT,
#                     duration TEXT,
#                     watched_date TEXT,
#                     to_rewatch BOOLEAN, 
#                     with_mom BOOLEAN,
#                     cinema BOOLEAN, 
#                     description TEXT
#                 )
#             ''',
#             'film__press': '''
#                 CREATE TABLE IF NOT EXISTS film_press (
#                     id_press INTEGER,
#                     id_film INTEGER,
#                     rating INTEGER,
#                     PRIMARY KEY (id_press, id_film),
#                     FOREIGN KEY (id_press) REFERENCES press(id_press),
#                     FOREIGN KEY (id_film) REFERENCES film(id_film)
#                 )
#             ''',
#             'film__genre': '''
#                 CREATE TABLE IF NOT EXISTS film_genre (
#                     id_genre INTEGER,
#                     id_film INTEGER,
#                     PRIMARY KEY (id_genre, id_film),
#                     FOREIGN KEY (id_genre) REFERENCES genre(id_genre),
#                     FOREIGN KEY (id_film) REFERENCES film(id_film)
#                 )
#             ''',
#             'film__watched_date': '''
#                 CREATE TABLE IF NOT EXISTS film_watched_date (
#                     id_film INTEGER,
#                     id_watched_date INTEGER,
#                     PRIMARY KEY (id_film, id_watched_date),
#                     FOREIGN KEY (id_film) REFERENCES film(id_film),
#                     FOREIGN KEY (id_watched_date) REFERENCES watched_date(id_watched_date)
#                 )
#             ''',
#             'film__recommendation': '''
#                 CREATE TABLE IF NOT EXISTS film_recommendation (
#                     id_film INTEGER,
#                     id_recommendation INTEGER,
#                     link TEXT,
#                     time TEXT,
#                     PRIMARY KEY (id_film, id_recommendation),
#                     FOREIGN KEY (id_film) REFERENCES film(id_film),
#                     FOREIGN KEY (id_recommendation) REFERENCES recommendation(id_recommendation)
#                 )
#             ''',
#             'film__employee__job': '''
#                 CREATE TABLE IF NOT EXISTS film_employee_job (
#                     id_job INTEGER,
#                     id_film INTEGER DEFAULT 1,
#                     id_employee INTEGER DEFAULT 1,
#                     PRIMARY KEY (id_job, id_film, id_employee),
#                     FOREIGN KEY (id_job) REFERENCES job(id_job),
#                     FOREIGN KEY (id_film) REFERENCES film(id_film),
#                     FOREIGN KEY (id_employee) REFERENCES employee(id_employee)
#                 )
#             '''
#         }
#         for table_name, create_statement in tables.items():
#             self.cursor.execute(create_statement)
        
#         self.conn.commit()

#     def get_column_positions(self):
#         """Creates a dictionary that returns the position of columns for each table."""
#         schema = {}
#         types = {}
#         conditions = {}
#         tables = self.helper.get_table_names()

#         for table in tables:
#             self.cursor.execute(f"PRAGMA table_info({table})")
#             columns_info = self.cursor.fetchall()
#             schema[table] = {col[1]: col[0] for col in columns_info}
#             types[table] = {col[1]: col[2] for col in columns_info}
#             conditions[table] = {col[1]: "" for col in columns_info}
            
#         # (1-6)      (!)      (url)      (YYYY-MM-DD)        (path)       (HH-MM)  
#         # conditions["work"]["rating"] = "(1-6)"
#         conditions["press"]["press"] = "(!)"
#         conditions["genre"]["genre"] = "(!)"
#         conditions["recommandation"]["recommandation"] = "(!)"
#         conditions["employee"]["employee"] = "(!)"
#         conditions["job"]["job"] = "(!)"
#         conditions["film"]["film"] = "(!)"
#         conditions["film"]["work"] = "(!)"
#         conditions["film"]["work"] = "(path)"
#         conditions["film"]["release_date"] = "(YYYY)"
#         conditions["film"]["duration"] = "(HH-MM)"
#         conditions["watched_date"]["watched_date"] = "(YYYY-MM)"
#         conditions["film__press"]["rating"] = "(1-6)"
#         conditions["film__recommendation"]["link"] = "url"
#         conditions["film__recommendation"]["time"] = "HH-MM-SS"
#         return [schema, conditions, types]

#     def import_values(self): 
#         # L_to_draw = ['No', 'Chara Design', "Simple", "Exercise", "FOV", "Various"]
#         # dictio = {'to_draw' : L_to_draw}
#         # self.helper.loop_insert (self.db_path, 'to_draw', dictio)
        
#         tables = {"Presse": "press", "Film - Presse": "film__press", "Film - Genre": "film__genre", "Film - Recommandation": "film__recommendation", "Film - Employé - Métier": "film__employee__job",
#                   "Genre": "genre", "Recommendation": "recommendation", "Employé": "employee", "Métier": "job", "Film": "film"}
#         fields = {"Presse": {"Id Presse": "id_press", "Artiste": "press"},
#                   "Film - Presse": {"Id Presse": "id_press", "Id Film": "id_film"},
#                   "Film - Genre": {"Id Genre": "id_genre", "Id Film": "id_film"}, 
#                   "Film - Recommandation": {"Id Recommandation": "id_recommandation", "Id Film": "id_film"}, 
#                   "Convention": {"Id Convention": "id_convention", "Date": "date", "Id Nom Convention": "id_convention_name"}, 
#                   "Nom Convention": {"Id Nom Convention": "id_convention_name", "Nom": "convention_name"}, 
#                   "Oeuvre": {"Id Oeuvre": "id_work", "Image": "work", "Lien": "website", "Note": "rating", "Id Pg": "id_PG", "Id Style Oeuvre": "id_style", "Id Artiste": "id_artist", "Id Convention": "id_convention"}, 
#                   "PG": {"Id Pg": "id_PG", "PG": "PG"}, 
#                   "Site": {"Id Site": "id_site", "Nom": "site"}, 
#                   "Style Oeuvre": {"Id Style Oeuvre": "id_style", "Style Oeuvre": "style"}}
#         blank_id = {"Artiste" : {"Id Artiste" : 76}, "PG" : {"Id Pg" : 4}, "Style Oeuvre" : {"Id Style Oeuvre" : 6},
#                     "Nom Convention" : {"Id Nom Convention" : 7}}
#         blank_value = {"Artiste" : "artist", "PG" : "PG", "Style Oeuvre" : "style",
#                     "Nom Convention" : "convention_name"}
#         export = export_from_access(database_path = os.path.join(current_directory, "Access", "Artistes.accdb"))
        
#         value2 = "blaaaaaaaaaaaank to delete"
#         blank_id_bool = False
#         for table_name_access, table_name_db in tables.items():
#             fields_of_table_access_to_db = fields[table_name_access]
#             for row in export[table_name_access]:
#                 d = {}
#                 for field_access, value in row.items():
#                     if field_access in fields_of_table_access_to_db:
#                         db_field = fields_of_table_access_to_db[field_access]
#                         if field_access == "Convention":
#                             value = 1 if value else 2
#                         if "Id" in field_access : value += 1
#                         if blank_id_bool == True:
#                             if blank_value[table_name_access] == db_field : 
#                                 value = value2
#                                 blank_id_bool = False
#                         if field_access != "Image":
#                             d[db_field] = value 
#                         if table_name_access in blank_id.keys():
#                             if field_access in blank_id[table_name_access].keys():
#                                 if blank_id[table_name_access][field_access] == value-1:
#                                     blank_id_bool = True
                
#                 if d:  # Only proceed if we have data to insert
#                     placeholders = ', '.join(['?' for _ in d])
#                     columns = ', '.join(d.keys())
#                     sql = f"INSERT OR REPLACE INTO {table_name_db} ({columns}) VALUES ({placeholders})"
#                     try:
#                         self.conn.execute(sql, tuple(d.values()))
#                         self.conn.commit()
#                         # print(sql, tuple(d.values()))
#                     except Exception as e:
#                         self.conn.rollback()
#                         print(f"Error inserting into {table_name_db}: {e}")
#                         print(f"Problematic data: {d}")


# class artist:
#     def __init__(self, db_path: str, helper):
#         self.db_path = db_path
#         self.conn = sqlite3.connect(db_path)
#         self.cursor = self.conn.cursor()
#         self.helper = helper
        
#     def create_tables(self):
#         tables = {  # deals with feelings/atmosphere n_n
#             'ambiance': '''
#                 CREATE TABLE IF NOT EXISTS ambiance (
#                     id_ambiance INTEGER,
#                     ambiance TEXT UNIQUE, 
#                     PRIMARY KEY (id_ambiance)
#                 )
#             ''', # artistic movements or styles (pixel art, anime, vaporwave) 
#             'aesthetic': '''
#                 CREATE TABLE IF NOT EXISTS aesthetic (
#                     id_aesthetic INTEGER,
#                     aesthetic TEXT UNIQUE, 
#                     PRIMARY KEY (id_aesthetic)
#                 )
#             ''', # Purely descriptive of what is seen
#             'subject': '''
#                 CREATE TABLE IF NOT EXISTS subject (
#                     id_subject INTEGER,
#                     subject TEXT UNIQUE, 
#                     PRIMARY KEY (id_subject)
#                 )
#             ''', # Purely descriptive what tag it is
#             'scene': '''
#                 CREATE TABLE IF NOT EXISTS scene (
#                     id_scene INTEGER,
#                     scene TEXT UNIQUE, 
#                     PRIMARY KEY (id_scene)
#                 )
#             ''', # Purely descriptive what tag it is
#             'tag': '''
#                 CREATE TABLE IF NOT EXISTS tag (
#                     id_tag INTEGER,
#                     tag TEXT UNIQUE, 
#                     PRIMARY KEY (id_tag)
#                 )
#             ''', # methods used to create the image (lineart, watercolor, digital)
#             'technique': ''' 
#                 CREATE TABLE IF NOT EXISTS technique (
#                     id_technique INTEGER,
#                     technique TEXT UNIQUE, 
#                     PRIMARY KEY (id_technique)
#                 )
#             ''',
#             'fanart': '''
#                 CREATE TABLE IF NOT EXISTS fanart (
#                     id_fanart INTEGER,
#                     fanart TEXT UNIQUE, 
#                     PRIMARY KEY (id_fanart)
#                 )
#             ''',
#             'PG': '''
#                 CREATE TABLE IF NOT EXISTS PG (
#                     id_PG INTEGER,
#                     PG TEXT UNIQUE, 
#                     PRIMARY KEY (id_PG)
#                 )
#             ''',
#             'work_type': '''
#                 CREATE TABLE IF NOT EXISTS work_type (
#                     id_work_type INTEGER,
#                     work_type TEXT UNIQUE, 
#                     PRIMARY KEY (id_work_type)
#                 )
#             ''',
#             'site': '''
#                 CREATE TABLE IF NOT EXISTS site (
#                     id_site INTEGER,
#                     site TEXT UNIQUE, 
#                     PRIMARY KEY (id_site)
#                 )
#             ''',
#             'to_draw': '''
#                 CREATE TABLE IF NOT EXISTS to_draw (
#                     id_to_draw INTEGER,
#                     to_draw TEXT UNIQUE, 
#                     PRIMARY KEY (id_to_draw)
#                 )
#             ''',
#             'artist': '''
#                 CREATE TABLE IF NOT EXISTS artist (
#                     id_artist INTEGER PRIMARY KEY,
#                     artist TEXT UNIQUE,
#                     see_in_convention BOOLEAN DEFAULT 0,
#                     linktree TEXT,
#                     rating INTEGER
#                 )
#             ''',
#             'convention_name': '''
#                 CREATE TABLE IF NOT EXISTS convention_name (
#                     id_convention_name INTEGER PRIMARY KEY,
#                     convention_name TEXT UNIQUE
#                 )
#             ''',
#             'convention': '''
#                 CREATE TABLE IF NOT EXISTS convention (
#                     id_convention INTEGER PRIMARY KEY,
#                     id_convention_name INTEGER DEFAULT 1,
#                     date TEXT,
#                     website TEXT,
#                     FOREIGN KEY(id_convention_name) REFERENCES convention_name(id_convention_name)
#                 )
#             ''',
#             'work': '''
#                 CREATE TABLE IF NOT EXISTS work (
#                     id_work INTEGER PRIMARY KEY,
#                     id_artist INTEGER DEFAULT 1,
#                     id_convention INTEGER DEFAULT 1,
#                     id_work_type INTEGER DEFAULT 1,
#                     id_PG INTEGER DEFAULT 1,
#                     rating INTEGER,
#                     work TEXT UNIQUE,
#                     website TEXT,
#                     FOREIGN KEY(id_artist) REFERENCES artist(id_artist),
#                     FOREIGN KEY(id_convention) REFERENCES convention(id_convention),
#                     FOREIGN KEY(id_work_type) REFERENCES work_type(id_work_type),
#                     FOREIGN KEY(id_PG) REFERENCES PG(id_PG)
#                 )
#             ''',
#             'artist__convention': '''
#                 CREATE TABLE IF NOT EXISTS artist__convention (
#                     id_artist INTEGER,
#                     id_convention INTEGER,
#                     PRIMARY KEY (id_artist, id_convention),
#                     FOREIGN KEY (id_artist) REFERENCES artist(id_artist),
#                     FOREIGN KEY (id_convention) REFERENCES convention(id_convention)
#                 )
#             ''',
#             'work__ambiance': '''
#                 CREATE TABLE IF NOT EXISTS work__ambiance (
#                     id_work INTEGER,
#                     id_ambiance INTEGER,
#                     PRIMARY KEY (id_work, id_ambiance),
#                     FOREIGN KEY (id_work) REFERENCES work(id_work),
#                     FOREIGN KEY (id_ambiance) REFERENCES ambiance(id_ambiance)
#                 )
#             ''',
#             'work__aesthetic': '''
#                 CREATE TABLE IF NOT EXISTS work__aesthetic (
#                     id_work INTEGER,
#                     id_aesthetic INTEGER,
#                     PRIMARY KEY (id_work, id_aesthetic),
#                     FOREIGN KEY (id_work) REFERENCES work(id_work),
#                     FOREIGN KEY (id_aesthetic) REFERENCES aesthetic(id_aesthetic)
#                 )
#             ''',
#             'work__subject': '''
#                 CREATE TABLE IF NOT EXISTS work__subject (
#                     id_work INTEGER,
#                     id_subject INTEGER,
#                     PRIMARY KEY (id_work, id_subject),
#                     FOREIGN KEY (id_work) REFERENCES work(id_work),
#                     FOREIGN KEY (id_subject) REFERENCES subject(id_subject)
#                 )
#             ''',
#             'work__scene': '''
#                 CREATE TABLE IF NOT EXISTS work__scene (
#                     id_work INTEGER,
#                     id_scene INTEGER,
#                     PRIMARY KEY (id_work, id_scene),
#                     FOREIGN KEY (id_work) REFERENCES work(id_work),
#                     FOREIGN KEY (id_scene) REFERENCES scene(id_scene)
#                 )
#             ''',
#             'work__technique': '''
#                 CREATE TABLE IF NOT EXISTS work__technique (
#                     id_work INTEGER,
#                     id_technique INTEGER,
#                     PRIMARY KEY (id_work, id_technique),
#                     FOREIGN KEY (id_work) REFERENCES work(id_work),
#                     FOREIGN KEY (id_technique) REFERENCES technique(id_technique)
#                 )
#             ''',
#             'work__fanart': '''
#                 CREATE TABLE IF NOT EXISTS work__fanart (
#                     id_work INTEGER,
#                     id_fanart INTEGER,
#                     PRIMARY KEY (id_work, id_fanart),
#                     FOREIGN KEY (id_work) REFERENCES work(id_work),
#                     FOREIGN KEY (id_fanart) REFERENCES fanart(id_fanart)
#                 )
#             ''',
#             'work__tag': '''
#                 CREATE TABLE IF NOT EXISTS work__tag (
#                     id_work INTEGER,
#                     id_tag INTEGER,
#                     PRIMARY KEY (id_work, id_tag),
#                     FOREIGN KEY (id_work) REFERENCES work(id_work),
#                     FOREIGN KEY (id_tag) REFERENCES tag(id_tag)
#                 )
#             ''',
#             'artist__site': '''
#                 CREATE TABLE IF NOT EXISTS artist__site (
#                     id_artist INTEGER,
#                     id_site INTEGER,
#                     website TEXT,
#                     importance INTEGER,
#                     PRIMARY KEY (id_artist, id_site),
#                     FOREIGN KEY (id_artist) REFERENCES artist(id_artist),
#                     FOREIGN KEY (id_site) REFERENCES site(id_site)
#                 )
#             ''',
#             'work__to_draw': '''
#                 CREATE TABLE IF NOT EXISTS work__to_draw (
#                     id_work INTEGER,
#                     id_to_draw INTEGER,
#                     PRIMARY KEY (id_work, id_to_draw),
#                     FOREIGN KEY (id_work) REFERENCES artist(id_work),
#                     FOREIGN KEY (id_to_draw) REFERENCES to_draw(id_to_draw)
#                 )
#             ''',
#             }
#         for table_name, create_statement in tables.items():
#             self.cursor.execute(create_statement)
        
#         self.conn.commit()

#     def get_column_positions(self):
#         """Creates a dictionary that returns the position of columns for each table."""
#         schema = {}
#         types = {}
#         conditions = {}
#         tables = self.helper.get_table_names()

#         for table in tables:
#             self.cursor.execute(f"PRAGMA table_info({table})")
#             columns_info = self.cursor.fetchall()
#             schema[table] = {col[1]: col[0] for col in columns_info}
#             types[table] = {col[1]: col[2] for col in columns_info}
#             conditions[table] = {col[1]: "" for col in columns_info}

#         conditions["work"]["rating"] = "(1-6)"
#         conditions["work"]["rating_to_draw"] = "(1-3)"
#         conditions["artist"]["artist"] = "(!)"
#         conditions["convention_name"]["convention_name"] = "(!)"
#         conditions["ambiance"]["ambiance"] = "(!)"
#         conditions["aesthetic"]["aesthetic"] = "(!)"
#         conditions["subject"]["subject"] = "(!)"
#         conditions["scene"]["scene"] = "(!)"
#         conditions["tag"]["tag"] = "(!)"
#         conditions["PG"]["PG"] = "(!)"
#         conditions["size"]["size"] = "(!)"
#         conditions["site"]["site"] = "(!)"
#         conditions["to_draw"]["to_draw"] = "(!)"
#         conditions["fanart"]["fanart"] = "(!)"
#         conditions["other_use"]["other_use"] = "(!)"
#         conditions["production"]["production"] = "(!)"
#         conditions["work"]["work"] = "(path)"
#         for i in range (2,14):
#             conditions["work"][f"work{i}"] = "(path)"
#         conditions["work"]["website"] = "(url)"
#         conditions["convention"]["website"] = "(url)"
#         conditions["artist__site"]["website"] = "(url)"
#         conditions["artist"]["linktree"] = "(url)"
#         conditions["artist"]["to_buy"] = "(url)"
#         conditions["convention"]["date"] = "(YYYY-MM-DD)"
#         return [schema, conditions, types]

#     def import_values(self):         
#         L_to_draw = ['No', 'Chara Design', "Simple", "Exercise", "FOV", "Complete"]
#         dictio = {'to_draw' : L_to_draw}
#         self.helper.loop_insert (self.db_path, 'to_draw', dictio)
        
#         # ambiance
#         L_ambiance = ['Joyful', 'Dreamlike', 'Soothing', 'Mysterious', 'Melancholy', 'Sadness', 'Dark', 'Horror/Creepy', 'Chaotic', 'Badass', 'Violent']
#         dictio = {'ambiance' : L_ambiance}
#         self.helper.loop_insert(self.db_path, 'ambiance', dictio)

#         # aesthetic
#         L_aesthetic = ['Lineart', 'Bicolore', 'Monochrome', 'Cell Shading', 'Anime', 'Grunge']
#         dictio = {'aesthetic' : L_aesthetic}
#         self.helper.loop_insert(self.db_path, 'aesthetic', dictio)

#         # subject
#         L_subject = ['Portrait', 'Female Character', 'Male Character', 'Character', 'Animals', 'Flora', 'Natural landscape', 'Urban landscape', 'Building', 'Cosmic']
#         dictio = {'subject' : L_subject}
#         self.helper.loop_insert(self.db_path, 'subject', dictio)

#         # scene
#         L_scene = ['Portrait', 'Daily life', 'Action scene', 'Ritual/Ceremony']
#         dictio = {'scene' : L_scene}
#         self.helper.loop_insert(self.db_path, 'scene', dictio)

#         # technique
#         L_technique = ['Digital', 'Watercolor', 'Sketch', 'Ink' 'Engraving', 'Pastel', 'Pencil', 'Painting', 'Marker']
#         dictio = {'technique' : L_technique}
#         self.helper.loop_insert(self.db_path, 'technique', dictio)

#         # tag
#         L_tag = ['Cyberpunk', 'Steampunk', 'Fantasy', 'Science-fiction', 'Post-apocalyptic', 'Dystopia', 'Western']
#         dictio = {'tag' : L_tag}
#         self.helper.loop_insert(self.db_path, 'tag', dictio)
        
#         # work_type
#         L_work_type = ['Artbook', 'BD', 'Illustration', 'Photography']
#         dictio = {'work_type' : L_work_type}
#         self.helper.loop_insert (self.db_path, 'work_type', dictio)
        
#         # fanart
#         L_fanart = ['No', 'Arcane', 'Jinx', 'Chainsaw Man', 'Makima']
#         dictio = {'fanart' : L_fanart}
#         self.helper.loop_insert (self.db_path, 'fanart', dictio)
        
#         tables = {"Artiste": "artist", "Artiste - Convention": "artist__convention", "Artiste - Site": "artist__site", 
#                   "Convention": "convention", "Nom Convention": "convention_name", "Oeuvre": "work", "PG": "PG", "Site": "site"}
#         fields = {"Artiste": {"Id Artiste": "id_artist", "Artiste": "artist"},
#                   "Artiste - Convention": {"Id Artiste": "id_artist", "Id Convention": "id_convention"},
#                   "Artiste - Site": {"Id Artiste": "id_artist", "Id Site": "id_site", "Lien": "website", "Importance": "importance"}, 
#                   "Convention": {"Id Convention": "id_convention", "Date": "date", "Id Nom Convention": "id_convention_name"}, 
#                   "Nom Convention": {"Id Nom Convention": "id_convention_name", "Nom": "convention_name"}, 
#                   "Oeuvre": {"Id Oeuvre": "id_work", "Image": "work", "Lien": "website", "Note": "rating", "Id Pg": "id_PG", "Id Artiste": "id_artist", "Id Convention": "id_convention"}, 
#                   "PG": {"Id Pg": "id_PG", "PG": "PG"}, 
#                   "Site": {"Id Site": "id_site", "Nom": "site"},}
#         blank_id = {"Artiste" : {"Id Artiste" : 76}, "PG" : {"Id Pg" : 4},
#                     "Nom Convention" : {"Id Nom Convention" : 7}}
#         blank_value = {"Artiste" : "artist", "PG" : "PG", 
#                     "Nom Convention" : "convention_name"}
#         export = export_from_access(database_path = os.path.join(current_directory, "Access", "Artistes.accdb"))
        
        
#         value2 = "blaaaaaaaaaaaank to delete"
#         blank_id_bool = False
#         for table_name_access, table_name_db in tables.items():
#             fields_of_table_access_to_db = fields[table_name_access]
#             for row in export[table_name_access]:
#                 d = {}
#                 for field_access, value in row.items():
#                     if field_access in fields_of_table_access_to_db:
#                         db_field = fields_of_table_access_to_db[field_access]
#                         if field_access == "Convention":
#                             value = 1 if value else 2
#                         if field_access == "Lien" and value is not None:
#                             value = value.replace("#", "")
#                         if "Id" in field_access : value += 1
#                         if blank_id_bool == True:
#                             if blank_value[table_name_access] == db_field : 
#                                 value = value2
#                                 blank_id_bool = False
#                         if field_access != "Image":
#                             d[db_field] = value 
#                         if table_name_access in blank_id.keys():
#                             if field_access in blank_id[table_name_access].keys():
#                                 if blank_id[table_name_access][field_access] == value-1:
#                                     blank_id_bool = True
                
#                 if d:  # Only proceed if we have data to insert
#                     placeholders = ', '.join(['?' for _ in d])
#                     columns = ', '.join(d.keys())
#                     sql = f"INSERT OR REPLACE INTO {table_name_db} ({columns}) VALUES ({placeholders})"
#                     try:
#                         self.conn.execute(sql, tuple(d.values()))
#                         self.conn.commit()
#                         # print(sql, tuple(d.values()))
#                     except Exception as e:
#                         self.conn.rollback()
#                         print(f"Error inserting into {table_name_db}: {e}")
#                         print(f"Problematic data: {d}")


#     def import_values_from_jbdownloader_instagram(self):
#         def table_name_to_name(table_name):
#             name = table_name.replace("_"," ")
#             name = name.split(" ")
#             for index, caracter in enumerate(name):
#                 if caracter!="":
#                     break
#             return (" ".join(name[index:])).title()
#         matplotlib.use('Agg')  # Set non-interactive backend
        
#         # Path to artwork folder
#         artwork_path = os.path.join(current_directory, 'Image', 'Instagram', 'Mysteriousgentlemann')
        
#         # Create database handler
#         db_handler = DatabaseHandler(self.db_path)
        
#         # Process files
#         for index, filename in enumerate(os.listdir(artwork_path)):
#             if index < 100000:
#                 print(f"Processing file {index}: {filename}")
                
#                 if filename.endswith('.txt'):
#                     continue
                    
#                 # Process each file in a new database connection
#                 with db_handler.get_connection() as conn:
#                     cursor = conn.cursor()
                    
#                     try:
#                         # Split filename
#                         artist_name, shortcode, date, number, site = filename.split('---')
#                         artist_name_to_name = table_name_to_name(artist_name)
#                         instagram_profile = f"https://www.instagram.com/{artist_name}/"
#                         instagram_profile_no_slash = instagram_profile[:-1]
#                         # Check if artist exists
#                         cursor.execute("""
#                                        SELECT artist.id_artist 
#                                        FROM artist 
#                                        JOIN artist__site ON artist.id_artist = artist__site.id_artist 
#                                        WHERE artist__site.website IN (?, ?)
#                                        GROUP BY artist.id_artist""", (instagram_profile_no_slash, instagram_profile))
                        
#                         artist_result = cursor.fetchone()
                        
#                         if artist_result is None:
#                             # Create new artist
#                             cursor.execute("""
#                                 INSERT OR IGNORE INTO artist (artist, see_in_convention, linktree, rating, id_production)
#                                 VALUES (?, NULL, NULL, NULL, 2)
#                             """, (artist_name_to_name,))
#                             artist_id = cursor.lastrowid
#                             cursor.execute("""
#                                 INSERT OR IGNORE INTO artist__site (id_artist, id_site, website, importance)
#                                 VALUES (?, 2, ?, NULL)
#                             """, (artist_id, instagram_profile))
#                         else:
#                             artist_id = artist_result[0]
                        
#                         # Full file path and Instagram URL
#                         full_file_path = os.path.join(artwork_path, filename)
#                         relative_path = os.path.relpath(full_file_path, current_directory)
#                         instagram_url = f"https://www.instagram.com/p/{shortcode}"
                        
#                         cursor.execute("SELECT id_work FROM work WHERE website = ?", (instagram_url,))
#                         id_work = cursor.fetchone()
#                         if id_work: 
#                             id_work = id_work[0]
#                             for i in range (2,14):
#                                 cursor.execute(f"SELECT work{i} FROM work WHERE website = ?", (instagram_url,))
#                                 work_i = cursor.fetchone()
#                                 work_i = work_i[0]
#                                 if work_i is None or work_i=="" : 
#                                     work_table = Table(os.path.join(current_directory, "work.db"), "work")
#                                     work_table.update({f"work{i}": relative_path}, {f"id_work": id_work})
#                                     break
                            
#                         else : 
#                             # Insert work
#                             cursor.execute(f"""
#                                 INSERT INTO work 
#                                 (id_artist, id_convention, id_work_type, id_PG, id_size, id_other_use, rating, work, website)
#                                 VALUES (?, 1, 4, 1, 1, 1, NULL, ?, ?)
#                             """, (artist_id, relative_path, instagram_url))
                        
#                         # Commit each file individually
#                         conn.commit()
#                         print(f"Successfully processed file {index}")
                        
#                     except ValueError as e:
#                         print(f"Error processing file {filename}: {str(e)}")
#                         continue
#                     except sqlite3.Error as e:
#                         print(f"Database error processing file {filename}: {str(e)}")
#                         continue
#                     except Exception as e:
#                         print(f"Unexpected error processing file {filename}: {str(e)}")
#                         continue


        table = Table(path, table_name)
        for index in range (len(dictio[list(dictio.keys())[0]])):
            dict_to_insert={}
            for key in dictio.keys(): 
                dict_to_insert[key] = dictio[key][index]
            table.insert(dict_to_insert)