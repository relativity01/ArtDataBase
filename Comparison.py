import customtkinter as ctk
import sqlite3
from Main import Main, DB_initialization

class ComparisonMain(Main):
    def __init__(self, master, db_name1, db_name2):
        self.master = master
        self.db_name1 = db_name1
        self.db_name2 = db_name2
        self.db_name3 = "difference"
        
        # Initialize the databases
        self.db1 = DB_initialization(f"{db_name1}.db")
        self.db2 = DB_initialization(f"{db_name2}.db")
        
        # Create the difference database
        self.create_difference_db()
        
        # Initialize the UI using the parent class
        super().__init__(master, self.db_name3)

    def create_difference_db(self):
        # Connect to the difference database
        self.diff_conn = sqlite3.connect(f"{self.db_name3}.db")
        self.diff_cursor = self.diff_conn.cursor()

        # Get the schema from one of the databases (assuming they have the same schema)
        self.db1.cursor.execute("SELECT sql FROM sqlite_master WHERE type='table'")
        tables = self.db1.cursor.fetchall()

        # Create the same tables in the difference database
        for table in tables:
            self.diff_cursor.execute(table[0])

        # Compare and populate the difference database
        self.compare_and_populate()

        self.diff_conn.commit()
        self.diff_conn.close()

    def compare_and_populate(self):
        # Get all table names
        self.db1.cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [table[0] for table in self.db1.cursor.fetchall()]

        for table in tables:
            # Get all rows from both databases
            self.db1.cursor.execute(f"SELECT * FROM {table}")
            rows1 = set(map(tuple, self.db1.cursor.fetchall()))

            self.db2.cursor.execute(f"SELECT * FROM {table}")
            rows2 = set(map(tuple, self.db2.cursor.fetchall()))

            # Find differences
            differences = rows1.symmetric_difference(rows2)

            # Insert differences into the difference database
            i=1
            for row in differences:
                placeholders = ','.join(['?' for _ in row])
                print(f"INSERT INTO {table} VALUES ({placeholders})", row)
                if i%2==0 : self.diff_cursor.execute(f"INSERT INTO {table} VALUES ({placeholders})", row)
                i+=1

    # def show_choose_db(self):
    #     self.ui_manager.clear()
    #     self.initialisation()

    #     label = ctk.CTkLabel(self.master, text=f"Comparison Results: {self.db_name1} vs {self.db_name2}", font=self.font_title)
    #     label.pack(pady=20)

    #     button_groups = {
    #         "View Differences": lambda: self.show_differences(),
    #     }
        
    #     self.navigation_manager.navigate_to(self.show_menu_helper, button_groups)
    #     self.show_menu_helper(button_groups, show_choose_db=False)

    def show_differences(self):
        # Implement a method to display the differences
        pass

# Usage
if __name__ == "__main__":
    root = ctk.CTk()
    # ComparisonMain(root, "work", "work2")
    app = Main(root, db_name="difference")
    app.run()