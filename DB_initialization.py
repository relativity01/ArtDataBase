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
                    link BLOB,
                    FOREIGN KEY(id_author__images) REFERENCES authors(id_author)
                )
            '''
        }

        for table_name, create_statement in tables.items():
            self.cursor.execute(create_statement)
        
        self.conn.commit()

    def create_values(self):
        authors_table = Table("test.db", 'authors')
        authors_table.insert({'author': 'Jane Smith'})

        images_table = Table("test.db", 'images')
        image_directory = current_directory / "Image"
        
        for image_path in image_directory.glob('*'):
            image_byte = self._path_to_byte(image_path)
            images_table.insert({
                'id_author__images': 1,
                'rating': 4,
                'classification': 'portrait',
                'link': image_byte
            })

    @staticmethod
    def _path_to_byte(image_path: Path) -> bytes:
        return image_path.read_bytes()

    def close_connection(self):
        self.conn.close()

if __name__ == "__main__":
    db_init = DBInitialization("test.db")
    db_init.create_tables()
    db_init.create_sample_data()
    db_init.close_connection()