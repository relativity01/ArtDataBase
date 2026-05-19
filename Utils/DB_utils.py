import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import sys

class DB:
    """
    Permet de contrôler les bases de données
    
    Paramètre:
    db_path (str): Le chemin vers le fichier de la base de données SQLite.
    """
    def __init__(self, db_path):
        self.connect = sqlite3.connect(db_path)
        self.cursor = self.connect.cursor()
        
    def commit(self):
        self.connect.commit()
        
    def execute_query(self, query, params=None, fetchall=False):
        if params:
            self.cursor.execute(query, params)
        else:
            self.cursor.execute(query)
        self.commit()
        if fetchall:
            results = self.cursor.fetchall()
            return results
            
    def fetch_query(self, query, params=None):
        return self.execute_query(query, params=params, fetchall=True)

    def create_table(self, table_name, columns):
        columns_definition = ", ".join([f"{col} {type}" for col, type in columns.items()])
        query = f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_definition})"
        self.execute_query(query)
    
    def drop_table(self, table_name):
        query = f"DROP TABLE IF EXISTS {table_name}"
        self.execute_query(query)
        
        
class Table(DB):
    def __init__(self, db_path, table_name):
        super().__init__(db_path)
        self.table_name = table_name

    def insert(self, data):
        if isinstance(data, dict):
            columns = ", ".join(data.keys())
            placeholders = ", ".join(["?"] * len(data))
            query = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})"
            self.execute_query(query, tuple(data.values()))
        elif isinstance(data,list):
            placeholders = ", ".join(["?"] * len(data))
        query = f"INSERT INTO {self.table_name} VALUES ({placeholders})"
        self.execute_query(query, tuple(data))

    def update(self, data, conditions):
        set_clause = ", ".join([f"{col} = ?" for col in data.keys()])
        where_clause = " AND ".join([f"{col} = ?" for col in conditions.keys()])
        query = f"UPDATE {self.table_name} SET {set_clause} WHERE {where_clause}"
        self.execute_query(query, tuple(data.values()) + tuple(conditions.values()))

    def delete(self, conditions):
        where_clause = " AND ".join([f"{col} = ?" for col in conditions.keys()])
        query = f"DELETE FROM {self.table_name} WHERE {where_clause}"
        self.execute_query(query, tuple(conditions.values()))

    def select(self, columns='*', conditions=None):
        query = f"SELECT {columns} FROM {self.table_name}"
        if conditions:
            where_clause = " AND ".join([f"{col} = ?" for col in conditions.keys()])
            query += f" WHERE {where_clause}"
            self.connect()
            self.cursor.execute(query, tuple(conditions.values()))
        else:
            self.connect()
            self.cursor.execute(query)
        return self.cursor.fetchall()

    def count(self, conditions=None):
        query = f"SELECT COUNT(*) FROM {self.table_name}"
        if conditions:
            where_clause = " AND ".join([f"{col} = ?" for col in conditions.keys()])
            query += f" WHERE {where_clause}"
            self.connect()
            self.cursor.execute(query, tuple(conditions.values()))
        else:
            self.connect()
            self.cursor.execute(query)
        return self.cursor.fetchone()[0]



def print_all_tables_and_columns(db_path):
    """
    Affiche toutes les tables d'une base de données SQLite, 
    ainsi que leurs colonnes et les données associées.
    
    Paramètre:
    db_path (str): Le chemin vers le fichier de la base de données SQLite.
    """
    # Se connecter à la base de données SQLite
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Récupérer la liste de toutes les tables dans la base de données
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    # Parcourir toutes les tables
    for table in tables:
        table_name = table[0]
        print(f"\nTable: {table_name}")
        
        # Récupérer la liste des colonnes de la table actuelle
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        
        column_names = [column[1] for column in columns]
        print(f"Colonnes: {', '.join(column_names)}")
        
        for row in cursor.execute(f"SELECT * FROM {table_name}"):
            print(row)
        
