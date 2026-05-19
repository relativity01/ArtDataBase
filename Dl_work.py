import os
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from urllib.parse import urlparse, unquote
import hashlib
import time
import sys
import traceback
from datetime import datetime
import myjdapi


import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
utils_directory = os.path.join(current_directory, "Utils")
sys.path.insert(1, utils_directory)
sys.path.insert(1, current_directory)

class Dl_work():
    def __init__(self, main):
        self.main = main
        self.history_file_path = os.path.join(current_directory,"history.txt")
        self.author_no_download_file_path = os.path.join(current_directory,"author_no_download.txt")
        self.download_directory_path = os.path.join(current_directory, "Image", "Other")
        # self.site_perso_list = ["Threads"]
        # self.site_perso_list = ["Artstation"]
        # self.site_perso_list = ["Deviantart"] 
        self.site_perso_list = ["Site Perso", "Site Perso 2", "Site Perso 3", "Site Perso 4", "Site Perso 5", "Site Perso 6"]
        # self.site_perso_list = ["Site Perso", "Site Perso 2", "Site Perso 3", "Site Perso 4", "Site Perso 5", "Site Perso 6", "Threads", "Artstation"]
        self.site_to_download = ["Deviantart"]  # ["Pixiv", "Tumblr", "X 2", "Instagram 2"] ["X", "Instagram"], "Deviantart"
        
    def dl_work(self):
        # Set credentials for My.JDownloader
        EMAIL = "endowment_five922@simplelogin.com"
        PASSWORD = "OrMYtt2gL$15&FFhAkwUDng*Q"
        APP_KEY = "my-app-key"

        # Initialize and connect
        jd = myjdapi.Myjdapi()
        jd.set_app_key(APP_KEY)
        jd.connect(EMAIL, PASSWORD)

        # Get the JDownloader device
        device_name = "JDownloader@Drake" 
        device_name = "JDownloader@Drake_PC"  
        self.device = jd.get_device(device_name)

        self.device.linkgrabber.clear_list()

                    
        try:
            with open(self.history_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()  # Read all lines once
                self.history = set(line.strip() for line in lines[1:])
        except FileNotFoundError:
            self.history = set()

        # Ajouter la date à la première ligne du fichier "history.txt"
        current_date = datetime.now().strftime('%Y-%m-%d')
        with open(self.history_file_path, 'w', encoding='utf-8') as f:
            f.write(f"Script executed the : {current_date}\n")  # Première ligne
            f.write("\n".join(self.history) + "\n")  # Réécrire l'historique existant (mis à jour plus tard)
        with open(self.author_no_download_file_path, 'w', encoding='utf-8') as f:
            f.write(f"Script executed the : {current_date}\n")
        

        # Path to your Chrome profile (replace with your actual profile path)
        chrome_profile_path = "C:/Users/remot/AppData/Local/Google/Chrome/User Data/Default"

        # Set up Chrome options to use the existing profile
        chrome_options = Options()
        chrome_options.add_argument(f"user-data-dir={chrome_profile_path}")
        chrome = webdriver.Chrome()
        chrome.get("https://www.google.fr/") 
        chrome.execute_script("window.open('');")
        chrome.switch_to.window(chrome.window_handles[-1])

        query = """
            SELECT DISTINCT site.site
            FROM artist__site
            JOIN artist ON artist__site.id_artist = artist.id_artist
            JOIN site ON artist__site.id_site = site.id_site
            AND artist__site.download_from = True
            ORDER BY site.site ASC
            """
        sites_with_download_from = self.main.db_manager.cursor.execute(query).fetchall()
        sites_with_download_from = self.site_to_download
        for site in sites_with_download_from[0:]:
            print(site)

            query = f"""
                SELECT artist__site.website, site.site, artist.id_artist
                FROM artist__site
                JOIN artist ON artist__site.id_artist = artist.id_artist
                JOIN site ON artist__site.id_site = site.id_site
                WHERE artist.id_artist != 1
                AND artist__site.download_from = True
                AND site.site = '{site}'
                ORDER BY artist.id_artist ASC"""
            
            artist_sites_raw = self.main.db_manager.cursor.execute(query).fetchall()
            
            self.website_to_site_dict = {}
            self.website_to_id_artist_dict = {}
            
            for artist_sites in artist_sites_raw:
                self.website_to_site_dict[artist_sites[0]] = artist_sites[1]
                self.website_to_id_artist_dict[artist_sites[0]] = artist_sites[2]
            
            print("self.website_to_site_dict", self.website_to_site_dict)

            # Step 1: Read URLs
            urls = self.website_to_site_dict.keys()

            # Step 2: Send URLs to JDownloader
            for url in urls:
                print("main_url", url)
                self.url = url
                # if self.website_to_id_artist_dict[self.url] != 119 : continue # or  self.website_to_id_artist_dict[self.url] > 75 : continue # not in [93,95,99,101,102,105,107,117,118,119,121]: continue
                if self.website_to_site_dict[self.url] in ["Artstation", "Deviantart", "Threads"] or self.website_to_site_dict[self.url] in self.site_perso_list:
                    self.dl_despite_cloudflare(chrome)
                elif self.website_to_site_dict[self.url] in ["Bluesky"]:
                    self.dl_manually_with_wfdownloader()
                else : self.dl_classical(self.url)
            
            # sys.exit()
        chrome.quit()
                
        
    def dl_classical(self, device):        
        device = self.device
        device.linkgrabber.add_links([{"autostart": False, "links": self.url, "comment": self.url}])

        time_10s = 0
        while device.linkgrabber.is_collecting():
            time_10s+=1
            time.sleep(10)      
            print(f"Still Collecting links : {time_10s*10}s")
        print("Collecting finished")


        link_grab = device.linkgrabber.query_links()
        pckg_grab = device.linkgrabber.query_packages()

        # print(link_grab[0])
        # print(pckg_grab[0])
        # sys.exit()

        pckg_uuid_to_name_dict = {}
        pckg_uuid_to_hosts_dict = {}
        for pckg in pckg_grab:
            pckg_uuid_to_name_dict[pckg["uuid"]] = pckg["name"]
            pckg_uuid_to_hosts_dict[pckg["uuid"]] = pckg["hosts"]
            
                    
        # {'name': '2018-10-14_samkaat_1051519139205062656_Dpe_DsvW4AE4BSF.jpg', 'comment': 'https://x.com/samkaat/media?lang=fr', 'availability': 'ONLINE', 
        # 'packageUUID': 1734398197813, 'uuid': 1734398205169, 'url': 'https://pbs.twimg.com/media/Dpe_DsvW4AE4BSF.jpg', 'enabled': True}
        
        # {'onlineCount': 142, 'offlineCount': 0, 'saveTo': 'C:\\Users\\remot\\Bureau\\Git\\Customtkinter\\ArtDataBaseV38 - Img in artist\\Image\\jdownload', 'unknownCount': 0, 
        # 'hosts': ['x.com', 'youtube.com'], 'name': 'samkaat - media', 'childCount': 142, 
        # 'comment': 'I like to make things move 🎬 Former animator @dotemu on #WINDJAMMERS2 (out now!) among other things ✨', 'uuid': 1734398197813, 'bytesTotal': 60823006, 
        # 'enabled': True, 'tempUnknownCount': 0}

        # Listes pour conserver les UUIDs et packages à garder ou supprimer
        link_ids_to_keep = []
        link_ids_to_delete = []
        package_ids_to_keep = []
        package_ids_to_delete = []

        # Listes pour les nouveaux liens à garder (mettre dans history)
        garder = []

        # print(historique)
        for index_link, link in enumerate(link_grab, 1):
            original_url = link.get("comment", "") 
            if original_url[:8] != "https://": 
                continue
            
            # Construction de la représentation unique pour l'historique
            historique_entry = f"{link['url']}___{link['name']}"

            list = link["name"].split(".")
            extension = "."+list.pop()
            link_name = ".".join(list)

            if extension in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.heic', '.mp4', '.avi', '.mov', '.mkv']:
                if historique_entry in self.history:
                    link_ids_to_delete.append(link["uuid"])
                    package_ids_to_delete.append(link["packageUUID"])
                elif (
                    self.website_to_site_dict[original_url] == 'Site Perso'
                    # and (pckg_uuid_to_name_dict[link['packageUUID']] != "Fichiers divers"
                    and ("http links" not in pckg_uuid_to_hosts_dict[link["packageUUID"]]
                    or (
                        pckg_uuid_to_name_dict[link['packageUUID']] == "Fichiers divers"
                        and link["name"].endswith(".js"))
                    )
                ):
                    self.history.add(historique_entry)
                    link_ids_to_delete.append(link["uuid"])
                    package_ids_to_delete.append(link["packageUUID"])
                else:
                    garder.append(historique_entry)
                    self.history.add(historique_entry)
                    link_ids_to_keep.append(link["uuid"])
                    package_ids_to_keep.append(link["packageUUID"])
                
                if "youtube" in link["url"]:
                    print("carefull youtube", link)
                    id_artist = self.website_to_id_artist_dict[original_url]
                    youtube_id = link["url"].replace("https://www.youtube.com/watch?v=", "")
                    youtube_id = link["url"].replace("youtubev2://P1zighcAfC0/", "")
                    if "/" in youtube_id : 
                        print(youtube_id)
                        sys.exit()
                    device.linkgrabber.rename_link(link["uuid"], f"id_artist_{id_artist}---{youtube_id}"+3*"---"+'youtube'+f"{extension}")
                else : 
                    if self.website_to_site_dict[original_url] in ["Deviantart", "Deviantart 2", "Deviantart 3"]:   # https://www.deviantart.com/vyrhelle-vyrl/gallery/all
                        id_artist = self.website_to_id_artist_dict[original_url]
                        print(self.website_to_site_dict[original_url], link_name) # Ambre et Charnag by Vyrhelle-VyrL_872510840.jpg
                        link2 = link_name.split("_")[-1] # https://www.deviantart.com/vyrhelle-vyrl/art/Ambre-et-Charnag-872510840
                        link1 = link_name.split(" by")[0].replace(" ", "-").replace(".","").replace(";","").replace(",","").replace("?","").replace("!","")
                        link_url = link1 + "-" + link2
                        date, index = "", ""
                        device.linkgrabber.rename_link(link["uuid"], f"id_artist_{id_artist}---{link_url}---{date}---{index}---deviantart"+f"{extension}") 
                    elif self.website_to_site_dict[original_url] in ["Instagram", "Instagram 2", "Instagram 3"]: 
                        id_artist = self.website_to_id_artist_dict[original_url]
                        print(self.website_to_site_dict[original_url], link_name)
                        username, link_url, date, index = link_name.split("---")
                        device.linkgrabber.rename_link(link["uuid"], f"id_artist_{id_artist}---{link_url}---{date}---{index}---instagram"+f"{extension}")
                    elif self.website_to_site_dict[original_url] in ["Tumblr", "Tumblr 2", "Tumblr 3"]:  # https://kinnoishi-studio.tumblr.com/
                        id_artist = self.website_to_id_artist_dict[original_url]
                        print(self.website_to_site_dict[original_url], link_name) # tumblr_a31bc593150d7bce8b82de9ddf25526c_e45e58a2_640
                        if "tumblr_" in link_name : unicity = link_name.split("tumblr_")[1]
                        else : unicity = link_name
                        date, index = "", ""
                        device.linkgrabber.rename_link(link["uuid"], f"id_artist_{id_artist}---{unicity}---{date}---{index}---instagram"+f"{extension}")   
                    elif self.website_to_site_dict[original_url] in ["Pixiv", "Pixiv 2", "Pixiv 3"]: # https://www.pixiv.net/en/users/68839843
                        id_artist = self.website_to_id_artist_dict[original_url]
                        print(self.website_to_site_dict[original_url], link_name) #124519587_p1 HALLOWEEN, halloween, original ⁄ プランプキンちゃん - Mitsu.jpg   
                        link_url, index = link_name.split("_p")[:2] #https://www.pixiv.net/en/artworks/124519587
                        index = index.split(" ")[0]
                        date = "" 
                        device.linkgrabber.rename_link(link["uuid"], f"id_artist_{id_artist}---{link_url}---{date}---{index}---pixiv"+f"{extension}")
                    elif self.website_to_site_dict[original_url] in ["X", "X 2", "X 3"]: # https://twitter.com/gore_vermin/media
                        id_artist = self.website_to_id_artist_dict[original_url]
                        print(self.website_to_site_dict[original_url], link_name) # 2021-12-15_1471245434760880133_FGrp7EzWYAc4lVJ
                        date, link_url= link_name.split("_")[0:2] # https://x.com/samkaat/status/1471245434760880133
                        device.linkgrabber.rename_link(link["uuid"], f"id_artist_{id_artist}---{link_url}---{date}"+2*"---"+'x'+f"{extension}")
                    else :
                        print("Error : Site not in those treated (go check Dl_work around line 200)")
            else :
                link_ids_to_delete.append(link["uuid"])
                package_ids_to_delete.append(link["packageUUID"])
            

        # Mise à jour de l'historique
        with open(self.history_file_path, 'a', encoding='utf-8') as f:
            f.write("\n".join(garder) + "\n")

        # Résultats des listes
        # print("Liens à garder:", garder)
        # print("link_ids_to_keep:", link_ids_to_keep)
        # print("package_ids_to_keep:", package_ids_to_keep)
        # print("link_ids_to_delete:", link_ids_to_delete)
        # print("package_ids_to_delete:", package_ids_to_delete)

        # print(link_ids_to_delete, package_ids_to_delete)
        # Remove unwanted files
        device.downloads.remove_links(link_ids=link_ids_to_delete, package_ids=package_ids_to_delete)

        packages_grab = device.linkgrabber.query_packages(params=[{
            "bytesTotal": True,
            "childCount": True,
            "comment": True,
            "enabled": True,
            "hosts": True,
            "packageUUIDs": [],
            "priority": True,
            "saveTo": True,
            "status": True
        }])

        # Step 5: Extract package IDs and link IDs
        package_ids = [pkg['uuid'] for pkg in packages_grab]

        # Step 3: Move all links to the download list
        if package_ids:  # Ensure there are packages to move
            move_response = device.linkgrabber.move_to_downloadlist(link_ids=link_ids_to_keep, package_ids=package_ids_to_keep)
            print("Links moved to download list:", move_response)
        else:
            print("No packages found in the link grabber.")

        # Optional Step 4: Start downloads (if desired)
        device.downloadcontroller.start_downloads()

        print("Download started for remaining files.")
        
        
    def dl_manually_with_wfdownloader(self):
        with open("manual_download_necessary.txt", "a") as file:
            file.write(f"{self.url} \n")

    def dl_despite_cloudflare(self, chrome):
        id_artist = self.website_to_id_artist_dict[self.url]
        print(f"Scraping images from: {self.url}")
        
        def turn_url_into_part_filename(str_url):
            str_url = str_url.replace("?", "@Q@")  
            str_url = str_url.replace("&", "@A@")  
            str_url = str_url.replace("=", "@E@")
            str_url = str_url.replace("/", "@S@")
            str_url = str_url.replace(":", "@T@")
            str_url = str_url.replace(".", "@P@")
            return(str_url)

        def generate_unique_filename(id_artist, full_res_url, site, extension, index_thumbnail=None, max_length=250):
            """
            Generate a unique filename while ensuring it doesn't exceed maximum length.
            Falls back to a shorter format using hash if needed.
            """
            def create_hash(text):
                """Create a short hash from text."""
                return hashlib.md5(text.encode()).hexdigest()[:10]
            
            def truncate_url_part(url_part, max_len=50):
                """Truncate URL part while keeping some meaningful information."""
                if len(url_part) <= max_len:
                    return url_part
                # Keep start and end, remove middle
                half = max_len // 2
                return f"{url_part[:half]}___{url_part[-half:]}"
            
            site = site.lower()
            str_url = turn_url_into_part_filename(full_res_url)
            index = ""
            
            # First attempt - full filename
            filename = f"id_artist_{id_artist}---{str_url}---{index}---{site}{extension}"
            if index_thumbnail:
                filename = f"{index_thumbnail}---{filename}"
            
            # Check if filename is too long
            if len(filename) > max_length:
                url_hash = create_hash(full_res_url)
                truncated_url = truncate_url_part(str_url)
                filename = f"id_artist_{id_artist}---{truncated_url}---{url_hash}---{site}{extension}"
                
                if index_thumbnail:
                    filename = f"{index_thumbnail}---{filename}"
            
            return filename

        def download_image(image_url, filename):
            try:
                response = requests.get(image_url, stream=True, timeout=10)
                if response.status_code == 200:
                    
                    # Save the image
                    with open(os.path.join(self.download_directory_path, filename) , "wb") as file:
                        for chunk in response.iter_content(1024):
                            file.write(chunk)
                    
            except Exception as e: print(e)

        def scroll_to_bottom(chrome, sleep_between_scroll=1):
            chrome.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(sleep_between_scroll)

        def scroll_to_top_gradually(driver, sleep_time):
            total_height = driver.execute_script("return document.body.scrollHeight")
            current_position = total_height
            
            while current_position > 0:
                current_position = max(0, current_position - 1000)
                driver.execute_script(f"window.scrollTo(0, {current_position});")
                time.sleep(sleep_time)

        def get_full_resolution_url(full_res_url, site, extract_extention):
            if full_res_url and full_res_url.startswith("//"):
                full_res_url = "https:" + full_res_url
            if full_res_url and full_res_url.startswith("http"):
                extension = extract_extention(full_res_url)                                            
                if extension not in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.heic', '.mp4', '.avi', '.mov', '.mkv']:
                    print(f"Problem with extension {extension}: Search in Dl_work 300 line")
                    sys.exit()
                    
                filename = generate_unique_filename(id_artist, full_res_url, site, extension)
                
                if filename not in self.history:
                    print("step 4 : download image")
                    download_image(full_res_url, filename)
                    with open(self.history_file_path, 'a', encoding='utf-8') as f:
                        f.write(filename + "\n")
   

        def sanitize_cookies(cookies):
            sanitized_cookies = []
            for cookie in cookies:
                # Fix invalid 'sameSite' attribute
                if cookie.get("sameSite") not in ["Strict", "Lax", "None"]:
                    cookie["sameSite"] = "Lax"  # Default to a valid value
                # Remove unnecessary attributes for Selenium
                cookie.pop("storeId", None)
                cookie.pop("isSearch", None)
                cookie.pop("index", None)
                # Add sanitized cookie
                sanitized_cookies.append(cookie)
            return sanitized_cookies

        def uploading_cookies (chrome, cookies): 
            sanitized_cookies = sanitize_cookies(cookies)
            for cookie in sanitized_cookies:
                try:
                    chrome.add_cookie(cookie)
                except Exception as e:
                    print(f"Failed to add cookie {cookie['name']}: {e}")
            chrome.refresh()
            return sanitized_cookies

        if self.website_to_site_dict[self.url] == "Artstation":
            artstation_url = "https://www.artstation.com/"
            chrome.get(artstation_url)
            chrome.maximize_window()
            
            cookies = [{"domain":".www.artstation.com","expirationDate":1770051962.085827,"hostOnly":False,"httpOnly":False,"name":"G_ENABLED_IDPS","path":"/","sameSite":"unspecified","secure":False,"session":False,"storeId":"0","value":"google","index":0,"isSearch":False},{"domain":".www.artstation.com","expirationDate":1767028822,"hostOnly":False,"httpOnly":False,"name":"__stripe_mid","path":"/","sameSite":"strict","secure":True,"session":False,"storeId":"0","value":"bbde5e63-3ba7-451b-ada8-8f5ef130b92cbdf582","index":1,"isSearch":False},{"domain":".artstation.com","expirationDate":1735493756.786612,"hostOnly":False,"httpOnly":True,"name":"__cf_bm","path":"/","sameSite":"no_restriction","secure":True,"session":False,"storeId":"0","value":"Yx8Q_RMMApjvgBQFWBx0bVpIVe96FIk9AGXEmbSASQs-1735491958-1.0.1.1-NiObeSj2qefJCJvsW0Mcibuv9unVjj63wj355UAlx2_Xm2HSZH6S3pqymv8YWMs.VYEFR4q5K8Or6_VSmclHLT1DVS7R226PckoEttdsp4s","index":2,"isSearch":False},{"domain":".www.artstation.com","expirationDate":1735494622,"hostOnly":False,"httpOnly":False,"name":"__stripe_sid","path":"/","sameSite":"strict","secure":True,"session":False,"storeId":"0","value":"df624634-c68d-46be-940f-0c7b3edcf9e60605b0","index":3,"isSearch":False},{"domain":".artstation.com","expirationDate":1735752021.54013,"hostOnly":False,"httpOnly":True,"name":"ArtStationSessionCookie","path":"/","sameSite":"lax","secure":True,"session":False,"storeId":"0","value":"IjUyYjIxMTFmLTJkYWQtNDRhMC1iZjc2LWU4MTRkNjgwYzFlOSI%3D--ea803c966e577c2e22d38d85943e6159161023ea1a5818e407437cfd647aedb4","index":4,"isSearch":False},{"domain":".www.artstation.com","hostOnly":False,"httpOnly":True,"name":"PRIVATE-CSRF-TOKEN","path":"/","sameSite":"lax","secure":True,"session":True,"storeId":"0","value":"dIG0mjOmzloTQSCiiaE6ojqYdxKe7%2FNIObzLlJC0NTY%3D","index":5,"isSearch":False},{"domain":".artstation.com","expirationDate":1735498227.324772,"hostOnly":False,"httpOnly":True,"name":"_ArtStation_session","path":"/","sameSite":"unspecified","secure":True,"session":False,"storeId":"0","value":"SEowNFJ4UTExYXBoYWorUmRONStTN2Uvc2lnYTB1L1FLSVNIT3VSMTlsU3NjSnFQT3FzV3lISkpudUVOb0RxTzRYcEZVeU5hT1BPQXcvTXVZa25uMkE9PS0tVmIyblh6WnJvNEVXNzcwc2ZQekpuQT09--4b4e0422f7cf752b7743bf6b674e270369a21885","index":6,"isSearch":False}]
            sanitized_cookies = uploading_cookies(chrome, cookies)

            if not sanitized_cookies:
                try:
                    # Initialize the AT Protocol client for login
                    artstation_email = "tackle_vocally035@simplelogin.com"
                    artstation_password = "^$5HT6R5P^T8K&#kLBShNV"

                    connexion_button = WebDriverWait(chrome, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "i.far.fa-sign-in.md-18"))
                    )
                    connexion_button.click()
                    
                    # Fill in the "Pseudo ou e-mail" field
                    email_field = WebDriverWait(chrome, 10).until(
                        EC.presence_of_element_located((By.XPATH, '//input[@placeholder="email@example.com"]'))  # Adjust XPath if needed
                    )
                    email_field.send_keys(artstation_email)

                    # Fill in the "Mot de passe" field
                    password_field = WebDriverWait(chrome, 10).until(
                        EC.presence_of_element_located((By.XPATH, '//input[@placeholder="password"]'))  # Adjust XPath if needed
                    )
                    password_field.send_keys(artstation_password)

                    # Click on the "Suivant" button
                    signin_button = WebDriverWait(chrome, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "button.bs-btn.bs-btn-block.bs-btn-primary.btn-signin"))
                    )
                    signin_button.click()

                    # Wait to ensure actions complete
                    time.sleep(3)
                
                except: print("already logined")
            
        elif self.website_to_site_dict[self.url] == "Threads":
            
            threads_url = "https://www.threads.com/"
            chrome.get(threads_url)
            chrome.maximize_window()

            cookies = [
                        {
                            "domain": ".threads.net",
                            "expirationDate": 1767214880.870256,
                            "hostOnly": False,
                            "httpOnly": False,
                            "name": "csrftoken",
                            "path": "/",
                            "sameSite": None,
                            "secure": True,
                            "session": False,
                            "storeId": None,
                            "value": "OmGxXcBv9Y0oOYpVjdjoWxoGdkRH2HCc"
                        },
                        {
                            "domain": ".threads.net",
                            "hostOnly": False,
                            "httpOnly": True,
                            "name": "rur",
                            "path": "/",
                            "sameSite": "lax",
                            "secure": True,
                            "session": True,
                            "storeId": None,
                            "value": "\"RVA\\05445026716753\\0541767301284:01f7e24fec5f41a9b0091d1453e74b015cb14d7ce9c99f16198dbc721d2fadc9b8a39bcc\""
                        },
                        {
                            "domain": ".threads.net",
                            "expirationDate": 1745281240.21626,
                            "hostOnly": False,
                            "httpOnly": True,
                            "name": "cb",
                            "path": "/",
                            "sameSite": "no_restriction",
                            "secure": True,
                            "session": False,
                            "storeId": None,
                            "value": "1_2024_03_17_"
                        },
                        {
                            "domain": ".threads.net",
                            "expirationDate": 1743541280.870354,
                            "hostOnly": False,
                            "httpOnly": False,
                            "name": "ds_user_id",
                            "path": "/",
                            "sameSite": None,
                            "secure": True,
                            "session": False,
                            "storeId": None,
                            "value": "45026716753"
                        },
                        {
                            "domain": ".threads.net",
                            "expirationDate": 1752682176.622982,
                            "hostOnly": False,
                            "httpOnly": True,
                            "name": "ig_did",
                            "path": "/",
                            "sameSite": None,
                            "secure": True,
                            "session": False,
                            "storeId": None,
                            "value": "B5199A28-EFE4-4D3D-91C7-DA9AEA7B986D"
                        },
                        {
                            "domain": ".threads.net",
                            "expirationDate": 1745281240.245257,
                            "hostOnly": False,
                            "httpOnly": True,
                            "name": "mid",
                            "path": "/",
                            "sameSite": "no_restriction",
                            "secure": True,
                            "session": False,
                            "storeId": None,
                            "value": "ZfeI1wALAAG4dyFWt4GBM5Ugr6c4"
                        },
                        {
                            "domain": ".threads.net",
                            "expirationDate": 1767300239.379163,
                            "hostOnly": False,
                            "httpOnly": True,
                            "name": "sessionid",
                            "path": "/",
                            "sameSite": "no_restriction",
                            "secure": True,
                            "session": False,
                            "storeId": None,
                            "value": "45026716753%3ATa8nuWLYXSHNd4%3A12%3AAYfaqxwy1dS0FCA79Fh5STNhPfun1FP0z2mrQmSLjg"
                        }
                    ]

            sanitized_cookies = uploading_cookies(chrome, cookies)
            
        elif self.website_to_site_dict[self.url] == "Deviantart":
            
            deviantart_url = "https://www.deviantart.com/users/login"
            chrome.get(deviantart_url)
            chrome.maximize_window()

            deviantart_username = "MysteriouGentlemann"
            deviantart_password = "NXFJNe6yN&M!*3s&^jp799"

            username_field = WebDriverWait(chrome, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            username_field.send_keys(deviantart_username)
            
            signin_button = WebDriverWait(chrome, 10).until(
                EC.element_to_be_clickable((By.ID, "loginbutton"))
            )
            signin_button.click()

            username_field = WebDriverWait(chrome, 10).until(
                EC.presence_of_element_located((By.ID, "password"))
            )
            username_field.send_keys(deviantart_password)
            
            signin_button = WebDriverWait(chrome, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "span[class*=_18VZw]"))
            )
            signin_button.click()
            time.sleep(3)
        wait = WebDriverWait(chrome, 10)

        def tabulation(index_window) : return ("    "*index_window)

        def search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, site, extract_extention, index_window=0, called_by_search_in_all_pages=False, **kwargs):
            index_window_to_search_in_all_pages = kwargs.get("index_window_to_search_in_all_pages", {})

            def launch_search_in_all_pages(selector, index_window, get_attribute):
                if index_window in index_window_to_search_in_all_pages.keys() and not called_by_search_in_all_pages:
                    add_to_url = index_window_to_search_in_all_pages[index_window]
                    current_url = chrome.current_url
                    if not current_url.endswith(add_to_url) : 
                        if not current_url.endswith("/") : current_url = current_url + "/"
                        current_url = current_url + add_to_url
                    print(tabulation(index_window) + "launch search_in_all_pages")
                    search_in_all_pages(search_thumbnails_to_open_pages_with_full_res_images, chrome, wait, list_of_selector, site, extract_extention, index_window, current_url, **kwargs)
                else :
                    from_selector_to_download(selector, index_window, get_attribute)

            try : 
                index_window_to_get_attribute = kwargs.get("index_window_to_get_attribute", {})
                index_window_to_choose_element = kwargs.get("index_window_to_choose_element", {})
                index_window_to_search_for_url = kwargs.get("index_window_to_search_for_url", {})
                index_window_to_scroll_to_top_sleep = kwargs.get("index_window_to_scroll_to_top_sleep", {}) 
                index_window_to_sleep_to_load_page = kwargs.get("index_window_to_sleep_to_load_page", {}) 
                index_window_to_sleep_between_scroll = kwargs.get("index_window_to_sleep_between_scroll", {}) 
                get_url = kwargs.get("get_url", False)

                def get_url_from_webelement_and_navigate_or_download(clickable_thumbnails, clickable_thumbnail, index, index_window, get_attribute):
                    print(tabulation(index_window) + 'get_attribute', get_attribute)
                    # print("\n", clickable_thumbnail.get_attribute('outerHTML'),"\n")
                    image_website_url = clickable_thumbnail.get_attribute(get_attribute)
                    print(tabulation(index_window) + image_website_url)
                    
                    if get_url : image_website_url = chrome.current_url + image_website_url
                    if index_window in index_window_to_search_for_url.keys(): 
                        print(tabulation(index_window) + image_website_url)
                        image_website_url = index_window_to_search_for_url[index_window](image_website_url)
                    print(tabulation(index_window) + image_website_url)
                    print(tabulation(index_window) + f"thumbnail {index}/{len(clickable_thumbnails)}: URL - {image_website_url}")

                    if len(list_of_selector)> index_window + 1 :   
                        print(tabulation(index_window) + f"idx_window : {index_window}, Step 3: open thumbnail")
                        chrome.execute_script("window.open('');")
                        chrome.switch_to.window(chrome.window_handles[-1])
                        chrome.get(image_website_url)
                        chrome.maximize_window()
        
                        search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, site, extract_extention, index_window=index_window+1, **kwargs)
                        
                        print(tabulation(index_window) + f"idx_window : {index_window}, step 6: close thumbnail window")
                        chrome.close()
                        chrome.switch_to.window(chrome.window_handles[-1])

                    else : #last window
                        print(tabulation(index_window) + f"idx_window : {index_window}, Step 3: onto downloading {image_website_url}")
                        get_full_resolution_url(image_website_url, site, extract_extention)

                def from_selector_to_download(selector, index_window, get_attribute):
                    previous_count = 0
                    print(tabulation(index_window) + f"idx_window : {index_window}, step 1 : Scroll Down")
                
                    while True:
                        should_continue = True
                        while should_continue:
                            print(tabulation(index_window) + selector)
                            if index_window in index_window_to_sleep_to_load_page.keys() : 
                                sleep_to_load_page = index_window_to_sleep_to_load_page[index_window]
                                time.sleep(sleep_to_load_page)
                            else : time.sleep(2)
                            clickable_thumbnails = chrome.find_elements(By.CSS_SELECTOR, selector)
                            if index_window in index_window_to_choose_element.keys():
                                clickable_thumbnails = index_window_to_choose_element[index_window](clickable_thumbnails)

                            current_count = len(clickable_thumbnails)
                            
                            if current_count == previous_count:
                                should_continue = False  # Instead of break, set flag to False
                            else:
                                previous_count = current_count
                                if index_window in index_window_to_sleep_between_scroll.keys() : 
                                    print(f"idx_window : {index_window}, Scrolling... {current_count} thumbnails loaded so far.")
                                    sleep_between_scroll = index_window_to_sleep_between_scroll[index_window]
                                    scroll_to_bottom(chrome, sleep_between_scroll)
                                elif len(list_of_selector)> index_window + 1:
                                    print(f"idx_window : {index_window}, Scrolling... {current_count} thumbnails loaded so far.")
                                    scroll_to_bottom(chrome, 2)
                        
                        if index_window in index_window_to_scroll_to_top_sleep.keys(): 
                            scroll_to_top_sleep = index_window_to_scroll_to_top_sleep[index_window]
                            print(f"Scroll to Top")
                            scroll_to_top_gradually(chrome, sleep_time=scroll_to_top_sleep)
                            clickable_thumbnails = chrome.find_elements(By.CSS_SELECTOR, selector)
                            if index_window in index_window_to_choose_element.keys():
                                clickable_thumbnails = index_window_to_choose_element[index_window](clickable_thumbnails)
                            current_count = len(clickable_thumbnails)
                        if current_count == previous_count:
                            break  # This break will exit the outer loop
                        print(f"idx_window : {index_window}, Scrolling top bot... {current_count} thumbnails loaded so far.")

                    for index, clickable_thumbnail in enumerate(clickable_thumbnails, 1):
                        print(tabulation(index_window) + f"idx_window : {index_window}, step 2 : get the url from the thumbnail")
                        get_url_from_webelement_and_navigate_or_download(clickable_thumbnails, clickable_thumbnail, index, index_window, get_attribute)



                index_window_to_sometimes_sub_albums = kwargs.get("index_window_to_sometimes_sub_albums", {})
                try : #test si sub album
                    if index_window in index_window_to_sometimes_sub_albums.keys():
                        print(tabulation(index_window), "sub albums")
                        index_of_selector = index_window_to_sometimes_sub_albums[index_window]
                        selector = list_of_selector[index_of_selector]
                        if isinstance(selector, list): # essaie les différentes conditions de selector et attribute
                            for index, sub_selector in enumerate(selector) : 
                                print(tabulation(index_window), "Testing different selectors")
                                print(tabulation(index_window) + "pre wait" + sub_selector)
                                wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, sub_selector)))  
                                print(tabulation(index_window) + "post wait")
                                index_window = index_of_selector
                                print(tabulation(index_window), "index_of_window = index_of_selector :", index_of_selector)
                                if index_window in index_window_to_get_attribute.keys(): 
                                    get_attribute = index_window_to_get_attribute[index_window]
                                    if isinstance(get_attribute, list) : sub_get_attribute = get_attribute[index]
                                    else : sub_get_attribute = "href"
                                print(tabulation(index_window), "from_selector_to_download")
                                launch_search_in_all_pages(sub_selector, index_window, sub_get_attribute)
                        else :
                            print(tabulation(index_window), "Only one selector for this window")
                            print(tabulation(index_window) + "pre wait" + selector)
                            wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, selector)))  
                            print(tabulation(index_window) + "post wait")
                            index_window = index_of_selector
                            print(tabulation(index_window), "index_of_window = index_of_selector :", index_of_selector)
                            if index_window in index_window_to_get_attribute.keys(): get_attribute = index_window_to_get_attribute[index_window]
                            else : get_attribute = "href"
                            print(tabulation(index_window), "from_selector_to_download")
                            launch_search_in_all_pages(selector, index_window, get_attribute)

                    else: raise Exception()  
                except : 
                    print(tabulation(index_window), "not a sub albums")
                    selector = list_of_selector[index_window]
                    if isinstance(selector, list): # essaie les différentes conditions de selector et attribute
                        for index, sub_selector in enumerate(selector) : 
                            print(tabulation(index_window), "Testing different selectors")
                            print(tabulation(index_window) + "pre wait" + sub_selector)
                            wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, sub_selector)))  
                            print(tabulation(index_window) + "post wait")
                            print(tabulation(index_window), "index_of_window :", index_window)
                            if index_window in index_window_to_get_attribute.keys(): 
                                get_attribute = index_window_to_get_attribute[index_window]
                                if isinstance(get_attribute, list) : sub_get_attribute = get_attribute[index]
                                else : sub_get_attribute = "href"
                            print(tabulation(index_window), "from_selector_to_download")
                            launch_search_in_all_pages(sub_selector, index_window, sub_get_attribute)
                    else :
                        print(tabulation(index_window), "Only one selector for this window")
                        selector = list_of_selector[index_window]
                        print(tabulation(index_window) + "pre wait" + selector)
                        wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, selector)))  
                        print(tabulation(index_window) + "post wait")
                        print(tabulation(index_window), "index_of_window :", index_window)
                        if index_window in index_window_to_get_attribute.keys(): get_attribute = index_window_to_get_attribute[index_window]
                        else : get_attribute = "href"
                        print(tabulation(index_window), "from_selector_to_download")
                        launch_search_in_all_pages(selector, index_window, get_attribute)

            except Exception as e: 
                if index_window in index_window_to_search_in_all_pages.keys() and not called_by_search_in_all_pages:
                    add_to_url = index_window_to_search_in_all_pages[index_window]
                    current_url = chrome.current_url
                    if not current_url.endswith(add_to_url) : 
                        if not current_url.endswith("/") : current_url = current_url + "/"
                        current_url = current_url + add_to_url
                else : current_url = chrome.current_url
                print("in except")
                print(called_by_search_in_all_pages)
                print("page=1" in current_url, "page/1" in current_url)
                if called_by_search_in_all_pages and not ("page=1" in current_url or "page/1" in current_url):
                    print("do raise?")
                    raise NoMorePagesException("No new pages found, stopping search_in_all_pages.")
                else:
                    # Get the full traceback
                    error_traceback = traceback.format_exc()
                    
                    # Print detailed error information
                    print(f"\nError type: {type(e).__name__}")
                    print(f"Error message: {str(e)}")
                    print("\nFull traceback:")
                    print(error_traceback)
                    
                    # Write detailed error information to file
                    with open(self.author_no_download_file_path, 'a', encoding='utf-8') as f:
                        f.write(f"\n{'-'*50}\n")
                        f.write(f"URL: {self.website_to_id_artist_dict[self.url]}, {self.url}\n")
                        f.write(f"Error type: {type(e).__name__}\n")
                        f.write(f"Error message: {str(e)}\n")
                        f.write("\nFull traceback:\n")
                        f.write(error_traceback)
                        f.write(f"\n{'-'*50}\n")

        chrome.get(self.url)
        chrome.maximize_window()
        print(f"Navigated to {self.url}.")

        def search_in_all_pages(search_thumbnails_to_open_pages_with_full_res_images, chrome, wait, list_of_selector, site, extract_extention, index_window, current_url, **kwargs):
            index_window_to_stop_condition = kwargs.get("index_window_to_stop_condition", {})
            try:
                for count in range(1,1000):
                    print(tabulation(index_window) + "count page", count)
                    if "page=1" or "page/1" not in current_url:
                        if "page=1" in current_url: page_ext = "page=" 
                        elif "page/1" in current_url: page_ext = "page/" 
                        extra_url = f"{page_ext}{count}"
                        chrome.switch_to.window(chrome.window_handles[-1])
                        new_url = current_url.replace(f"{page_ext}1", extra_url)
                        print(tabulation(index_window) + f"page url - {new_url}")
                        chrome.get(new_url)
                        chrome.maximize_window()
                        if index_window in index_window_to_stop_condition.keys(): 
                            stop_condition = index_window_to_stop_condition[index_window]
                            # try : 
                            #     wait.until(EC.presence_of_element_located(By.CSS_SELECTOR, stop_condition))
                            time.sleep(0.5)
                            elmts = chrome.find_elements(By.CSS_SELECTOR, stop_condition)
                            if len(elmts)>0:
                                print(tabulation(index_window) + f"stop condition found : {stop_condition}")
                                break
                            else : 
                            # except :
                                print(tabulation(index_window) + f"stop condition not found : {stop_condition}")
                                pass
                        
                        try:
                            search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, site, extract_extention, index_window=index_window, called_by_search_in_all_pages=True, **kwargs)
                        except NoMorePagesException:
                            print(tabulation(index_window) + "second raise")
                            print(tabulation(index_window) + "No more pages found. Stopping search_in_all_pages.")
                            break 
                    else:
                        search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, site, extract_extention, index_window=index_window, called_by_search_in_all_pages=True, **kwargs)
                        
            except Exception as e:
                print(tabulation(index_window) + f"Error in search_in_all_pages: {e}")
        


            except Exception as e:
                album_urls = None

        if self.website_to_site_dict[self.url] == "Artstation":

            try : album_urls = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "a[href*='/albums/']")))
            except : album_urls = None

            if album_urls : 
                # def extract_count_thumbnails(count_element): return count_element.text       
                album_selector = "a[href*='/albums/']"
                thumbnail_selector = "a[class*='gallery-grid-link ng-tns-c3401297169-']"
                full_res_selector = "img[class*='img img-fluid block-center']"
                list_of_selector = [album_selector, thumbnail_selector, full_res_selector]
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "artstation",  lambda url: "." + url.split('?')[0].split(".")[-1], index_window_to_get_attribute = {2:'src'},
                                                                    #  index_window_to_number_of_thumbnails={0: {"div[class='count']" : extract_count_thumbnails}},
                                                                     index_window_to_sleep_between_scroll={0:5, 1:5, 2:5}, index_window_to_scroll_to_top_sleep={0:2, 1:2, 2:2}, index_window_to_sleep_to_load_page={2:4})
            
            else :  
                thumbnail_selector = "a[class*='gallery-grid-link ng-tns-c3401297169-']"
                full_res_selector = "img[class*='img img-fluid block-center']"
                list_of_selector = [thumbnail_selector, full_res_selector]
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "artstation",  lambda url: "." + url.split('?')[0].split(".")[-1], index_window_to_get_attribute = {1:'src'},
                                                                    index_window_to_sleep_between_scroll={0:5, 1:5}, index_window_to_scroll_to_top_sleep={0:2, 1:2}, index_window_to_sleep_to_load_page={1:4})


        elif self.website_to_site_dict[self.url] == "Threads":
            thumbnail_selector = "div[class*='x1xdureb xkbb5z x13vxnyz'] img" 
            list_of_selector = [thumbnail_selector]
            search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "threads", lambda url: "." + url.split('?')[0].split(".")[-1], index_window_to_get_attribute = {0:'src'},
                                                                    index_window_to_sleep_between_scroll={0:5}, index_window_to_scroll_to_top_sleep={0:2})


        elif self.website_to_site_dict[self.url] == "Deviantart":
            # print("ok")
            album_selector = "div[class*='_1xcj5 _1QdgI'] > a" 
            thumbnail_selector = "div[class*='_2Rewc']>img"   #https://www.deviantart.com/vyrhelle-vyrl/art/The-Oracle-of-Ausros-1104091276
            list_of_selector = [album_selector, thumbnail_selector]
            search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "threads", lambda url: ".jpg", index_window_to_get_attribute = {1:'src'},
                                                                    index_window_to_search_in_all_pages = {0 : "page=1"},
                                                                      index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2})




        elif self.website_to_site_dict[self.url] in self.site_perso_list:
            id_artist = self.website_to_id_artist_dict[self.url]
            if id_artist == 6: # https://ictb.life
                thumbnail_selector = "a[class*='gallery-masonry-lightbox-link'] img"
                list_of_selector = [thumbnail_selector]
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {0:'data-src'},
                                                                    index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2})
            elif id_artist == 7: # https://nihoame.com
                album_selector = "a[class*='fusion-link-wrapper']"
                thumbnail_selector = "a[class*='avada-product-gallery-lightbox-trigger']"
                list_of_selector = [album_selector, thumbnail_selector]   
                def choose_element(elements): 
                    if len(elements)>1: return [elements[1]]
                    else : return elements
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_choose_element = {1:choose_element},
                                                                    index_window_to_scroll_to_top_sleep={0:2})
            elif id_artist == 14: # https://www.ctnplant.com
                thumbnail_selector = "source[type*='image/png']"
                list_of_selector = [thumbnail_selector]   
                def search_for_url(text): 
                    url = text.split('4x, ')[1]
                    url = url.split(' 5x')[0]
                    return(url)
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {0:'srcset'},
                                                                    index_window_to_search_for_url = {0:search_for_url},
                                                                    index_window_to_sleep_between_scroll={0:5}, index_window_to_scroll_to_top_sleep={0:2})
            elif id_artist == 18 and self.url=="https://www.mathieucoudray.com/boutique/tableaux/" or self.url=="https://www.mathieucoudray.com/boutique/vente-d-originaux-1/":
                thumbnail_selector = "a[class*='cc-product-superzoom cc-no-clickable-arrow sz-thumb']"
                list_of_selector = [thumbnail_selector]   
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1],
                                                                     index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2})
            elif id_artist == 18 and self.url=="https://www.mathieucoudray.com/boutique/cartes-postales/":
                album_selector = "a[class*='cc-webview-product-image j-catalog-product-image-link']"
                thumbnail_selector = "a[class*='cc-product-superzoom cc-no-clickable-arrow sz-thumb']"
                list_of_selector = [album_selector, thumbnail_selector]   
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1],
                                                                     index_window_to_sleep_between_scroll={0:2, 1:2}, index_window_to_scroll_to_top_sleep={0:2, 1:2})
            elif id_artist == 20: # "https://nayth.art"
                thumbnail_selector = "figure[class*='vp-portfolio__item'] img"
                list_of_selector = [thumbnail_selector]   
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {0:'src'},
                                                                     index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2})
            elif id_artist == 22: # https://luffystud-art.com/
                album_selector = "div[class*='image-block'] > a:first-child"
                thumbnail_selector = "div[class*='woocommerce-product-gallery__wrapper'] a"
                list_of_selector = [album_selector, thumbnail_selector]   
                def choose_element1(elements): 
                    if len(elements)>1: return [elements[1]]
                    else : return elements 
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_choose_element = {1:choose_element1},
                                                                      index_window_to_search_in_all_pages = {0 : "page/1"},
                                                                      index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2})
            elif id_artist == 30: # https://danielazconegui.com  ne fonctionne pas (anti scrapping) ('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))
                album_selector = "a[class*='product_img_link    pro_img_hover_scale']"
                thumbnail_selector = "a[class*='  replace-2x ']"
                list_of_selector = [album_selector, thumbnail_selector]   
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_search_in_all_pages = {0 : "page=1"})
            elif id_artist == 43: # https://dwarxshop.com #to define
                thumbnail_selector = "img[class*='grid-product__image lazyautosizes lazyloaded']"
                list_of_selector = [thumbnail_selector]   
                def search_for_url(text): 
                    url = text.split('900w, ')[1]
                    url = url.split(' 1080w')[0]
                    return(url)
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split('?')[0].split(".")[-1], index_window_to_get_attribute = {0:'srcset'},
                                                                    index_window_to_search_for_url = {0:search_for_url}, index_window_to_sleep_to_load_page={0:3}, index_window_to_search_in_all_pages = {0 : "page=1"},
                                                                    index_window_to_sleep_between_scroll={0:2}, )
                
            elif "https://kudnallashop.com" in self.url:
                album_selector = "a[class*='grid-view-item__link grid-view-item__image-container full-width-link']"
                thumbnail_selector = "img[role*='presentation']"
                list_of_selector = [album_selector, thumbnail_selector]        
                def search_for_url(text): 
                    url = text.replace("_1024x1024", "")
                    return(url)       
                def choose_element(elements): 
                    if len(elements)>1: return [elements[0]]
                    else : return elements 
                if "https://kudnallashop.com/collections/impressions-dart-art-prints?page=1" in self.url:
                    search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split('?')[0].split(".")[-1], index_window_to_get_attribute = {1:'src'},
                                                                        index_window_to_search_in_all_pages = {0 : "page=1"}, index_window_to_search_for_url = {1:search_for_url}, index_window_to_choose_element = {1:choose_element},
                                                                        index_window_to_sleep_between_scroll={0:2})#, 1:2}, index_window_to_scroll_to_top_sleep={0:2, 1:2})#, index_window_to_sleep_to_load_page={1:10})
                else:
                    search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split('?')[0].split(".")[-1], index_window_to_get_attribute = {1:'src'},
                                                                         index_window_to_search_for_url = {1:search_for_url}, index_window_to_choose_element = {1:choose_element},
                                                                        index_window_to_sleep_between_scroll={0:2})#, 1:2}, index_window_to_scroll_to_top_sleep={0:2, 1:2})#, index_window_to_sleep_to_load_page={1:4})
            elif "https://www.anna-karen.com" in self.url :
                thumbnail_selector = "source[type*='image/webp']"
                list_of_selector = [thumbnail_selector]   
                def search_for_url(text): 
                    url = text.split('4x, ')[1]
                    url = url.split(' 5x')[0]
                    return(url)
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {0:'srcset'},
                                                                    index_window_to_search_for_url = {0:search_for_url},
                                                                    index_window_to_sleep_between_scroll={0:5}, index_window_to_scroll_to_top_sleep={0:2}) 
            elif "https://www.lily-fu.com" in self.url :
                album_selector = "div[class*='grid-product__wrap-inner'] a[class*='grid-product__image']"
                thumbnail_selector = "img[class*='details-gallery__picture details-gallery__photoswipe-index-0']"
                list_of_selector = [album_selector, thumbnail_selector]    
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {1:'src'}) 
            elif "https://www.frozen-garden.com" in self.url :
                thumbnail_selector = ["div[class*='vc_column-inner'] div[class*='vc_single_image-wrapper   vc_box_border_grey'] > img[src*='https://www.frozen-garden.com/wp-content/uploads/2023/01/ab-1.jpg']",
                                      "div[class*='vc_column-inner'] div[class*='vc_single_image-wrapper   vc_box_border_grey'] > img:not([src*='https://www.frozen-garden.com/wp-content/uploads/2023/01/ab-1.jpg'])",
                                      "div[class*='vc_column-inner'] div[class*='qode-aig-image-inner'] > img",
                ]
                list_of_selector = [thumbnail_selector]    
                def search_for_url(text): 
                    if " 1000w" in text : 
                        url = text.split(' 1000w')[0]
                    else : url = text
                    return(url)
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], 
                                                                     index_window_to_get_attribute = {0:['src', 'data-srcset', 'data-src']}, index_window_to_search_for_url = {0:search_for_url},
                                                                    index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2}, index_window_to_sleep_to_load_page={0:3}) 
            elif "https://www.ybpkstudio.com" in self.url :
                album_selector = "a[class*='AJctir bGFTjD']"
                thumbnail_selector = "wow-image img"
                list_of_selector = [album_selector, thumbnail_selector]    
                def search_for_url(text): 
                    if "png" in text : 
                        url = text.split('~mv2.png/')[0]
                        url = url + '~mv2.png'
                    if "jpg" in text : 
                        url = text.split('~mv2.jpg/')[0]
                        url = url + '~mv2.jpg'
                    return(url)
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {1:'src'}, index_window_to_search_for_url = {1:search_for_url}) 
            elif "https://picturas.fr" in self.url :
                album_selector = "div[class*='et_pb_row et_pb_row_6'] a[class*='woocommerce-LoopProduct-link woocommerce-loop-product__link']"
                thumbnail_selector = "img[class*='zoomImg']"
                list_of_selector = [album_selector, thumbnail_selector]
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split('?')[0].split(".")[-1], index_window_to_get_attribute = {1:'src'},
                                                                      index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2}) 
            elif "https://vyrhelle.com" in self.url :
                thumbnail_selector = "li[class*='col-xs-6 col-sm-4 col-md-3']"
                list_of_selector = [thumbnail_selector]
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split('?')[0].split(".")[-1], index_window_to_get_attribute = {0:'data-src'}, get_url=True,
                                                                    index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2}) 
            elif "https://gwendolyn" in self.url :
                album_selector = "a[class*='list-product']"
                thumbnail_selector = "a[data-selector*='os-theme-gallery-main-image-1']"
                list_of_selector = [album_selector, thumbnail_selector]
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split('?')[0].split(".")[-1], index_window_to_search_in_all_pages = {0 : "page=1"})
            elif "https://www.tutankart.com" in self.url :
                album_selector = "a[class*='grid-item']"
                thumbnail_selector = "img"
                list_of_selector = [album_selector, thumbnail_selector] 
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {1:'data-src'},
                                                                    index_window_to_sleep_between_scroll={1:2}, index_window_to_scroll_to_top_sleep={1:2})
            elif "https://a2twilldraw.com" in self.url :
                thumbnail_selector = "a[class*='product__media product__media--featured lazyloaded']"
                list_of_selector = [thumbnail_selector] 
                def search_for_url(text): 
                    url = text.split(',')[-1]
                    url = url.split(' ')[-3]
                    return('https:'+url)
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split('?')[0].split(".")[-1], index_window_to_get_attribute = {0:'data-bgset'},
                                                                    index_window_to_search_for_url = {0:search_for_url}) 
            elif "https://www.snipsnipart.com" in self.url : #to define
                print("/!\ not define (around 800line dl_work)")
                with open(self.author_no_download_file_path, 'a', encoding='utf-8') as f:
                    f.write(f"{self.website_to_id_artist_dict[self.url]}, {self.url} \n")
            elif "https://helenelenoble.com" in self.url :
                if "galerie" in self.url:
                    thumbnail_selector = "div[class*='swiper-slide'] img"
                    list_of_selector = [thumbnail_selector] 
                    search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {0:'src'}) 
                if "boutique" in self.url:
                    album_selector = "ul[class*='products content-wrap product-archive grid-cols grid-ss-col-2 grid-sm-col-3 grid-md-col-4 grid-lg-col-5 woo-archive-action-on-hover woo-archive-btn-text woo-archive-loop  woo-archive-image-hover-none'] a"
                    thumbnail_selector = "ul[class*='products content-wrap product-archive grid-cols grid-ss-col-2 grid-sm-col-3 grid-md-col-4 grid-lg-col-5 woo-archive-action-on-hover woo-archive-btn-text woo-archive-loop  woo-archive-image-hover-none'] img"
                    list_of_selector = [album_selector, thumbnail_selector] 
                    def search_for_url(text): 
                        url = text.replace('-300x300','')
                        return(url)
                    search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {1:'src'},
                                                                    index_window_to_search_for_url = {1:search_for_url}, index_window_to_search_in_all_pages = {1 : "page/1"},
                                                                    index_window_to_sleep_between_scroll={1:2}, index_window_to_scroll_to_top_sleep={1:2}) 
            elif "https://www.darcyhw.com" in self.url :
                thumbnail_selector = "img[class*='thumb-image loaded']"
                list_of_selector = [thumbnail_selector] 
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {0:'data-src'},
                                                                        index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:5}) 
            elif "https://www.shirogane-sama.com" in self.url:
                thumbnail_selector = "source[type*='image/webp']"
                list_of_selector = [thumbnail_selector]   
                def search_for_url(text): 
                    url = text.split('4x, ')[1]
                    url = url.split(' 5x')[0]
                    return(url)
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {0:'srcset'},
                                                                    index_window_to_search_for_url = {0:search_for_url},
                                                                    index_window_to_sleep_between_scroll={0:8}, index_window_to_scroll_to_top_sleep={0:2})          
            elif "https://www.elorapautrat.com" in self.url:
                thumbnail_selector = "div[id*='thumbnails'] img"
                list_of_selector = [thumbnail_selector]   
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {0:'data-src'},
                                                                        index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2})
            elif "https://www.highkeysakimi.com" in self.url:
                thumbnail_selector = "a[class*='static-product-image product product-image s123-image-ratio-3-4 bgLazyload s123-fast-page-load entered loaded']"
                list_of_selector = [thumbnail_selector]   
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {0:'data-bg'},
                                                                      index_window_to_sleep_between_scroll={0:8}, index_window_to_scroll_to_top_sleep={0:2})
            elif "https://www.zellgarm.com" in self.url:
                thumbnail_selector = "source[type*='image/webp']"
                list_of_selector = [thumbnail_selector]   
                def search_for_url(text): 
                    url = text.split('4x, ')[1]
                    url = url.split(' 5x')[0]
                    return(url)
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1], index_window_to_get_attribute = {0:'srcset'},
                                                                    index_window_to_search_for_url = {0:search_for_url},
                                                                    index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2})   
            elif "https://chane-art.com" in self.url:
                thumbnail_selector = "a[class*='thumbnail product-thumbnail'] img"
                list_of_selector = [thumbnail_selector]                   
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1],
                                                                     index_window_to_get_attribute = {0:'data-full-size-image-url'}, index_window_to_search_in_all_pages = {0 : "page=1"},
                                                                        index_window_to_sleep_between_scroll={0:2}, index_window_to_scroll_to_top_sleep={0:2})
            elif "https://shop.ukiyoeheroes.com" in self.url : #to define
                print("/!\ not define (around 800line dl_work)")
                with open(self.author_no_download_file_path, 'a', encoding='utf-8') as f:
                    f.write(f"{self.website_to_id_artist_dict[self.url]}, {self.url} \n")
            elif "https://lordover.shop" in self.url:
                thumbnail_selector = "a[class*='thumbnail product-thumbnail'] img"
                list_of_selector = [thumbnail_selector]                   
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1],
                                                                     index_window_to_get_attribute = {0:'data-full-size-image-url'}, index_window_to_search_in_all_pages = {0 : "page=1"},
                                                                        index_window_to_sleep_between_scroll={0:2, 1:2},  index_window_to_scroll_to_top_sleep={0:2, 1:2})
            elif "https://www.plumesetcrocs.fr" in self.url:
                album_selector = "li[class*='product-category product'] a"
                thumbnail_selector = "ul[class*='products columns-4'] img"
                list_of_selector = [album_selector, thumbnail_selector]        
                def search_for_url(text): 
                    url = text.replace("-" + text.split('-')[-1].split('.')[-2], "")
                    return(url)             
                search_thumbnails_to_open_pages_with_full_res_images(chrome, wait, list_of_selector, "site_perso", lambda url: "." + url.split(".")[-1],
                                                                     index_window_to_get_attribute = {1:'src'}, index_window_to_search_in_all_pages = {1 : "page/1"},
                                                                    index_window_to_search_for_url = {1:search_for_url}, index_window_to_stop_condition = {1:"section[aria-label*='Produits populaires']"}, index_window_to_sometimes_sub_albums = {1:0},
                                                                    index_window_to_sleep_between_scroll={0:2, 1:2, 2:2}, index_window_to_scroll_to_top_sleep={0:2, 1:2, 2:2})
            else : 
                print("/!\ not in list of artist in the Dl_work code")
                with open(self.author_no_download_file_path, 'a', encoding='utf-8') as f:
                    f.write(f"{self.website_to_id_artist_dict[self.url]}, {self.url} \n")

            # 20 https://nayth.art/projects/worldmaps-project/
            # 26 https://kudnallashop.com/collections/impressions-dart-art-prints?page=1
            # 31 https://www.anna-karen.com/galerie
            # 32 https://www.lily-fu.com/illustrations/Zodiac-Girls-et-Saisons-c57921530
            # 40 https://www.frozen-garden.com/illustration/
            # 47 https://www.ybpkstudio.com/postera3
            # 53 https://picturas.fr/boutique/
            # 62 https://vyrhelle.com/galerie/
            # 74 https://gwendolyn-art.sumupstore.com/produits?page=1
            # 86 https://a2twilldraw.com/collections/prints
            # 93 https://www.snipsnipart.com
            # 95 https://helenelenoble.com/galerie/
            # 99 https://www.darcyhw.com/
            # 101 https://www.shirogane-sama.com/copy-of-1st-lvl
            # 102 https://www.elorapautrat.com/
            # 105 https://www.highkeysakimi.com/store/posters
            # 107 https://www.zellgarm.com/anatomie-des-creatures-fantastiques
            # 117 https://chane-art.com/fr/29-tableaux?page=1
            # 118 https://shop.ukiyoeheroes.com/collections/giclee-prints
            # 119 https://lordover.shop/fr/4-theme?page=1
        
        print("Scraping complete.")   

class NoMorePagesException(Exception):
    pass
