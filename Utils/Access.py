import pyodbc

import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
parent_directory = os.path.dirname(current_directory)
grand_parent_directory = os.path.dirname(parent_directory)
utils_directory = os.path.join(current_directory, "Utils")
sys.path.insert(1, utils_directory)
sys.path.insert(1, current_directory)

from DB_utils import Table, DB, print_all_tables_and_columns


def export_from_access (database_path):

    # Create the connection string
    print(database_path, os.path.exists(database_path))
    conn_str = (
        r'DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};'
        r'DBQ=' + database_path + ';'
    )

    # Connect to the Access database
    conn = pyodbc.connect(conn_str)

    # print_all_tables_and_columns("test.db")

    return print_all_tables_and_columns(None, conn=conn)



if __name__ == "__main__":# Utilisation
    database_path = os.path.join(grand_parent_directory, "Access", "Jeux Video.accdb")
    export = export_from_access(database_path)
    # print(export)
