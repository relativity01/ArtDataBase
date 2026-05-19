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
import sqlite3
from typing import Union, Dict, List, Tuple

### TODO relaunch automatically the download to retry what failed
### TODO passer de instagram, instagram 2, instagram 3 à une relation n-n (rajouter une ligne dans instagram pour avoir un nouvel url)
### TODO changer website en url

import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
parent_directory = os.path.dirname(current_directory)
utils_directory = os.path.join(current_directory, "Utils")
sys.path.insert(1, utils_directory)
sys.path.insert(1, current_directory)

from DB_utils import Table, DB, print_all_tables_and_columns

class Dl_artwork():
    def __init__(self, main):
        self.main = main
        
        self.author_without_total_dl_file_path = os.path.join(parent_directory, "Ressources", "Artwork","author_without_total_dl.txt")
        self.dl_completed_file_path = os.path.join(parent_directory, "Ressources", "Artwork","dl_completed.txt")
        
        self.file_url_db = FileToUrlDB(os.path.join(parent_directory, "Ressources", "Artwork", "filename_to_url.db"))
        
        self.restrained_sites_to_download = ["Site Perso"] # ["Artstation", "Bluesky", "Deviantart", "Instagram", "Pixiv", "Site Perso", "Threads", "Tumblr", "X"]  # [] # Fait [] # restrain site to download to them (with 2, 3, 4...)
        self.temporary_site_to_site_for_filename = {"Artstation":"artstation", "Bluesky":"bluesky", "Deviantart":"deviantart", "Instagram":"instagram",
                                                    "Pixiv":"pixiv", "Site Perso":"site_perso", "Threads":"threads", "Tumblr":"tumblr", "X":"x"}
        self.site_to_site_for_filename={}
        for (site, site_for_filename) in self.temporary_site_to_site_for_filename.items():
            self.site_to_site_for_filename[site] = site_for_filename
                

    def authenticate(self):
        # Set credentials for My.JDownloader
        EMAIL = "endowment_five922@simplelogin.com"
        PASSWORD = "OrMYtt2gL$15&FFhAkwUDng*Q"
        APP_KEY = "my-app-key"

        # Initialize and connect
        device_name = "JDownloader@Drake" 
        # device_name = "JDownloader@Drake_PC"  
        
        jd = myjdapi.Myjdapi()
        jd.set_app_key(APP_KEY)
        jd.connect(EMAIL, PASSWORD) 
        device = jd.get_device(device_name)
        return device

    def check_and_act(self):
        """Create a verification system so that it stops dl only when the new loop didn't find any new pics
        """
        try:
            with open(self.dl_completed_file_path, 'r') as file:
                current_text = file.read().strip()
        except Exception as e:
            with open(self.dl_completed_file_path, 'w') as file:
                file.write("")
                current_text = ""
        
        while True:
            previous_text = current_text
            self.dl_work()
            with open(self.dl_completed_file_path, 'r') as file:
                current_text = file.read().strip()
            if previous_text == current_text:
                break
       
        self.selenium_manager.quit()
        print("No more scrapping")

         
            
    def dl_work(self):
        self.selenium_manager = Selenium_Manager(self)

        self.device = self.authenticate()
        self.device.linkgrabber.clear_list()

        dontcare = TextHistory(self.author_without_total_dl_file_path)
        self.dl_completed = TextHistory(self.dl_completed_file_path)
        

        self.selenium_manager.driver.get("https://www.google.fr/") 
        self.selenium_manager.driver.maximize_window()
        self.selenium_manager.driver.execute_script("window.open('');")
        self.selenium_manager.driver.switch_to.window(self.selenium_manager.driver.window_handles[-1])


        query = """
            SELECT DISTINCT site.site
            FROM artist__site
            JOIN artist ON artist__site.id_artist = artist.id_artist
            JOIN site ON artist__site.id_site = site.id_site
            WHERE artist__site.download_from = True
            ORDER BY site.site ASC
            """
        # AND artist__site.download_from = True

        sites_with_download_from = self.main.cursor.execute(query).fetchall()
        sites_with_download_from = sites_with_download_from[0:]
        final_list_of_site_to_dl_from=[]
        for site in sites_with_download_from:
            site = site[0]
            for site_to_download in self.restrained_sites_to_download:
                if site_to_download in site :
                    final_list_of_site_to_dl_from.append(site)

        print("final_list_of_site_to_dl_from : ", final_list_of_site_to_dl_from)
        for idx_site, site in enumerate(final_list_of_site_to_dl_from, 1):
            site_for_filename = self.site_to_site_for_filename[site]
            self.idx_site = idx_site
            self.len_idx_site = len(final_list_of_site_to_dl_from)
            
            
            if not self.dl_completed.search(f"Site : {site}"):
                print(site)

                query = f"""
                    SELECT artist__site.url, site.site, artist.id_artist
                    FROM artist__site
                    JOIN artist ON artist__site.id_artist = artist.id_artist
                    JOIN site ON artist__site.id_site = site.id_site
                    WHERE artist.id_artist != 1
                    AND artist.id_artist < 150
                    AND artist__site.download_from = True
                    AND (
                        (site.site LIKE 'Site Perso%' AND artist__site.download_from = TRUE)
                        OR (site.site NOT LIKE 'Site Perso%')
                    )
                    AND site.site = '{site}'
                    ORDER BY artist.id_artist ASC"""
                # AND artist__site.download_from = True
                
                artist_sites_raw = self.main.cursor.execute(query).fetchall()
                
                website_to_site_dict = {}
                website_to_id_artist_dict = {}
                
                for artist_sites in artist_sites_raw:
                    website_to_site_dict[artist_sites[0]] = artist_sites[1]
                    website_to_id_artist_dict[artist_sites[0]] = artist_sites[2]
                
                print("website_to_site_dict", website_to_site_dict)

                urls_from_db = website_to_site_dict.keys()

                for idx_id_artist, url_from_db in enumerate(urls_from_db, 1): # one url per site = one artist
                    id_artist = website_to_id_artist_dict[url_from_db]
                    len_idx_id_artist = len(urls_from_db)
                    begin_text_of_progression = f"Site : {site} {self.idx_site}/{self.len_idx_site},  " 
                    begin_text_of_progression += f"Artist {id_artist}: {idx_id_artist}/{len_idx_id_artist},  "
                    print("Begin dl", begin_text_of_progression)
                    
                    selenium_loop_of_url_from_db = Selenium_Loop_Of_Url_From_DB(self.selenium_manager, site, site_for_filename, id_artist, begin_text_of_progression, url_from_db)
                    
                    if not self.dl_completed.search(f"Site : {site}, Id Artist : {id_artist}"):
                        print(begin_text_of_progression, "main_url", url_from_db)
                        if id_artist not in [32]: continue #sub albums artstation not in [97] ; sub albums site perso [121]
                        if site in ["Artstation", "Threads", "Site Perso"] :
                            self.download_directory_path = os.path.join(parent_directory, "Image", f"selenium - {site_for_filename}")
                            os.makedirs(self.download_directory_path, exist_ok=True)
                            self.use_selenium_class(selenium_loop_of_url_from_db)
                            if self.dl_completed.search(begin_text_of_progression):
                                self.dl_completed.erase_line(begin_text_of_progression)
                                self.dl_completed.add(f"Site : {site}, Id Artist : {id_artist}")
                        elif site in ["Bluesky"]:
                            self.dl_manually_with_wfdownloader(url_from_db)
                            self.dl_completed.add(f"Site : {site}, Id Artist : {id_artist}")
                        else : 
                            not_empty = self.dl_classical(selenium_loop_of_url_from_db)
                            if not_empty : self.dl_completed.add(f"Site : {site}, Id Artist : {id_artist}")
                        
                add_site = True
                with open(self.dl_completed_file_path, 'r', encoding='utf-8') as f:
                    print(f.readlines())
                print("urls_from_db", urls_from_db)
                for idx_id_artist, url_from_db in enumerate(urls_from_db, 1):
                    id_artist = website_to_id_artist_dict[url_from_db]
                    # print(f"Site : {site}, Id Artist : {id_artist}")
                    # print(self.dl_completed.search(f"Site : {site}, Id Artist : {id_artist}"))
                    if not self.dl_completed.search(f"Site : {site}, Id Artist : {id_artist}"):
                        add_site = False
                        print("break", f"Site : {site}, Id Artist : {id_artist}")
                        break
                        
                if add_site :                         
                    # Remove all lines starting with "Id Artist" before adding the Site entry
                    for url_from_db in urls_from_db:
                        id_artist = website_to_id_artist_dict[url_from_db]
                        self.dl_completed.erase_line(f"Site : {site}, Id Artist : {id_artist}")
                        print("remove", f"Site : {site}, Id Artist : {id_artist}")
                    self.dl_completed.add(f"Site : {site}")
            # sys.exit()

             
        
    def dl_classical(self, selenium_loop_of_url_from_db):        
        url_from_db = selenium_loop_of_url_from_db.url_from_db    
        id_artist = selenium_loop_of_url_from_db.id_artist    
        site = selenium_loop_of_url_from_db.site  
        site_for_filename = selenium_loop_of_url_from_db.site_for_filename
        
        try:
            self.device.linkgrabber.add_links([{"autostart": False, "links": url_from_db, "comment": url_from_db,
                                        "destinationFolder": os.path.join(parent_directory, "Image", f"jdownload - {site_for_filename}")}])
        except myjdapi.exception.MYJDTokenInvalidException as e:
            print("Token invalid, re-authenticating...")
            self.device = self.authenticate()
            time.sleep(5)
            self.device.linkgrabber.add_links([{"autostart": False, "links": url_from_db, "comment": url_from_db,
                                        "destinationFolder": os.path.join(parent_directory, "Image", f"jdownload - {site_for_filename}")}])
                
        time_10s = 0
        while self.device.linkgrabber.is_collecting():
            time_10s+=1
            time.sleep(10)      
            print(f"Still Collecting links : {time_10s*10}s")
        print("Collecting finished")
        
        link_grab = self.device.linkgrabber.query_links()
        pckg_grab = self.device.linkgrabber.query_packages()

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

        # print(historique)
        # print("number of link", len (link_grab))
        number_of_link = len(link_grab)
        for idx_link, link in enumerate(link_grab, 1):
            print(f"{idx_link}/{number_of_link}")
            # print(f"1 {idx_link}")
            list = link["name"].split(".")
            extension = "."+list.pop()
            link_name = ".".join(list)
            
            # print(f"2 {idx_link} : {link_name}")
            # original_url = link.get("comment", "") 
            # print(f"3 {idx_link}")
            
            # Construction de la représentation unique pour l'historique
            historique_entry = f"{link['url']}___{link['name']}"
            # print(f"4 {idx_link}")

            if extension in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.heic', '.mp4', '.avi', '.mov', '.mkv']:
                if self.file_url_db.url_exists(historique_entry):
                    # print(f"/!\ delete {link_name}")
                    link_ids_to_delete.append(link["uuid"])
                    package_ids_to_delete.append(link["packageUUID"])
                else:                    
                    try : 
                        if "youtube" in link["url"]: 
                            if "https://www.youtube.com/watch?v=" in link["url"]: youtube_id = link["url"].replace("https://www.youtube.com/watch?v=", "")
                            elif "youtubev2" in link["url"] : youtube_id = link["url"].split("/")[-2] #youtubev2://FprRyyeoFhU/40896d612f9581cdbcb203a52b0fbffe
                            else : 
                                print(link["url"])
                                raise 
                            filename = f"id_artist_{id_artist}_---_{youtube_id}"+3*"_---_"+'youtube'+f"{extension}"
                            self.device.linkgrabber.rename_link(link["uuid"], filename)
                            self.file_url_db.add_entry(filename, historique_entry)
                            print(filename)
                        else : 
                            if site in ["Deviantart", "Deviantart 2", "Deviantart 3"]:   # https://www.deviantart.com/vyrhelle-vyrl/gallery/all
                                # print(site, link_name) # Ambre et Charnag by Vyrhelle-VyrL_872510840.jpg
                                link2 = link_name.split("_ ")[-1] # https://www.deviantart.com/vyrhelle-vyrl/art/Ambre-et-Charnag-872510840
                                link1 = link_name.split(" by")[0].replace(" ", "-").replace(".","").replace(";","").replace(",","").replace("?","").replace("!","")
                                # print(f"* {idx_link}")
                                link_url = link1 + "-" + link2
                                date, index = "", ""
                                filename = f"id_artist_{id_artist}_---_{link_url}_---_{date}_---_{index}_---_{site_for_filename}"+f"{extension}"
                                self.device.linkgrabber.rename_link(link["uuid"], filename) 
                                self.file_url_db.add_entry(filename, historique_entry)
                                # print(filename)
                            elif site in ["Instagram", "Instagram 2", "Instagram 3"]: 
                                # print(site, link_name)
                                username, link_url, date, index, site_without_use = link_name.split("_---_")
                                filename = f"id_artist_{id_artist}_---_{link_url}_---_{date}_---_{index}_---_{site_for_filename}"+f"{extension}"
                                self.device.linkgrabber.rename_link(link["uuid"], filename)
                                self.file_url_db.add_entry(filename, historique_entry)
                                # print(filename)
                            elif site in ["Tumblr", "Tumblr 2", "Tumblr 3"]:  # https://kinnoishi-studio.tumblr.com/
                                # print(site, link_name) # tumblr_a31bc593150d7bce8b82de9ddf25526c_e45e58a2_640
                                if "tumblr_" in link_name : unicity = link_name.split("tumblr_")[1]
                                else : unicity = link_name
                                date, index = "", ""
                                filename = f"id_artist_{id_artist}_---_{unicity}_---_{date}_---_{index}_---_{site_for_filename}"+f"{extension}"
                                self.device.linkgrabber.rename_link(link["uuid"], filename)  
                                self.file_url_db.add_entry(filename, historique_entry) 
                            elif site in ["Pixiv", "Pixiv 2", "Pixiv 3"]: # https://www.pixiv.net/en/users/68839843
                                # print(site, link_name) #124519587_p1 HALLOWEEN, halloween, original ⁄ プランプキンちゃん - Mitsu.jpg   
                                link_url, index = link_name.split("_p")[:2] #https://www.pixiv.net/en/artworks/124519587
                                index = index.split(" ")[0]
                                date = "" 
                                filename = f"id_artist_{id_artist}_---_{link_url}_---_{date}_---_{index}_---_{site_for_filename}"+f"{extension}"
                                self.device.linkgrabber.rename_link(link["uuid"], filename)
                                self.file_url_db.add_entry(filename, historique_entry)
                            elif site in ["X", "X 2", "X 3"]: # https://twitter.com/gore_vermin/media
                                # print(site, link_name) # 2021-12-15_1471245434760880133_FGrp7E_zWYAc4lVJ
                                link_name_split = link_name.split("_") # https://x.com/samkaat/status/1471245434760880133
                                date = link_name_split[0]
                                for part in link_name_split[1:]:
                                    try :
                                        if len(part) > 10:
                                            link_url = int(part)
                                    except : continue                         
                                filename = f"id_artist_{id_artist}_---_{link_url}_---_{date}"+2*"_---_"+f'{site_for_filename}'+f"{extension}"
                                self.device.linkgrabber.rename_link(link["uuid"], filename)
                                self.file_url_db.add_entry(filename, historique_entry)
                                # print(filename)
                            else :
                                print("Error : Site not in those treated (go check Dl_artwork around line 300)")
                                raise
                            print(f"download", filename)
                            link_ids_to_keep.append(link["uuid"])
                            package_ids_to_keep.append(link["packageUUID"])
                    except : 
                        print(f"delete", link_name)
                        link_ids_to_delete.append(link["uuid"])
                        package_ids_to_delete.append(link["packageUUID"])
            else : 
                print(f"delete", link_name)
                # print(f"end {idx_link}")
                # print(f"/!\ {link_name}")
                link_ids_to_delete.append(link["uuid"])
                package_ids_to_delete.append(link["packageUUID"])

        # Résultats des listes
        # print("link_ids_to_keep:", link_ids_to_keep)
        # print("package_ids_to_keep:", package_ids_to_keep)
        # print("link_ids_to_delete:", link_ids_to_delete)
        # print("package_ids_to_delete:", package_ids_to_delete)

        # Remove unwanted files
        self.device.downloads.remove_links(link_ids=link_ids_to_delete, package_ids=package_ids_to_delete)

        packages_grab = self.device.linkgrabber.query_packages(params=[{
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

        package_ids = [pkg['uuid'] for pkg in packages_grab]

        if package_ids:  # Ensure there are packages to move
            try:
                move_response = self.device.linkgrabber.move_to_downloadlist(link_ids=link_ids_to_keep, package_ids=package_ids_to_keep)
                print("Links moved to download list:", move_response)
            except myjdapi.exception.MYJDTokenInvalidException as e:
                print("Token invalid, re-authenticating...")
                self.device = self.authenticate()
                time.sleep(5)
                move_response = self.device.linkgrabber.move_to_downloadlist(link_ids=link_ids_to_keep, package_ids=package_ids_to_keep)
                print("Links moved to download list:", move_response)
        else:
            print("No packages found in the link grabber.")
            return False

        self.device.downloadcontroller.start_downloads()
        print("Download started for remaining files.")
        self.device.linkgrabber.clear_list()
        return True
        
        
    def dl_manually_with_wfdownloader(self, url_from_db):
        with open("manual_download_necessary.txt", "a") as file:
            file.write(f"{url_from_db} \n")

    def use_selenium_class(self, selenium_loop_of_url_from_db):
        id_artist = selenium_loop_of_url_from_db.id_artist    
        site = selenium_loop_of_url_from_db.site  
        url_from_db = selenium_loop_of_url_from_db.url_from_db  

        if site == "Artstation":
            artstation_url = "https://www.artstation.com/"
            self.selenium_manager.driver.get(artstation_url)
            
            # self.selenium_manager.driver.save_screenshot(os.path.join(parent_directory,"pre sleep.png"))
            time.sleep(10)
            # self.selenium_manager.driver.save_screenshot(os.path.join(parent_directory,"post sleep.png"))
            
            cookies = [{"domain":".www.artstation.com","expirationDate":1770051962.085827,"hostOnly":False,"httpOnly":False,"name":"G_ENABLED_IDPS","path":"/","sameSite":"unspecified","secure":False,"session":False,"storeId":"0","value":"google","index":0,"isSearch":False},{"domain":".www.artstation.com","expirationDate":1767028822,"hostOnly":False,"httpOnly":False,"name":"__stripe_mid","path":"/","sameSite":"strict","secure":True,"session":False,"storeId":"0","value":"bbde5e63-3ba7-451b-ada8-8f5ef130b92cbdf582","index":1,"isSearch":False},{"domain":".artstation.com","expirationDate":1735493756.786612,"hostOnly":False,"httpOnly":True,"name":"__cf_bm","path":"/","sameSite":"no_restriction","secure":True,"session":False,"storeId":"0","value":"Yx8Q_RMMApjvgBQFWBx0bVpIVe96FIk9AGXEmbSASQs-1735491958-1.0.1.1-NiObeSj2qefJCJvsW0Mcibuv9unVjj63wj355UAlx2_Xm2HSZH6S3pqymv8YWMs.VYEFR4q5K8Or6_VSmclHLT1DVS7R226PckoEttdsp4s","index":2,"isSearch":False},{"domain":".www.artstation.com","expirationDate":1735494622,"hostOnly":False,"httpOnly":False,"name":"__stripe_sid","path":"/","sameSite":"strict","secure":True,"session":False,"storeId":"0","value":"df624634-c68d-46be-940f-0c7b3edcf9e60605b0","index":3,"isSearch":False},{"domain":".artstation.com","expirationDate":1735752021.54013,"hostOnly":False,"httpOnly":True,"name":"ArtStationSessionCookie","path":"/","sameSite":"lax","secure":True,"session":False,"storeId":"0","value":"IjUyYjIxMTFmLTJkYWQtNDRhMC1iZjc2LWU4MTRkNjgwYzFlOSI%3D--ea803c966e577c2e22d38d85943e6159161023ea1a5818e407437cfd647aedb4","index":4,"isSearch":False},{"domain":".www.artstation.com","hostOnly":False,"httpOnly":True,"name":"PRIVATE-CSRF-TOKEN","path":"/","sameSite":"lax","secure":True,"session":True,"storeId":"0","value":"dIG0mjOmzloTQSCiiaE6ojqYdxKe7%2FNIObzLlJC0NTY%3D","index":5,"isSearch":False},{"domain":".artstation.com","expirationDate":1735498227.324772,"hostOnly":False,"httpOnly":True,"name":"_ArtStation_session","path":"/","sameSite":"unspecified","secure":True,"session":False,"storeId":"0","value":"SEowNFJ4UTExYXBoYWorUmRONStTN2Uvc2lnYTB1L1FLSVNIT3VSMTlsU3NjSnFQT3FzV3lISkpudUVOb0RxTzRYcEZVeU5hT1BPQXcvTXVZa25uMkE9PS0tVmIyblh6WnJvNEVXNzcwc2ZQekpuQT09--4b4e0422f7cf752b7743bf6b674e270369a21885","index":6,"isSearch":False}]
            sanitized_cookies = self.selenium_manager.uploading_cookies(cookies)

            if not sanitized_cookies:
                try:
                    # Initialize the AT Protocol client for login
                    artstation_email = "tackle_vocally035@simplelogin.com"
                    artstation_password = "^$5HT6R5P^T8K&#kLBShNV"

                    connexion_button = self.selenium_manager.wait.until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "i.far.fa-sign-in.md-18"))
                    )
                    connexion_button.click()
                    
                    # Fill in the "Pseudo ou e-mail" field
                    email_field = self.selenium_manager.wait.until(
                        EC.presence_of_element_located((By.XPATH, '//input[@placeholder="email@example.com"]'))  # Adjust XPath if needed
                    )
                    email_field.send_keys(artstation_email)

                    # Fill in the "Mot de passe" field
                    password_field = self.selenium_manager.wait.until(
                        EC.presence_of_element_located((By.XPATH, '//input[@placeholder="password"]'))  # Adjust XPath if needed
                    )
                    password_field.send_keys(artstation_password)

                    # Click on the "Suivant" button
                    signin_button = self.selenium_manager.wait.until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "button.bs-btn.bs-btn-block.bs-btn-primary.btn-signin"))
                    )
                    signin_button.click()

                    # Wait to ensure actions complete
                    time.sleep(3)
                
                except: print("already logined")
            
        elif site == "Threads":
            
            threads_url = "https://www.threads.com/"
            self.selenium_manager.driver.get(threads_url)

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

            sanitized_cookies = self.selenium_manager.uploading_cookies(cookies)
            
        elif site == "Deviantart":
            
            deviantart_url = "https://www.deviantart.com/users/login"
            self.selenium_manager.driver.get(deviantart_url)

            deviantart_username = "MysteriouGentlemann"
            deviantart_password = "NXFJNe6yN&M!*3s&^jp799"

            username_field = self.selenium_manager.wait.until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            username_field.send_keys(deviantart_username)
            
            signin_button = self.selenium_manager.wait.until(
                EC.element_to_be_clickable((By.ID, "loginbutton"))
            )
            signin_button.click()

            username_field = self.selenium_manager.wait.until(
                EC.presence_of_element_located((By.ID, "password"))
            )
            username_field.send_keys(deviantart_password)
            
            signin_button = self.selenium_manager.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "span[class*=_18VZw]"))
            )
            signin_button.click()
            time.sleep(3)


        if site == "Artstation":
            self.site_for_filename = "artstation"
            
            self.selenium_manager.driver.get(url_from_db)
            try : 
                print("try albums")
                album_urls = self.selenium_manager.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "a[class*='album']"))) # It pauses execution until at least one element matching the selector is present in the DOM. If the elements never appear within the timeout, a timeout exception is raised.
                print("there are albums")
            except : 
                print("there are no albums")
                album_urls = None
            
            if album_urls:     
                album_selector = "a[class*='album']"
                thumbnail_selector = "a[class*='gallery-grid-link ng-tns-c2742463904']"
                full_res_pic_selector = "img[class*='img img-fluid block-center']"
                video_selector = "div[_ngcontent-ng-c1455865278][class*='asset-embedded video-clip'] > iframe"
                full_res_vid_selector = "video > source"
                youtube_vid_selector = "div[_ngcontent-ng-c2649426467][class*='asset-embedded']"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector, (0,2):full_res_pic_selector, (1,2):video_selector, (1,3):full_res_vid_selector, (2,2):youtube_vid_selector}
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,2):'src', (1,2):'src', (1,3):'src'},
                                list_of_idx_selector_and_idx_window_with_error_allowed = [(1,2)], list_of_idx_selector_and_idx_window_to_ignore=[(2,2)],
                                idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):5, (0,1):5}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2}, idx_selector_and_idx_window_to_sleep_to_load_page={(0,2):4})
                                
            else :  
                thumbnail_selector = "a[class*='gallery-grid-link ng-tns-c2742463904']"
                full_res_pic_selector = "img[class*='img img-fluid block-center']"
                video_selector = "div[_ngcontent-ng-c1455865278][class*='asset-embedded video-clip'] > iframe"
                full_res_vid_selector = "video > source"
                youtube_vid_selector = "div[_ngcontent-ng-c2649426467][class*='asset-embedded']"
                dict_of_selector = {(0,0):thumbnail_selector, (0,1):full_res_pic_selector, (1,1):video_selector, (1,2):full_res_vid_selector}
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,1):'src', (1,1):'src', (1,2):'src'},
                                list_of_idx_selector_and_idx_window_with_error_allowed = [(1,1)], list_of_idx_selector_and_idx_window_to_ignore=[(2,2)],
                                idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):5}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2}, idx_selector_and_idx_window_to_sleep_to_load_page={(0,1):4})

        elif site == "Threads":
            self.site_for_filename = "threads"
            thumbnail_selector = "div[class*='x1xdureb xkbb5z x13vxnyz'] img" 
            dict_of_selector = {(0,0):thumbnail_selector}
            Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'src'},
                                            idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):5}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})

        elif site == "Deviantart":
            self.site_for_filename = "deviantart"
            album_selector = "div[class*='_1xcj5 _1QdgI'] > a" 
            thumbnail_selector = "div[class*='_2Rewc']>img"   #https://www.deviantart.com/vyrhelle-vyrl/art/The-Oracle-of-Ausros-1104091276
            dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}
            Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_extract_extension={(0,1) : lambda url: ".jpg"}, idx_selector_and_idx_window_to_get_attribute = {(0,1):'src'},
                            idx_selector_and_idx_window_to_search_in_all_pages = {(0,0): ("page=1", "a[class*='_1qdQj']", -2)},
                            idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})
        elif site == "Site Perso":
            self.site_for_filename = "site_perso"
            if id_artist == 6: # https://ictb.life
                thumbnail_selector = "a[class*='gallery-masonry-lightbox-link'] img"
                dict_of_selector = {(0,0):thumbnail_selector}
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'data-src'},
                                idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})
            elif id_artist == 7: # https://nihoame.com
                album_selector = "a[class*='fusion-link-wrapper']"
                thumbnail_selector = "a[class*='avada-product-gallery-lightbox-trigger']"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}   
                def choose_element(elements): 
                    if len(elements)>1: return [elements[1]]
                    else : return elements
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_choose_element = {(0,1):choose_element},
                                                                    idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})
            elif id_artist == 14: # https://www.ctnplant.com
                thumbnail_selector = "source[type*='image']"
                dict_of_selector = {(0,0):thumbnail_selector}   
                def search_for_url(text): 
                    url = text.split('4x, ')[1]
                    url = url.split(' 5x')[0]
                    return(url)
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'srcset'},
                                                                    idx_selector_and_idx_window_to_search_for_url = {(0,0):search_for_url},
                                                                    idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):5}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})
            elif id_artist == 18 and url_from_db=="https://www.mathieucoudray.com/boutique/tableaux/" or url_from_db=="https://www.mathieucoudray.com/boutique/vente-d-originaux-1/":
                thumbnail_selector = "a[class*='cc-product-superzoom cc-no-clickable-arrow sz-thumb']"
                dict_of_selector = {(0,0):thumbnail_selector}   
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector,
                                    idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})
            elif id_artist == 18 and url_from_db=="https://www.mathieucoudray.com/boutique/cartes-postales/":
                album_selector = "a[class*='cc-webview-product-image j-catalog-product-image-link']"
                thumbnail_selector = "a[class*='cc-product-superzoom cc-no-clickable-arrow sz-thumb']"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}   
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector,
                                idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2, (0,1):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2, (0,1):2})
            elif id_artist == 20: # "https://nayth.art"
                thumbnail_selector = "figure[class*='vp-portfolio__item'] img"
                dict_of_selector = {(0,0):thumbnail_selector}   
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'src'},
                                                                     idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})
            elif id_artist == 22: # https://luffystud-art.com/
                album_selector = "div[class*='image-block'] > a:first-child"
                thumbnail_selector = "div[class*='woocommerce-product-gallery__wrapper'] a"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}   
                def choose_element1(elements): 
                    if len(elements)>1: return [elements[1]]
                    else : return elements 
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_choose_element = {(0,1):choose_element1},
                                                                      idx_selector_and_idx_window_to_search_in_all_pages = {(0,0): ("page/1", "a[class*='page-numbers']", -2)},
                                                                      idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})
            elif id_artist == 30: # https://danielazconegui.com  ne fonctionne pas (anti scrapping) ('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))
                album_selector = "a[class*='product_img_link    pro_img_hover_scale']"
                thumbnail_selector = "a[class*='  replace-2x ']"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}   
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_search_in_all_pages = {(0,0): ("page=1", "a[class*='page']", -1)})
            elif id_artist == 43: # https://dwarxshop.com #to define
                thumbnail_selector = "img[class*='grid-product__image lazyautosizes lazyloaded']"
                dict_of_selector = {(0,0):thumbnail_selector}   
                def search_for_url(text): 
                    url = text.split('900w, ')[1]
                    url = url.split(' 1080w')[0]
                    return(url)
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'srcset'},
                                                idx_selector_and_idx_window_to_search_for_url = {(0,0):search_for_url}, idx_selector_and_idx_window_to_sleep_to_load_page={(0,0):3}, 
                                                idx_selector_and_idx_window_to_search_in_all_pages = {(0,0): ("page=1", "a[class*='page-link js-search-link']", -1)},
                                                idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, )
                
            elif "https://kudnallashop.com" in url_from_db:
                album_selector = "a[class*='grid-view-item__link grid-view-item__image-container full-width-link']"
                thumbnail_selector = "img[role*='presentation']"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}        
                def search_for_url(text): 
                    url = text.replace("_1024x1024", "")
                    return(url)   
                def search_for_max_pages(text): 
                    url = text.replace("Page 1 sur ", "")
                    return(url)       
                def choose_element(elements): 
                    if len(elements)>1: return [elements[0]]
                    else : return elements 
                if "https://kudnallashop.com/collections/impressions-dart-art-prints?page=1" in url_from_db:
                    Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,1):'src'},
                                                    idx_selector_and_idx_window_to_search_in_all_pages = {(0,0): ("page=1", "li[class*='pagination__text']", -1)},
                                                    idx_selector_and_idx_window_to_search_for_max_pages = {(0,0):search_for_max_pages},
                                                    idx_selector_and_idx_window_to_search_for_url = {(0,1):search_for_url}, idx_selector_and_idx_window_to_choose_element = {(0,1):choose_element},
                                                    idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2})
                else:
                    Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,1):'src'},
                                                    idx_selector_and_idx_window_to_search_for_url = {(0,1):search_for_url}, idx_selector_and_idx_window_to_choose_element = {(0,1):choose_element},
                                                    idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2})
            elif "https://www.anna-karen.com" in url_from_db :
                thumbnail_selector = "img[class*='gallery-item-visible gallery-item gallery-item-preloaded']"
                dict_of_selector = {(0,0):thumbnail_selector}   
                def search_for_url(text): 
                    url = text.split('.jpg')[0]
                    url += '.jpg'
                    return(url)
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'src'},
                                                                    idx_selector_and_idx_window_to_search_for_url = {(0,0):search_for_url},
                                                                    idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):5}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2}) 
            elif "https://www.lily-fu.com" in url_from_db :
                page_selector = "div[class*='grid-category grid-category'] a[class*='grid-category__image']"
                album_selector = "div[class*='grid-product__wrap-inner'] a[class*='grid-product__image']"
                thumbnail_selector = "img[class*='details-gallery__photoswipe-index-0 details-gallery__picture']"
                dict_of_selector = {(0,0):page_selector, (0,1):album_selector, (0,2):thumbnail_selector}    
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,2):'src'},
                                              idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,2):2}) 
            elif "https://www.frozen-garden.com" in url_from_db :
                thumbnail_selector1 = "div[class*='vc_column-inner'] div[class*='vc_single_image-wrapper   vc_box_border_grey'] > img[src*='https://www.frozen-garden.com/wp-content/uploads/2023/01/ab-1.jpg']"
                thumbnail_selector2 = "div[class*='vc_column-inner'] div[class*='vc_single_image-wrapper   vc_box_border_grey'] > img:not([src*='https://www.frozen-garden.com/wp-content/uploads/2023/01/ab-1.jpg'])"
                thumbnail_selector3 = "div[class*='vc_column-inner'] div[class*='qode-aig-image-inner'] > img"
                dict_of_selector = {(0,0):thumbnail_selector1, (1,0):thumbnail_selector2, (2,0):thumbnail_selector3}
                def search_for_url(text): 
                    if " 1000w" in text : 
                        url = text.split(' 1000w')[0]
                    else : url = text
                    return(url)
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector,  
                                idx_selector_and_idx_window_to_get_attribute = {(0,0):'src', (1,0):'data-srcset', (2,0):'data-src'}, idx_selector_and_idx_window_to_search_for_url = {(0,0):search_for_url, (1,0):search_for_url, (2,0):search_for_url},
                                idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2}, idx_selector_and_idx_window_to_sleep_to_load_page={(0,0):3}) 
            elif "https://www.ybpkstudio.com" in url_from_db :
                album_selector = "a[class*='AJctir bGFTjD']"
                thumbnail_selector = "wow-image img"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}    
                def search_for_url(text): 
                    if "png" in text : 
                        url = text.split('~mv2.png/')[0]
                        url = url + '~mv2.png'
                    if "jpg" in text : 
                        url = text.split('~mv2.jpg/')[0]
                        url = url + '~mv2.jpg'
                    return(url)
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,1):'src'}, idx_selector_and_idx_window_to_search_for_url = {(0,1):search_for_url}) 
            elif "https://picturas.fr" in url_from_db :
                album_selector = "div[class*='et_pb_row et_pb_row_6'] a[class*='woocommerce-LoopProduct-link woocommerce-loop-product__link']"
                thumbnail_selector = "img[class*='zoomImg']"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,1):'src'},
                                                                      idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2}) 
            elif "https://vyrhelle.com" in url_from_db :
                thumbnail_selector = "li[class*='col-xs-6 col-sm-4 col-md-3']"
                dict_of_selector = {(0,0):thumbnail_selector}
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'data-src'}, add_curent_url_to_caught_url_via_selector=True,
                                                                    idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2}) 
            elif "https://gwendolyn" in url_from_db :
                album_selector = "a[class*='list-product']"
                thumbnail_selector = "a[data-selector*='os-theme-gallery-main-image-1']"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector,
                                              idx_selector_and_idx_window_to_search_in_all_pages = {(0,0): ("page=1", "a[class*='pagination-item generated-link-item']", -2)})
            elif "https://www.tutankart.com" in url_from_db :
                album_selector = "a[class*='grid-item']"
                thumbnail_selector = "img"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector} 
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,1):'data-src'},
                                                                    idx_selector_and_idx_window_to_sleep_between_scroll={(0,1):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,1):2})
            elif "https://a2twilldraw.com" in url_from_db :
                thumbnail_selector = "a[class*='product__media product__media--featured lazyloaded']"
                dict_of_selector = {(0,0):thumbnail_selector} 
                def search_for_url(text): 
                    url = text.split(',')[-1]
                    url = url.split(' ')[-3]
                    return('https:'+url)
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'data-bgset'},
                                                idx_selector_and_idx_window_to_search_for_url = {(0,0):search_for_url},
                                                idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2}) 
            elif "https://www.snipsnipart.com" in url_from_db : #to define
                print("/!\ not define (around 800line dl_work)")
                with open(self.author_without_total_dl_file_path, 'a', encoding='utf-8') as f:
                    f.write(f"\n{'-'*50}\n")
                    f.write(f"{id_artist}, {url_from_db} \n")
                    f.write(f"website not fully constructed")
                    f.write(f"\n{'-'*50}\n")
            elif "https://helenelenoble.com" in url_from_db :
                if "galerie" in url_from_db:
                    thumbnail_selector = "div[class*='swiper-slide'] img"
                    dict_of_selector = {(0,0):thumbnail_selector} 
                    Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'src'}) 
                if "boutique" in url_from_db:
                    album_selector = "ul[class*='products content-wrap product-archive grid-cols grid-ss-col-2 grid-sm-col-3 grid-md-col-4 grid-lg-col-5 woo-archive-action-on-hover woo-archive-btn-text woo-archive-loop  woo-archive-image-hover-none'] a"
                    thumbnail_selector = "ul[class*='products content-wrap product-archive grid-cols grid-ss-col-2 grid-sm-col-3 grid-md-col-4 grid-lg-col-5 woo-archive-action-on-hover woo-archive-btn-text woo-archive-loop  woo-archive-image-hover-none'] img"
                    dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector} 
                    def search_for_url(text): 
                        url = text.replace('-300x300','')
                        return(url)
                    Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,1):'src'},
                                                    idx_selector_and_idx_window_to_search_for_url = {(0,1):search_for_url}, 
                                                    idx_selector_and_idx_window_to_search_in_all_pages = {(0,1): ("page/1", "a[class*='page-numbers']", -2)},
                                                    idx_selector_and_idx_window_to_sleep_between_scroll={(0,1):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,1):2}) 
            elif "https://www.darcyhw.com" in url_from_db :
                thumbnail_selector = "img[class*='thumb-image loaded']"
                dict_of_selector = {(0,0):thumbnail_selector} 
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'data-src'},
                                                                        idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):5}) 
            elif "https://www.shirogane-sama.com" in url_from_db:
                thumbnail_selector = "source[type*='image']"
                dict_of_selector = {(0,0):thumbnail_selector}   
                def search_for_url(text): 
                    url = text.split('4x, ')[1]
                    url = url.split(' 5x')[0]
                    return(url)
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'srcset'},
                                                                    idx_selector_and_idx_window_to_search_for_url = {(0,0):search_for_url},
                                                                    idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):8}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})          
            elif "https://www.elorapautrat.com" in url_from_db:
                thumbnail_selector = "div[id*='thumbnails'] img"
                dict_of_selector = {(0,0):thumbnail_selector}   
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'data-src'},
                                                                        idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})
            elif "https://www.highkeysakimi.com" in url_from_db:
                thumbnail_selector = "a[class*='static-product-image product product-image s123-image-ratio-3-4 bgLazyload s123-fast-page-load entered loaded']"
                dict_of_selector = {(0,0):thumbnail_selector}   
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'data-bg'},
                                                                      idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):8}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})
            elif "https://www.zellgarm.com" in url_from_db:
                thumbnail_selector = "source[type*='image']"
                dict_of_selector = {(0,0):thumbnail_selector}   
                def search_for_url(text): 
                    url = text.split('4x, ')[1]
                    url = url.split(' 5x')[0]
                    return(url)
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector, idx_selector_and_idx_window_to_get_attribute = {(0,0):'srcset'},
                                                                    idx_selector_and_idx_window_to_search_for_url = {(0,0):search_for_url}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})   
            elif "https://chane-art.com" in url_from_db:
                thumbnail_selector = "a[class*='thumbnail product-thumbnail'] img"
                dict_of_selector = {(0,0):thumbnail_selector}                   
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector,
                                                idx_selector_and_idx_window_to_get_attribute = {(0,0):'data-full-size-image-url'},
                                                idx_selector_and_idx_window_to_search_in_all_pages = {(0,0): ("page=1", "a[class*='js-search-link']", -2)},
                                                idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2})
            elif "https://shop.ukiyoeheroes.com" in url_from_db : #to define
                print("/!\ not define (around 800line dl_work)")
                with open(self.author_without_total_dl_file_path, 'a', encoding='utf-8') as f:
                    f.write(f"\n{'-'*50}\n")
                    f.write(f"{id_artist}, {url_from_db} \n")
                    f.write(f"website not fully constructed")
                    f.write(f"\n{'-'*50}\n")
            elif "https://lordover.shop" in url_from_db:
                thumbnail_selector = "a[class*='thumbnail product-thumbnail'] img"
                dict_of_selector = {(0,0):thumbnail_selector}                   
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector,
                                                idx_selector_and_idx_window_to_get_attribute = {(0,0):'data-full-size-image-url'}, 
                                                idx_selector_and_idx_window_to_search_in_all_pages = {(0,0): ("page=1", "a[class*='js-search-link']", -2)},
                                                idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2, (0,1):2},  idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2, (0,1):2})
            elif "https://www.plumesetcrocs.fr" in url_from_db:
                album_selector = "li[class*='product-category product'] a"
                thumbnail_selector = "ul[class*='products columns-4'] img"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}        
                def search_for_url(text): 
                    url = text.replace("-" + text.split('-')[-1].split('.')[-2], "")
                    return(url)             
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector,
                                            idx_selector_and_idx_window_to_get_attribute = {(0,1):'src'}, idx_selector_and_idx_window_to_search_in_all_pages = {(0,1): ("page/1", "a[class*='page-numbers']", -2)},
                                            idx_selector_and_idx_window_to_search_for_url = {(0,1):search_for_url}, idx_selector_and_idx_window_to_stop_condition = {(0,1):"section[aria-label*='Produits populaires']"}, idx_selector_and_idx_window_to_sometimes_sub_albums = {(0,1):(0,0)},
                                            idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2, (0,1):2, (0,2):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2, (0,1):2, (0,2):2})
            elif "https://kaevane.com" in url_from_db:
                album_selector = "li[class*='product-category product'] a"
                thumbnail_selector = "ul[class*='products columns-4'] img"
                dict_of_selector = {(0,0):album_selector, (0,1):thumbnail_selector}        
                def search_for_url(text): 
                    url = text.replace("-" + text.split('-')[-1].split('.')[-2], "")
                    return(url)             
                Selenium_Specific_Url_From_DB(selenium_loop_of_url_from_db, dict_of_selector,
                                            idx_selector_and_idx_window_to_get_attribute = {(0,1):'src'}, idx_selector_and_idx_window_to_search_in_all_pages = {(0,1): ("page/1", "a[class*='page-numbers']", -2)},
                                            idx_selector_and_idx_window_to_search_for_url = {(0,1):search_for_url}, idx_selector_and_idx_window_to_stop_condition = {(0,1):"section[aria-label*='Produits populaires']"}, idx_selector_and_idx_window_to_sometimes_sub_albums = {(0,1):(0,0)},
                                            idx_selector_and_idx_window_to_sleep_between_scroll={(0,0):2, (0,1):2, (0,2):2}, idx_selector_and_idx_window_to_scroll_to_top_sleep={(0,0):2, (0,1):2, (0,2):2})
            else : 
                print("/!\ not in list of artist in the Dl_artwork code")
                with open(self.author_without_total_dl_file_path, 'a', encoding='utf-8') as f:
                    f.write(f"\n{'-'*50}\n")
                    f.write(f"{id_artist}, {url_from_db} \n")
                    f.write(f"Site perso but no case for it")
                    f.write(f"\n{'-'*50}\n")
        
        # self.dl_completed.erase_line("Id Artist : 10")
        # with open(self.dl_completed_file_path, 'r', encoding='utf-8') as f:
        #     print("before scraping complete")
        #     print(f.readlines())
        #     print("end scraping complete")
        print("Scraping complete.")   



class Selenium_Manager:
    def __init__(self, dl_work, time_wait_driver=10):
        self.dl_work = dl_work
        
        options = Options()
        # options.add_argument("--headless")  
        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, time_wait_driver)
        
        
    def open_window_with_url (self, url, maximize=False):
        self.driver.execute_script("window.open('');")
        self.driver.switch_to.window(self.driver.window_handles[-1])
        self.driver.get(url) 
        if maximize : self.driver.maximize_window()

    def close_window (self):
        self.driver.close()
        self.driver.switch_to.window(self.driver.window_handles[-1])

    def quit(self):
        self.driver.quit()


    def sanitize_cookies(self, cookies):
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

    def uploading_cookies (self, cookies): 
        sanitized_cookies = self.sanitize_cookies(cookies)
        for cookie in sanitized_cookies:
            try:
                self.driver.add_cookie(cookie)
            except Exception as e:
                print(f"Failed to add cookie {cookie['name']}: {e}")
        self.driver.refresh()
        return sanitized_cookies
        
              
    def turn_url_into_part_filename(self, str_url):
        str_url = str_url.replace("?", "@Q@")  
        str_url = str_url.replace("&", "@A@")  
        str_url = str_url.replace("=", "@E@")
        str_url = str_url.replace("/", "@S@")
        str_url = str_url.replace(":", "@T@")
        # str_url = str_url.replace(".jpg", "@Pj@")
        # str_url = str_url.replace(".jpeg", "@Pje@")
        # str_url = str_url.replace(".webp", "@Pw@")
        # str_url = str_url.replace(".png", "@Pp@")
        # str_url = str_url.replace(".mp4", "@Pm@")
        # str_url = str_url.replace(".gif", "@Pg@")
        # str_url = str_url.replace(".heic", "@Ph@")
        # str_url = str_url.replace(".bmp", "@Pb@")
        # str_url = str_url.replace(".avi", "@Pa@")
        # str_url = str_url.replace(".mov", "@Pmo@")
        # str_url = str_url.replace(".mkv", "@Pmk@")
        str_url = str_url.replace(".", "@P@")
        return(str_url)  
     

    def scroll_to_bottom(self, sleep_between_scroll=1):
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(sleep_between_scroll)

    def scroll_to_top_gradually(self, sleep_time):
        total_height = self.driver.execute_script("return document.body.scrollHeight")
        current_position = total_height
        
        while current_position > 0:
            current_position = max(0, current_position - 1000)
            self.driver.execute_script(f"window.scrollTo(0, {current_position});")
            time.sleep(sleep_time)


class Selenium_Loop_Of_Url_From_DB:
    def __init__(self, selenium_manager, site, site_for_filename, id_artist, begin_text_of_progression, url_from_db):
        self.site = site
        self.site_for_filename = site_for_filename
        self.id_artist = id_artist
        self.begin_text_of_progression = begin_text_of_progression
        self.url_from_db = url_from_db

        self.selenium_manager = selenium_manager

class Selenium_Specific_Url_From_DB: # Inheritance (Selenium_Specific_Url_From_DB(Selenium_Manager)) is useful when all loops are fundamentally types of Selenium_Manager that share core behaviors. 
                        # Composition is preferred when you want to reuse an existing Selenium_Manager instance across multiple distinct tasks without tying them directly into the same inheritance hierarchy.
    def __init__(self, selenium_loop_of_url_from_db, dict_of_selector, **kwargs):
        self.dict_of_selector = dict_of_selector
        
        self.site_for_filename = selenium_loop_of_url_from_db.site_for_filename
        self.id_artist = selenium_loop_of_url_from_db.id_artist
        self.begin_text_of_progression = selenium_loop_of_url_from_db.begin_text_of_progression
        self.url_from_db =  selenium_loop_of_url_from_db.url_from_db
        
        self.selenium_manager = selenium_loop_of_url_from_db.selenium_manager
        self.driver = self.selenium_manager.driver
        self.wait = self.selenium_manager.wait
        self.dl_work = self.selenium_manager.dl_work
        self.file_url_db = self.dl_work.file_url_db

        self.idx_selector_and_idx_window_to_img_progression = []
        self.idx_selector_and_idx_window_to_dl_completed = []
        
        # index selector are in fact first index selector of the page (since we load the page depending on the window, not the selector, no need to cite all the selector of the window)
        self.idx_selector_and_idx_window_to_extract_extension = kwargs.get("idx_selector_and_idx_window_to_extract_extension", {})
        self.idx_selector_and_idx_window_to_get_attribute = kwargs.get("idx_selector_and_idx_window_to_get_attribute", {})
        self.idx_selector_and_idx_window_to_choose_element = kwargs.get("idx_selector_and_idx_window_to_choose_element", {})
        self.idx_selector_and_idx_window_to_search_for_url = kwargs.get("idx_selector_and_idx_window_to_search_for_url", {})
        self.idx_selector_and_idx_window_to_scroll_to_top_sleep = kwargs.get("idx_selector_and_idx_window_to_scroll_to_top_sleep", {}) 
        self.idx_selector_and_idx_window_to_sleep_to_load_page = kwargs.get("idx_selector_and_idx_window_to_sleep_to_load_page", {}) 
        self.idx_selector_and_idx_window_to_sleep_between_scroll = kwargs.get("idx_selector_and_idx_window_to_sleep_between_scroll", {}) 
        self.idx_selector_and_idx_window_to_sometimes_sub_albums = kwargs.get("idx_selector_and_idx_window_to_sometimes_sub_albums", {})
        self.idx_selector_and_idx_window_to_stop_condition = kwargs.get("idx_selector_and_idx_window_to_stop_condition", {}) # if search in all pages doesn't stop by itself since it has thumbnail/img to dl even if no new pages
        self.idx_selector_and_idx_window_to_search_in_all_pages = kwargs.get("idx_selector_and_idx_window_to_search_in_all_pages", {})
        self.idx_selector_and_idx_window_to_search_for_max_pages = kwargs.get("idx_selector_and_idx_window_to_search_for_max_pages", {})
        self.list_of_idx_selector_and_idx_window_with_error_allowed = kwargs.get("list_of_idx_selector_and_idx_window_with_error_allowed", []) 
        self.list_of_idx_selector_and_idx_window_to_ignore = kwargs.get("list_of_idx_selector_and_idx_window_to_ignore", []) 
        self.add_curent_url_to_caught_url_via_selector = kwargs.get("add_curent_url_to_caught_url_via_selector", False)
        
        print(f"Scraping images from: {self.url_from_db}")
        self.from_url_of_the_artist_to_dl_full_res ()
        
        
    def tabulation(self, idx_window, sub_albums_tab) : return ("      "*(idx_window + 1) + "," + "      "*(sub_albums_tab) + ",")


    def download_image(self, image_url, filename):
        response = requests.get(image_url, stream=True, timeout=10)
        if response.status_code == 200:
                
                # Save the image
                with open(os.path.join(self.dl_work.download_directory_path, filename) , "wb") as file:
                    for chunk in response.iter_content(1024):
                        file.write(chunk)
                
    def generate_unique_filename(self, extension):
        timestamp = int(time.time() * 1000)
        filename = f"id_artist_{self.id_artist}_---_{timestamp}_---__---__---_{self.site_for_filename}{extension}"
        # id_artist_{id_artist}_---_{link_url}_---_{date}_---_{index}_---_{site_for_filename}
        return filename   
    

    def get_full_resolution_url(self, full_res_url, idx_selector, idx_window, sub_albums_tab):
        if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_extract_extension.keys(): 
            sub_extract_extention = self.idx_selector_and_idx_window_to_extract_extension[(idx_selector, idx_window)]
        else : sub_extract_extention = lambda url: "." + url.split('?')[0].split(".")[-1]
            
        if full_res_url and full_res_url.startswith("//"):
            full_res_url = "https:" + full_res_url
        if full_res_url and full_res_url.startswith("http"):
            extension = sub_extract_extention(full_res_url)                                            
            if extension not in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.heic', '.mp4', '.avi', '.mov', '.mkv']:
                print(f"Problem with extension {extension}: Search in Dl_artwork 300 line")
                sys.exit()
                
            filename = self.generate_unique_filename(extension)
            
        if not self.file_url_db.url_exists(full_res_url):
            print(self.tabulation(idx_window, sub_albums_tab) + "   " + f"Step {(idx_selector, idx_window)}.5 : download image")
            self.download_image(full_res_url, filename)
            self.file_url_db.add_entry(filename, full_res_url)
        else:
            print(self.tabulation(idx_window, sub_albums_tab) + "   " + f"Step {(idx_selector, idx_window)}.5 : image already downloaded")
                        
    def load_elt_of_the_page(self, idx_window, all_idx_selector_for_this_window, sub_albums_tab):
        previous_idx_selector_to_clickable_thumbnails = {}
        idx_selector_to_clickable_thumbnails = {}
        previous_position = 0
        while True:
            should_continue = True
            print(self.tabulation(idx_window, sub_albums_tab) + f"Load the page... ") 
            print(self.tabulation(idx_window, sub_albums_tab) + f"Index selector {all_idx_selector_for_this_window} for window {idx_window}")
            for idx_selector in all_idx_selector_for_this_window:
                if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_sleep_to_load_page.keys() : 
                    sleep_to_load_page = self.idx_selector_and_idx_window_to_sleep_to_load_page[(idx_selector, idx_window)]
                    time.sleep(sleep_to_load_page)
                    break
                else : time.sleep(2)
            while should_continue:
                for idx_selector in all_idx_selector_for_this_window : 
                    selector = self.dict_of_selector[(idx_selector, idx_window)]
                    clickable_thumbnails = self.driver.find_elements(By.CSS_SELECTOR, selector) # If they’re not yet present, it simply returns an empty list without waiting
                    print(self.tabulation(idx_window, sub_albums_tab) + f"(idx window, idx selector) : {(idx_selector, idx_window)}, nbr of elts : {len(clickable_thumbnails)},  selector : {selector}")
                    if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_choose_element.keys():
                        clickable_thumbnails = self.idx_selector_and_idx_window_to_choose_element[(idx_selector, idx_window)](clickable_thumbnails)
                    idx_selector_to_clickable_thumbnails[idx_selector] = clickable_thumbnails

                total_height = self.driver.execute_script("return document.body.scrollHeight")
                
                if previous_idx_selector_to_clickable_thumbnails == idx_selector_to_clickable_thumbnails and previous_position == total_height:
                    should_continue = False  # Instead of break, set flag to False
                else:
                    previous_position = total_height
                    previous_idx_selector_to_clickable_thumbnails = idx_selector_to_clickable_thumbnails
                    
                    for idx_selector in all_idx_selector_for_this_window:
                        if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_sleep_between_scroll.keys() : 
                            print(self.tabulation(idx_window, sub_albums_tab) + f"Scrolling... ") # {current_count} thumbnails loaded so far.")
                            sleep_between_scroll = self.idx_selector_and_idx_window_to_sleep_between_scroll[(idx_selector, idx_window)]
                            self.selenium_manager.scroll_to_bottom(sleep_between_scroll)
                            break
                        elif (idx_selector, idx_window+1) in self.dict_of_selector : # by default put a scroll if not last window
                            print(self.tabulation(idx_window, sub_albums_tab) + f"Scrolling... ") # {current_count} thumbnails loaded so far.")
                            self.selenium_manager.scroll_to_bottom(2)
                            break
             
            for idx_selector in all_idx_selector_for_this_window:           
                if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_scroll_to_top_sleep.keys(): 
                    scroll_to_top_sleep = self.idx_selector_and_idx_window_to_scroll_to_top_sleep[(idx_selector, idx_window)]
                    print(self.tabulation(idx_window, sub_albums_tab) + f"Scroll to Top")
                    self.selenium_manager.scroll_to_top_gradually(sleep_time=scroll_to_top_sleep)
                    selector = self.dict_of_selector[(idx_selector, idx_window)]
                    clickable_thumbnails = self.driver.find_elements(By.CSS_SELECTOR, selector) # If they’re not yet present, it simply returns an empty list without waiting
                    print(self.tabulation(idx_window, sub_albums_tab) + f"(idx window, idx selector) : {(idx_selector, idx_window)}, nbr of elts : {len(clickable_thumbnails)},  selector : {selector}")
                    if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_choose_element.keys():
                        clickable_thumbnails = self.idx_selector_and_idx_window_to_choose_element[(idx_selector, idx_window)](clickable_thumbnails)
                    idx_selector_to_clickable_thumbnails[idx_selector] = clickable_thumbnails
                    break

            if previous_idx_selector_to_clickable_thumbnails == idx_selector_to_clickable_thumbnails:
                break  # This break will exit the outer loop
            print(self.tabulation(idx_window, sub_albums_tab) + f"Scrolling top bot... ") # {current_count} thumbnails loaded so far.")
        
        return idx_selector_to_clickable_thumbnails
   
   
    def text_of_progression(self, idx_window, sub_albums_tab, not_the_last=False, print_bool=True):
        # print(self.idx_selector_and_idx_window_to_img_progression)
        list_idx_selector_and_idx_window_to_img_progression = self.idx_selector_and_idx_window_to_img_progression
        if not_the_last : list_idx_selector_and_idx_window_to_img_progression = self.idx_selector_and_idx_window_to_img_progression[:-1]
        text = self.begin_text_of_progression
        for (part, total) in list_idx_selector_and_idx_window_to_img_progression:
            text += f"{part}/{total}  "
        if print_bool : print(self.tabulation(idx_window, sub_albums_tab) + "Progression : " + text)
        return text
   
    def run_through_all_the_thumbnail_and_display_progression(self, clickable_thumbnails, idx_selector, idx_window, sub_albums_tab, **kwargs):
        print(self.tabulation(idx_window, sub_albums_tab) + "run_through_all_the_thumbnail_and_display_progression")
        self.clickable_thumbnails = clickable_thumbnails
            
        for index_thumbnail, clickable_thumbnail in enumerate(clickable_thumbnails, 1):
            self.idx_selector_and_idx_window_to_img_progression.append((index_thumbnail, len(clickable_thumbnails)))
            text = self.text_of_progression(idx_window, sub_albums_tab)
            try:
                if not self.dl_work.dl_completed.search(text):
                    if (idx_selector, idx_window) not in self.list_of_idx_selector_and_idx_window_to_ignore:
                        print(self.tabulation(idx_window, sub_albums_tab) + "   " + f"Step {(idx_selector, idx_window)}.3 : get the url from the thumbnail")
                        self.get_url_from_webelement_and_navigate_or_download(clickable_thumbnail, idx_selector, idx_window, sub_albums_tab, **kwargs)
                        if (idx_selector, idx_window+1) not in self.dict_of_selector.keys():
                            if hasattr(self, 'text_of_progression_error'): 
                                if text != self.text_of_progression_error:
                                    self.dl_work.dl_completed.add(text)
                            else : self.dl_work.dl_completed.add(text)
                    else : #  no get url but still enter the url in the history
                        if (idx_selector, idx_window+1) not in self.dict_of_selector.keys():
                            if hasattr(self, 'text_of_progression_error'): 
                                if text != self.text_of_progression_error:
                                    self.dl_work.dl_completed.add(text)
                            else : self.dl_work.dl_completed.add(text)
            except : raise
            finally : self.idx_selector_and_idx_window_to_img_progression.pop()
                

    def get_url_from_webelement_and_navigate_or_download(self, clickable_thumbnail, idx_selector, idx_window, sub_albums_tab, **kwargs):
        if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_get_attribute.keys(): 
            get_attribute = self.idx_selector_and_idx_window_to_get_attribute[(idx_selector, idx_window)]
        else : get_attribute = "href"
        print(self.tabulation(idx_window, sub_albums_tab) + "   " + 'get_attribute', get_attribute)
        # print("\n", clickable_thumbnail.get_attribute('outerHTML'),"\n")
        image_website_url = clickable_thumbnail.get_attribute(get_attribute)
        print(self.tabulation(idx_window, sub_albums_tab) + "   " + image_website_url)
        
        if self.add_curent_url_to_caught_url_via_selector : image_website_url = self.driver.current_url + image_website_url
        if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_search_for_url.keys(): 
            image_website_url = self.idx_selector_and_idx_window_to_search_for_url[(idx_selector, idx_window)](image_website_url)
        print(self.tabulation(idx_window, sub_albums_tab) + "   " + "URL - " + image_website_url)

        if (idx_selector, idx_window+1) in self.dict_of_selector.keys():   
            print(self.tabulation(idx_window, sub_albums_tab) + "   " + f"Step {(idx_selector, idx_window)}.4: open thumbnail")
            self.from_url_of_the_artist_to_dl_full_res(url=image_website_url, idx_window=idx_window+1, idx_selector=idx_selector, sub_albums_tab=sub_albums_tab, **kwargs)

        else : #last window
            print(self.tabulation(idx_window, sub_albums_tab) + "   " + f"Step {(idx_selector, idx_window)}.4: onto downloading {image_website_url}")
            self.get_full_resolution_url(image_website_url, idx_selector, idx_window, sub_albums_tab)
            

    def search_in_all_pages(self, idx_selector, idx_window, sub_albums_tab, **kwargs):
        try:
            print(self.tabulation(idx_window, sub_albums_tab) + "launch search_in_all_pages")
            add_to_url, nb_pages_selector, which_element = self.idx_selector_and_idx_window_to_search_in_all_pages[(idx_selector, idx_window)]
            # print(nb_pages_selector, which_element)
            elements = self.driver.find_elements(By.CSS_SELECTOR, nb_pages_selector)
            # for element in elements:
            #     print("text", element.text)
            #     print(element.get_attribute("innerHTML"))
            #     print(element.get_attribute("textContent"))
            # print(len(elements))
            if len(elements) != 0:
                text_for_nb_pages = elements[which_element].get_attribute("textContent")
                if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_search_for_max_pages.keys(): 
                    text_for_nb_pages = self.idx_selector_and_idx_window_to_search_for_max_pages[(idx_selector, idx_window)](text_for_nb_pages)
                # print(text_for_nb_pages)
                nb_pages = int(text_for_nb_pages)
            else : nb_pages = 1
            current_url = self.driver.current_url
            if not current_url.endswith(add_to_url) : 
                if not current_url.endswith("/") : current_url = current_url + "/"
                current_url = current_url + add_to_url
                
            for count in range(1, nb_pages+1):
                self.idx_selector_and_idx_window_to_img_progression.append((count, nb_pages))
                text = self.text_of_progression(idx_window, sub_albums_tab)
                try :
                    if not self.dl_work.dl_completed.search(text):
                        print(self.tabulation(idx_window, sub_albums_tab) + "count page", count)
                        if "page=1" or "page/1" not in current_url: # car souvent page=1 ne s'affiche pas pour la première page
                            if "page=1" in current_url: page_ext = "page=" 
                            elif "page/1" in current_url: page_ext = "page/" 
                            extra_url = f"{page_ext}{count}"
                            self.driver.switch_to.window(self.driver.window_handles[-1])
                            new_url = current_url.replace(f"{page_ext}1", extra_url)
                            print(self.tabulation(idx_window, sub_albums_tab) + f"page url - {new_url}")
                            self.driver.get(new_url)
                            
                            if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_stop_condition.keys(): 
                                stop_condition = self.idx_selector_and_idx_window_to_stop_condition[(idx_selector, idx_window)]
                                # try : 
                                #     self.wait.until(EC.presence_of_element_located(By.CSS_SELECTOR, stop_condition))
                                time.sleep(0.5)
                                elmts = self.driver.find_elements(By.CSS_SELECTOR, stop_condition)
                                if len(elmts) > 0:
                                    print(self.tabulation(idx_window, sub_albums_tab) + f"stop condition found : {stop_condition}")
                                    break
                                else : 
                                # except :
                                    print(self.tabulation(idx_window, sub_albums_tab) + f"stop condition not found : {stop_condition}")
                                    pass
                            
                            try:
                                self.from_url_of_the_artist_to_dl_full_res(idx_window=idx_window, idx_selector=idx_selector, called_by_search_in_all_pages=True, sub_albums_tab=sub_albums_tab, **kwargs)
                            except NoMorePagesException:
                                print(self.tabulation(idx_window, sub_albums_tab) + "second raise")
                                print(self.tabulation(idx_window, sub_albums_tab) + "No more pages found. Stopping search_in_all_pages.")
                                break 
                            except : raise
                        else:
                            try: self.from_url_of_the_artist_to_dl_full_res(idx_window=idx_window, idx_selector=idx_selector, called_by_search_in_all_pages=True, sub_albums_tab=sub_albums_tab, **kwargs)
                            except : raise
                finally : 
                    text = self.text_of_progression(idx_window, sub_albums_tab, print_bool=False)
                    self.check_and_consolidate_tracking(text, idx_window, sub_albums_tab)
                    self.idx_selector_and_idx_window_to_img_progression.pop()
                    
        except : raise
        


    def from_url_of_the_artist_to_dl_full_res(self, url=None, idx_window=0, idx_selector=0, called_by_search_in_all_pages=False, sub_albums=False, sub_albums_tab=0, **kwargs):
        def collect_all_thumbnails(new_idx_selector, idx_window, sub_albums_tab): # Evite de retester ce qui a déjà été testé   
            all_idx_selector_for_this_window = self.find_all_idx_selector_for_this_window(new_idx_selector, idx_window)
            # print(new_idx_selector, all_idx_selector_for_this_window)
            print(self.tabulation(idx_window, sub_albums_tab) + f"Step {(new_idx_selector, idx_window)}.1: Scroll Down")
            idx_selector_to_clickable_thumbnails = self.load_elt_of_the_page(idx_window, all_idx_selector_for_this_window, sub_albums_tab)   
            print(self.tabulation(idx_window, sub_albums_tab) + f"End of scrolling")
            # if self.text_of_progression(idx_window, sub_albums_tab) == "Index site 1/1  Index id_artist 1/4  2/40  " : idx_selector_to_clickable_thumbnails = {0:[], 1:[]} test
            return idx_selector_to_clickable_thumbnails
        
        try : 
            if not called_by_search_in_all_pages and not sub_albums:
                if url is None : url = self.url_from_db
                print(self.tabulation(idx_window, sub_albums_tab) + f"Step {(idx_selector, idx_window)}.0: Navigate to {url}.")
                self.selenium_manager.open_window_with_url(url)

            for new_idx_selector in range(idx_selector, 10):
                print(self.tabulation(idx_window, sub_albums_tab) + f"start of index selector {new_idx_selector}")
                try :
                    if (new_idx_selector, idx_window) in self.idx_selector_and_idx_window_to_sometimes_sub_albums.keys():
                        print(self.tabulation(idx_window, sub_albums_tab) + "sub albums")
                        new_new_idx_selector, new_idx_window = self.idx_selector_and_idx_window_to_sometimes_sub_albums[(new_idx_selector, idx_window)]   
                        sub_albums_tab += 1
                        print(self.tabulation(new_idx_window, sub_albums_tab) + "sub albums may exist")
                        bool_sub_album_useful = self.from_url_of_the_artist_to_dl_full_res(idx_window=new_idx_window, idx_selector=new_new_idx_selector, sub_albums_tab=sub_albums_tab, sub_albums=True, called_by_search_in_all_pages=called_by_search_in_all_pages)
                        # print(bool_sub_album_useful)
                        if bool_sub_album_useful is not None:
                            if not bool_sub_album_useful : 
                                sub_albums_tab -= 1
                                print(self.tabulation(idx_window, sub_albums_tab) + "no sub albums found")
                                raise Exception()
                    else: raise Exception()
                except : 
                    if (new_idx_selector, idx_window) in self.idx_selector_and_idx_window_to_search_in_all_pages.keys() and not called_by_search_in_all_pages and not sub_albums:
                        # if not sub_albums : print(self.tabulation(idx_window, sub_albums_tab) + "not a sub albums")
                        # else : 
                        print(self.tabulation(idx_window, sub_albums_tab) + f"no sub albums {(new_idx_selector, idx_window)}")
                        self.search_in_all_pages(new_idx_selector, idx_window, sub_albums_tab)
                        
                        text = self.text_of_progression(idx_window, sub_albums_tab, print_bool=False)
                        # print("text", text)
                        self.check_and_consolidate_tracking(text, idx_window, sub_albums_tab)
                    else :
                        if (new_idx_selector, idx_window) in self.dict_of_selector.keys() : 
                            if self.first_selector_of_the_page_bool(new_idx_selector, idx_window) :
                                if not sub_albums : print(self.tabulation(idx_window, sub_albums_tab) + "not a sub albums")
                                else : print(self.tabulation(idx_window, sub_albums_tab) + f"into sub albums {(new_idx_selector, idx_window)}")
                                idx_selector_to_clickable_thumbnails = collect_all_thumbnails(new_idx_selector, idx_window, sub_albums_tab)
                                
                                if (new_idx_selector, idx_window) not in self.list_of_idx_selector_and_idx_window_with_error_allowed: # no_element_found_check
                                    if all(len(lst) == 0 for lst in idx_selector_to_clickable_thumbnails.values()) :
                                        if not sub_albums: 
                                            print(self.tabulation(idx_window, sub_albums_tab) + "no elts")
                                            raise Exception("No Elements")  
                                        else :
                                            print(self.tabulation(idx_window, sub_albums_tab) + "no elts in the sub_albums")
                                            return False
                                
                                for idx_selector in idx_selector_to_clickable_thumbnails.keys():
                                    selector = self.dict_of_selector[(idx_selector, idx_window)]
                                    clickable_thumbnails = idx_selector_to_clickable_thumbnails[idx_selector]
                                    print(self.tabulation(idx_window, sub_albums_tab) + f"Step {(idx_selector, idx_window)}.1 : Selector : {selector}") 
                                    self.run_through_all_the_thumbnail_and_display_progression (clickable_thumbnails, idx_selector, idx_window, sub_albums_tab, **kwargs)
                                    
                                text = self.text_of_progression(idx_window, sub_albums_tab, print_bool=False)
                                # print("text", text)
                                self.check_and_consolidate_tracking(text, idx_window, sub_albums_tab)
                                                       
                        
            if not called_by_search_in_all_pages and not sub_albums:
                print(self.tabulation(idx_window, sub_albums_tab) + "   " + "end of index selector")
                print (self.tabulation(idx_window, sub_albums_tab) + "   " + f"close because end of index selector, index window = {idx_window}")
                print(self.tabulation(idx_window, sub_albums_tab) + "   " + f"number of window {len(self.driver.window_handles)}")
                print(self.tabulation(idx_window, sub_albums_tab) + "   " + f"Step (,).6: close window")
                self.selenium_manager.close_window()
                
        except Exception as e: 
            if (idx_selector, idx_window) in self.idx_selector_and_idx_window_to_search_in_all_pages.keys() and not called_by_search_in_all_pages:
                add_to_url = self.idx_selector_and_idx_window_to_search_in_all_pages[(idx_selector, idx_window)][0]
                current_url = self.driver.current_url
                if not current_url.endswith(add_to_url) : 
                    if not current_url.endswith("/") : current_url = current_url + "/"
                    current_url = current_url + add_to_url
            else : current_url = self.driver.current_url
            print("in except")
            print(called_by_search_in_all_pages)
            print(current_url.endswith("page=1"), current_url.endswith("page/1"))
            if called_by_search_in_all_pages and not (current_url.endswith("page=1") or current_url.endswith("page/1")):
                print("do raise!")
                raise NoMorePagesException("No new pages found, stopping search_in_all_pages.")
            else:
                print(self.tabulation(idx_window, sub_albums_tab) + "   " + f"number of window {self.driver.window_handles}")
                print(self.tabulation(idx_window, sub_albums_tab) + "   " + f"Step {(idx_selector, idx_window)}.6: close window")
                self.selenium_manager.close_window()
                # Get the full traceback
                error_traceback = traceback.format_exc()
                
                # Print detailed error information
                print(f"\nError type: {type(e).__name__}")
                print(f"Error message: {str(e)}")
                print("\nFull traceback:")
                print(error_traceback)
                
                # Write detailed error information to file
                self.idx_selector_and_idx_window_to_dl_completed += [(idx_selector, idx_window)]
                self.text_of_progression_error = self.text_of_progression(idx_window, sub_albums_tab)
                with open(self.dl_work.author_without_total_dl_file_path, 'a', encoding='utf-8') as f:
                    f.write(f"\n{'-'*50}\n")
                    f.write(f"Id Artist : {self.id_artist}, URL: {self.url_from_db}\n")
                    f.write(self.text_of_progression_error + current_url + '\n')
                    f.write(f"Error type: {type(e).__name__}\n")
                    f.write(f"Error message: {str(e)}\n")
                    f.write("\nFull traceback:\n")
                    f.write(error_traceback)
                    f.write(f"\n{'-'*50}\n")     
                    
    def check_and_consolidate_tracking(self, base_pattern, idx_window, sub_albums_tab):
        """
        Checks if all image lines for a specific sub-album exist in the tracking file, 
        and if so, replaces them with a single summary line.
        """
        no_line = True
        for line in self.dl_work.dl_completed.lines:
            if base_pattern in line:
                if len(base_pattern.split("/")) == len(line.split("/"))-1:
                    reference_line = line
                    no_line = False
                    break
        
        if no_line : return
        
        image_index_part = reference_line.split()[-1]  # 5/34
        total_images = int(image_index_part.split("/")[-1]) # 34
        
        # Check if all image lines from 1 to total_images exist
        all_images_exist = True
        
        for img_index in range(1, total_images + 1):
            image_line = f"{base_pattern}{img_index}/{total_images}  "
            if not self.dl_work.dl_completed.search(image_line):
                print(image_line)
                print(f"all_images_doesnt_exist break {img_index}")
                return
        
        # If all images exist, erase them and add the summary line
        if all_images_exist:
            print(self.tabulation(idx_window, sub_albums_tab) + "all_images_exist")
            if self.dl_work.dl_completed.search(base_pattern):
                return 
            
            # Remove all individual image lines
            for img_index in range(1, total_images + 1):
                # print("erase line")
                image_line = f"{base_pattern}{img_index}/{total_images}  "
                self.dl_work.dl_completed.erase_line(image_line)
            
            # Add the summary line
            self.dl_work.dl_completed.add(base_pattern)
            
            print(self.tabulation(idx_window, sub_albums_tab) + f"Consolidated {total_images} image lines into summary: {base_pattern}")
      
        

    def first_selector_of_the_page_bool(self, idx_selector, idx_window):
        # print("first_selector_of_the_page_bool?", idx_selector, idx_window)
        bool0 = (idx_selector, idx_window) in self.dict_of_selector.keys()
        bool1 = (idx_selector, idx_window-1) in self.dict_of_selector.keys()
        bool2 = (idx_selector == 0 and idx_window == 0)
        # print(bool0, bool1, bool2)
        return bool0 and (bool1 or bool2)
    
    def alternate_selector_for_this_page_bool(self, idx_selector, idx_window):
        # print("alternate_selector_for_this_page_bool?", idx_selector, idx_window)
        bool0 = (idx_selector, idx_window) in self.dict_of_selector.keys()
        bool1 = (idx_selector, idx_window-1) not in self.dict_of_selector.keys()
        bool2 = (idx_selector != 0 and idx_window == 0)
        # print(bool0, bool1, bool2)
        return bool0 and (bool1 or bool2)
    
    def find_all_idx_selector_for_this_window(self, idx_selector, idx_window):
        if not self.first_selector_of_the_page_bool(idx_selector, idx_window): 
            # print("not first_selector_of_the_page_bool")
            raise
        all_selector_for_this_window = [idx_selector]
        for new_idx_selector in range(idx_selector+1, 10):
            # print("new_idx_selector", new_idx_selector)
            if self.alternate_selector_for_this_page_bool(new_idx_selector, idx_window):
                all_selector_for_this_window.append(new_idx_selector)
            else : break
        # print(idx_selector, idx_window, "all_selector_for_this_window", all_selector_for_this_window)
        return all_selector_for_this_window


class TextHistory:
    def __init__(self, filepath):
        self.filepath = filepath
        self.lines, self.history_set = self.load_history()

    def load_history(self):
        if not os.path.exists(self.filepath):
            return [], set()
        with open(self.filepath, 'r', encoding='utf-8') as f:
            lines = [line.rstrip('\n') for line in f if line.strip()] # only keeps lines where the stripped version is non-empty
        return lines, set(lines)

    def add(self, text):
        if text not in self.history_set:
            with open(self.filepath, 'a', encoding='utf-8') as f:
                f.write(text + "\n")
            self.lines.append(text)
            self.history_set.add(text)

    def search(self, query):
        # print("\n", f",{query},")
        # print("\n",self.history_set)
        return query in self.history_set
    
    def erase_line(self, text):
        """Erase the specific line matching `text` from history."""
        if text in self.history_set:
            self.lines = [line for line in self.lines if line != text]
            self.history_set.discard(text)
            self._rewrite_file()

    def _rewrite_file(self):
        with open(self.filepath, 'w', encoding='utf-8') as f:
            f.write("\n".join(self.lines) + "\n")
                      

class FileToUrlDB:
    def __init__(self, db_path: str):
        """Initialize the database for tracking downloaded images"""
        self.db_path = db_path
        self.table = Table(db_path, "filename_to_url")
        self._initialize_db()

    def _initialize_db(self):
        """Create the database and table if they don't exist"""
        # Check if database file exists
        db_exists = os.path.isfile(self.db_path)
        
        # Create connection to database
        with self.table as db:
            if not db._table_exists():
                # Create the table with required fields
                db.create_new_table("""
                    id_filename INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT UNIQUE NOT NULL,
                    url TEXT NOT NULL
                """)
                print(f"Created new table 'filename_to_url' in {self.db_path}")

    def url_exists(self, url: str) -> bool:
        """Check if a URL already exists in the database"""
        with self.table as db:
            result = db.fetch_all("SELECT 1 FROM filename_to_url WHERE url = ?", (url,))
            return len(result) > 0

    def add_entry(self, filename: str, url: str) -> None:
        """Add a new filename-url pair to the database"""
        with self.table as db:
            try:
                db.insert({"filename": filename, "url": url})
            except sqlite3.IntegrityError:
                # If filename already exists, update the URL
                db.update({"url": url}, {"filename": filename})

    def get_filename_by_url(self, url: str) -> Union[str, None]:
        """Get filename associated with a URL if it exists"""
        with self.table as db:
            result = db.fetchone("SELECT filename FROM filename_to_url WHERE url = ?", (url,))
            return result[0] if result else None

    def get_url_by_filename(self, filename: str) -> Union[str, None]:
        """Get URL associated with a filename if it exists"""
        with self.table as db:
            result = db.fetchone("SELECT url FROM filename_to_url WHERE filename = ?", (filename,))
            return result[0] if result else None
      
class DeletedFilesDB:
    def __init__(self, db_path: str):
        """Initialize the database for tracking downloaded images"""
        self.db_path = db_path
        self.table = Table(db_path, "deleted_filename")
        self._initialize_db()

    def _initialize_db(self):
        """Create the database and table if they don't exist"""
        # Check if database file exists
        db_exists = os.path.isfile(self.db_path)
        
        # Create connection to database
        with self.table as db:
            if not db._table_exists():
                # Create the table with required fields
                db.create_new_table("""
                    id_deleted_filename INTEGER PRIMARY KEY AUTOINCREMENT,
                    deleted_filename TEXT UNIQUE NOT NULL
                """)

    def add_entry(self, filename: str) -> None:
        """Add a new filename to the deleted ones to the database"""
        with self.table as db:
            db.insert({"deleted_filename": filename})
        

class NoMorePagesException(Exception):
    pass
