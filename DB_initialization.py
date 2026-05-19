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
        tables = { # DEFAULT 'unknown_author' 
            'author': '''
                CREATE TABLE IF NOT EXISTS author (
                    id_author INTEGER PRIMARY KEY,
                    author TEXT UNIQUE 
                )
            ''',
            'image': '''
                CREATE TABLE IF NOT EXISTS image (
                    id_image INTEGER PRIMARY KEY,
                    id_author INTEGER,
                    id_convention INTEGER,
                    id_PG INTEGER,
                    id_style INTEGER,
                    id_genre INTEGER,
                    rating INTEGER,
                    image TEXT UNIQUE,
                    FOREIGN KEY(id_author) REFERENCES author(id_author)
                    FOREIGN KEY(id_convention) REFERENCES convention(id_convention)
                    FOREIGN KEY(id_PG) REFERENCES convention(id_PG)
                    FOREIGN KEY(id_style) REFERENCES convention(id_style)
                    FOREIGN KEY(id_genre) REFERENCES convention(id_genre)
                )
            ''',
            'convention': '''
                CREATE TABLE IF NOT EXISTS convention (
                    id_convention INTEGER PRIMARY KEY,
                    id_nom_convention INTEGER,
                    date TEXT,
                    FOREIGN KEY(id_nom_convention) REFERENCES nom_convention(id_nom_convention)
                )
            ''',
            'nom_convention': '''
                CREATE TABLE IF NOT EXISTS nom_convention (
                    id_nom_convention INTEGER PRIMARY KEY,
                    nom_convention TEXT UNIQUE
                )
            ''',
            'author__convention': '''
                CREATE TABLE IF NOT EXISTS author__convention (
                    id_author INTEGER,
                    id_convention INTEGER,
                    PRIMARY KEY (id_author, id_convention),
                    FOREIGN KEY (id_author) REFERENCES authors(id_author),
                    FOREIGN KEY (id_convention) REFERENCES conventions(id_convention)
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

        conditions["image"]["rating"]="(1-5)"
        conditions["author"]["author"]="(!)"
        conditions["nom_convention"]["nom_convention"]="(!)"
        conditions["genre"]["genre"]="(!)"
        conditions["style"]["style"]="(!)"
        conditions["PG"]["PG"]="(!)"
        conditions["image"]["image"]="(path)"
        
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

        # author
        L_author = ['Alan Smithee', 'Judas Booth', 'John Smith', 'Kenneth Brannah']
        dictio = {'author' : L_author}
        loop_insert (path, 'author', dictio)

        # nom_convention
        L_nom_convention = ['', 'Harajuku', 'Japan Expo', 'Salon Fantastique', 'Jonetsu', 'Y-con', 'Le Raincy']
        dictio = {'nom_convention' : L_nom_convention}
        loop_insert (path, 'nom_convention', dictio)
        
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
        
        # convention
        len_convention = len(L_nom_convention)
        author__convention = Table('test.db', 'convention')
        for index in range(len_convention):
            author__convention.insert({
                'id_nom_convention': (index % len(L_nom_convention)) + 1, 
                'date': f'2024-08-{index}'
            })
            
        # author_convention
        len_author_convention = 9
        author__convention = Table('test.db', 'author__convention')
        for index in range(len_author_convention):
            author__convention.insert({
                'id_author': (index % len(L_author)) + 1,
                'id_convention': (index % len_convention) + 1
            })

        # image
        image_table = Table('test.db', 'image')
        image_directory = Path("Image")
        L_image = natsorted(image_directory.glob('*'))
        for index, image in enumerate(L_image):
            image_table.insert({
                'id_author': (index % len(L_author)) + 1,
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