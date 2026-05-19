import os

current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)

def rename_files(directory):
    valid_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.heic', '.mp4', '.avi', '.mov', '.mkv', '.txt'}
    
    for filename in os.listdir(directory):
        file_path = os.path.join(directory, filename)
        
        if os.path.isdir(file_path):
            continue
        
        base, ext = os.path.splitext(filename)
        
        if "..." in base:
            new_name = base.replace("...","___") + ext
            new_path = os.path.join(directory, new_name)
            print(new_path)
            
            os.rename(file_path, new_path)
            print(f"Renamed: {filename} -> {new_name}")

target_directory = os.path.join(current_directory,"Image", 'jdownload - Insta 2 X 2 Tumblr Pixiv')
             
rename_files(target_directory)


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