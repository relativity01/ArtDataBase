import sqlite3
import os
import sys
from pathlib import Path

query ="""
-- Pure Percentile Debug Version
SELECT
    film.id_film,
    coeff.press,
    coeff.rating,
    coeff.mean_rating,
    coeff.percentile,
    coeff.rating_coeff,
    CASE
        WHEN Total_Sum IS NULL THEN NULL
        ELSE ROUND(Total_Sum, 1)
    END AS Total_Sum_2
FROM
    film
    LEFT JOIN (
        SELECT
            a.id_film,
            AVG(coeff.rating_coeff) AS Total_Sum
        FROM
            film a
            LEFT JOIN (
                -- Pure percentile approach - scale independent
                SELECT
                    ap.id_film,
                    p.press,
                    ap.rating,
                    avg_r.Mean_Rating as mean_rating,
                    -- Percentile within each press source (0 to 1)
                    PERCENT_RANK() OVER (PARTITION BY p.id_press ORDER BY ap.rating) as percentile,
                    -- Convert percentile to score: 0-100 scale, centered at 50
                    (PERCENT_RANK() OVER (PARTITION BY p.id_press ORDER BY ap.rating)) * 100 AS rating_coeff
                FROM
                    film__press ap
                    INNER JOIN press p ON ap.id_press = p.id_press
                    INNER JOIN (
                        -- Still calculate mean for reference (not used in scoring)
                        SELECT
                            p2.id_press,
                            p2.press,
                            AVG(ap2.rating) AS Mean_Rating
                        FROM
                            film__press ap2
                            INNER JOIN press p2 ON ap2.id_press = p2.id_press
                        WHERE
                            p2.press <> 'Personal'
                        GROUP BY
                            p2.id_press,
                            p2.press
                    ) avg_r ON p.id_press = avg_r.id_press
                WHERE
                    p.press <> 'Personal'
            ) AS coeff ON a.id_film = coeff.id_film
        GROUP BY
            a.id_film
    ) AS total_sum ON film.id_film = total_sum.id_film
    -- Add the detailed coefficient data for debugging
    LEFT JOIN (
        SELECT
            ap.id_film,
            p.press,
            ap.rating,
            avg_r.Mean_Rating as mean_rating,
            PERCENT_RANK() OVER (PARTITION BY p.id_press ORDER BY ap.rating) as percentile,
            (PERCENT_RANK() OVER (PARTITION BY p.id_press ORDER BY ap.rating)) * 100 AS rating_coeff
        FROM
            film__press ap
            INNER JOIN press p ON ap.id_press = p.id_press
            INNER JOIN (
                SELECT
                    p2.id_press,
                    p2.press,
                    AVG(ap2.rating) AS Mean_Rating
                FROM
                    film__press ap2
                    INNER JOIN press p2 ON ap2.id_press = p2.id_press
                WHERE
                    p2.press <> 'Personal'
                GROUP BY
                    p2.id_press,
                    p2.press
            ) avg_r ON p.id_press = avg_r.id_press
        WHERE p.press <> 'Personal'
    ) AS coeff ON film.id_film = coeff.id_film
WHERE film.id_film = 411  -- Your excellent film
ORDER BY coeff.press;
"""

current_directory = Path(__file__).parent.resolve()
utils_directory = current_directory / "Utils"
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
parent_directory = os.path.dirname(current_directory)
grand_parent_directory = os.path.dirname(parent_directory)
sys.path.extend([str(utils_directory), str(current_directory)])


db_directory = os.path.join(parent_directory, "Ressources", "Film")
db_path = os.path.join(db_directory, "film.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute(query)
rows = cursor.fetchall()

for row in rows:
    print(row)

# letter_counter = word_counter = {}
# print(id(word_counter))
# print(id(letter_counter))

# letter_counter["aled"] = "ca marche"
# print(id(word_counter))
# print(id(letter_counter))


# # BAD - same list reused
# def bad_function(items=[]):
#     items.append("new")
#     return items

# print(bad_function())  # ['new']
# print(bad_function())  # ['new', 'new'] - oops!

# # GOOD - new list each time  
# def good_function(items=None):
#     if items is None:
#         items = []
#     items.append("new")
#     return items

# print(good_function())  # ['new']
# print(good_function())  # ['new'] - correct!


# import sqlite3
# import re
# from typing import List, Dict, Tuple, Set

# class WorkColumnSplitter:
#     def __init__(self, db_path: str):
#         self.db_path = db_path
#         self.conn = sqlite3.connect(db_path)
#         self.conn.row_factory = sqlite3.Row  # Enable column access by name
        
#     def __enter__(self):
#         return self
    
#     def __exit__(self, exc_type, exc_val, exc_tb):
#         self.conn.close()
    
#     def get_work_columns(self) -> List[str]:
#         """Get all column names from the work table."""
#         cursor = self.conn.cursor()
#         cursor.execute("PRAGMA table_info(work)")
#         return [col[1] for col in cursor.fetchall()]
    
#     def get_work_numbered_columns(self) -> Dict[str, List[str]]:
#         """
#         Find all work{i} columns where i > 1 and group them by base name.
#         Returns dict like {'work': ['work2', 'work3', 'work4']}
#         """
#         columns = self.get_work_columns()
#         grouped_columns = {}
        
#         for col in columns:
#             # Match pattern like work2, work3, etc. (but not work1 or work)
#             match = re.match(r'^(.+?)(\d+)$', col)
#             if match:
#                 base_name = match.group(1)
#                 number = int(match.group(2))
                
#                 if number > 1:  # Only process columns with number > 1
#                     if base_name not in grouped_columns:
#                         grouped_columns[base_name] = []
#                     grouped_columns[base_name].append(col)
        
#         return grouped_columns
    
#     def get_foreign_tables(self) -> List[str]:
#         """Get all table names that have id_work as a foreign key."""
#         cursor = self.conn.cursor()
        
#         # Get all tables in the database
#         cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
#         all_tables = [row[0] for row in cursor.fetchall()]
        
#         foreign_tables = []
        
#         # Check each table for id_work column
#         for table in all_tables:
#             if table == 'work':  # Skip the main work table
#                 continue
                
#             try:
#                 cursor.execute(f"PRAGMA table_info({table})")
#                 columns = [col[1] for col in cursor.fetchall()]
#                 if 'id_work' in columns:
#                     foreign_tables.append(table)
#             except sqlite3.Error:
#                 continue
        
#         return foreign_tables
    
#     def find_rows_to_split(self, work_columns: Dict[str, List[str]]) -> List[Dict]:
#         """Find all rows that have data in work{i} columns where i > 1."""
#         cursor = self.conn.cursor()
#         rows_to_split = []
        
#         for base_name, numbered_columns in work_columns.items():
#             # Create a condition to check if any of the numbered columns have non-null values
#             conditions = []
#             for col in numbered_columns:
#                 conditions.append(f"{col} IS NOT NULL AND {col} != ''")
            
#             if conditions:
#                 where_clause = " OR ".join(conditions)
#                 query = f"SELECT * FROM work WHERE {where_clause}"
                
#                 cursor.execute(query)
#                 rows = cursor.fetchall()
                
#                 for row in rows:
#                     row_dict = dict(row)
                    
#                     # Find which numbered columns have data
#                     columns_with_data = []
#                     for col in numbered_columns:
#                         if row_dict[col] is not None and row_dict[col] != '':
#                             columns_with_data.append(col)
                    
#                     if columns_with_data:
#                         rows_to_split.append({
#                             'id_work': row['id_work'],
#                             'base_name': base_name,
#                             'columns_with_data': columns_with_data,
#                             'row_data': row_dict
#                         })
        
#         return rows_to_split
    
#     def create_new_work_entries(self, rows_to_split: List[Dict]) -> Dict[int, List[int]]:
#         """
#         Create new work entries for each work{i} column that has data.
#         Returns mapping of old_id_work -> [new_id_work_list]
#         """
#         cursor = self.conn.cursor()
#         all_work_columns = self.get_work_columns()
#         id_mapping = {}
        
#         for row_info in rows_to_split:
#             old_id = row_info['id_work']
#             base_name = row_info['base_name']
#             columns_with_data = row_info['columns_with_data']
#             row_data = row_info['row_data'].copy()
            
#             new_ids = []
            
#             # Create a new entry for each work{i} column that has data
#             for col in columns_with_data:
#                 # Prepare the data for the new entry
#                 new_row_data = row_data.copy()
                
#                 # Set the base column (e.g., 'work') to the value from work{i}
#                 new_row_data[base_name] = row_data[col]
                
#                 # Clear all the numbered columns (work2, work3, etc.)
#                 for numbered_col in columns_with_data:
#                     if numbered_col in new_row_data:
#                         new_row_data[numbered_col] = None
                
#                 # Remove id_work since it's auto-increment
#                 del new_row_data['id_work']
                
#                 # Create the INSERT statement
#                 columns = ', '.join(new_row_data.keys())
#                 placeholders = ', '.join(['?' for _ in new_row_data.values()])
                
#                 cursor.execute(
#                     f"INSERT INTO work ({columns}) VALUES ({placeholders})",
#                     list(new_row_data.values())
#                 )
                
#                 new_id = cursor.lastrowid
#                 new_ids.append(new_id)
#                 print(f"Created new work entry: id={new_id}, {base_name}='{row_data[col]}' (from {col})")
            
#             if old_id not in id_mapping:
#                 id_mapping[old_id] = []
#             id_mapping[old_id].extend(new_ids)
            
#             # Update the original entry: clear the work{i} columns and keep only the base
#             update_data = {}
#             for col in columns_with_data:
#                 update_data[col] = None
            
#             if update_data:
#                 set_clause = ', '.join([f"{col} = ?" for col in update_data.keys()])
#                 cursor.execute(
#                     f"UPDATE work SET {set_clause} WHERE id_work = ?",
#                     list(update_data.values()) + [old_id]
#                 )
#                 print(f"Cleared work{{i}} columns in original entry: id={old_id}")
        
#         return id_mapping
    
#     def replicate_foreign_relationships(self, id_mapping: Dict[int, List[int]]):
#         """Replicate all foreign key relationships for the new work entries."""
#         foreign_tables = self.get_foreign_tables()
#         cursor = self.conn.cursor()
        
#         for table_name in foreign_tables:
#             print(f"Processing foreign table: {table_name}")
            
#             # Get table structure
#             cursor.execute(f"PRAGMA table_info({table_name})")
#             columns = [col[1] for col in cursor.fetchall()]
            
#             # For each old id_work that was split
#             for old_id, new_ids in id_mapping.items():
#                 # Get all rows that reference the old id_work
#                 cursor.execute(f"SELECT * FROM {table_name} WHERE id_work = ?", (old_id,))
#                 related_rows = cursor.fetchall()
                
#                 # For each related row, create copies for each new id_work
#                 for row in related_rows:
#                     row_dict = dict(row)
                    
#                     for new_id in new_ids:
#                         # Update the id_work to the new value
#                         row_dict['id_work'] = new_id
                        
#                         # Create INSERT statement (excluding any auto-increment primary key)
#                         insert_columns = [col for col in columns if not self.is_primary_key(table_name, col) or col == 'id_work']
#                         insert_data = {col: row_dict[col] for col in insert_columns}
                        
#                         columns_str = ', '.join(insert_data.keys())
#                         placeholders = ', '.join(['?' for _ in insert_data.values()])
                        
#                         cursor.execute(
#                             f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})",
#                             list(insert_data.values())
#                         )
                        
#                         print(f"  Replicated relationship: {table_name} -> new id_work={new_id}")
    
#     def is_primary_key(self, table_name: str, column_name: str) -> bool:
#         """Check if a column is a primary key (and likely auto-increment)."""
#         cursor = self.conn.cursor()
#         cursor.execute(f"PRAGMA table_info({table_name})")
        
#         for col_info in cursor.fetchall():
#             if col_info[1] == column_name and col_info[5] == 1:  # pk column is index 5
#                 return True
#         return False
    
#     def verify_results(self, original_rows: List[Dict], id_mapping: Dict[int, List[int]]):
#         """Print verification information about the splitting operation."""
#         cursor = self.conn.cursor()
        
#         print("\n" + "="*50)
#         print("VERIFICATION RESULTS")
#         print("="*50)
        
#         print("\nOriginal entries that were split:")
#         for row_info in original_rows:
#             old_id = row_info['id_work']
#             base_name = row_info['base_name']
#             columns_with_data = row_info['columns_with_data']
            
#             cursor.execute(f"SELECT {base_name} FROM work WHERE id_work = ?", (old_id,))
#             result = cursor.fetchone()
#             current_value = result[0] if result else None
            
#             print(f"  ID {old_id}: {base_name}='{current_value}', cleared columns: {columns_with_data}")
        
#         print("\nNew entries created:")
#         for old_id, new_ids in id_mapping.items():
#             for new_id in new_ids:
#                 cursor.execute("SELECT * FROM work WHERE id_work = ?", (new_id,))
#                 row = cursor.fetchone()
#                 if row:
#                     row_dict = dict(row)
#                     # Show non-null values
#                     values = {k: v for k, v in row_dict.items() if v is not None and v != '' and k != 'id_work'}
#                     print(f"  ID {new_id}: {values} (split from ID {old_id})")
        
#         print(f"\nTotal original entries processed: {len(set(row['id_work'] for row in original_rows))}")
#         print(f"Total new entries created: {sum(len(new_ids) for new_ids in id_mapping.values())}")
    
#     def split_work_entries(self):
#         """Main method to perform the work splitting operation."""
#         try:
#             self.conn.execute("BEGIN TRANSACTION")
            
#             print("Analyzing work table structure...")
#             work_columns = self.get_work_numbered_columns()
            
#             if not work_columns:
#                 print("No work{i} columns found where i > 1.")
#                 return
            
#             print(f"Found work{{i}} columns: {work_columns}")
            
#             print("\nFinding rows with data in work{i} columns...")
#             rows_to_split = self.find_rows_to_split(work_columns)
            
#             if not rows_to_split:
#                 print("No rows found with data in work{i} columns.")
#                 return
            
#             print(f"Found {len(rows_to_split)} rows to split.")
            
#             print("\nCreating new work entries...")
#             id_mapping = self.create_new_work_entries(rows_to_split)
            
#             print("\nReplicating foreign key relationships...")
#             self.replicate_foreign_relationships(id_mapping)
            
#             print("\nCommitting changes...")
#             self.conn.commit()
            
#             # Verify results
#             self.verify_results(rows_to_split, id_mapping)
            
#             print("\n✅ Work splitting completed successfully!")
            
#         except Exception as e:
#             print(f"\n❌ Error occurred: {e}")
#             print("Rolling back changes...")
#             self.conn.rollback()
#             raise

# # Usage example
# def main():
#     # Replace 'your_database.db' with your actual database path
#     db_path = 'work.db'
    
#     # Create a backup first (recommended)
#     import shutil
#     backup_path = 'backup.db'
#     shutil.copy2(db_path, backup_path)
#     print(f"Created backup: {backup_path}")
    
#     # Perform the splitting operation
#     with WorkColumnSplitter(db_path) as splitter:
#         splitter.split_work_entries()

# if __name__ == "__main__":
#     main()










# import sqlite3

# def fix_work_to_draw_foreign_key(db_path):
#     conn = sqlite3.connect(db_path)
#     cursor = conn.cursor()
    
    
#     print(cursor.execute(f"PRAGMA table_info(work__to_draw)").fetchall())
#     print(cursor.execute(f"PRAGMA foreign_key_list(work__to_draw);").fetchall())

#     cursor.execute("PRAGMA foreign_keys = OFF")  # Disable temporarily

#     # 1. Rename the broken table
#     cursor.execute("ALTER TABLE work__to_draw RENAME TO work__to_draw_old")

#     # 2. Recreate the table with the correct foreign key
#     cursor.execute("""
#                 CREATE TABLE IF NOT EXISTS work__to_draw (
#                 id_work INTEGER,
#                 id_to_draw INTEGER,
#                 PRIMARY KEY (id_work, id_to_draw),
#                 FOREIGN KEY (id_work) REFERENCES work(id_work) ON DELETE CASCADE,
#                 FOREIGN KEY (id_to_draw) REFERENCES to_draw(id_to_draw) ON DELETE CASCADE
#                 )
#     """)

#     # 3. Copy data from the old table
#     cursor.execute("""
#         INSERT INTO work__to_draw (id_work)
#         SELECT id_work FROM work__to_draw_old
#     """)

#     # If there were other columns, list them explicitly:
#     # INSERT INTO work__to_draw (id_work, status, priority)
#     # SELECT id_work, status, priority FROM work__to_draw_old

#     # 4. Drop the old broken table
#     cursor.execute("DROP TABLE work__to_draw_old")

#     cursor.execute("PRAGMA foreign_keys = ON")  # Re-enable
#     print(cursor.execute(f"PRAGMA table_info(work__to_draw)").fetchall())
#     print(cursor.execute(f"PRAGMA foreign_key_list(work__to_draw);").fetchall())
#     conn.commit()
#     conn.close()
    

# # Run it
# fix_work_to_draw_foreign_key("work.db")






# import os

# current_file_path = os.path.abspath(__file__)
# current_directory = os.path.dirname(current_file_path)

# def rename_files(directory):
#     valid_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.heic', '.mp4', '.avi', '.mov', '.mkv', '.txt'}
    
#     for filename in os.listdir(directory):
#         file_path = os.path.join(directory, filename)
        
#         if os.path.isdir(file_path):
#             continue
        
#         base, ext = os.path.splitext(filename)
        
#         if "..." in base:
#             new_name = base.replace("...","___") + ext
#             new_path = os.path.join(directory, new_name)
#             print(new_path)
            
#             os.rename(file_path, new_path)
#             print(f"Renamed: {filename} -> {new_name}")

# target_directory = os.path.join(current_directory,"Image", 'jdownload - Insta 2 X 2 Tumblr Pixiv')
             
# rename_files(target_directory)


# import sqlite3
# import sys

# # Path to the database
# db_path = "work.db"

# # Connect to the database
# conn = sqlite3.connect(db_path)
# cursor = conn.cursor()

# # # Query to fetch artist data
# # # query = """
# # # SELECT artist.id_artist, artist__site.website
# # # FROM artist__site
# # # JOIN artist ON artist__site.id_artist = artist.id_artist
# # # JOIN site ON artist__site.id_site = site.id_site
# # # AND site.site = 'Bluesky'
# # # ORDER BY artist.id_artist
# # # """

# query = """
#             SELECT artist.id_artist, artist__site.website
#             FROM artist__site
#             JOIN artist ON artist__site.id_artist = artist.id_artist
#             JOIN site ON artist__site.id_site = site.id_site
#             WHERE artist.id_artist != 1
#             AND artist__site.download_from = True
#             AND site.site = 'Artstation'
#             ORDER BY artist.id_artist ASC
# """

# # Fetch data
# records = cursor.execute(query).fetchall()
# print(records)
# # sys.exit()
# # Process each record
# updated_data = []
# for artist_id, url in records:
#     if not url.startswith("https://www.artstation.com/"):
#         username = url.split("https://")[1].split(".artstation.com/")[0]
#         new_url = f"https://www.artstation.com/{username}"
#         updated_data.append((new_url, artist_id))

# # Update the database with new URLs
# update_query = "UPDATE artist__site SET website = ? WHERE id_artist = ?"
# cursor.executemany(update_query, updated_data)

# # Commit changes and close the connection
# conn.commit()


# records = cursor.execute(query).fetchall()
# print(records)

# conn.close()

# print("URLs updated successfully!")




# import subprocess
# import os

# import subprocess

# # Replace 'wfdownloader-cli' with the actual CLI command if available
# command = [
#     "wfdownloader-cli",
#     "--input", "input_links.txt",  # File with download links
#     "--output", "downloaded_files/",
#     "--option", "additional_options"
# ]

# result = subprocess.run(command, capture_output=True, text=True)

# if result.returncode == 0:
#     print("Download completed successfully!")
# else:
#     print(f"Error: {result.stderr}")

# # # Usage example
# # downloader = WFDownloader("C:/Users/remot/AppData/Local/WFDownloaderApp/WFDownloaderApp.exe")
# # success, message = downloader.download(
# #     url="https://bsky.app/profile/loveisintheaira.bsky.social",
# #     output_dir="C:/Users/remot/Downloads"
# # )




# import json
# from selenium import webdriver
# import time

# # Start ChromeDriver
# chrome = webdriver.Chrome()

# # Navigate to the target website
# chrome.get("https://www.artstation.com")

# cookies = [{"domain":".www.artstation.com","expirationDate":1770051962.085827,"hostOnly":False,"httpOnly":False,"name":"G_ENABLED_IDPS","path":"/","sameSite":"unspecified","secure":False,"session":False,"storeId":"0","value":"google","index":0,"isSearch":False},{"domain":".www.artstation.com","expirationDate":1767028822,"hostOnly":False,"httpOnly":False,"name":"__stripe_mid","path":"/","sameSite":"strict","secure":True,"session":False,"storeId":"0","value":"bbde5e63-3ba7-451b-ada8-8f5ef130b92cbdf582","index":1,"isSearch":False},{"domain":".artstation.com","expirationDate":1735493756.786612,"hostOnly":False,"httpOnly":True,"name":"__cf_bm","path":"/","sameSite":"no_restriction","secure":True,"session":False,"storeId":"0","value":"Yx8Q_RMMApjvgBQFWBx0bVpIVe96FIk9AGXEmbSASQs-1735491958-1.0.1.1-NiObeSj2qefJCJvsW0Mcibuv9unVjj63wj355UAlx2_Xm2HSZH6S3pqymv8YWMs.VYEFR4q5K8Or6_VSmclHLT1DVS7R226PckoEttdsp4s","index":2,"isSearch":False},{"domain":".www.artstation.com","expirationDate":1735494622,"hostOnly":False,"httpOnly":False,"name":"__stripe_sid","path":"/","sameSite":"strict","secure":True,"session":False,"storeId":"0","value":"df624634-c68d-46be-940f-0c7b3edcf9e60605b0","index":3,"isSearch":False},{"domain":".artstation.com","expirationDate":1735752021.54013,"hostOnly":False,"httpOnly":True,"name":"ArtStationSessionCookie","path":"/","sameSite":"lax","secure":True,"session":False,"storeId":"0","value":"IjUyYjIxMTFmLTJkYWQtNDRhMC1iZjc2LWU4MTRkNjgwYzFlOSI%3D--ea803c966e577c2e22d38d85943e6159161023ea1a5818e407437cfd647aedb4","index":4,"isSearch":False},{"domain":".www.artstation.com","hostOnly":False,"httpOnly":True,"name":"PRIVATE-CSRF-TOKEN","path":"/","sameSite":"lax","secure":True,"session":True,"storeId":"0","value":"dIG0mjOmzloTQSCiiaE6ojqYdxKe7%2FNIObzLlJC0NTY%3D","index":5,"isSearch":False},{"domain":".artstation.com","expirationDate":1735498227.324772,"hostOnly":False,"httpOnly":True,"name":"_ArtStation_session","path":"/","sameSite":"unspecified","secure":True,"session":False,"storeId":"0","value":"SEowNFJ4UTExYXBoYWorUmRONStTN2Uvc2lnYTB1L1FLSVNIT3VSMTlsU3NjSnFQT3FzV3lISkpudUVOb0RxTzRYcEZVeU5hT1BPQXcvTXVZa25uMkE9PS0tVmIyblh6WnJvNEVXNzcwc2ZQekpuQT09--4b4e0422f7cf752b7743bf6b674e270369a21885","index":6,"isSearch":False}]

# def sanitize_cookies(cookies):
#     sanitized_cookies = []
#     for cookie in cookies:
#         # Fix invalid 'sameSite' attribute
#         if cookie.get("sameSite") not in ["Strict", "Lax", "None"]:
#             cookie["sameSite"] = "Lax"  # Default to a valid value
#         # Remove unnecessary attributes for Selenium
#         cookie.pop("storeId", None)
#         cookie.pop("isSearch", None)
#         cookie.pop("index", None)
#         # Add sanitized cookie
#         sanitized_cookies.append(cookie)
#     return sanitized_cookies

# sanitized_cookies = sanitize_cookies(cookies)

# for cookie in sanitized_cookies:
#     try:
#         chrome.add_cookie(cookie)
#     except Exception as e:
#         print(f"Failed to add cookie {cookie['name']}: {e}")

# chrome.refresh()
  
# time.sleep(100)