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
            'authors': '''
                CREATE TABLE IF NOT EXISTS authors (
                    id_author INTEGER PRIMARY KEY,
                    author TEXT UNIQUE 
                )
            ''',
            'images': '''
                CREATE TABLE IF NOT EXISTS images (
                    id_image INTEGER PRIMARY KEY,
                    id_author__images INTEGER,
                    id_convention__images INTEGER,
                    rating INTEGER,
                    classification TEXT,
                    image TEXT UNIQUE,
                    FOREIGN KEY(id_author__images) REFERENCES authors(id_author)
                    FOREIGN KEY(id_convention__images) REFERENCES authors(id_convention)
                )
            ''',
            'conventions': '''
                CREATE TABLE IF NOT EXISTS conventions (
                    id_convention INTEGER PRIMARY KEY,
                    convention TEXT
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

        conditions["images"]["rating"]="(1-5)"
        conditions["authors"]["author"]="(!)"
        conditions["images"]["image"]="(path)"
        
        return schema, conditions, types


    def create_values(self):
        authors_table = Table("test.db", 'authors')
        authors_table.insert({'author': 'Jane Smith'})
        authors_table.insert({'author': 'Alan Smithee'})
        conventions_table = Table("test.db", 'conventions')
        conventions_table.insert({'convention': 'Japan Expo'})
        conventions_table.insert({'convention': 'Harajuku'})

        images_table = Table("test.db", 'images')
        image_directory = Path("Image")

        for image_path in natsorted(image_directory.glob('*'))[:5]:
            images_table.insert({
                'id_author__images': 1,
                'id_convention__images': 1,
                'rating': 4,
                'classification': 'portrait',
                'image': str(image_path)
            })
            print(image_path)

        for image_path in natsorted(image_directory.glob('*'))[5:]:
            images_table.insert({
                'id_author__images': 2,
                'id_convention__images': 2,
                'rating': 3,
                'classification': 'photo',
                'image': str(image_path)
            })
            print(image_path)

    def close_connection(self):
        self.conn.close()


if __name__ == "__main__":# Utilisation
    db = DB_initialization('test.db')
    db.create_tables()
    schema, conditions, types = db.get_column_positions()

    # Affiche les positions des colonnes
    print(schema, "\n", conditions, "\n", types)