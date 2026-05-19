import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

# Configuration de la base de données SQLite
def init_db():
    conn = sqlite3.connect('my_database.db')
    cursor = conn.cursor()

    # Création de la table Customers
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE
    )
    ''')

    # Création de la table Orders
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product TEXT NOT NULL,
        quantity INTEGER NOT NULL
    )
    ''')

    # Création de la table Customers_Orders avec des clés étrangères liées à Customers et Orders
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Customers_Orders (
        customer_id INTEGER,
        orders_id INTEGER,
        FOREIGN KEY(customer_id) REFERENCES Customers(id),
        FOREIGN KEY(orders_id) REFERENCES Orders(id)
    )
    ''')

    # Insertion de données initiales
    cursor.execute('INSERT OR IGNORE INTO Customers (name, email) VALUES (?, ?)', ('John Doe', 'john@example.com'))
    cursor.execute('INSERT OR IGNORE INTO Customers (name, email) VALUES (?, ?)', ('Jane Smith', 'jane@example.com'))
    cursor.execute('INSERT OR IGNORE INTO Orders (product, quantity) VALUES (?, ?)', ('Laptop', 1))
    cursor.execute('INSERT OR IGNORE INTO Orders (product, quantity) VALUES (?, ?)', ('Phone', 2))
    cursor.execute('INSERT OR IGNORE INTO Customers_Orders (customer_id, orders_id) VALUES (?, ?)', (1, 1))
    cursor.execute('INSERT OR IGNORE INTO Customers_Orders (customer_id, orders_id) VALUES (?, ?)', (2, 2))

    conn.commit()
    conn.close()

# Affichage des données des clients
def show_customers():
    conn = sqlite3.connect('my_database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM Customers')
    customers = cursor.fetchall()
    conn.close()

    listbox.delete(0, tk.END)
    for customer in customers:
        listbox.insert(tk.END, f"ID: {customer[0]}, Name: {customer[1]}, Email: {customer[2]}")

# Affichage des commandes pour un client sélectionné
def show_orders():
    selected = listbox.curselection()
    if not selected:
        messagebox.showwarning("Selection Error", "Please select a customer first.")
        return
    
    customer_id = listbox.get(selected).split(',')[0].split(':')[1].strip()

    conn = sqlite3.connect('my_database.db')
    cursor = conn.cursor()
    cursor.execute('''
    SELECT Orders.id, Orders.product, Orders.quantity 
    FROM Orders
    LEFT JOIN Customers_Orders ON Customers_Orders.orders_id = Orders.id
    WHERE Customers_Orders.customer_id = ?
    ''', (customer_id,))
    orders = cursor.fetchall()
    conn.close()

    listbox.delete(0, tk.END)
    for order in orders:
        listbox.insert(tk.END, f"Order ID: {order[0]}, Product: {order[1]}, Quantity: {order[2]}")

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
    init_db()
    create_ui()
