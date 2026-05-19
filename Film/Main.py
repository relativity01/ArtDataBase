import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import sys
from pathlib import Path
from PIL import Image, ImageTk
import io

current_file_path = Path(__file__).resolve()
current_directory = current_file_path.parent
utils_directory = current_directory.parent / "Utils"
sys.path.insert(1, str(utils_directory))
sys.path.insert(1, str(current_directory))

from DB_utils import print_all_tables_and_columns, Table, DB
from UI import DatabaseViewer

### TODO Verifier si vu mais pas mis de date

def insert_data_movie(table, index, film, image_path):
    with open(image_path, 'rb') as file:
        image_data = file.read()
    table.insert([index, film, image_data])

db=DB("Film.db")
db.drop_table("Film")        
db.create_table("Film", {'id' : 'INTEGER PRIMARY KEY AUTOINCREMENT', 'film' : 'TEXT NOT NULL', 'affiche' : 'BLOB NOT NULL'})
table_film=Table("Film.db", "Film")

for i in range(20):
    insert_data_movie(table_film, f"{i}", "300", str(current_directory / "Image") + "/spiderman.jpg")
    
# table_film.insert(["3","100","affiche1"])
# print_all_tables_and_columns("Film.db")    

from UI import DatabaseViewer

viewer = DatabaseViewer(db)
viewer.create_ui()


    
"""
# Configuration de la base de données SQLite
def init_db():
    conn = sqlite3.connect('Film.db')
    cursor = conn.cursor()

    cursor.execute('DROP TABLE IF EXISTS Film')
    cursor.execute('DROP TABLE IF EXISTS Genre')
    cursor.execute('DROP TABLE IF EXISTS Film_Genre')
    
    # Création de la table Customers
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Film (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        film TEXT NOT NULL,
        affiche TEXT NOT NULL
    )
    ''')

    # Création de la table Orders
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Genre (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        genre TEXT NOT NULL
    )
    ''')

    # Création de la table Customers_Orders avec des clés étrangères liées à Customers et Orders
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Film_Genre (
        id_film INTEGER,
        id_genre INTEGER,
        FOREIGN KEY(id_film) REFERENCES Film(id),
        FOREIGN KEY(id_genre) REFERENCES Genre(id)
    )
    ''')

    # Insertion de données initiales
    cursor.execute('INSERT OR IGNORE INTO Film (film, affiche) VALUES (?, ?)', ('300', 'image1'))
    cursor.execute('INSERT OR IGNORE INTO Film (film, affiche) VALUES (?, ?)', ('A.I.', 'image2'))
    cursor.execute('INSERT OR IGNORE INTO Genre (genre) VALUES (?)', ('Action',))
    cursor.execute('INSERT OR IGNORE INTO Genre (genre) VALUES (?)', ('SF',))
    cursor.execute('INSERT OR IGNORE INTO Film_Genre (id_film, id_genre) VALUES (?, ?)', (1, 1))
    cursor.execute('INSERT OR IGNORE INTO Film_Genre (id_film, id_genre) VALUES (?, ?)', (2, 1))
    cursor.execute('INSERT OR IGNORE INTO Film_Genre (id_film, id_genre) VALUES (?, ?)', (2, 2))

    conn.commit()
    conn.close()

# Affichage des données des clients
def show_customers():
    conn = sqlite3.connect('Film.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM Film')
    Film = cursor.fetchall()
    conn.close()

    listbox.delete(0, tk.END)
    for film in Film:
        listbox.insert(tk.END, f"ID: {film[0]}, Name: {film[1]}, Affiche: {film[2]}")

# Affichage des commandes pour un client sélectionné
def show_orders():
    selected = listbox.curselection()
    if not selected:
        messagebox.showwarning("Selection Error", "Please select a film first.")
        return
    
    id_film = listbox.get(selected).split(',')[0].split(':')[1].strip()

    conn = sqlite3.connect('Film.db')
    cursor = conn.cursor()
    cursor.execute('''
    SELECT Genre.id, Genre.genre
    FROM Genre
    INNER JOIN Film_Genre ON Film_Genre.id_genre = Genre.id
    WHERE Film_Genre.id_film = ?
    ''', (id_film,))
    Genre = cursor.fetchall()
    conn.close()

    listbox.delete(0, tk.END)
    for genre in Genre:
        listbox.insert(tk.END, f"Genre ID: {genre[0]}, Genre: {genre[1]}")

# Configuration de l'interface utilisateur Tkinter
def create_ui():
    global listbox
    root = tk.Tk()
    root.title("Simple Database Viewer")

    frame = tk.Frame(root)
    frame.pack(padx=10, pady=10)

    listbox = tk.Listbox(frame, width=50, height=15)
    listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    scrollbar = tk.Scrollbar(frame, orient=tk.VERTICAL)
    scrollbar.config(command=listbox.yview)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    listbox.config(yscrollcommand=scrollbar.set)

    button_frame = tk.Frame(root)
    button_frame.pack(padx=10, pady=5)

    btn_show_customers = tk.Button(button_frame, text="Show Customers", command=show_customers)
    btn_show_customers.pack(side=tk.LEFT, padx=5)

    btn_show_orders = tk.Button(button_frame, text="Show Orders", command=show_orders)
    btn_show_orders.pack(side=tk.LEFT, padx=5)

    root.mainloop()

# Initialisation de la base de données et démarrage de l'interface
if __name__ == '__main__':
    # init_db()
    create_ui()
"""
