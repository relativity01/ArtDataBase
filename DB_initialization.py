import sqlite3
import os
import sys
from pathlib import Path
from typing import List, Dict

current_directory = Path(__file__).parent.resolve()
utils_directory = current_directory / "Utils"
sys.path.extend([str(utils_directory), str(current_directory)])

from DB_utils import Table

class DB_initialization:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()

    def create_tables(self):
        tables = {
            'authors': '''
                CREATE TABLE IF NOT EXISTS authors (
                    id_author INTEGER PRIMARY KEY,
                    author TEXT DEFAULT 'unknown_author'
                )
            ''',
            'images': '''
                CREATE TABLE IF NOT EXISTS images (
                    id_image INTEGER PRIMARY KEY,
                    id_author__images INTEGER,
                    rating INTEGER,
                    classification TEXT,
                    image BLOB,
                    FOREIGN KEY(id_author__images) REFERENCES authors(id_author)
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
        
        return schema, conditions, types


    def create_values(self):
        authors_table = Table("test.db", 'authors')
        authors_table.insert({'author': 'Jane Smith'})
        authors_table.insert({'author': 'Alan Smithee'})

        images_table = Table("test.db", 'images')
        image_directory = current_directory / "Image"
        
        for i in range(1):
            for image_path in image_directory.glob('*'):
                image_byte = self._path_to_byte(image_path)
                images_table.insert({
                    'id_author__images': 1,
                    'rating': 4,
                    'classification': 'portrait',
                    'image': image_byte
                })

        for i in range(1):
            for image_path in image_directory.glob('*'):
                image_byte = self._path_to_byte(image_path)
                images_table.insert({
                    'id_author__images': 2,
                    'rating': 3,
                    'classification': 'photo',
                    'image': image_byte
                })

    @staticmethod
    def _path_to_byte(image_path: Path) -> bytes:
        return image_path.read_bytes()

    def close_connection(self):
        self.conn.close()


if __name__ == "__main__":# Utilisation
    db = DB_initialization('test.db')
    db.create_tables()
    schema, conditions, types = db.get_column_positions()

    # Affiche les positions des colonnes
    print(schema, conditions, types)