import pyodbc

# Define the path to your MS Access database
database_path = r'C:/Users/remot/Bureau/Access 17-08/Artistes.accdb'

# Create the connection string
conn_str = (
    r'DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};'
    r'DBQ=' + database_path + ';'
)

# Connect to the Access database
conn = pyodbc.connect(conn_str)

# Create a cursor to interact with the database
cursor = conn.cursor()

# Example: Read data from a table
cursor.execute('SELECT * FROM artiste')

# Fetch all rows
rows = cursor.fetchall()

# Print the results
for row in rows:
    print(row)

# Close the connection
conn.close()
