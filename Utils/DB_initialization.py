import sqlite3
import os
import sys
from pathlib import Path
from typing import List, Dict
from natsort import natsorted
import time 
import matplotlib
import myjdapi
from decimal import Decimal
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

                # Meilleurs Passages, Liens Meilleurs Passages
                # Release date <1900 >2025
                # Poster / Image


class DB_initialization:
    def __init__(self, db_name: str, access_name=None,  import_values_from_jbdownloader_instagram=False, create_and_import_the_DB_bool=False, current_timestamp=None):
        self.current_timestamp = current_timestamp
        db_directory = os.path.join(grand_parent_directory, "Ressources", db_name.replace('_', ' ').title().replace('Tv', 'TV').replace(' ', '_'))
        db_path = os.path.join(db_directory, f"{db_name}.db")
        os.makedirs(db_directory, exist_ok=True)
        
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper(db_path)
        class_ = globals()[db_name.replace('_', ' ').title().replace('Tv', 'TV').replace(' ', '_')](db_path, self.helper)
        
        def initialize_the_class(class_):
            self.get_column_positions = class_.get_column_positions()
        
        def create_and_import_the_DB(class_): 
            class_.create_tables()
            table = Table(db_path, db_name)
            if not table.value_exists():
                access_path = os.path.join(grand_parent_directory, "Access", access_name+".accdb")
                self.helper.create_blank_values()
                class_.import_values(access_path)
            self.get_column_positions = class_.get_column_positions()
        
        if create_and_import_the_DB_bool: create_and_import_the_DB(class_)
        else : initialize_the_class(class_)
        if import_values_from_jbdownloader_instagram : self.import_values_from_jbdownloader_instagram = class_.import_values_from_jbdownloader_instagram()
        
# Anime "Comic" "Film" "Manga" "Novel" "TV Series" "Video Game" 

def class_condition(db_name, conditions, studio=False, type=False, franchise=False, publisher=False, duration=True):
        conditions[db_name]["release_date"] = ["(YYYY)"]
        conditions["experienced_date"]["experienced_date"] = ["(YYYY)", "(!)"]
        
        conditions[db_name]["poster"] = ["(path)", "(!)"]
        if db_name != "novel" : conditions["image"]["image"] = ["(path)", "(!)"]
        
        conditions[f"{db_name}__curator"]["link"] = ["(url)"]
        if db_name in ["film", "tv_series"]: conditions[db_name]["youtube_link"]= ["(url)"]
        
        conditions[f"{db_name}__curator"]["time"] = ["(HH-MM-SS)"]
        if duration : 
            conditions[db_name]["duration"] = ["(HH)"] if db_name in ["video_game"] else ["(MM)"]
        
        conditions["press"]["press"] = ["(!)"]
        conditions["genre"]["genre"] = ["(!)"]
        conditions["curator"]["curator"] = ["(!)"]
        conditions["job"]["job"] = ["(!)"]
        if db_name != "anime": conditions[db_name][db_name] = ["(!)"]
        if studio : conditions["studio"]["studio"] = ["(!)"]
        if type : conditions["type"]["type"] = ["(!)"]
        if franchise and db_name == "anime": 
            conditions["franchise"]["franchise_VF"] = ["(!)"]
            conditions["franchise"]["franchise_VA"] = ["(!)"]
            conditions["franchise"]["franchise_VJ"] = ["(!)"]
        if publisher : conditions["publisher"]["publisher"] = ["(!)"]
        
        return conditions


def create_classical_table(foreign_table_name, add='', type_of_data='TEXT'):
    dict ={f'{foreign_table_name}': f'''
            CREATE TABLE IF NOT EXISTS {foreign_table_name} (
                id_{foreign_table_name} INTEGER PRIMARY KEY,
                {foreign_table_name} {type_of_data} UNIQUE{add})
        '''} 
    return dict

def create_classical_bitable(table_name, foreign_table_name):
    dict ={f'{table_name}__{foreign_table_name}': f'''
                CREATE TABLE IF NOT EXISTS {table_name}__{foreign_table_name} (
                    id_{table_name} INTEGER DEFAULT 1,
                    id_{foreign_table_name} INTEGER DEFAULT 1,
                    PRIMARY KEY (id_{table_name}, id_{foreign_table_name}),
                    FOREIGN KEY (id_{table_name}) REFERENCES {table_name}(id_{table_name}),
                    FOREIGN KEY (id_{foreign_table_name}) REFERENCES {foreign_table_name}(id_{foreign_table_name})
                )
            ''',} 
    return dict

def create_classical_table_bitable(table_name, foreign_table_name):
    dict = {}
    dict = dict | create_classical_table(foreign_table_name)
    dict = dict | create_classical_bitable(table_name, foreign_table_name)
    return dict

def create_employee_job_table_bitable(table_name) :
    return {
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
            f'{table_name}__employee__job': f'''
                CREATE TABLE IF NOT EXISTS {table_name}__employee__job (
                    id_job INTEGER DEFAULT 1,
                    id_{table_name} INTEGER DEFAULT 1,
                    id_employee INTEGER DEFAULT 1,
                    PRIMARY KEY (id_job, id_{table_name}, id_employee),
                    FOREIGN KEY (id_job) REFERENCES job(id_job),
                    FOREIGN KEY (id_{table_name}) REFERENCES {table_name}(id_{table_name}),
                    FOREIGN KEY (id_employee) REFERENCES employee(id_employee)
                )
            ''',
            }
    
def create_press_table_bitable(table_name) :
    return {
            'press': '''
                CREATE TABLE IF NOT EXISTS press (
                    id_press INTEGER PRIMARY KEY,
                    press TEXT UNIQUE,
                    public_rating BOOLEAN,
                    max_rating INTEGER
                )
            ''',
            f'{table_name}__press': f'''
                CREATE TABLE IF NOT EXISTS {table_name}__press (
                    id_press INTEGER,
                    id_{table_name} INTEGER DEFAULT 1,
                    rating DECIMAL,
                    {"from_season INTEGER," if table_name=="tv_series" else "from_volume INTEGER," if table_name in ["comic", "manga", "novel"] else ""}
                    {"to_included INTEGER," if table_name in ["tv_series", "comic", "manga", "novel"] else ""}
                    PRIMARY KEY (id_press, id_{table_name}),
                    FOREIGN KEY (id_press) REFERENCES press(id_press),
                    FOREIGN KEY (id_{table_name}) REFERENCES {table_name}(id_{table_name})
                )
            ''',
    }   

def create_curator_table_bitable(table_name, franchise=False) :
    string_dict = f'''
                CREATE TABLE IF NOT EXISTS {table_name}__curator (
                    id_{table_name}__curator INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_{table_name} INTEGER DEFAULT 1,
                    id_curator INTEGER DEFAULT 1,
                    link TEXT,
                    time TEXT,
                    importance INTEGER,
                    '''

    string_dict += f'''
                    recommend BOOLEAN,
                    in_a_top BOOLEAN,
                    {"franchise BOOLEAN," if franchise else ""}
                    FOREIGN KEY (id_{table_name}) REFERENCES {table_name}(id_{table_name}),
                    FOREIGN KEY (id_curator) REFERENCES curator(id_curator)
                )
            '''
    return create_classical_table("curator") | {
            f'{table_name}__curator': string_dict
    }
    
def create_genre_table_bitable(table_name) :
    return create_classical_table("genre") | {
            f'{table_name}__genre': f'''
                CREATE TABLE IF NOT EXISTS {table_name}__genre (
                    id_{table_name} INTEGER ,
                    id_genre INTEGER DEFAULT 1,
                    PRIMARY KEY (id_{table_name}, id_genre),
                    FOREIGN KEY (id_{table_name}) REFERENCES {table_name}(id_{table_name}),
                    FOREIGN KEY (id_genre) REFERENCES genre(id_genre)
                )
            '''
    }
    
def create_experienced_date_table_bitable(table_name, add='') :
    return create_classical_table("experienced_date", type_of_data='INTEGER') | {
            f'{table_name}__experienced_date': f'''
                CREATE TABLE IF NOT EXISTS {table_name}__experienced_date (
                    id_{table_name} INTEGER,
                    id_experienced_date INTEGER DEFAULT 1,
                    early_dropout BOOLEAN, 
                    {add}
                    {"from_season INTEGER," if table_name=="tv_series" else "from_volume INTEGER," if table_name in ["comic", "manga", "novel"] else ""}
                    {"to_included INTEGER," if table_name in ["tv_series", "comic", "manga", "novel"] else ""}
                    PRIMARY KEY (id_{table_name}, id_experienced_date),
                    FOREIGN KEY (id_{table_name}) REFERENCES {table_name}(id_{table_name}),
                    FOREIGN KEY (id_experienced_date) REFERENCES experienced_date(id_experienced_date)
                )
            ''',
    }

def create_media_table_bitable(table_name, foreign_table_list, duration=False):
    string_dict = f'''CREATE TABLE IF NOT EXISTS {table_name} (
                    id_{table_name} INTEGER PRIMARY KEY,
                    '''
    
    for foreign_table_name in foreign_table_list:
        string_dict += f'''id_{foreign_table_name} INTEGER DEFAULT 1,
                    '''
    
    if table_name not in ["anime"] : string_dict += f'''{table_name} TEXT UNIQUE,
                    '''
    
    if table_name in ["film", "tv_series"]: string_dict += f'''youtube_link TEXT,
                    '''
    
    if "franchise" in foreign_table_list:
        string_dict += '''season_or_film_number DECIMAL,  
                    season_or_film_name TEXT DEFAULT '',
                    '''

    if duration:
        string_dict += '''
                    duration INTEGER,'''
    
    string_dict += '''
                    release_date INTEGER,
                    to_complete BOOLEAN DEFAULT 0,
                    '''
    
    if table_name not in ["film"]:
        string_dict += '''experience_in_progress BOOLEAN DEFAULT 0, 
                    '''
    
    if table_name not in ["anime"]: string_dict += '''to_reexperience BOOLEAN DEFAULT 0, 
                    '''
    
    if table_name in ["comic", "manga", "novel"]:
        string_dict += '''next_volume_to_buy INTEGER, 
                    next_chapter_to_read INTEGER,
                    '''
    
    string_dict += '''
                    description TEXT,
                    poster TEXT UNIQUE'''
    
    for foreign_table_name in foreign_table_list:
        string_dict += f''',
                    FOREIGN KEY(id_{foreign_table_name}) REFERENCES {foreign_table_name}(id_{foreign_table_name})'''
    
    string_dict += ")"
    
    return {f'{table_name}': string_dict}


def import_classical_value(access_table_name, table_name, franchise=False, studio=False, type=False):
    tables = {f"{access_table_name}": f"{table_name}", f"{access_table_name} - Employé - Métier":f"{table_name}__employee__job", f"{access_table_name} - Presse": f"{table_name}__press",
              f"{access_table_name} - Recommandation": f"{table_name}__curator"}
    if franchise : tables = tables | {"Franchise": "franchise", "Franchise - Genre": "franchise__genre"}
    else : tables = tables | {f"{access_table_name} - Genre": f"{table_name}__genre"}
    tables = tables | {"Employé": "employee", "Genre": "genre",  "Métier": "job", "Presse": "press", "Recommandation": "curator"} 
    if studio : 
        tables = tables | {"Studio": "studio"}
        if table_name=="video_game" :  tables = tables | {f"{access_table_name} - Studio": f"{table_name}__studio"}
    if type : tables = tables | {"Type": "type"}
    
    fields = {}
    fields[f"{access_table_name}"]={}
    fields[f"{access_table_name}"] = fields[f"{access_table_name}"] | {f"Id {access_table_name}": f"id_{table_name}"}
    if table_name not in ["anime"]: fields[f"{access_table_name}"] = fields[f"{access_table_name}"] | {f"{access_table_name}": f"{table_name}"}
    fields[f"{access_table_name}"] = fields[f"{access_table_name}"] | {"Date de Sortie": "release_date", 
                                       "A Revoir" if table_name in ['film', 'tv_series'] else "A Relire" if table_name in ['comic', 'manga', 'novel'] else "A Rejouer": "to_reexperience",
                                       "Description": "description"}
    fields = fields | {f"{access_table_name} - Employé - Métier": {"Id Métier": "id_job", f"Id {access_table_name}": f"id_{table_name}", "Id Employé": "id_employee"},
                  f"{access_table_name} - Presse": {"Id Presse": "id_press", f"Id {access_table_name}": f"id_{table_name}", "Note": "rating"},
                  f"{access_table_name} - Genre": {"Id Genre": "id_genre", f"Id {access_table_name}": f"id_{table_name}"}, 
                  f"{access_table_name} - Recommandation": {"Id Recommandation": "id_curator", f"Id {access_table_name}": f"id_{table_name}", "Lien": "link", "Temps": "time"}, 
                  "Employé": {"Id Employé": "id_employee", ("Prénom Employé", "Nom Employé"): "employee"}, 
                  "Genre": {"Id Genre": "id_genre", "Genre": "genre"}, 
                  "Métier": {"Id Métier": "id_job", "Métier": "job"},
                  "Presse": {"Id Presse": "id_press", "Presse": "press", "Note du Publique?": "public_rating", "Note Max": "max_rating"},
                  "Recommandation": {"Id Recommandation": "id_curator", "Recommandation": "curator"}}
    if franchise : 
        fields[f"{access_table_name}"] = fields[f"{access_table_name}"] | {"Saison": "season_or_film_number", "Nom de Saison": "season_or_film_name","Id Franchise": "id_franchise"}
        fields = fields | {"Franchise": {"Id Franchise": "id_franchise"}, "Franchise - Genre": {"Id Franchise": "id_franchise", "Id Genre": "id_genre"}}
    else : fields = fields | {f"{access_table_name} - Genre": {f"Id {access_table_name}": f"id_{table_name}", "Id Genre": "id_genre"}}
    if type : 
        fields[f"{access_table_name}"] = fields[f"{access_table_name}"] | {"Id Type": "id_type"}
        fields = fields | {"Type": {"Id Type": "id_type", "Type": "type"}}
    if studio : 
        fields = fields | {"Studio": {"Id Studio": "id_studio", "Nom Studio": "studio"}}
        if table_name in ["video_game"] : fields = fields | {f"{access_table_name} - Studio": {"Id Studio": "id_studio", f"Id {access_table_name}": f"id_{table_name}"}}
        if table_name in ["anime"] : fields[f"{access_table_name}"] = fields[f"{access_table_name}"] | {"Id Studio": "id_studio"}
    
    date_suffix = "Vu En" if access_table_name in ['Film', 'Série', 'Anime'] else "Lu En" if access_table_name in ['BD', 'Manga', 'Roman'] else "Joué En" if access_table_name == 'JV' else "Date" #else "Date" useless (just for code)
    n1_to_nn = {(access_table_name, date_suffix) : ("experienced_date", f"{table_name}__experienced_date")}
    if access_table_name in ["Manga", "JV"] : n1_to_nn = n1_to_nn | {(access_table_name, "Id Editeur"): ("publisher", f"{table_name}__publisher")}
    if access_table_name in ["JV"] : n1_to_nn = n1_to_nn | {(access_table_name, "Id Intérêt"): ("appeal", f"{table_name}__appeal")}
    # print("n1_to_nn", n1_to_nn)
    
    id_suffix = "Id Déjà Vu" if access_table_name in ['Série', 'Anime'] else "Id Déjà Lu" if access_table_name in ['BD', 'Manga', 'Roman'] else "Id Déjà Joué" if access_table_name == 'JV' else "Date" #else "Date" useless (just for code)
    experience_in_progress = {(access_table_name, id_suffix) : (f"{table_name}", "experience_in_progress")}
    if franchise : experience_in_progress = experience_in_progress | {("Franchise", id_suffix) : ("franchise", "experience_in_progress")}
    
    franchise_to_reexperience = {(access_table_name, "A Revoir"): ("franchise", "to_reexperience")}
    
    if table_name == "anime": return tables, fields, n1_to_nn, experience_in_progress, franchise_to_reexperience
    if table_name == "film": return tables, fields, n1_to_nn
    return tables, fields, n1_to_nn, experience_in_progress
    
    
def finish_the_import(self, db_name, access_path, tables, fields, blank_value, blank_id, n1_to_nn={}, experience_in_progress={}, franchise_to_reexperience={}, dict_of_change_id={}):
    export = export_from_access(database_path = access_path)
    
    value2 = "blaaaaaaaaaaaank to delete"
    blank_id_bool = False
    for table_name_access, table_name_db in tables.items():
        print("Table :", table_name_db)#, table_name_access, fields)
        fields_of_table_access_to_db = fields[table_name_access]
        for row in export[table_name_access]:
            # print(row)
            d = {}
            skip_row = False
            
            # Handle regular fields and tuple fields
            for field_key, db_field in fields_of_table_access_to_db.items():
                # print(field_key, blank_id_bool)
                # print(db_field)
                if isinstance(field_key, tuple):
                    # Handle tuple case - concatenate multiple fields
                    concatenated_values = []
                    for field_name in field_key:
                        if field_name in row:
                            field_value = row[field_name]
                            if field_value is not None:
                                concatenated_values.append(str(field_value))
                    
                    if concatenated_values:
                        value = " ".join(concatenated_values)
                    else:
                        value = None
                        
                    # Apply the same processing as regular fields
                    if blank_id_bool == True:
                        if isinstance(blank_value[table_name_access], list):
                            for field in blank_value[table_name_access]:
                                if db_field == field: 
                                    value = value2
                                    if db_field==blank_value[table_name_access][-1]:
                                        blank_id_bool = False
                        if blank_value[table_name_access] == db_field : 
                            value = value2
                            blank_id_bool = False
                    
                    if isinstance(value, Decimal):
                        value = float(value)
                        if table_name_access in blank_id.keys():
                            if field_access in blank_id[table_name_access].keys():
                                if blank_id[table_name_access][field_access] == value-1:
                                    # blank_id_bool = True
                                    skip_row = True
                    if not skip_row :
                        # print(db_field,  value)
                        d[db_field] = value
                    
                else:
                    # Handle regular single field case
                    field_access = field_key
                    if field_access in row:
                        value = row[field_access]
                        
                        if (table_name_db, db_field) in [(table.split('__')[1], field) for (table, field) in dict_of_change_id.keys()]:
                            if value in dict_of_change_id[(f"{db_name}__{table_name_db}", db_field)][0].keys() or value in dict_of_change_id[(f"{db_name}__{table_name_db}", db_field)][1].keys():
                                skip_row = True
                            
                        if (table_name_db, db_field) in dict_of_change_id.keys():
                            if value in dict_of_change_id[(table_name_db, db_field)][0].keys():
                                value = dict_of_change_id[(table_name_db, db_field)][0][value]
                            if value in dict_of_change_id[(table_name_db, db_field)][1].keys():
                                value = dict_of_change_id[(table_name_db, db_field)][1][value]
                                d["in_a_top"] = 1 
                        
                        if field_access == "Convention":
                            value = 1 if value else 2
                        # print(row, field_access)
                        if "Id" in field_access : 
                            if value is None : value = 1
                            else : value += 1
                            
                        if blank_id_bool == True:
                            if isinstance(blank_value[table_name_access], list):
                                for field in blank_value[table_name_access]:
                                    if db_field == field: 
                                        value = value2
                                        if db_field==blank_value[table_name_access][-1]:
                                            blank_id_bool = False
                            if blank_value[table_name_access] == db_field : 
                                value = value2
                                blank_id_bool = False
                        if isinstance(value, Decimal):
                            value = float(value)
                        # if value is None and not (self.helper.is_primary_key(table_name_db, db_field) or self.helper.is_foreign_key(table_name_db, db_field)) : value = ''
                        if db_field=="link" and value is not None : 
                            # print(value)
                            value=value.replace("#", "")
                            # print(value)
                        if table_name_access in blank_id.keys():
                            if field_access in blank_id[table_name_access].keys():
                                if blank_id[table_name_access][field_access] == value-1:
                                    # blank_id_bool = True
                                    skip_row = True
                        if not skip_row :
                            # print(db_field,  value)
                            d[db_field] = value 

            
            if d:  # Only proceed if we have data to insert
                placeholders = ', '.join(['?' for _ in d])
                columns = ', '.join(d.keys())
                sql = f"INSERT OR REPLACE INTO {table_name_db} ({columns}) VALUES ({placeholders})"
                try:
                    self.conn.execute(sql, tuple(d.values()))
                    self.conn.commit()
                except Exception as e:
                    self.conn.rollback()
                    print(f"Error inserting into {table_name_db}: {e}")
                    print(sql, tuple(d.values()))
        # sys.exit()
    
    for access, db in n1_to_nn.items():
        # print("access", access)
        table_name_access, field_access = access
        table_name_db, bitable_name_db = db
        for row in export[table_name_access]:
            # print("row", row)
            value = row[field_access]
            if table_name_db=="experienced_date": 
                if value is not None : 
                    value = int(value)  # Only proceed if we have data to insert
            if value is not None:
                if table_name_db=="experienced_date": 
                    # Insert with parameterized query
                    sql = f"INSERT OR IGNORE INTO {table_name_db} ({table_name_db}) VALUES (?)"
                    # print(sql)
                    self.conn.execute(sql, (value,))
                    self.conn.commit()
                    
                    # Select with parameterized query
                    sql = f"SELECT {table_name_db}.id_{table_name_db} FROM {table_name_db} WHERE {table_name_db}.{table_name_db}=?"
                    # print(sql, (value,))
                    id_table_name_db_value = self.conn.execute(sql, (value,)).fetchone()
                else: id_table_name_db_value = [value + 1]
                    
                id_main_table_name_db_value = row[f"Id {table_name_access}"]+1
                
                # For the INSERT INTO bitables, you'll need to extract the actual values
                columns = tuple(bitable_name_db.split('__'))
                new_columns = f"id_{columns[0]}", f"id_{columns[1]}"
                if table_name_db == "appeal" and id_table_name_db_value[0]==4:
                    for new_value in [2,3]:
                        sql = f"INSERT OR IGNORE INTO {bitable_name_db} {new_columns} VALUES (?, ?)"
                        self.conn.execute(sql, (id_main_table_name_db_value, new_value))
                        self.conn.commit()
                    
                else : 
                    sql = f"INSERT OR IGNORE INTO {bitable_name_db} {new_columns} VALUES (?, ?)"
                    self.conn.execute(sql, (id_main_table_name_db_value, id_table_name_db_value[0]))
                    self.conn.commit()
                    
                main_table_name_db = tables[table_name_access]
                if main_table_name_db in ["film", "tv_series"]: 
                    sql = f"UPDATE {bitable_name_db} SET with_mom = ?, cinema = ? WHERE id_{main_table_name_db} = ? AND id_{table_name_db} = ?"
                    self.conn.execute(sql, (int(row["Maman"]), int(row["Ciné"]), id_main_table_name_db_value, id_table_name_db_value[0]))
                    self.conn.commit()   
            
    for access, db in experience_in_progress.items():
        # print("access", access)
        table_name_access, field_access = access
        main_table_name_db = tables[table_name_access]
        table_name_db, bitable_name_db = db
        for row in export[table_name_access]:
            # print("row", row)
            value = row[field_access]
            if value == 3:
                id_main_table_name_db_value = row[f"Id {table_name_access}"]+1
                sql = f"UPDATE {main_table_name_db} SET experience_in_progress = ? WHERE {main_table_name_db}.id_{main_table_name_db}=?"
                # print(sql, (1, id_main_table_name_db_value[0]))
                self.conn.execute(sql, (1, id_main_table_name_db_value))
                self.conn.commit()            
        
    for access, db in franchise_to_reexperience.items():
        # print("access", access)
        table_name_access, field_access = access
        main_table_name_db = tables[table_name_access]
        table_name_db, field_name_db = db
        for row in export[table_name_access]:
            # print("row", row)
            value = row[field_access]
            if value == 1:
                id_main_table_name_db_value = row[f"Id {table_name_access}"]+1
                sql = f"SELECT {table_name_db}.id_{table_name_db} FROM {table_name_db} JOIN {main_table_name_db} ON {main_table_name_db}.id_{table_name_db} = {table_name_db}.id_{table_name_db} WHERE {main_table_name_db}.id_{main_table_name_db}=?"
                # print(sql, (row[table_name_access],))
                id_table_name_db_value = self.conn.execute(sql, (id_main_table_name_db_value,)).fetchone()
                sql = f"UPDATE {table_name_db} SET {field_name_db} = ? WHERE {table_name_db}.id_{table_name_db}=?"
                self.conn.execute(sql, (1, id_table_name_db_value[0]))
                self.conn.commit()  
    
class Artwork:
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

        # (HH-MM-SS) (YYYY-MM-DD) (1-6) (!) (path) (url)
        conditions["artwork"]["rating"] = ["(1-6)"]
        conditions["artwork"]["rating_to_draw"] = ["(1-3)"]
        conditions["artist"]["artist"] = ["(!)"]
        conditions["convention_name"]["convention_name"] = ["(!)"]
        conditions["ambiance"]["ambiance"] = ["(!)"]
        conditions["aesthetic"]["aesthetic"] = ["(!)"]
        conditions["subject"]["subject"] = ["(!)"]
        conditions["scene"]["scene"] = ["(!)"]
        conditions["tag"]["tag"] = ["(!)"]
        conditions["PG"]["PG"] = ["(!)"]
        conditions["size"]["size"] = ["(!)"]
        conditions["site"]["site"] = ["(!)"]
        conditions["to_draw"]["to_draw"] = ["(!)"]
        conditions["fanart"]["fanart"] = ["(!)"]
        conditions["other_use"]["other_use"] = ["(!)"]
        conditions["production"]["production"] = ["(!)"]
        conditions["album"]["album"] = ["(!)"]
        conditions["artwork"]["artwork"] = ["(path)", "(!)"]
        conditions["artwork"]["url"] = ["(url)"]
        conditions["convention"]["url"] = ["(url)"]
        conditions["artist__site"]["url"] = ["(url)"]
        conditions["artist"]["linktree"] = ["(url)"]
        conditions["artist"]["to_buy"] = ["(url)"]
        conditions["convention"]["date"] = ["(YYYY-MM-DD)"]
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
                # print(f"Processing file {index}: {filename}")
                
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
                        
                        cursor.execute("SELECT id_artwork FROM artwork WHERE url = ?", (instagram_url,))
                        id_artwork = cursor.fetchone()
                        if id_artwork: 
                            id_artwork = id_artwork[0]
                            
                        else : 
                            # Insert work
                            cursor.execute(f"""
                                INSERT INTO artwork 
                                (id_artist, id_convention, id_artwork_type, id_PG, id_size, id_other_use, rating, artwork, url)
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


class Anime:
    def __init__(self, db_path: str, helper):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper
        self.db_name = "anime"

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

        # (HH-MM-SS) (YYYY-MM-DD) (1-6) (!) (path) (url)
        conditions = class_condition(self.db_name, conditions, studio=True, type=True, franchise=True)
            
        # Unique identifier conditions (!)
        conditions["franchise"]["franchise_VF"] = "(!)"
        conditions["franchise"]["franchise_VA"] = "(!)"
        conditions["franchise"]["franchise_VJ"] = "(!)"
        
        return [schema, conditions, types] 
        
    
    def create_tables(self): # DEFAULT 'unknown_artist'
        tables = create_media_table_bitable(self.db_name, ["franchise", "type", "studio"])
        tables = tables | create_classical_table("type")
        
        tables = tables | {'franchise': f'''
            CREATE TABLE IF NOT EXISTS franchise (
                id_franchise INTEGER PRIMARY KEY,
                franchise_VF TEXT UNIQUE,
                franchise_VA TEXT UNIQUE,
                franchise_VJ TEXT UNIQUE, 
                experience_in_progress BOOLEAN,
                to_reexperience BOOLEAN DEFAULT 0)
            '''}
        
        tables = tables | create_classical_table("studio")
        tables = tables | create_classical_table_bitable(self.db_name,"image")
        tables = tables | create_employee_job_table_bitable(self.db_name)
        tables = tables | create_press_table_bitable(self.db_name)
        tables = tables | create_curator_table_bitable(self.db_name, franchise=True)
        tables = tables | create_genre_table_bitable("franchise")
        add="""
                    cinema BOOLEAN, 
                    with_mom BOOLEAN, """
        tables = tables | create_experienced_date_table_bitable(self.db_name, add=add)
        # print(tables)

        for table_name, create_statement in tables.items():
            print(create_statement)
            self.cursor.execute(create_statement)
        
        # self.conn.commit()

    def import_values(self, access_path):         
        tables, fields, n1_to_nn, experience_in_progress, franchise_to_reexperience =  import_classical_value("Anime", self.db_name, franchise=True, studio=True, type=True) 
        fields["Franchise"] = fields["Franchise"]|{"Franchise VF":"franchise_VF", "Franchise VA": "franchise_VA", "Franchise VJ": "franchise_VJ"}
                  
        blank_id = {"Employé" : {"Id Employé" : 346}, "Franchise" : {"Id Franchise" : 63},
                    "Genre" : {"Id Genre" : 70}, "Recommandation" : {"Id Recommandation" : 33}, "Studio" : {"Id Studio" : 40}}
        blank_value = {"Employé": "employee", "Genre": "genre",  "Franchise": "franchise_VF", "Presse": "press", "Recommandation": "curator", "Studio": "studio"}
        
        dict_of_change_id = {(f"{self.db_name}__curator", "id_curator") : ({11:5, 12:7, 17:14, 16:14, 28:6, 30:15}, {25:7, 22:6, 23:6, 19:13, 21:5})}

        finish_the_import(self, self.db_name, access_path, tables, fields, blank_value, blank_id, n1_to_nn=n1_to_nn, experience_in_progress=experience_in_progress,
                          franchise_to_reexperience=franchise_to_reexperience, dict_of_change_id=dict_of_change_id)
        
        
class Video_Game:
    def __init__(self, db_path: str, helper):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper
        self.db_name = "video_game"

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

        # (HH-MM-SS) (YYYY-MM-DD) (1-6) (!) (path) (url)
        conditions = class_condition(self.db_name, conditions, publisher=True, duration=True)
        
        conditions["appeal"]["appeal"] = "(!)"
        conditions["platform"]["platform"] = "(!)"
        
        return [schema, conditions, types]
    
    
    def create_tables(self): # DEFAULT 'unknown_artist'
        tables = create_media_table_bitable(self.db_name, [], duration=True)
        tables = tables | create_classical_table_bitable(self.db_name,"appeal")
        tables = tables | create_classical_table_bitable(self.db_name,"studio")
        tables = tables | create_classical_table_bitable(self.db_name,"publisher")
        tables = tables | create_classical_table_bitable(self.db_name,"image")
        tables = tables | create_classical_table_bitable(self.db_name,"platform")
        tables = tables | create_employee_job_table_bitable(self.db_name)
        tables = tables | create_press_table_bitable(self.db_name)
        tables = tables | create_curator_table_bitable(self.db_name)
        tables = tables | create_genre_table_bitable(self.db_name)
        tables = tables | create_experienced_date_table_bitable(self.db_name)

        for table_name, create_statement in tables.items():
            # print(create_statement)
            self.cursor.execute(create_statement)
        
        self.conn.commit()
        
    def import_values(self, access_path):       
        tables, fields, n1_to_nn, experience_in_progress =  import_classical_value("JV", self.db_name, studio=True)   
        tables = tables | {"Editeur": "publisher", "Intérêt": "appeal", "JV - Plateforme": "video_game__platform", "Plateforme": "platform"}
        fields = fields | {"Editeur": {"Id Editeur": "id_publisher", "Editeur": "publisher"}, 
                  "Intérêt": {"Id Intérêt": "id_appeal", "Intérêt": "appeal"}, 
                  "JV - Plateforme": {"Id Plateforme": "id_platform", "Id JV": "id_video_game"}, 
                  "Plateforme": {"Id Plateforme": "id_platform", "Plateforme": "platform"}}
        fields["JV"] = fields["JV"] | {"Durée du Jeu (heures)": "duration"}  
                
        blank_id = {"Editeur" : {"Id Editeur" : 118}, "Employé" : {"Id Employé" : 570}, "Genre" : {"Id Genre" : 65}, "Intérêt" : {"Id Intérêt" : 4}, "JV" : {"Id JV" : 191}, 
                    "Plateforme" : {"Id Plateforme" : 13}, "Studio" : {"Id Studio" : 135}}
        blank_value = {"Editeur": "publisher", "Employé": "employee", "Genre": "genre", "Intérêt": "appeal", "JV": "video_game", "Plateforme": "platform", "Studio": "studio"}

        dict_of_change_id = {(f"{self.db_name}__curator", "id_curator") : ({29:1, 33:11, 62:52}, {40:4, 67:72, 68:26, 70:27, 66:73, 47:21, 38:8, 39:35, 41:6, 43:11, 63:24, 36:13, 37:10})}

        finish_the_import(self, self.db_name, access_path, tables, fields, blank_value, blank_id, n1_to_nn, experience_in_progress, dict_of_change_id=dict_of_change_id)
        
        
class Film:
    def __init__(self, db_path: str, helper):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper
        self.db_name = "film"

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

        # (HH-MM-SS) (YYYY-MM-DD) (1-6) (!) (path) (url)
        conditions = class_condition(self.db_name, conditions, publisher=True, duration=True)            
        
        return [schema, conditions, types]
    
    
    def create_tables(self): # DEFAULT 'unknown_artist'
        tables = create_media_table_bitable(self.db_name, [], duration=True)
        tables = tables | create_classical_table_bitable(self.db_name,"publisher")
        tables = tables | create_classical_table_bitable(self.db_name,"image")
        tables = tables | create_employee_job_table_bitable(self.db_name)
        tables = tables | create_press_table_bitable(self.db_name)
        tables = tables | create_curator_table_bitable(self.db_name)
        tables = tables | create_genre_table_bitable(self.db_name)
        add="""
                    cinema BOOLEAN, 
                    with_mom BOOLEAN, """
        tables = tables | create_experienced_date_table_bitable(self.db_name, add=add)

        for table_name, create_statement in tables.items():
            # print(create_statement)
            self.cursor.execute(create_statement)
        
        self.conn.commit()
    
    def import_values(self, access_path):         
        tables, fields, n1_to_nn =  import_classical_value("Film", self.db_name)  
        fields["Film"] = fields["Film"] | {"Durée": "duration"}  
                  
        blank_id = {"Employé" : {"Id Employé" : 775}, "Genre" : {"Id Genre" : 52}, "Film" : {"Id Film" : 316}}
        blank_value = {"Employé": "employee", "Genre": "genre", "Film": "film"}
        
        dict_of_change_id = {(f"{self.db_name}__curator", "id_curator") : ({}, {7:17, 8:17, 10:4})}

        finish_the_import(self, self.db_name, access_path, tables, fields, blank_value, blank_id, n1_to_nn, dict_of_change_id=dict_of_change_id)
        
        
class TV_Series:
    def __init__(self, db_path: str, helper):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper
        self.db_name = "tv_series"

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

        # (HH-MM-SS) (YYYY-MM-DD) (1-6) (!) (path) (url)
        conditions = class_condition(self.db_name, conditions, publisher=True)
            
        return [schema, conditions, types]
    
    def create_tables(self):# DEFAULT 'unknown_artist'
        tables = create_media_table_bitable(self.db_name, [])
        tables = tables | create_classical_table_bitable(self.db_name,"publisher")
        tables = tables | create_classical_table_bitable(self.db_name,"image")
        tables = tables | create_employee_job_table_bitable(self.db_name)
        tables = tables | create_press_table_bitable(self.db_name)
        tables = tables | create_curator_table_bitable(self.db_name)
        tables = tables | create_genre_table_bitable(self.db_name)
        add="""
                    cinema BOOLEAN, 
                    with_mom BOOLEAN, """
        tables = tables | create_experienced_date_table_bitable(self.db_name, add=add)

        for table_name, create_statement in tables.items():
            # print(create_statement)
            self.cursor.execute(create_statement)
        
        self.conn.commit()
        
    
    def import_values(self, access_path):      
        tables, fields, n1_to_nn, experience_in_progress =  import_classical_value("Série", self.db_name) 
                  
        blank_id = {"Genre" : {"Id Genre" : 60}, "Série" : {"Id Série" : 124}}
        blank_value = {"Genre": "genre",  "Série": "tv_series"}
        
        dict_of_change_id = {(f"{self.db_name}__curator", "id_curator") : ({15:4, 16:4}, {18:17, 11:6, 10:29})}

        finish_the_import(self, self.db_name, access_path, tables, fields, blank_value, blank_id, n1_to_nn, experience_in_progress, dict_of_change_id=dict_of_change_id)
        
        
class Manga:
    def __init__(self, db_path: str, helper):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper
        self.db_name = "manga"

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

        # (HH-MM-SS) (YYYY-MM-DD) (1-6) (!) (path) (url)
        conditions = class_condition(self.db_name, conditions, publisher=True)            
        
        return [schema, conditions, types]
    
    
    def create_tables(self): # DEFAULT 'unknown_artist'
        tables = create_media_table_bitable(self.db_name, [])
        tables = tables | create_classical_table_bitable(self.db_name,"publisher")
        tables = tables | create_classical_table_bitable(self.db_name,"image")
        tables = tables | create_employee_job_table_bitable(self.db_name)
        tables = tables | create_press_table_bitable(self.db_name)
        tables = tables | create_curator_table_bitable(self.db_name)
        tables = tables | create_genre_table_bitable(self.db_name)
        tables = tables | create_experienced_date_table_bitable(self.db_name)

        for table_name, create_statement in tables.items():
            # print(create_statement)
            self.cursor.execute(create_statement)
        
        self.conn.commit()
    
    def import_values(self, access_path):         
        tables, fields, n1_to_nn, experience_in_progress =  import_classical_value("Manga", self.db_name)
        tables = tables | {"Editeur": "publisher"}
        fields = fields | {"Editeur": {"Id Editeur": "id_publisher", "Editeur": "publisher"}}
                  
        blank_id = {"Employé" : {"Id Employé" : 182}, "Genre" : {"Id Genre" : 87}, "Manga" : {"Id Manga" : 157}}
        blank_value = {"Employé": "employee", "Genre": "genre", "Manga": "manga"}

        dict_of_change_id = {(f"{self.db_name}__curator", "id_curator") : ({34:15, 24:16, 19:11}, {21:15, 27:3, 28:12, 25:16})}

        finish_the_import(self, self.db_name, access_path, tables, fields, blank_value, blank_id, n1_to_nn, experience_in_progress, dict_of_change_id=dict_of_change_id)
        
        
class Comic:
    def __init__(self, db_path: str, helper):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper
        self.db_name = "comic"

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

        # (HH-MM-SS) (YYYY-MM-DD) (1-6) (!) (path) (url)
        conditions = class_condition(self.db_name, conditions, publisher=True)            
        
        return [schema, conditions, types]
    
    
    def create_tables(self): # DEFAULT 'unknown_artist'
        tables = create_media_table_bitable(self.db_name, [])
        tables = tables | create_classical_table_bitable(self.db_name,"publisher")
        tables = tables | create_classical_table_bitable(self.db_name,"image")
        tables = tables | create_employee_job_table_bitable(self.db_name)
        tables = tables | create_press_table_bitable(self.db_name)
        tables = tables | create_curator_table_bitable(self.db_name)
        tables = tables | create_genre_table_bitable(self.db_name)
        tables = tables | create_experienced_date_table_bitable(self.db_name)

        for table_name, create_statement in tables.items():
            # print(create_statement)
            self.cursor.execute(create_statement)
        
        self.conn.commit()
    
    def import_values(self, access_path):         
        tables, fields, n1_to_nn, experience_in_progress =  import_classical_value("BD", self.db_name)  
                  
        blank_id = {"Employé" : {"Id Employé" : 182}, "Genre" : {"Id Genre" : 87}, "BD" : {"Id BD" : 157}}
        blank_value = {"Employé": "employee", "Genre": "genre", "BD": "comic"}
        
        dict_of_change_id = {(f"{self.db_name}__curator", "id_curator") : ({}, {})}

        finish_the_import(self, self.db_name, access_path, tables, fields, blank_value, blank_id, n1_to_nn, experience_in_progress, dict_of_change_id=dict_of_change_id)
        
        
class Novel:
    def __init__(self, db_path: str, helper):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.helper = helper
        self.db_name = "novel"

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

        # (HH-MM-SS) (YYYY-MM-DD) (1-6) (!) (path) (url)
        conditions = class_condition(self.db_name, conditions, publisher=True)            
        
        return [schema, conditions, types]
    
    
    def create_tables(self): # DEFAULT 'unknown_artist'
        tables = create_media_table_bitable(self.db_name, [])
        tables = tables | create_classical_table_bitable(self.db_name,"publisher")
        tables = tables | create_classical_table_bitable(self.db_name,"image")
        tables = tables | create_employee_job_table_bitable(self.db_name)
        tables = tables | create_press_table_bitable(self.db_name)
        tables = tables | create_curator_table_bitable(self.db_name)
        tables = tables | create_genre_table_bitable(self.db_name)
        tables = tables | create_experienced_date_table_bitable(self.db_name)

        for table_name, create_statement in tables.items():
            # print(create_statement)
            self.cursor.execute(create_statement)
        
        self.conn.commit()
    
    def import_values(self, access_path):         
        tables, fields, n1_to_nn, experience_in_progress =  import_classical_value("Roman", self.db_name)  
                  
        blank_id = {"Employé" : {"Id Employé" : 182}, "Genre" : {"Id Genre" : 87}, "Roman" : {"Id Roman" : 157}}
        blank_value = {"Employé": "employee", "Genre": "genre", "Roman": "novel"}
        
        dict_of_change_id = {(f"{self.db_name}__curator", "id_curator") : ({}, {})}

        finish_the_import(self, self.db_name, access_path, tables, fields, blank_value, blank_id, n1_to_nn, experience_in_progress, dict_of_change_id=dict_of_change_id)
        
        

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
                # print(insert_sql, values)
                self.cursor.execute(insert_sql, values)
                self.conn.commit()
            except sqlite3.Error as e:
                print(f"Error inserting blank value into {table_name}: {e}")

        # print("Blank values created for all tables.")

                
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