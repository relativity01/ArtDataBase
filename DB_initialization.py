import sqlite3
import os
import sys
from pathlib import Path
from typing import List, Dict
from natsort import natsorted
import time 
current_directory = Path(__file__).parent.resolve()
utils_directory = current_directory / "Utils"
sys.path.extend([str(utils_directory), str(current_directory)])

from DB_utils import Table
from Access import export_from_access

class DB_initialization:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        
        self.helper = helper(db_path)
        class_ = artist(db_path, self.helper)
        class_.create_tables()
        db_name = db_path.split(".")[0]
        table = Table (db_path, db_name)
        if not table.value_exists(): 
            self.helper.create_blank_values()
            class_.import_values()
        self.get_column_positions = class_.get_column_positions()
        

class movie:
    def __init__(self, db_path: str, helper):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper
        
    def create_tables(self):# DEFAULT 'unknown_artist'
        tables = {
            'press': '''
                CREATE TABLE IF NOT EXISTS press (
                    id_press INTEGER PRIMARY KEY,
                    press TEXT UNIQUE,
                    public_rating INTEGER,
                    rating_description TEXT,
                    max_rating INTEGER
                )
            ''',
            'genre': '''
                CREATE TABLE IF NOT EXISTS genre (
                    id_genre INTEGER PRIMARY KEY,
                    genre TEXT UNIQUE
                )
            ''',
            'watched_date': '''
                CREATE TABLE IF NOT EXISTS watched_date (
                    id_watched_date INTEGER PRIMARY KEY,
                    watched_date INTEGER UNIQUE
                )
            ''',
            'recommendation': '''
                CREATE TABLE IF NOT EXISTS recommendation (
                    id_recommendation INTEGER PRIMARY KEY,
                    recommendation TEXT UNIQUE
                )
            ''',
            'employee': '''
                CREATE TABLE IF NOT EXISTS employee (
                    id_employee INTEGER PRIMARY KEY,
                    employee TEXT UNIQUE
                )
            ''',
            'job': '''
                CREATE TABLE IF NOT EXISTS job (
                    id_job INTEGER PRIMARY KEY,
                    job TEXT UNIQUE
                )
            ''',
            'film': '''
                CREATE TABLE IF NOT EXISTS film (
                    id_film INTEGER PRIMARY KEY,
                    id_watched_date INTEGER DEFAULT 1,
                    film TEXT UNIQUE,
                    work TEXT UNIQUE,
                    release_date TEXT,
                    duration TEXT,
                    to_rewatch BOOLEAN, 
                    with_mom BOOLEAN,
                    cinema BOOLEAN, 
                    description TEXT
                    FOREIGN KEY (id_watched_date) REFERENCES watched_date(id_watched_date),
                )
            ''',
            'film__press': '''
                CREATE TABLE IF NOT EXISTS film_press (
                    id_press INTEGER,
                    id_film INTEGER,
                    rating INTEGER,
                    PRIMARY KEY (id_press, id_film),
                    FOREIGN KEY (id_press) REFERENCES press(id_press),
                    FOREIGN KEY (id_film) REFERENCES film(id_film)
                )
            ''',
            'film__genre': '''
                CREATE TABLE IF NOT EXISTS film_genre (
                    id_genre INTEGER,
                    id_film INTEGER,
                    PRIMARY KEY (id_genre, id_film),
                    FOREIGN KEY (id_genre) REFERENCES genre(id_genre),
                    FOREIGN KEY (id_film) REFERENCES film(id_film)
                )
            ''',
            'film__watched_date': '''
                CREATE TABLE IF NOT EXISTS film_watched_date (
                    id_film INTEGER,
                    id_watched_date INTEGER,
                    PRIMARY KEY (id_film, id_watched_date),
                    FOREIGN KEY (id_film) REFERENCES film(id_film),
                    FOREIGN KEY (id_watched_date) REFERENCES watched_date(id_watched_date)
                )
            ''',
            'film__recommendation': '''
                CREATE TABLE IF NOT EXISTS film_recommendation (
                    id_film INTEGER,
                    id_recommendation INTEGER,
                    link TEXT,
                    time TEXT,
                    PRIMARY KEY (id_film, id_recommendation),
                    FOREIGN KEY (id_film) REFERENCES film(id_film),
                    FOREIGN KEY (id_recommendation) REFERENCES recommendation(id_recommendation)
                )
            ''',
            'film__employee__job': '''
                CREATE TABLE IF NOT EXISTS film_employee_job (
                    id_job INTEGER,
                    id_film INTEGER DEFAULT 1,
                    id_employee INTEGER DEFAULT 1,
                    PRIMARY KEY (id_job, id_film, id_employee),
                    FOREIGN KEY (id_job) REFERENCES job(id_job),
                    FOREIGN KEY (id_film) REFERENCES film(id_film),
                    FOREIGN KEY (id_employee) REFERENCES employee(id_employee)
                )
            '''
        }
        for table_name, create_statement in tables.items():
            self.cursor.execute(create_statement)
        
        self.conn.commit()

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
        # (1-6)      (!)      (url)      (YYYY-MM-DD)        (path)       (HH-MM)  
        # conditions["work"]["rating"] = "(1-6)"
        conditions["press"]["press"] = "(!)"
        conditions["genre"]["genre"] = "(!)"
        conditions["watched_date"]["watched_date"] = "(!)"
        conditions["recommandation"]["recommandation"] = "(!)"
        conditions["employee"]["employee"] = "(!)"
        conditions["job"]["job"] = "(!)"
        conditions["film"]["film"] = "(!)"
        conditions["work"]["work"] = "(!)"
        conditions["work"]["work"] = "(path)"
        conditions["watched_date"]["watched_date"] = "(YYYY-MM)"
        
        return [schema, conditions, types]

    def import_values(self): 
        L_see_in_convention = ['True', 'False']
        dictio = {'see_in_convention' : L_see_in_convention}
        self.helper.loop_insert(self.db_path, 'see_in_convention', dictio)
        
        L_to_draw = ['No', 'Chara Design', "Simple", "Exercise", "FOV", "Various"]
        dictio = {'to_draw' : L_to_draw}
        self.helper.loop_insert (self.db_path, 'to_draw', dictio)
        
        tables = {"Artiste": "artist", "Artiste - Convention": "artist__convention", "Artiste - Site": "artist__site", "Artiste - Style Artiste": "artist__style", 
                  "Convention": "convention", "Nom Convention": "convention_name", "Oeuvre": "work", "PG": "PG", "Site": "site", "Style Oeuvre": "style"}
        fields = {"Artiste": {"Id Artiste": "id_artist", "Artiste": "artist"},
                  "Artiste - Convention": {"Id Artiste": "id_artist", "Id Convention": "id_convention"},
                  "Artiste - Site": {"Id Artiste": "id_artist", "Id Site": "id_site"}, 
                  "Artiste - Style Artiste": {"Id Artiste": "id_artist", "Id Style Artiste": "id_style"}, 
                  "Convention": {"Id Convention": "id_convention", "Date": "date", "Id Nom Convention": "id_convention_name"}, 
                  "Nom Convention": {"Id Nom Convention": "id_convention_name", "Nom": "convention_name"}, 
                  "Oeuvre": {"Id Oeuvre": "id_work", "Image": "work", "Lien": "website", "Note": "rating", "Id Pg": "id_PG", "Id Style Oeuvre": "id_style", "Id Artiste": "id_artist", "Id Convention": "id_convention"}, 
                  "PG": {"Id Pg": "id_PG", "PG": "PG"}, 
                  "Site": {"Id Site": "id_site", "Nom": "site"}, 
                  "Style Oeuvre": {"Id Style Oeuvre": "id_style", "Style Oeuvre": "style"}}
        blank_id = {"Artiste" : {"Id Artiste" : 76}, "PG" : {"Id Pg" : 4}, "Style Oeuvre" : {"Id Style Oeuvre" : 6},
                    "Nom Convention" : {"Id Nom Convention" : 7}}
        blank_value = {"Artiste" : "artist", "PG" : "PG", "Style Oeuvre" : "style",
                    "Nom Convention" : "convention_name"}
        export = export_from_access(database_path = os.path.join(current_directory, "Access", "Artistes.accdb"))
        
        value2 = "blaaaaaaaaaaaank to delete"
        blank_id_bool = False
        for table_name_access, table_name_db in tables.items():
            fields_of_table_access_to_db = fields[table_name_access]
            for row in export[table_name_access]:
                d = {}
                for field_access, value in row.items():
                    if field_access in fields_of_table_access_to_db:
                        db_field = fields_of_table_access_to_db[field_access]
                        if field_access == "Convention":
                            value = 1 if value else 2
                        if "Id" in field_access : value += 1
                        if blank_id_bool == True:
                            if blank_value[table_name_access] == db_field : 
                                value = value2
                                blank_id_bool = False
                        if field_access != "Image":
                            d[db_field] = value 
                        if table_name_access in blank_id.keys():
                            if field_access in blank_id[table_name_access].keys():
                                if blank_id[table_name_access][field_access] == value-1:
                                    blank_id_bool = True
                
                if d:  # Only proceed if we have data to insert
                    placeholders = ', '.join(['?' for _ in d])
                    columns = ', '.join(d.keys())
                    sql = f"INSERT OR REPLACE INTO {table_name_db} ({columns}) VALUES ({placeholders})"
                    try:
                        self.conn.execute(sql, tuple(d.values()))
                        self.conn.commit()
                        # print(sql, tuple(d.values()))
                    except Exception as e:
                        self.conn.rollback()
                        print(f"Error inserting into {table_name_db}: {e}")
                        print(f"Problematic data: {d}")


class artist:
    def __init__(self, db_path: str, helper):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper
        
    def create_tables(self):
        tables = {  
            'artist': '''
                CREATE TABLE IF NOT EXISTS artist (
                    id_artist INTEGER PRIMARY KEY,
                    artist TEXT UNIQUE,
                    see_in_convention BOOLEAN DEFAULT 0,
                    linktree TEXT UNIQUE,
                    rating INTEGER
                )
            ''',
            'work': '''
                CREATE TABLE IF NOT EXISTS work (
                    id_work INTEGER PRIMARY KEY,
                    id_artist INTEGER DEFAULT 1,
                    id_PG INTEGER DEFAULT 1,
                    id_work_type INTEGER DEFAULT 1,
                    id_style INTEGER DEFAULT 1,
                    id_genre INTEGER DEFAULT 1,
                    id_convention INTEGER DEFAULT 1,
                    rating INTEGER,
                    work TEXT UNIQUE,
                    website TEXT,
                    FOREIGN KEY(id_artist) REFERENCES artist(id_artist)
                    FOREIGN KEY(id_convention) REFERENCES convention(id_convention)
                    FOREIGN KEY(id_work_type) REFERENCES work_type(id_work_type)
                    FOREIGN KEY(id_PG) REFERENCES PG(id_PG)
                    FOREIGN KEY(id_style) REFERENCES style(id_style)
                    FOREIGN KEY(id_genre) REFERENCES genre(id_genre)
                )
            ''',
            'convention': '''
                CREATE TABLE IF NOT EXISTS convention (
                    id_convention INTEGER PRIMARY KEY,
                    id_convention_name INTEGER DEFAULT 1,
                    date TEXT,
                    website TEXT,
                    FOREIGN KEY(id_convention_name) REFERENCES convention_name(id_convention_name)
                )
            ''',
            'convention_name': '''
                CREATE TABLE IF NOT EXISTS convention_name (
                    id_convention_name INTEGER PRIMARY KEY,
                    convention_name TEXT UNIQUE
                )
            ''',
            'artist__convention': '''
                CREATE TABLE IF NOT EXISTS artist__convention (
                    id_artist INTEGER,
                    id_convention INTEGER,
                    PRIMARY KEY (id_artist, id_convention),
                    FOREIGN KEY (id_artist) REFERENCES artist(id_artist),
                    FOREIGN KEY (id_convention) REFERENCES convention(id_convention)
                )
            ''',
            'artist__style': '''
                CREATE TABLE IF NOT EXISTS artist__style (
                    id_artist INTEGER,
                    id_style INTEGER,
                    PRIMARY KEY (id_artist, id_style),
                    FOREIGN KEY (id_artist) REFERENCES artist(id_artist),
                    FOREIGN KEY (id_style) REFERENCES style(id_style)
                )
            ''',
            'artist__site': '''
                CREATE TABLE IF NOT EXISTS artist__site (
                    id_artist INTEGER,
                    id_site INTEGER,
                    website TEXT,
                    importance INTEGER,
                    PRIMARY KEY (id_artist, id_site),
                    FOREIGN KEY (id_artist) REFERENCES artist(id_artist),
                    FOREIGN KEY (id_site) REFERENCES site(id_site)
                )
            ''',
            'work__to_draw': '''
                CREATE TABLE IF NOT EXISTS work__to_draw (
                    id_work INTEGER,
                    id_to_draw INTEGER,
                    PRIMARY KEY (id_work, id_to_draw),
                    FOREIGN KEY (id_work) REFERENCES artist(id_work),
                    FOREIGN KEY (id_to_draw) REFERENCES to_draw(id_to_draw)
                )
            ''',
            'style': '''
                CREATE TABLE IF NOT EXISTS style (
                    id_style INTEGER,
                    style TEXT UNIQUE, 
                    PRIMARY KEY (id_style)
                )
            ''',
            'genre': '''
                CREATE TABLE IF NOT EXISTS genre (
                    id_genre INTEGER,
                    genre TEXT UNIQUE, 
                    PRIMARY KEY (id_genre)
                )
            ''',
            'PG': '''
                CREATE TABLE IF NOT EXISTS PG (
                    id_PG INTEGER,
                    PG TEXT UNIQUE, 
                    PRIMARY KEY (id_PG)
                )
            ''',
            'work_type': '''
                CREATE TABLE IF NOT EXISTS work_type (
                    id_work_type INTEGER,
                    work_type TEXT UNIQUE, 
                    PRIMARY KEY (id_work_type)
                )
            ''',
            'site': '''
                CREATE TABLE IF NOT EXISTS site (
                    id_site INTEGER,
                    site TEXT UNIQUE, 
                    PRIMARY KEY (id_site)
                )
            ''',
            'to_draw': '''
                CREATE TABLE IF NOT EXISTS to_draw (
                    id_to_draw INTEGER,
                    to_draw TEXT UNIQUE, 
                    PRIMARY KEY (id_to_draw)
                )
            ''',
            }
        for table_name, create_statement in tables.items():
            self.cursor.execute(create_statement)
        
        self.conn.commit()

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
        conditions["artist"]["artist"] = "(!)"
        conditions["artist"]["linktree"] = "(!)"
        conditions["convention_name"]["convention_name"] = "(!)"
        conditions["genre"]["genre"] = "(!)"
        conditions["style"]["style"] = "(!)"
        conditions["PG"]["PG"] = "(!)"
        conditions["site"]["site"] = "(!)"
        conditions["to_draw"]["to_draw"] = "(!)"
        conditions["work"]["work"] = "(path)"
        conditions["work"]["website"] = "(url)"
        conditions["convention"]["website"] = "(url)"
        conditions["artist__site"]["website"] = "(url)"
        conditions["artist"]["linktree"] = "(url)"
        conditions["convention"]["date"] = "(YYYY-MM-DD)"
        
        return [schema, conditions, types]

    def import_values(self):         
        L_to_draw = ['No', 'Chara Design', "Simple", "Exercise", "FOV", "Various"]
        dictio = {'to_draw' : L_to_draw}
        self.helper.loop_insert (self.db_path, 'to_draw', dictio)
        
        # genre
        L_genre = ['Cyberpunk', 'Portrait', 'Fantasie', 'Paysage']
        dictio = {'genre' : L_genre}
        self.helper.loop_insert (self.db_path, 'genre', dictio)
        
        # work_type
        L_work_type = ['Illustrat', 'Artbook', 'BD']
        dictio = {'work_type' : L_work_type}
        self.helper.loop_insert (self.db_path, 'work_type', dictio)
        
        # style
        L_style = ['Lineart', 'Photorealisme', 'Chibi', 'Cell Shading', 'Grunge', 'Sketch', 'Minimaliste', 'Retro 80s', 'Art Deco', 'Pixel Art', 'Psychedelique', 'Digital Painting', 'Anime']
        dictio = {'style' : L_style}
        self.helper.loop_insert (self.db_path, 'style', dictio)
        
        # PG
        L_PG = ['SFW', 'NSFW', 'VNSFW']
        dictio = {'PG' : L_PG}
        
        tables = {"Artiste": "artist", "Artiste - Convention": "artist__convention", "Artiste - Site": "artist__site", "Artiste - Style Artiste": "artist__style", 
                  "Convention": "convention", "Nom Convention": "convention_name", "Oeuvre": "work", "PG": "PG", "Site": "site", "Style Oeuvre": "style"}
        fields = {"Artiste": {"Id Artiste": "id_artist", "Artiste": "artist"},
                  "Artiste - Convention": {"Id Artiste": "id_artist", "Id Convention": "id_convention"},
                  "Artiste - Site": {"Id Artiste": "id_artist", "Id Site": "id_site", "Lien": "website", "Importance": "importance"}, 
                  "Artiste - Style Artiste": {"Id Artiste": "id_artist", "Id Style Artiste": "id_style"}, 
                  "Convention": {"Id Convention": "id_convention", "Date": "date", "Id Nom Convention": "id_convention_name"}, 
                  "Nom Convention": {"Id Nom Convention": "id_convention_name", "Nom": "convention_name"}, 
                  "Oeuvre": {"Id Oeuvre": "id_work", "Image": "work", "Lien": "website", "Note": "rating", "Id Pg": "id_PG", "Id Style Oeuvre": "id_style", "Id Artiste": "id_artist", "Id Convention": "id_convention"}, 
                  "PG": {"Id Pg": "id_PG", "PG": "PG"}, 
                  "Site": {"Id Site": "id_site", "Nom": "site"}, 
                  "Style Oeuvre": {"Id Style Oeuvre": "id_style", "Style Oeuvre": "style"}}
        blank_id = {"Artiste" : {"Id Artiste" : 76}, "PG" : {"Id Pg" : 4}, "Style Oeuvre" : {"Id Style Oeuvre" : 6},
                    "Nom Convention" : {"Id Nom Convention" : 7}}
        blank_value = {"Artiste" : "artist", "PG" : "PG", "Style Oeuvre" : "style",
                    "Nom Convention" : "convention_name"}
        export = export_from_access(database_path = os.path.join(current_directory, "Access", "Artistes.accdb"))
        
        
        value2 = "blaaaaaaaaaaaank to delete"
        blank_id_bool = False
        for table_name_access, table_name_db in tables.items():
            fields_of_table_access_to_db = fields[table_name_access]
            for row in export[table_name_access]:
                d = {}
                for field_access, value in row.items():
                    if field_access in fields_of_table_access_to_db:
                        db_field = fields_of_table_access_to_db[field_access]
                        if field_access == "Convention":
                            value = 1 if value else 2
                        if field_access == "Lien" and value is not None:
                            value = value.replace("#", "")
                        if "Id" in field_access : value += 1
                        if blank_id_bool == True:
                            if blank_value[table_name_access] == db_field : 
                                value = value2
                                blank_id_bool = False
                        if field_access != "Image":
                            d[db_field] = value 
                        if table_name_access in blank_id.keys():
                            if field_access in blank_id[table_name_access].keys():
                                if blank_id[table_name_access][field_access] == value-1:
                                    blank_id_bool = True
                
                if d:  # Only proceed if we have data to insert
                    placeholders = ', '.join(['?' for _ in d])
                    columns = ', '.join(d.keys())
                    sql = f"INSERT OR REPLACE INTO {table_name_db} ({columns}) VALUES ({placeholders})"
                    try:
                        self.conn.execute(sql, tuple(d.values()))
                        self.conn.commit()
                        # print(sql, tuple(d.values()))
                    except Exception as e:
                        self.conn.rollback()
                        print(f"Error inserting into {table_name_db}: {e}")
                        print(f"Problematic data: {d}")

    def create_values(self):
        path=self.db_path

        # true_false
        L_see_in_convention = ['True', 'False']
        dictio = {'see_in_convention' : L_see_in_convention}
        self.helper.loop_insert (path, 'see_in_convention', dictio)
        
        # to_draw
        L_to_draw = ['No', 'Chara Design', "Simple", "Exercise", "FOV", "Various"]
        dictio = {'to_draw' : L_to_draw}
        self.helper.loop_insert (path, 'to_draw', dictio)

        # artist
        L_artist = ['Alan Smithee', 'Judas Booth', 'John Smith', 'Kenneth Brannah']
        dictio = {'artist' : L_artist}
        self.helper.loop_insert (path, 'artist', dictio)

        # convention_name
        L_convention_name = ['', 'Harajuku', 'Japan Expo', 'Salon Fantastique', 'Jonetsu', 'Y-con', 'Le Raincy']
        dictio = {'convention_name' : L_convention_name}
        self.helper.loop_insert (path, 'convention_name', dictio)
        
        # genre
        L_genre = ['', 'Cyberpunk', 'Portrait', 'Fantasie', 'Paysage']
        dictio = {'genre' : L_genre}
        self.helper.loop_insert (path, 'genre', dictio)
        
        # work_type
        L_work_type = ['', 'Illustrat', 'Artbook', 'BD']
        dictio = {'work_type' : L_work_type}
        self.helper.loop_insert (path, 'work_type', dictio)
        
        # style
        L_style = ['', 'Lineart', 'Photorealisme', 'Chibi', 'Cell Shading', 'Grunge', 'Sketch', 'Minimaliste', 'Retro 80s', 'Art Deco', 'Pixel Art', 'Psychedelique', 'Digital Painting', 'Anime']
        dictio = {'style' : L_style}
        self.helper.loop_insert (path, 'style', dictio)
        
        # PG
        L_PG = ['', 'SFW', 'NSFW', 'VNSFW']
        dictio = {'PG' : L_PG}
        self.helper.loop_insert (path, 'PG', dictio)
        
        # Site
        L_site = ['', 'Perso', 'Insta', 'X', 'Etchy', 'Kofee']
        dictio = {'Site' : L_site}
        self.helper.loop_insert (path, 'site', dictio)
        
        # convention
        len_convention = len(L_convention_name)
        artist__convention = Table(self.db_path, 'convention')
        for index in range(len_convention):
            artist__convention.insert({
                'id_convention_name': (index % len(L_convention_name)) + 1, 
                'website': f'https://www.google.fr/search?q=sql+weblink+python&sca_esv=21b94de909c39182&sca_upv=1&sxsrf=ADLYWIL19Qg3xe5tmfubGt99Jn3MwmFSnQ%3A1727363839494&ei=_3r1ZtfvHYmQkdUPrZiXyQM&ved=0ahUKEwiX67Pg8-CIAxUJSKQEHS3MJTkQ4dUDCBA&uact=5&oq=sql+weblink+python&gs_lp=Egxnd3Mtd2l6LXNlcnAiEnNxbCB3ZWJsaW5rIHB5dGhvbjIIEAAYgAQYogQyCBAAGIAEGKIEMggQABiABBiiBDIIEAAYgAQYogRI-SRQwgJY7CJwAngBkAECmAGdCKAB0x-qAQswLjQuNS0xLjIuMbgBA8gBAPgBAZgCCKAC3BLCAgoQABiwAxjWBBhHwgIGEAAYFhgewgIIEAAYFhgeGA_CAgcQIxiwAhgnwgIHECEYoAEYCpgDAIgGAZAGCJIHCTIuNC41LTEuMaAH6hs&sclient=gws-wiz-serp',
                'date': f'2024-08-{index}'
            })
            
        # artist_convention
        len_artist_convention = 9
        artist__convention = Table(self.db_path, 'artist__convention')
        for index in range(len_artist_convention):
            artist__convention.insert({
                'id_artist': (index % len(L_artist)) + 1,
                'id_convention': (index % len_convention) + 1
            })
            
        # artist_style
        len_artist_style = 9
        artist__style = Table(self.db_path, 'artist__style')
        for index in range(len_artist_style):
            artist__style.insert({
                'id_artist': (index % len(L_artist)) + 1,
                'id_style': (index % len(L_style)) + 1
            })
            
        # artist_site
        len_artist_site = 9
        artist__site = Table(self.db_path, 'artist__site')
        for index in range(len_artist_site):
            artist__site.insert({
                'id_artist': (index % len(L_artist)) + 1,
                'id_site': (index % len(L_site)) + 1
            })

        # work__to_draw
        work_table = Table(self.db_path, 'work')
        work_directory = Path("work")
        L_work = natsorted(work_directory.glob('*'))
        len_work__to_draw = 12
        work__to_draw = Table(self.db_path, 'work__to_draw')
        for index in range(len_work__to_draw):
            work__to_draw.insert({
                'id_work': (index % len(L_work)) + 1,
                'id_to_draw': (index % len(L_to_draw)) + 1
            })

        # work
        for index, work in enumerate(L_work):
            if str(work).lower().endswith(('.jpg', '.png', '.jpeg', '.gif', '.bmp', '.webp', ".mp4")):
                work_table.insert({
                    'id_artist': (index % len(L_artist)) + 1,
                    'id_convention': (index % len_convention) + 1,
                    'id_PG': (index % len(L_PG)) + 1,
                    'id_style': (index % len(L_style)) + 1,
                    'id_genre': (index % len(L_genre)) + 1,
                    'rating': (index % 5) + 1,
                    'work': str(work)
                })
                print(work)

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
                    values.append(None)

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

if __name__ == "__main__":# Utilisation
    db = DB_initialization("artist.db")
    db.create_tables()
    schema, conditions, types = db.get_column_positions()

    print(schema, "\n", conditions, "\n", types)