import sqlite3
import os
import sys
from pathlib import Path
from typing import List, Dict
from natsort import natsorted
current_directory = Path(__file__).parent.resolve()
utils_directory = current_directory / "Utils"
sys.path.extend([str(utils_directory), str(current_directory)])

from DB_utils import Table

class DB_initialization:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

    def create_tables(self):
        tables = { # DEFAULT 'unknown_artist' 
            'artist': '''
                CREATE TABLE IF NOT EXISTS artist (
                    id_artist INTEGER PRIMARY KEY,
                    artist TEXT UNIQUE 
                )
            ''',
            'image': '''
                CREATE TABLE IF NOT EXISTS image (
                    id_image INTEGER PRIMARY KEY,
                    id_artist INTEGER,
                    id_PG INTEGER,
                    id_style INTEGER,
                    id_genre INTEGER,
                    id_convention INTEGER,
                    rating INTEGER,
                    image TEXT UNIQUE,
                    FOREIGN KEY(id_artist) REFERENCES artist(id_artist)
                    FOREIGN KEY(id_convention) REFERENCES convention(id_convention)
                    FOREIGN KEY(id_PG) REFERENCES PG(id_PG)
                    FOREIGN KEY(id_style) REFERENCES style(id_style)
                    FOREIGN KEY(id_genre) REFERENCES genre(id_genre)
                    FOREIGN KEY(id_to_draw) REFERENCES to_draw(id_to_draw)
                )
            ''',
            'convention': '''
                CREATE TABLE IF NOT EXISTS convention (
                    id_convention INTEGER PRIMARY KEY,
                    id_convention_name INTEGER,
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
                    PRIMARY KEY (id_artist, id_site),
                    FOREIGN KEY (id_artist) REFERENCES artist(id_artist),
                    FOREIGN KEY (id_site) REFERENCES site(id_site)
                )
            ''',
            'image__to_draw': '''
                CREATE TABLE IF NOT EXISTS image__to_draw (
                    id_image INTEGER,
                    id_to_draw INTEGER,
                    PRIMARY KEY (id_image, id_to_draw),
                    FOREIGN KEY (id_image) REFERENCES artist(id_image),
                    FOREIGN KEY (id_to_draw) REFERENCES site(id_to_draw)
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
            'possessed': '''
                CREATE TABLE IF NOT EXISTS possessed (
                    id_possessed INTEGER,
                    possessed TEXT UNIQUE, 
                    PRIMARY KEY (id_possessed)
                )
            '''
            }
        for table_name, create_statement in tables.items():
            self.cursor.execute(create_statement)
        
        self.conn.commit()

    def get_table_names(self):
        """Récupère dynamiquement les noms des tables dans la base de données."""
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        tables = [row[0] for row in self.cursor.fetchall()]
        return tables
    
    def get_column_positions(self):
        """Crée un dictionnaire qui retourne la position des colonnes pour chaque table."""
        schema = {}
        types = {}
        conditions = {}
        tables = self.get_table_names()

        for table in tables:
            self.cursor.execute(f"PRAGMA table_info({table})")
            columns_info = self.cursor.fetchall()
            schema[table] = {col[1]: col[0] for col in columns_info}
            types[table] = {col[1]: col[2] for col in columns_info}
            conditions[table] = {col[1]: "" for col in columns_info}

        conditions["image"]["rating"]="(1-6)"
        conditions["artist"]["artist"]="(!)"
        conditions["convention_name"]["convention_name"]="(!)"
        conditions["genre"]["genre"]="(!)"
        conditions["style"]["style"]="(!)"
        conditions["PG"]["PG"]="(!)"
        conditions["site"]["site"]="(!)"
        conditions["to_draw"]["to_draw"]="(!)"
        conditions["possessed"]["possessed"]="(!)"
        conditions["image"]["image"]="(path)"
        conditions["convention"]["website"]="(url)"
        conditions["convention"]["date"]="(YYYY-MM-DD)"
        
        return schema, conditions, types


    def create_values(self):
        path='test.db'

        def loop_insert(path, table_name, dictio):
            table = Table(path, table_name)
            for index in range (len(dictio[list(dictio.keys())[0]])):
                dict_to_insert={}
                for key in dictio.keys(): 
                    dict_to_insert[key] = dictio[key][index]
                table.insert(dict_to_insert)

        # true_false
        L_possessed = ['True', 'False']
        dictio = {'possessed' : L_possessed}
        loop_insert (path, 'possessed', dictio)
        
        # to_draw
        L_to_draw = ['No', 'Chara Design', "Simple", "Exercise", "FOV", "Various"]
        dictio = {'to_draw' : L_to_draw}
        loop_insert (path, 'to_draw', dictio)

        # artist
        L_artist = ['Alan Smithee', 'Judas Booth', 'John Smith', 'Kenneth Brannah']
        dictio = {'artist' : L_artist}
        loop_insert (path, 'artist', dictio)

        # convention_name
        L_convention_name = ['', 'Harajuku', 'Japan Expo', 'Salon Fantastique', 'Jonetsu', 'Y-con', 'Le Raincy']
        dictio = {'convention_name' : L_convention_name}
        loop_insert (path, 'convention_name', dictio)
        
        # genre
        L_genre = ['', 'Cyberpunk', 'Portrait', 'Fantasie', 'Paysage']
        dictio = {'genre' : L_genre}
        loop_insert (path, 'genre', dictio)
        
        # style
        L_style = ['', 'Lineart', 'Photorealisme', 'Chibi', 'Cell Shading', 'Grunge', 'Sketch', 'Minimaliste', 'Retro 80s', 'Art Deco', 'Pixel Art', 'Psychedelique', 'Digital Painting', 'Anime']
        dictio = {'style' : L_style}
        loop_insert (path, 'style', dictio)
        
        # PG
        L_PG = ['', 'SFW', 'NSFW', 'VNSFW']
        dictio = {'PG' : L_PG}
        loop_insert (path, 'PG', dictio)
        
        # Site
        L_site = ['', 'Perso', 'Insta', 'X', 'Etchy', 'Kofee']
        dictio = {'Site' : L_site}
        loop_insert (path, 'site', dictio)
        
        # convention
        len_convention = len(L_convention_name)
        artist__convention = Table('test.db', 'convention')
        for index in range(len_convention):
            artist__convention.insert({
                'id_convention_name': (index % len(L_convention_name)) + 1, 
                'website': f'https://www.google.fr/search?q=sql+weblink+python&sca_esv=21b94de909c39182&sca_upv=1&sxsrf=ADLYWIL19Qg3xe5tmfubGt99Jn3MwmFSnQ%3A1727363839494&ei=_3r1ZtfvHYmQkdUPrZiXyQM&ved=0ahUKEwiX67Pg8-CIAxUJSKQEHS3MJTkQ4dUDCBA&uact=5&oq=sql+weblink+python&gs_lp=Egxnd3Mtd2l6LXNlcnAiEnNxbCB3ZWJsaW5rIHB5dGhvbjIIEAAYgAQYogQyCBAAGIAEGKIEMggQABiABBiiBDIIEAAYgAQYogRI-SRQwgJY7CJwAngBkAECmAGdCKAB0x-qAQswLjQuNS0xLjIuMbgBA8gBAPgBAZgCCKAC3BLCAgoQABiwAxjWBBhHwgIGEAAYFhgewgIIEAAYFhgeGA_CAgcQIxiwAhgnwgIHECEYoAEYCpgDAIgGAZAGCJIHCTIuNC41LTEuMaAH6hs&sclient=gws-wiz-serp',
                'date': f'2024-08-{index}'
            })
            
        # artist_convention
        len_artist_convention = 9
        artist__convention = Table('test.db', 'artist__convention')
        for index in range(len_artist_convention):
            artist__convention.insert({
                'id_artist': (index % len(L_artist)) + 1,
                'id_convention': (index % len_convention) + 1
            })
            
        # artist_style
        len_artist_style = 9
        artist__style = Table('test.db', 'artist__style')
        for index in range(len_artist_style):
            artist__style.insert({
                'id_artist': (index % len(L_artist)) + 1,
                'id_style': (index % len(L_style)) + 1
            })
            
        # artist_site
        len_artist_site = 9
        artist__site = Table('test.db', 'artist__site')
        for index in range(len_artist_site):
            artist__site.insert({
                'id_artist': (index % len(L_artist)) + 1,
                'id_site': (index % len(L_site)) + 1
            })

        # image__to_draw
        len_image__to_draw = 12
        image__to_draw = Table('test.db', 'image__to_draw')
        for index in range(len_image__to_draw):
            image__to_draw.insert({
                'id_image': (index % len(L_image)) + 1,
                'id_to_draw': (index % len(L_to_draw)) + 1
            })

        # image
        image_table = Table('test.db', 'image')
        image_directory = Path("Image")
        L_image = natsorted(image_directory.glob('*'))
        for index, image in enumerate(L_image):
            if str(image).lower().endswith(('.jpg', '.png', '.jpeg', '.gif', '.bmp', '.webp', ".mp4")):
                image_table.insert({
                    'id_artist': (index % len(L_artist)) + 1,
                    'id_convention': (index % len_convention) + 1,
                    'id_PG': (index % len(L_PG)) + 1,
                    'id_style': (index % len(L_style)) + 1,
                    'id_genre': (index % len(L_genre)) + 1,
                    'rating': (index % 5) + 1,
                    'image': str(image)
                })
                print(image)
            
        
            
    def close_connection(self):
        self.conn.close()


if __name__ == "__main__":# Utilisation
    db = DB_initialization('test.db')
    db.create_tables()
    schema, conditions, types = db.get_column_positions()

    # Affiche les positions des colonnes
    print(schema, "\n", conditions, "\n", types)