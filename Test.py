import customtkinter as ctk
import sqlite3
from PIL import Image
import io
from tkinter import filedialog
import numpy as np

import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
utils_directory = os.path.join(current_directory, "Utils")
sys.path.insert(1, utils_directory)
sys.path.insert(1, current_directory)

from Main import ImageManagerApp
from DB_utils import Table, DB

### TODO écrire un code qui permet de savoir ou il y a des placeholder





def test_main():
    """create a UI and tables from scratch (need to have images in a subdirectory "Image" tho)"""
    root = ctk.CTk()
    app = ImageManagerApp(root, test=True)
    root.mainloop()
    
    
def modify_table():
    """
    """
    db_path = 'test_db_utils.db'
    
    # Create initial tables
    with DB(db_path) as db:
        db.execute_query('''
            CREATE TABLE IF NOT EXISTS images
            (id INTEGER PRIMARY KEY,
                author TEXT DEFAULT 'Unknown Author',
                rating INTEGER DEFAULT 'Unknown Author',
                classification TEXT)
        ''')
        db.execute_query('''
            CREATE TABLE IF NOT EXISTS author
            (id INTEGER PRIMARY KEY,
                author TEXT)
        ''')
    
    table = Table(db_path, 'images')
    operations = [
        ('rename', 'id', 'id_image'),
        ('add', None, 'nouvelle_colonne', 'TEXT'),
        ('add', None, 'colonne_a_supprimer', 'TEXT'),
        ('delete', 'colonne_a_supprimer'),
        ('add', None, 'user_id', 'INTEGER', 'foreign key', 'author', 'id'),
        ('key', None, 'nouvelle_colonne', 'add'),
        ('move', 'id_image', 0)
    ]
    
    table.modify_columns(operations)