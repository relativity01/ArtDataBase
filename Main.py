"""
I maintain a personal media and art database that serves as my external memory for creative experiences. It has two main sections:
Media tracking - I log everything I experience (books, games, shows, films) with my personal ratings and notes. 
    I track whether I finished something or dropped it early, who recommended it to me, when I experienced it, and how I felt about it. 
    It pulls key info from online databases (director, date, genre) while filtering out the noise and adding what actually matters to me personally.
Art collection - I catalog artwork I love, pieces I own from conventions, artists I want to remember, and works that inspire my own drawing.

It's essentially my personalized version of Goodreads/IMDb/etc, but tailored to how I actually think about media. 
Instead of losing track of great discoveries or forgetting why I loved something, I have a system that captures my genuine reactions and helps me make better choices about what to experience next. 
Friends occasionally ask me for recommendations, and this makes that much easier too.
"""
import customtkinter as ctk
import sqlite3
from PIL import Image
from tkinter import filedialog
from copy import deepcopy
import webbrowser
import cv2
from CTkMessagebox import CTkMessagebox
import time
import numpy as np
import pyautogui
from moviepy.editor import VideoFileClip
import shutil
import os
from datetime import datetime
from send2trash import send2trash
import filecmp
import uuid
import tkinter as tk
import inspect

import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
parent_directory = os.path.dirname(current_directory)
utils_directory = os.path.join(current_directory, "Utils")
sys.path.insert(1, utils_directory)
sys.path.insert(1, current_directory)

### DONE from windows to panels (not sur 100% of it works though, need to use it to see if evrythings ok)

### TODO passé en revue toutes les oeuvres vu par le passé (surtout roman manga et série vue avec maman, et les personnes avec qui je suis allé au ciné + arcane avec elea)

### TODO put programs for media to automatically fill the information?

### TODO manual    
        # Complete video vu en 2025 youtube
        
### TODO intégrer les images convention
### TODO correct site with no total dl (see the txt files)
### TODO trun 1/40 to progression bar (or percentage) + time?
### TODO Dl toutes les images artistes conventions
### TODO intégrer les images 
### TODO les trier
### TODO Dl toutes les images des artistes queje suis
### TODO top priority Patreon, twitch, youtube or other to buy
### TODO créer une regle pour checker régyulièrement les sites des artistes dont je dl les images


### TODO create a planning of things to watch/see next year (maybe simply everything that is a 10 / reexperience)



    
### TODO Remplir les poster
    ### TODO Pour les media, afficher les poster et/ou les noms
    ### TODO display coefficiented rating of works (with poster)
    
### TODO manual        
        # link youtube à compléter (mettre une condition pour pas de note dans bitable empty, et toujours avoir le youtubeur dans employés)
        # turn audience score to whatever tomatometer did put and get rid of AniDB and get the other site (in access favoris)
        # virer les pubisher =1 dans le bitable et remplacer par le vrai publisher
        # in_a_top, recommend (curator)
        # re rate everything
        
        
### TODO write the backup with what is new at the beginning + if its a too long file cut the end (or by date rather)
### TODO delete field/table that have not check for a long time
### TODO adapt the dynamic layout to boolean (not = ... but True or False)
### TODO change the field order inside table
### TODO long term : fusionner les .db et fusionner les musique/meilleurs moments avec les oeuvres appropriés
### TODO do some research about UI to make it look better
### TODO clean the code (more function/name, more function one after another than one in another (create a function that fetch the ofther function one after the other))
### TODO stop displaying From ... to included when it's not personal or a new line

### TODO ???
### TODO give up is_front? (Replace by the order_index)




from DB_utils import Table, DB, print_all_tables_and_columns
from AutocompleteCombobox import StyledAutocompleteCombobox, ImageAutocompleteCombobox, idStyledAutocompleteCombobox
from DB_initialization import DB_initialization
from Utils import is_path, resize_img_length_goal, get_text_width, is_pic_format, is_video_format, has_valid_extentions, valid_extentions, resize_to_fit
from Dl_artwork import Dl_artwork, FileToUrlDB, DeletedFilesDB

class Main:
    def __init__(self, root):
        # Your existing initialization code...
        self.current_directory = current_directory  
        self.ressources = os.path.join(parent_directory, "Ressources")
        
        self.backups()
        
        self.scaling = 1
        self.root = root
        self.self_main__history = []
        self.master_history = []
        self.initialisation()
        
        # Pass the method name as string instead of the method itself
        self.panel_manager.create_panel(Route(self.show_test_scaling, "/test_scaling", "Test Scaling"))

    def initialisation(self, new_master=None):
        if new_master: self.root = new_master
        self.dl_work = Dl_artwork(self)
        self.ui_manager = UIManager(self)
        self.button_manager = ButtonManager(self)
        self.utils = Utils(self)
        self.query_joiner = SQLQueryJoiner(self)
        self.panel_manager = PanelManager(self)

    def show_test_scaling(self, panel_id, frame_button, page_frame):
        frame = ctk.CTkFrame(page_frame, fg_color="transparent")
        frame.pack(expand=True)
        
        label = ctk.CTkLabel(frame, text="Ce texte doit toucher les deux extrémités", font=("Helvetica", 106))
        label.pack(anchor="center", pady=40)
        
        self.scaling_and_appearance(frame)
        
        # Now you can use panel_id!
        validate_button = ctk.CTkButton(
            frame, 
            text="Confirm", 
            font=("Helvetica", 40), 
            corner_radius=20, 
            border_spacing=20
        )
        validate_button.pack(side="bottom", pady=50)
        self.button_manager.create_classical_binding(validate_button, panel_id, Route(self.show_choose_db, "/choose_db", "Choose the DB"))


    def show_choose_db(self, panel_id, frame_button, page_frame):
        ctk.set_appearance_mode(self.appearance_mode)
        button_groups = ["Choose the DB", {
            "Anime": lambda pid, fb, pf: self.show_generic_DB(pid, fb, pf, db_name="anime"),
            "Comic": lambda pid, fb, pf: self.show_generic_DB(pid, fb, pf, db_name="comic"),
            "Film": lambda pid, fb, pf: self.show_generic_DB(pid, fb, pf, db_name="film"),
            "Manga": lambda pid, fb, pf: self.show_generic_DB(pid, fb, pf, db_name="manga"),
            "Novel": lambda pid, fb, pf: self.show_generic_DB(pid, fb, pf, db_name="novel"),
            "TV Series": lambda pid, fb, pf: self.show_generic_DB(pid, fb, pf, db_name="tv_series"),
            "Video Game": lambda pid, fb, pf: self.show_generic_DB(pid, fb, pf, db_name="video_game"),
            "Artwork": lambda pid, fb, pf: self.show_generic_DB(pid, fb, pf, db_name="artwork"),
        }]
        self.show_menu_helper(panel_id, frame_button, page_frame, button_groups, show_choose_db=True)

    def show_generic_DB(self, panel_id, frame_button, page_frame, db_name=None, second_page=None):
        """Generic function that can handle all database types"""
        if db_name is None : db_name = self.db_name        
        # Configuration mapping - using db_name key to build names dynamically
        configs = {
            'anime': {
                'display_cbbx_config': {"anime": [], "franchise": []}, # display all the key but list
                'display_now_config': {"anime": ["press"], "franchise": ["genre"]}, # display only the list of the key
                'to_sort': {}, # display in sorting order
                'subdir': 'anime'.title()
            },
            'comic': {
                'display_cbbx_config': {"comic": []},
                'display_now_config': {"comic": ["press", "genre"]},
                'to_sort': {}, 
                'subdir': 'comic'.title()
            },
            'film': {
                'display_cbbx_config': {"film": []},
                'display_now_config': {"film": ["press", "genre"]},
                'to_sort': {}, 
                'subdir': 'film'.title()
            },
            'manga': {
                'display_cbbx_config': {"manga": []},
                'display_now_config': {"manga": ["press", "genre"]},
                'to_sort': {}, 
                'subdir': 'manga'.title()
            },
            'novel': {
                'display_cbbx_config': {"novel": []},
                'display_now_config': {"novel": ["press", "genre"]},
                'to_sort': {}, 
                'subdir': 'novel'.title()
            },
            'tv_series': {
                'display_cbbx_config': {"tv_series": [], "franchise": []},
                'display_now_config': {"tv_series": ["press"], "franchise": ["genre"]},
                'to_sort': {}, 
                'subdir': 'tv_series'.replace('_', ' ').title().replace('Tv', 'TV').replace(' ', '_')
            },
            'video_game': {
                'display_cbbx_config': {"video_game": []},
                'display_now_config': {"video_game": ["press", "genre", "appeal", "platform", "publisher", "studio"]},
                'to_sort': {}, 
                'subdir': 'video_game'.replace('_', ' ').title().replace(' ', '_')
            },
            'artwork': {
                'display_cbbx_config': {"artwork":[], "artist":["artwork"], "convention":[]},
                'display_now_config': {"artwork":["artist"], "artist":["production", "site"]},
                'to_sort': {"artist" : {"site": "artist__site.importance"}}, 
                'subdir': 'artwork'.title()
            }
        }
        config = configs[db_name]
        
        # Build dynamic properties based on db_name key
        db_file = f"{db_name}.db"
        save_file = f"save_changes_db_file.txt"
        
        self.subdir_ressources = os.path.join(parent_directory, "Ressources", config['subdir'])
        self.db_path = os.path.join(self.subdir_ressources, db_file)
        self.db_name = db_name
        
        if db_name == "artwork": 
            self.history_of_deleted_files = DeletedFilesDB(os.path.join(self.subdir_ressources, "history_of_deleted_files.db"))
            self.file_url_db = FileToUrlDB(os.path.join(self.subdir_ressources, "filename_to_url.db"))
            self.history_of_deleted_files_path = os.path.join(self.subdir_ressources, "history_of_deleted_files.db")
            self.file_url_db_path = os.path.join(self.subdir_ressources, "filename_to_url.db")
            self.author_without_total_dl_file_path = os.path.join(self.subdir_ressources, "author_without_total_dl.txt")
        
        # Set up database-specific attributes
        self.list_of_table_name_with_displayed_cbbx_bitable = config['display_cbbx_config'] #create a cbbx for them
        self.list_of_table_name_with_displayed_now_bitable = config['display_now_config'] #display directly the bitable
        self.to_sort = config['to_sort'] #display sorted
        
        save_file_attr = f"save_changes_db_file_path"
        setattr(self, save_file_attr, os.path.join(self.subdir_ressources, save_file))
        
        # Create save file if it doesn't exist
        with open(getattr(self, save_file_attr), 'a', encoding='utf-8') as f: 
            f.close
        
        # Initialize managers
        self.db_manager = DatabaseManager(self, comparison_db_path=None)
        self.add_edit_manager = AddEditManager(self)
        self.tk_manager = ToolkitManager(self)
        self.display_manager = DisplayManager(self)

        button_groups = ["Choose the Group", {
                        "Query": lambda pid, fb, pf: self.show_generic_query(pid, fb, pf),
                        "Table": lambda pid, fb, pf: self.show_generic_tables(pid, fb, pf),
                        "Difference": lambda pid, fb, pf: self.show_difference(self.show_generic_DB(pid, fb, pf))
        }
        ]
                     
        self.show_menu_helper(panel_id, frame_button, page_frame, button_groups, second_page=second_page) 

    def show_generic_query(self, panel_id, frame_button, page_frame, second_page=None):
        db_title = self.db_name.replace('_', ' ').title().replace('Tv', 'TV')
        
        if self.db_name == "artwork":             
            button_groups = ["Choose the Query", 
                {
                "Interface" : ["Interface action", 
                    {
                    "Best Artwork": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, self.db_name, best=True, mouse_over=True, click_callback=True),
                    "Artwork Rating Poster": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, self.db_name, best=True, change_artwork_rating=True, click_callback=True),
                    }
                    ],
                "Error / To complete" : ["Error / Complete checker",
                    {
                    f"{db_title} without Path": lambda pid, fb, pf: self.display_manager.show_media_without_path(pid, fb, pf, mouse_over=False, click_callback=True, update_now=True),
                    "With empty field/table": lambda pid, fb, pf: self.display_manager.show_artwork_mutiple_error(pid, fb, pf, mouse_over=True, click_callback=True, update_now=True),
                    }
                    ],
                "Program" : ["Choose the Program",
                    {
                    "Opening Artists url" : lambda pid, fb, pf: self.display_manager.opening_artist_url(pid, fb, pf),
                    "Download Artwork" : lambda pid, fb, pf: self.dl_work.check_and_act(pid, fb, pf),
                    "Delete Unreferenced Files" : lambda pid, fb, pf: self.display_manager.delete_unreferenced_files(pid, fb, pf), #files in directory that are not link with any path in the DB
                    "Include Files into DB" : lambda pid, fb, pf: self.display_manager.include_files_into_DB(pid, fb, pf),
                    }
                    ],
                "To buy again...": lambda pid, fb, pf: self.display_manager.to_buy_again(pid, fb, pf, mouse_over=False, click_callback=True, update_now=True),
                }
            ]
        
        else :
            interface_options = {
                    f"Best {db_title}": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, self.db_name, best=True, mouse_over=True, click_callback=True),
                    f"{db_title} Rating Poster": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, self.db_name, best=True, max_volume_season=True, change_artwork_rating=True, click_callback=True),
                    f"{db_title} Rating Title": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, self.db_name, best=True, max_volume_season=True, change_title_rating=True, click_callback=True),
                }
            if self.db_name == "anime":
                interface_options = interface_options|{
                    f"Best {db_title}": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, self.db_name, best=True, mouse_over=True, click_callback=True),
                    f"{db_title} Rating Poster": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, self.db_name, mouse_over=True, best=True, change_artwork_rating=True, click_callback=True),
                    f"{db_title} Rating Title": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, self.db_name, mouse_over=True, best=True, change_title_rating=True, click_callback=True),
                    "Franchise Rating Poster": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, "franchise", best=True, max_franchise=True, change_artwork_rating=True, click_callback=True),
                    "Franchise Rating Title": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, "franchise", best=True, max_franchise=True, change_title_rating=True, click_callback=True),
                }

            button_groups = ["Choose the Query", 
                {
                "Interface" : ["Interface action", interface_options],
                "Error / To complete" : ["Error / Complete checker",
                    {
                    f"{db_title} without Path": lambda pid, fb, pf: self.display_manager.show_media_without_path(pid, fb, pf, mouse_over=False, click_callback=True, update_now=True),
                    "With empty field/table": lambda pid, fb, pf: self.display_manager.show_media_with_empty_field_bitable(pid, fb, pf, mouse_over=True, click_callback=True, update_now=True),
                    }
                    ],
                "To experience / buy": lambda pid, fb, pf: self.display_manager.query_experience_buy(pid, fb, pf, "experience_in_progress")
                }
            ]
        
        self.show_menu_helper(panel_id, frame_button, page_frame, button_groups, second_page=second_page)
                    
    def show_generic_tables(self, panel_id, frame_button, page_frame, second_page=None):
        """Generic function that can handle all database types for tables view"""
                
        db_title = self.db_name.replace('_', ' ').title().replace('Tv', 'TV')
        
        # Build main media tables
        main_tables = {}
        if self.db_name == "artwork": 
            button_groups = ["Choose the Group", 
            {
                "Artwork": ["Choose the Group / Table",
                {
                    "Artwork": {},
                    "Artwork Type": {},
                    "Size": {},
                    "Album": {},
                    "To Draw": {},
                    "Other Use": {},
                    "Visual Description": ["Choose the Table",
                    {
                        "Ambiance": {},
                        "Aesthetic": {},
                        "Subject": {},
                        "Scene": {},
                        "Technique": {},
                        "Tag": {},
                        "PG": {},
                        "Fanart": {},
                    }],
                }],  
                "Artist": ["Choose the Table",
                {
                    "Artist": ["Choose the Interaction",
                               {
                                   f"Add Artist" : lambda pid, fb, pf: self.add_edit_manager.show_add_item(pid, fb, pf, "artist"),
                                   f"Display Artist" : lambda pid, fb, pf: self.display_manager.show_display_artist(pid, fb, pf, mouse_over=True, click_callback=True),
                                   f"Edit Artist" : lambda pid, fb, pf, frame: self.create_edit_button_helper(pid, fb, pf, "artist", frame),
                               }],
                    "Production": {},
                    "Site": {},
                }],
                "Convention": ["Choose the Table",
                {
                    "Convention": {},
                    "Convention Name": ["Choose the Interaction", {
                        "Add Conv Name": lambda pid, fb, pf: self.add_edit_manager.show_add_item(pid, fb, pf, "convention_name"),
                        "Display Conv Name": lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, "convention_name", mouse_over=False, click_callback=True),
                        "Edit Conv Name": lambda pid, fb, pf, frame: self.create_edit_button_helper(pid, fb, pf, "convention_name", frame)    
                    }],
                }],
            }]
        else : 
            common_tables = [db_title, "Curator", "Employee", "Experienced Date", "Image", "Job", "Person", "Press"]
            for table in common_tables:
                main_tables[table] = {}
            
            # Add media-specific tables
            if self.db_name in ["anime", "video_game"]:
                main_tables["Studio"] = {}
            
            if self.db_name == "anime":
                main_tables["Type"] = {}
            else:
                main_tables["Genre"] = {}
                main_tables["Publisher"] = {}
            
            # Build button groups structure
            button_groups = ["Choose the Group", {
                db_title: ["Choose the Group / Table", main_tables]
            }]
            
            # Add franchise group if applicable
            if self.db_name == "anime":
                button_groups[1]["Franchise"] = ["Choose the Table", {
                    "Franchise": {},
                    "Genre": {}
                }]
            
        self.show_menu_helper(panel_id, frame_button, page_frame, button_groups, second_page=second_page) 


    def create_edit_artwork_button(self, panel_id, frame_button, page_frame, frame):
        query = """
            SELECT artwork.id_artwork, artwork.artwork, a.artist 
            FROM artwork
            JOIN artist__artwork aw ON aw.id_artwork = aw.id_artwork
            JOIN artist a ON aw.id_artist = a.id_artist
            ORDER BY artwork.id_artwork DESC
            LIMIT 5
        """
        self.add_edit_manager.edit_artwork_from_cbbx(panel_id, frame, query, 100, "artwork")

    def create_edit_artist_button(self, frame):
        query = """
            SELECT id_artist, artist 
            FROM artist 
        """
        self.add_edit_manager.edit_text_from_cbbx(panel_id, frame_button, table_name, frame, query)
        
    def create_edit_button_helper(self, panel_id, frame_button, page_frame, table_name, frame):
        if table_name in ["convention", "anime", "franchise"] : query = getattr(self.button_manager, f"dropdown_{table_name}_query")()
        else : 
            query = f"""
                SELECT id_{table_name}, {table_name} 
                FROM {table_name} 
            """
        self.add_edit_manager.edit_text_from_cbbx(panel_id, frame_button, table_name, frame, query)



    def button_builder(self, table_name):
        button_groups = ["Choose the Interaction"]
        dict_of_button = {}
        dict_of_button [f"Add {table_name}"] = lambda pid, fb, pf: self.add_edit_manager.show_add_item(pid, fb, pf, self.utils.name_to_table_name(table_name))
        dict_of_button [f"Display {table_name}"] = lambda pid, fb, pf: self.display_manager.show_display_item(pid, fb, pf, self.utils.name_to_table_name(table_name), mouse_over=True, click_callback=True)
        dict_of_button [f"Edit {table_name}"] = lambda pid, fb, pf, frame: self.create_edit_button_helper(pid, fb, pf, self.utils.name_to_table_name(table_name), frame)
        button_groups.append(dict_of_button)
        return button_groups


    def show_menu_helper(self, panel_id, frame_button, page_frame, button_groups, second_page=None, show_choose_db=False):  
        title_of_the_page, dict_of_button = button_groups
        
        def wrap_program(cmd):
            dialog = self.ui_manager.show_popup_message(
                message=f"Are you sure you want to execute the program?",
                title="Program Execution!",
                icon="warning",
                option_1="Yes",
                option_2="No",
                fg_color="brown",
                button_width=150,  
                button_height=70,  
            )
            user_response = dialog.get()
            if user_response == "Yes":
                cmd()
            
        def wrap_command_with_binding(cmd, button, name):
            if callable(cmd):
                route = Route(
                    lambda pid, fb, pf: cmd(pid, fb, pf),
                    f"/{name.lower().replace(' ', '_')}", 
                    name
                )
                self.button_manager.create_classical_binding(button, panel_id, route)
            elif isinstance(cmd, list):
                # For nested menus, pass the list structure directly
                route = Route(
                    lambda pid, fb, pf: self.show_menu_helper(pid, fb, pf, cmd), 
                    f"/{name.lower().replace(' ', '_')}", 
                    name
                )
                self.button_manager.create_classical_binding(button, panel_id, route)
        
        if not show_choose_db:        
            def find_key_in_nested_dict(data, target_key):
                """
                Recursively search for a key in a nested data structure and return its value.
                
                Args:
                    data: The data structure to search in (can be dict, list, or other)
                    target_key (str): The key to search for
                
                Returns:
                    The value associated with the key if found, None otherwise
                """
                
                # If it's a dictionary, check its keys and recurse into values
                if isinstance(data, dict):
                    # First check if target_key is directly in this dictionary
                    if target_key in data:
                        if data[target_key] == {}:
                            return self.button_builder(target_key)
                        return data[target_key]
                    
                    # Then recursively search in all values
                    for key, value in data.items():
                        result = find_key_in_nested_dict(value, target_key)
                        if result is not None:
                            return result
                
                # If it's a list, recursively search in all elements
                elif isinstance(data, list):
                    result = find_key_in_nested_dict(data[1], target_key)
                    if result is not None:
                        return result
            
            if second_page : title_of_the_page, dict_of_button = find_key_in_nested_dict(button_groups, second_page)
        
        self.ui_manager.classical_display(page_frame, scrollable_frame=True)
        
        # Create buttons with fixed height
        number_of_column = 3
        for i, (group_name, buttons) in enumerate(dict_of_button.items()):
            col = i % number_of_column
            row = i // number_of_column
            
            group_frame = ctk.CTkFrame(self.frame_main_content, fg_color="transparent", height=200)  # Fixed height Frame
            group_frame.grid(row=row, column=col, padx=15, pady=10, sticky="nsew")
            
            if isinstance(buttons, list) or buttons=={}:
                if buttons=={} : buttons = self.button_builder(group_name)
                button = ctk.CTkButton(
                    group_frame, 
                    text=group_name, 
                    font=self.font_menu,
                    corner_radius=20,
                    border_spacing=20,
                    width=400,
                    height=200  # Fixed button height
                )
                button.pack(pady=5, fill="both", expand=True)
                # Apply binding after button creation
                wrap_command_with_binding(buttons, button, group_name)
                
            else:
                if title_of_the_page == "Choose the program": # doesn't go anywhere, simply launch the program
                    button = ctk.CTkButton(
                        group_frame, 
                        text=group_name, 
                        command=lambda cmd=buttons: wrap_program(cmd),  # Fixed lambda capture
                        font=self.font_menu,
                        corner_radius=20,
                        border_spacing=20,
                        width=400,
                        height=200  # Fixed button height
                    )
                    button.pack(pady=5, fill="both", expand=True)
                elif "Edit" in group_name:
                    buttons(panel_id, frame_button, page_frame, group_frame) # no need to wrap it with navigate_to bc it is already in the function edit_text_from_cbbx + no button needed
                else:
                    button = ctk.CTkButton(
                        group_frame, 
                        text=group_name,
                        font=self.font_menu,
                        corner_radius=20,
                        border_spacing=20,
                        width=400,
                        height=200  # Fixed button height
                    )
                    button.pack(pady=5, fill="both", expand=True)
                    # Apply binding after button creation
                    wrap_command_with_binding(buttons, button, group_name)

        # Configure columns to have equal weight()
        for i in range(0, number_of_column):
            self.frame_main_content.grid_columnconfigure(i, weight=1, uniform="col")
        
        # Configure rows to expand
        for i in range(len(dict_of_button) // number_of_column + len(dict_of_button) % number_of_column):
            self.frame_main_content.grid_rowconfigure(i, weight=1)





        
    def scaling_and_appearance(self, frame):
        frame = ctk.CTkFrame(frame, fg_color="transparent")
        frame.pack(pady=40, anchor="center")
        
        self.scaling_optionemenu = StyledAutocompleteCombobox (frame, font=("Arial", 35), values=[str(100+rate*10)+"%" for rate in range (-4, 5, 1)], command=self.change_scaling_event, dropdown_height=350, width=300, dropdown_in_frame=False)
        self.scaling_optionemenu.pack(side="left", padx=25)
        self.scaling = 1.0
        self.scaling_optionemenu.set("Scaling")
        
        self.appearance_mode_optionemenu = StyledAutocompleteCombobox (frame, values=["Light", "Dark"], font=("Arial", 35), command=self.change_appearance_mode_event, dropdown_height=120, width=300, dropdown_in_frame=False)
        self.appearance_mode_optionemenu.pack(side="left", padx=25)
        self.appearance_mode = "Light"
        self.appearance_mode_optionemenu.set("Appearance") 

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)
        self.appearance_mode = new_appearance_mode

    def change_scaling_event(self, new_scaling: str):
        new_scaling_float = int(new_scaling.replace("%", "")) / 100
        ctk.set_widget_scaling(new_scaling_float)
        self.scaling = new_scaling_float
        
    def run(self):
        self.root.mainloop()
            
    def _create_backup_for_directory(self, source_directory, backup_root_dir):
        """
        Helper function to create backup for a specific directory
        """
        # Create backup directory if it doesn't exist
        os.makedirs(backup_root_dir, exist_ok=True)
        
        # Generate a timestamp for the backup
        self.current_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create backup filename
        new_backup_subdir = os.path.join(backup_root_dir, f"backup_{self.current_timestamp}")
        
        # Get all existing backup subdirectories
        existing_backup_subdirs = [os.path.join(dirpath, dirname) 
                                for dirpath, dirnames, _ in os.walk(backup_root_dir) 
                                for dirname in dirnames]
        
        # Get all files to backup from source directory
        files_to_backup = []
        for root, dirs, files in os.walk(source_directory):
            for file in files:
                file_path = os.path.join(root, file)
                files_to_backup.append(file_path)
        
        # Check if backup is needed
        backup_needed = True
        
        if len(existing_backup_subdirs) >= 1:
            # Get the most recent backup directory
            most_recent_backup_dir = sorted(existing_backup_subdirs)[-1]
            
            # Get all files in the most recent backup
            backup_files_set = set()
            for root, dirs, files in os.walk(most_recent_backup_dir):
                for file in files:
                    relative_path = os.path.relpath(os.path.join(root, file), most_recent_backup_dir)
                    backup_files_set.add(relative_path)
            
            # Get all current files that should be backed up
            current_files_set = set()
            current_files_dict = {}  # Store actual paths for comparison
            
            for file_path in files_to_backup:
                if os.path.exists(file_path):
                    relative_filename = os.path.relpath(file_path, source_directory)
                    current_files_set.add(relative_filename)
                    current_files_dict[relative_filename] = file_path
            
            # Compare file sets - backup needed if sets are different
            if current_files_set != backup_files_set:
                backup_needed = True
            else:
                # Sets are the same, now compare file contents
                backup_needed = False
                for relative_filename in current_files_set:
                    current_file_path = current_files_dict[relative_filename]
                    backup_file_path = os.path.join(most_recent_backup_dir, relative_filename)
                    
                    # Compare file contents
                    if not filecmp.cmp(current_file_path, backup_file_path):
                        backup_needed = True
                        break
        
        # Create backup if needed
        if backup_needed:
            os.makedirs(new_backup_subdir, exist_ok=True)
            
            for file_path in files_to_backup:
                if os.path.exists(file_path):
                    relative_filename = os.path.relpath(file_path, source_directory)
                    backup_file_path = os.path.join(new_backup_subdir, relative_filename)
                    
                    # Create directory structure if needed
                    backup_file_dir = os.path.dirname(backup_file_path)
                    if backup_file_dir:
                        os.makedirs(backup_file_dir, exist_ok=True)
                    
                    # Create a backup of the original files
                    shutil.copy2(file_path, backup_file_path)
                    # print(f"Created backup: {backup_file_path}")
            
            print(f"Backup created: {new_backup_subdir}")
            return True
        else:
            print(f"No backup needed for {source_directory} - files are identical to the most recent backup")
            return False

    def backups(self):
        """
        Create backups for all directories in self.ressources
        """
        # Get all subdirectories in self.ressources
        resource_subdirs = []
        for item in os.listdir(self.ressources):
            item_path = os.path.join(self.ressources, item)
            if os.path.isdir(item_path) and item!="backups":
                resource_subdirs.append(item_path)
                
        self.backups_dir = os.path.join(self.ressources, "backups")
        # Create backup for each subdirectory
        backup_created = False
        for subdir in resource_subdirs:
            subdir_name = os.path.basename(subdir)
            backup_dir_for_subdir = os.path.join(self.backups_dir, subdir_name)
            
            if self._create_backup_for_directory(subdir, backup_dir_for_subdir):
                backup_created = True
        
        if backup_created:
            print("Backup process completed - some directories were backed up")
        else:
            print("Backup process completed - no directories needed backup")
     
    def change_master(self, new_master):
        self.master_history += [self.root]
        self.root = new_master
        
    def comeback_master(self):
        self.root = self.master_history.pop()
        self.initialisation()  
        
    def save_interesting_object_from_previous_window(self): # cannot deepcopy tkinter things
        pass
        # self.self_main__history += [self.main.display_manager]
        
    def retrieve_interesting_object_from_previous_window(self):
        pass
        # self.display_manager = self.self_main__history.pop()   
          
     
class AddEditManager:
    def __init__(self, main):        
        self.main = main
        self.root = self.main.root
        self.utils = self.main.utils
        self.db_manager = self.main.db_manager
        self.ui_manager = self.main.ui_manager
        self.button_manager = self.main.button_manager
        self.default_font = self.main.default_font

        self.ctklable_width = 350    
        
    def _show_add_edit_item(self, panel_id, frame_button, page_frame):
        self.add_item_entries = {}
        self.ui_manager.classical_display(page_frame, scrollable_frame=True)
        self.frame_main_content = self.main.frame_main_content

    def show_add_item(self, panel_id, frame_button, page_frame, table_name):
        self._show_add_edit_item(panel_id, frame_button, page_frame)
        # self.ui_manager.title(f"Add {self.utils.table_name_to_name(table_name)}")
        self.create_form(panel_id, frame_button, page_frame, table_name)
        self.create_action_buttons(panel_id, frame_button, page_frame, table_name)

    def show_edit_item(self, panel_id, frame_button, page_frame, table_name, id, **kwargs):   
        # print("show_edit_item", self.ui_manager.root)
        self._show_add_edit_item(panel_id, frame_button, page_frame)
        # self.ui_manager.title(f"Edit {self.utils.table_name_to_name(table_name)}")
        item_data = self.utils.get_item_data(table_name, id)
        if item_data is None:
            print(f"{self.utils.table_name_to_name(table_name)} not found!")
            return
        self.create_form(panel_id, frame_button, page_frame, table_name, item_data)
        self.create_action_buttons(panel_id, frame_button, page_frame, table_name, id, **kwargs)

    def create_form(self, panel_id, frame_button, page_frame, table_name, item_data=None):
        form_frame = ctk.CTkFrame(self.frame_main_content, fg_color="transparent")
        form_frame.pack(pady=10, padx=5, fill="x")
        self.first_image_field = True
        
        fields = list(self.main.field_positions[table_name].keys())
        if "artwork" == table_name and item_data:        
            if 1 == item_data[self.main.field_positions["artwork"]["id_convention"]]:
                for field in ["id_size", "numerotation"] : fields.remove(field)
        self.add_item_entries[table_name] = {}
        for index, field in enumerate(fields):
            if not (item_data is None and index == 0):  # Skip ID field when adding
                self.create_field(panel_id, frame_button, page_frame, form_frame, table_name, field, item_data)

        if table_name in self.main.list_of_table_name_with_displayed_cbbx_bitable.keys():
            self.handle_n_n_relations(panel_id, frame_button, page_frame, form_frame, table_name, item_data)
            
        if table_name == "artist" and item_data is not None:
            id_artist = item_data[self.main.field_positions[table_name]["id_artist"]]  
            self.display_artwork_of_artist(table_name, id_artist)
            
        if table_name == "album" and item_data is not None:
            id_album = item_data[self.main.field_positions[table_name]["id_album"]]  
            self.display_artwork_of_album(panel_id, frame_button, page_frame, table_name, id_album)
            
        if table_name == self.main.db_name and table_name != "artwork":
            # Create a main grid for image fields
            self.image_bitable_grid = ctk.CTkFrame(self.frame_main_content)
            self.image_bitable_grid.pack(fill="both", expand=True, padx=10, pady=10)
            self.image_bitable_grid.grid_columnconfigure((0,1,2,3), weight=1)
            self.image_bitable_grid.grid_rowconfigure((0,1,2), weight=1)
            
            # Track image field positions
            self.image_bitable_grid_row = 0
            self.image_bitable_grid_col = 0
            bitable_grid_frame = ctk.CTkFrame(self.image_bitable_grid, corner_radius=10)
            bitable_grid_frame.grid(row=self.image_bitable_grid_row, 
                            column=self.image_bitable_grid_col, 
                            padx=5, pady=5, 
                            sticky="nsew")
            
            bitable_name = f"{table_name}__image"
            # For bitable: get existing images from database
            if item_data:
                query = f"""
                SELECT image.id_image 
                FROM image 
                JOIN {bitable_name} ON image.id_image = {bitable_name}.id_image 
                WHERE {bitable_name}.id_{self.main.db_name} = ?
                """
                existing_images = self.main.cursor.execute(query, (item_data[self.main.field_positions[table_name][f'id_{table_name}']],))
                selected_image_id = [row[0] for row in existing_images] if existing_images else []
                # print(query, item_data[self.main.field_positions[table_name][f'id_{table_name}']], selected_image_id)
            else:
                selected_image_id = []
                
            if bitable_name not in self.add_item_entries:
                self.add_item_entries[bitable_name] = {}
                self.add_item_entries[bitable_name][f"id_{self.main.db_name}"] = []
                self.add_item_entries[bitable_name]["id_image"] = []
            self.add_item_entries[bitable_name]["id_image"].extend(selected_image_id)
                
            for image_id in selected_image_id:
                # Modify create_image_field to use grid frame
                self.create_image_field(table_name, field, item_data, container=bitable_grid_frame, image_id=image_id, media_name__image=True)
                
                # Update grid position
                self.image_bitable_grid_col += 1
                if self.image_bitable_grid_col > 3:
                    self.image_bitable_grid_col = 0
                    self.image_bitable_grid_row += 1
                    
                bitable_grid_frame = ctk.CTkFrame(self.image_bitable_grid, corner_radius=10)
                bitable_grid_frame.grid(row=self.image_bitable_grid_row, 
                            column=self.image_bitable_grid_col, 
                            padx=5, pady=5, 
                            sticky="nsew")
                    
            # self.create_image_field(table_name, field, item_data, container=bitable_grid_frame, media_name__image=True)
                    

    def create_field(self, panel_id, frame_button, page_frame, form_frame, table_name, field, item_data, bitable_name=False):
        if self.utils.is_image_field(table_name, field):
            if self.first_image_field: 
                self.create_image_field(table_name, field, item_data, bitable_name=bitable_name)
                self.first_image_field = False
                
                # Track image field positions
                self.image_grid_row = 0
                self.image_grid_col = 0
                
            else:
                # Create a main grid for image fields
                self.image_grid = ctk.CTkFrame(self.frame_main_content, fg_color="red")
                self.image_grid.pack(fill="both", expand=True, padx=10, pady=10)
                self.image_grid.grid_columnconfigure((0,1,2,3), weight=1)
                self.image_grid.grid_rowconfigure((0,1,2), weight=1)
                
                # Grid image fields
                grid_frame = ctk.CTkFrame(self.image_grid, corner_radius=10)
                grid_frame.grid(row=self.image_grid_row, 
                                column=self.image_grid_col, 
                                padx=5, pady=5, 
                                sticky="nsew")
                
                # Modify create_image_field to use grid frame
                self.create_image_field(table_name, field, item_data, container=grid_frame)
                
                # Update grid position
                self.image_grid_col += 1
                if self.image_grid_col > 3:
                    self.image_grid_col = 0
                    self.image_grid_row += 1
        
        else:
            row = ctk.CTkFrame(form_frame, fg_color="transparent")
            row.pack(fill="x", pady=5, padx=0)

            label_frame = ctk.CTkFrame(row, fg_color=("gray81", "gray19"))
            label_frame.pack(side="left",  padx=5, pady=0)
            label = self.utils.field_name_to_name(table_name, field)
            ctk.CTkLabel(label_frame, text=label, width=self.ctklable_width, font=self.default_font).pack(padx=2, pady=2)

            value_frame = ctk.CTkFrame(row, fg_color=("gray81", "gray19"), corner_radius=8)
            value_frame.pack(side="left", fill="both", expand=True, padx=5)
            if self.utils.is_primary_key(table_name, field):
                self.create_primary_key_field(value_frame, table_name, field, item_data, bitable_name=bitable_name)
            elif self.utils.is_foreign_key(table_name, field):
                self.create_foreign_key_field(panel_id, value_frame, table_name, field, item_data, bitable_name=bitable_name)
            elif self.utils.is_url_field(table_name, field):
                self.create_url_field(value_frame, table_name, field, item_data, bitable_name=bitable_name)
            elif self.utils.is_boolean_field(table_name, field):
                self.create_boolean_field(value_frame, table_name, field, item_data, bitable_name=bitable_name)
            else: self.create_regular_field(value_frame, table_name, field, item_data, bitable_name=bitable_name)

    def create_primary_key_field(self, row, table_name, field, item_data, bitable_name):
        entry = ctk.CTkLabel(row, text=str(item_data[self.main.field_positions[table_name][field]]), font=self.default_font)
        entry.pack(side="left", fill="x", padx=(5,0))
        if bitable_name : self.add_item_entries[table_name][field].append(entry)
        else : self.add_item_entries[table_name][field] = entry

    def create_url_field(self, row, table_name, field, item_data, bitable_name):
        if item_data : url = item_data[self.main.field_positions[table_name][field]]
        else : url = None
        button = self.button_manager.clickable_url(row, url)
        button.pack(side="left", fill="x", padx=5)
        self.create_regular_field(row, table_name, field, item_data, bitable_name)

    def create_foreign_key_field(self, panel_id, row, table_name, field, item_data, bitable_name):
        foreign_table = field.split("id_")[1]
        entry = self.button_manager.create_cbbx_from_table_name(row, foreign_table, all_item=False)
        
        if item_data:
            foreign_value = self.get_foreign_key_value(
                foreign_table, 
                field, 
                item_data[self.main.field_positions[table_name][field]]
            )
            entry.set_with_id(str(foreign_value))
            
        entry.pack(side="left", expand=True, fill="x", padx=(5,0))
        
        if bitable_name:
            self.add_item_entries[table_name][field].append(entry)
        else:
            self.add_item_entries[table_name][field] = entry                       

        def refresh_entry():
            nonlocal entry
            
            # Remove the old entry
            entry.destroy()
            
            # Create new entry with FRESH data from database
            entry = self.button_manager.create_cbbx_from_table_name(row, foreign_table, all_item=False)
            entry.pack(side="left", expand=True, fill="x", padx=(5,0), before=edit_button)
            
            # Update the reference in add_item_entries
            if bitable_name:
                self.add_item_entries[table_name][field][-1] = entry  # Replace the last one added
            else:
                self.add_item_entries[table_name][field] = entry
                
        edit_button = ctk.CTkButton(
            row, 
            text="Edit", 
            width=100, 
            font=self.default_font
        )

        route = Route(lambda pid, fb, pf: self.main.show_generic_tables(pid, fb, pf, second_page=self.main.utils.table_name_to_name(foreign_table)), "/table", "Table")
        self.button_manager.create_classical_binding(edit_button, panel_id, route)
        edit_button.pack(side="left", padx=5, pady=0)
        
        refresh_button = ctk.CTkButton(
            row, 
            text="🔄", 
            command=refresh_entry,
            width=100, 
            font=self.default_font
        )
        refresh_button.pack(side="left", padx=5, pady=0)
    
    def get_foreign_key_value(self, table_name, field, id):
        if table_name in ["convention", "anime", "franchise"] : 
            query = getattr(self.button_manager, f"dropdown_{table_name}_query")().split("ORDER")
            query = query[0].replace(f"{table_name}.id_{table_name},", "") + f"WHERE {table_name}.id_{table_name} = ?" + "ORDER" + query[1]
        else : query = f"SELECT {table_name} FROM {table_name} WHERE {field} = ?"
        # print(query, (id,), self.main.cursor.execute(query, (id,)).fetchone())
        data = self.main.cursor.execute(query, (id,)).fetchone()[0]
        return data
    
    def create_boolean_field(self, row, table_name, field, item_data, bitable_name):
        var = ctk.BooleanVar()
        if item_data:
            var.set(bool(item_data[self.main.field_positions[table_name][field]]))
        checkbox = ctk.CTkCheckBox(row, text="", variable=var, font=self.default_font)
        checkbox.pack(side="left", padx=(5,0))
        if bitable_name : self.add_item_entries[table_name][field].append(var)
        else : self.add_item_entries[table_name][field] = var

    def create_image_field(self, table_name, field, item_data, preview_label=None, container=None, bitable_name=False, image_id=None, media_name__image=False):
        if container is None:
            container = ctk.CTkFrame(self.frame_main_content)
            container.pack(pady=10)
            
        # Use provided preview_label and container, or create default ones
        if preview_label is None:
            preview_label = ctk.CTkLabel(container, text="No image selected", width=200, height=200, font=self.main.font_button)
            preview_label.pack(pady=10)
        
        if image_id is None:
            # Original single field logic
            if item_data:
                selected_image_path = item_data[self.main.field_positions[table_name][field]]
            else : 
                selected_image_path = None
            self.add_item_entries[table_name][field] = selected_image_path
            
        # Update preview
        if image_id is not None:
            selected_image_path = self.main.cursor.execute("""SELECT image.image FROM image WHERE image.id_image = ?""", (image_id,)).fetchone()[0]
            self.update_image_preview(selected_image_path, preview_label)
        elif selected_image_path:
            self.update_image_preview(selected_image_path, preview_label)
        else:
            preview_label.configure(text="No images selected")
        
        # Button within the container
        button_text = "Add Image" if bitable_name else "Select Image"
        command = lambda: self.select_image(table_name, field, preview_label, media_name__image=media_name__image)
        
        button = ctk.CTkButton(container, 
                            text=button_text, 
                            command=command, 
                            font=self.main.font_button)
        button.pack(side="bottom", pady=5)

    def create_regular_field(self, row, table_name, field, item_data, bitable_name):
        is_desc = field == "description"
        entry = ctk.CTkTextbox(row, font=self.default_font, height=200) if is_desc else ctk.CTkEntry(row, font=self.default_font)
        
        if item_data:
            placeholder = str(item_data[self.main.field_positions[table_name][field]])
            if placeholder is None or placeholder == "None": placeholder = ""
            entry.insert("1.0" if is_desc else 0, placeholder)
        
        entry.pack(side="left", expand=True, fill="x", padx=(5,0))
        
        if bitable_name: self.add_item_entries[table_name][field].append(entry)
        else: self.add_item_entries[table_name][field] = entry
        
    def handle_n_n_relations(self, panel_id, frame_button, page_frame, form_frame, table_name, item_data):
        list_of_foreign_table_name = []
        list_of_foreign_table_to_display_now = []
        for bitable_name in self.utils.get_related_bitables(table_name):
            foreign_table_name = self.utils.get_foreign_table_name_from_bitable_name(bitable_name, table_name)
            if any(name in bitable_name for name in self.main.list_of_table_name_with_displayed_now_bitable[table_name]):           
                list_of_foreign_table_to_display_now.append(foreign_table_name)
            elif not any(name in bitable_name for name in self.main.list_of_table_name_with_displayed_cbbx_bitable[table_name]):            
                list_of_foreign_table_name.append(foreign_table_name)
        
        if "artwork" == table_name and item_data:        
            if "Photography" == self.main.cursor.execute("SELECT artwork_type FROM artwork_type WHERE id_artwork_type = ?", (item_data[self.main.field_positions["artwork"]["id_artwork_type"]],)).fetchall()[0][0]:
                for table in ["aesthetic", "technique"] : list_of_foreign_table_name.remove(table)
            
        cbbx = StyledAutocompleteCombobox(
            form_frame, 
            font=self.default_font, 
            values=list_of_foreign_table_name,
            command=lambda foreign_table_name : self.create_n_n_relation_field(panel_id, frame_button, page_frame, form_frame, table_name, foreign_table_name, item_data),
            dropdown_height=350, 
            width=self.ctklable_width, 
            dropdown_in_frame=False, 
            pack=False, 
            all_item=True
        )
        cbbx.pack(side="left", padx=5)
        
        for foreign_table_name in list_of_foreign_table_to_display_now:
            self.create_n_n_relation_field(panel_id, frame_button, page_frame, form_frame, table_name, foreign_table_name, item_data)
            
            
    def create_n_n_relation_field(self, panel_id, frame_button, page_frame, form_frame, table_name, foreign_table_name, item_data):
        bitable_name = self.utils.get_bitable_name_from_foreign_table_name(table_name, foreign_table_name)
        row = ctk.CTkFrame(form_frame, fg_color="transparent")
        row.pack(fill="x", pady=5, padx=0)

        label_frame = ctk.CTkFrame(row, fg_color=("gray81", "gray19"))
        label_frame.pack(side="left", anchor="n", padx=5, pady=5)
        label = self.utils.table_name_to_name(foreign_table_name)
        ctk.CTkLabel(label_frame, text=label, width=self.ctklable_width-150, font=self.default_font).pack(padx=2, pady=2)

        self.add_item_entries[bitable_name] = {}
        fields = list(self.main.field_positions[bitable_name].keys())
        for field in fields:
            self.add_item_entries[bitable_name][field] = []

        # Create a container for the entries
        entries_plus_container = ctk.CTkFrame(row, fg_color="transparent")
        entries_plus_container.pack(side="left", fill="x", expand=True, padx=(5,0), pady=0)
        
        entries_container = ctk.CTkFrame(entries_plus_container, fg_color="transparent")
        entries_container.pack(side="top", fill="x", expand=True, padx=0, pady=0)

        # list_part_foreign_table_name = foreign_table_name.split("__")
        # if len(list_part_foreign_table_name) > 1:
        #     for part_foreign_table_name in list_part_foreign_table_name : 
        if item_data:
            related_items = self.get_related_items(table_name, foreign_table_name, bitable_name, item_data[0])
            if related_items == []:
                self.create_n_n_entry(entries_container, table_name, bitable_name, foreign_table_name)
            else:
                for related_item in related_items:
                    self.create_n_n_entry(panel_id, frame_button, page_frame, entries_container, table_name, bitable_name, foreign_table_name, related_item)
        else : self.create_n_n_entry(panel_id, frame_button, page_frame, entries_container, table_name, bitable_name, foreign_table_name)
        # else :  self.create_n_n_entry(entries_container, table_name, bitable_name, foreign_table_name)

        # Ajout d'un bouton pour créer une nouvelle entrée
        ctk.CTkButton(entries_plus_container, text="+", width=35, font=self.default_font, command=lambda: self.create_n_n_entry(entries_container, table_name, bitable_name, foreign_table_name)).pack(side="top", anchor="w", padx=(5,0), pady=0)

    def create_n_n_entry(self, panel_id, frame_button, page_frame, container, table_name, bitable_name, foreign_table_name, related_item=None):
        new_container = ctk.CTkFrame(container, fg_color=("gray89", "gray11"))
        new_container.pack(fill="x", pady=(0,10), padx=(0,5))

        minus_frame = ctk.CTkFrame(new_container, fg_color="transparent", corner_radius=8)
        minus_frame.pack(side="left", anchor="n", pady=0)

        ctk.CTkButton(minus_frame, text="-", width=35, font=self.default_font, command=lambda: self.remove_n_n_entry(new_container, table_name, bitable_name, foreign_table_name, entry)).pack(side="left", padx=(5,0), pady=5)
        
        secondary_entry_frame = ctk.CTkFrame(new_container, corner_radius=8, fg_color="green")#"transparent")
        secondary_entry_frame.pack(side="left", fill="x", pady=0, expand=True)

        for i, part_foreign_table_name in enumerate(foreign_table_name.split("__"),0):
            row = ctk.CTkFrame(secondary_entry_frame, fg_color="transparent")
            row.pack(fill="x", pady=0, padx=0)
            
            label_frame = ctk.CTkFrame(row, fg_color="red")#, fg_color=("gray81", "gray19"))
            label_frame.pack(side="left", anchor="n", padx=5, pady=5)
            label = self.utils.table_name_to_name(part_foreign_table_name)
            ctk.CTkLabel(label_frame, text=label, width=self.ctklable_width, font=self.default_font).pack(padx=2, pady=2)
        
            value_frame = ctk.CTkFrame(row, fg_color="yellow") #"transparent")
            value_frame.pack(side="left", fill="both", expand=True, padx=5, pady=0)
            entry = self.button_manager.create_cbbx_from_table_name(value_frame, part_foreign_table_name, all_item=False)
            entry.pack(side="top", expand=True, fill="x", padx=(5,0), pady=0)         

            def refresh_entry():
                nonlocal entry
                
                # Remove the old entry
                entry.destroy()
                
                # Create new entry with FRESH data from database
                entry = self.button_manager.create_cbbx_from_table_name(row, part_foreign_table_name, all_item=False)
                entry.pack(side="left", expand=True, fill="x", padx=(5,0), before=edit_button)
                
                # Update the reference in add_item_entries
                if bitable_name:
                    self.add_item_entries[table_name][field][-1] = entry  # Replace the last one added
                else:
                    self.add_item_entries[table_name][field] = entry
            
            edit_button = ctk.CTkButton(
                row, 
                text="Edit", 
                width=100, 
                font=self.default_font
            )

            route = Route(lambda pid, fb, pf: self.main.show_generic_tables(pid, fb, pf, second_page=self.main.utils.table_name_to_name(part_foreign_table_name)), "/table", "Table")
            self.button_manager.create_classical_binding(edit_button, panel_id, route)
            edit_button.pack(side="left", padx=5, pady=0)
            
            refresh_button = ctk.CTkButton(
                row, 
                text="🔄", 
                command=refresh_entry,
                width=100, 
                font=self.default_font
            )
            refresh_button.pack(side="left", padx=5, pady=0)
            
            if related_item:
                id_value, value = related_item[i*2], related_item[1+i*2]
                entry.set(value)
                entry.selected_id = id_value
                
            self.add_item_entries[bitable_name][f"id_{part_foreign_table_name}"].append(entry)

        if related_item:
            fields = list(self.main.field_positions[bitable_name].keys())
            for field in fields:
                if not self.utils.is_bitable_key(bitable_name, field):
                    self.create_field(panel_id, frame_button, page_frame, secondary_entry_frame, bitable_name, field, related_item[len(foreign_table_name.split("__"))*2:], bitable_name=True)
        else:
            fields = list(self.main.field_positions[bitable_name].keys())
            for field in fields:
                if not self.utils.is_bitable_key(bitable_name, field):
                    self.create_field(panel_id, frame_button, page_frame, secondary_entry_frame, bitable_name, field, None, bitable_name=True)


        return entry

    def remove_n_n_entry(self, row, table_name, bitable_name, foreign_table_name, entry):
        # Supprimer l'entrée de la liste
        # print(self.add_item_entries[bitable_name])
        # print(entry)
        part_foreign_table_name = foreign_table_name.split("__")[-1]
        index = self.add_item_entries[bitable_name][f"id_{part_foreign_table_name}"].index(entry)
        for field in self.add_item_entries[bitable_name].keys():
            if not self.utils.is_primary_key(table_name, field) and not self.utils.is_primary_key(bitable_name, field):
                self.add_item_entries[bitable_name][field].pop(index)
        # print(self.add_item_entries[bitable_name])
            
        # Supprimer le widget row
        parent_frame = row.master  # Obtenir le frame parent
        row.destroy()
        
        # Vérifier si le parent n'a plus d'enfants
        remaining_children = parent_frame.winfo_children()
        if not remaining_children:  # Si plus aucun enfant
            parent_frame.destroy()  # Supprimer le frame parent



    def create_action_buttons(self, panel_id, frame_button, page_frame, table_name, id=None, **kwargs):
        # Define the nested function FIRST
        def show_add_item_with_a_save_before(table_name, id, button1=True):
            update_success = self.add_or_edit_item(table_name, id)
            print("button1", button1)
            if not update_success:
                return  # Stop if update failed
            else: 
                route = Route(lambda pid, fb, pf: self.show_add_item(pid, fb, pf, table_name), f"/add_{table_name}", f"Add {self.main.utils.table_name_to_name(table_name)}")
                if button1: 
                    self.root.after(1600, lambda: self.main.panel_manager.show_page(panel_id, route, push=True))
                else: 
                    self.root.after(1600, lambda: self.main.panel_manager._open_in_new_panel_from(panel_id, route))
        
        if id:                        
            plus_button = ctk.CTkButton(frame_button, text=f"+", width=100,
                        font=self.main.font_button,
                        fg_color="green")
            plus_button.bind("<Button-1>", lambda e: show_add_item_with_a_save_before(table_name, id, button1=True))
            plus_button.bind("<Button-2>", lambda e: show_add_item_with_a_save_before(table_name, id, button1=False))
            plus_button.pack(side="right", padx=5)
            
            del_button = ctk.CTkButton(frame_button, text=f"Del", width=100,
                        fg_color="red", command=lambda: self.delete_and_actualize(panel_id, frame_button, table_name, id), 
                        font=self.main.font_button)
            del_button.pack(side="right", padx=5)
            
            nav_frame = ctk.CTkFrame(frame_button, fg_color="transparent")
            nav_frame.pack(side="right", padx=10)
            
            left_button = ctk.CTkButton(nav_frame, text="<", font=self.main.font_button, width=30)
            left_button.bind("<Button-1>", lambda e: self.navigate_to_id(panel_id, frame_button, table_name, id, button1=True, direction="backward"))
            left_button.bind("<Button-2>", lambda e: self.navigate_to_id(panel_id, frame_button, table_name, id, button1=False, direction="backward"))
            left_button.pack(side="left", padx=(5,2))
            
            right_button = ctk.CTkButton(nav_frame, text=">", font=self.main.font_button, width=30)
            right_button.bind("<Button-1>", lambda e: self.navigate_to_id(panel_id, frame_button, table_name, id, button1=True, direction="forward"))
            right_button.bind("<Button-2>", lambda e: self.navigate_to_id(panel_id, frame_button, table_name, id, button1=False, direction="forward"))
            right_button.pack(side="left", padx=(2,5))
            
            # Final frame analysis
            try:
                for i, child in enumerate(frame_button.winfo_children()):
                    child_type = type(child).__name__
                    
                    # Get text if it's a button
                    child_text = ""
                    if hasattr(child, 'cget'):
                        try:
                            child_text = child.cget('text')
                        except:
                            child_text = "N/A"
                    
                        
            except Exception as e:
                print(f"Error in final analysis: {e}")
            

        action = "Update" if id else "Add"
        ctk.CTkButton(frame_button, text=f"{action}", 
                    command=lambda: self.handle_button_action(table_name, id, **kwargs), 
                    font=self.main.font_button).pack(side="right", padx=5)
        
        def quit(quit_callback): quit_callback()
        quit_callback = kwargs.get("opening_artist_url", None)
        if quit_callback: 
            site_button = ctk.CTkButton(self.frame_main_content, text="QUIT", command=lambda: quit(quit_callback), font=self.main.font_button)
            site_button.pack(padx=10, pady=5)




    def handle_button_action(self, table_name, id, **kwargs):
        try:
            self.add_or_edit_item(table_name, id)                
        except ValidationCancelled:
            pass

    def navigate_to_id(self, panel_id, frame_button, table_name, current_id, button1, direction="forward", update=True, on_complete=None):
        def find_new_id():
            # Put the code that should run after the popup here
            error = True
            if direction == "forward":
                id_range = range(current_id + 1, current_id + 101)
            else:
                id_range = range(current_id - 1, current_id - 101, -1)
            
            for new_id in id_range:
                if self.check_id_exists(table_name, new_id): return new_id
            return None

        def raise_error_if_no_new_id(new_id):
            if new_id is None:
                self.ui_manager.show_popup_message(
                    message="Error: No valid ID found",
                    title="Error",
                    icon="cancel",
                    fg_color="brown",
                    delay=1500  
                )
        
        if update:
            new_id = find_new_id()
            if new_id : 
                update_success = self.add_or_edit_item(table_name, current_id)
                if not update_success:
                    return  # Stop if update failed
                else :
                    route = Route(lambda pid, fb, pf: self.show_edit_item(pid, fb, pf, table_name, new_id), f"/edit_{table_name}_{new_id}", f"Edit {self.main.utils.table_name_to_name(table_name)}")
                if button1: 
                    self.root.after(1600, lambda: self.main.panel_manager.show_page(panel_id, route, push=True))
                else: 
                    self.root.after(1600, lambda: self.main.panel_manager._open_in_new_panel_from(panel_id, route))
                
            # Wait for the popup message to disappear (1500ms + a small buffer)
            self.root.after(1600, lambda: raise_error_if_no_new_id(new_id))
            return  # Stop here to prevent immediate execution


    def check_id_exists(self, table_name, id):
        try:
            query = f"SELECT COUNT(*) FROM {table_name} WHERE id_{table_name} = ?"
            # print(query, (id,))
            count = self.main.cursor.execute(query, (id,)).fetchone()[0]
            # print(count)
            return count > 0
        except sqlite3.Error as e:
            return False

    def add_or_edit_item(self, table_name, id=None):
        try:
            if id is None : 
                query = f"SELECT MAX(id_{table_name}) FROM {table_name}"
                id = self.main.cursor.execute(query).fetchone()[0] + 1
                edit = False
            else : edit = True                
            data = self.gather_data_from_form(table_name, id)
            self.validate_data(data, table_name, id)
            self.save_data(table_name, data, edit, id)
            
            return_to = self.show_add_item(table_name) if not id else None
            self.ui_manager.show_popup_message(
                message=f"{'Updated' if id else 'Added'} successfully!",
                title="Success",
                icon="check",
                fg_color="green",
                delay=1500,
                return_to = lambda : return_to
            )
            return True  # Indicate success
        except ValidationCancelled:
            return False
        except ValueError as e:
            self.ui_manager.show_popup_message(
                message=f"Error: {e}",
                title="Error",
                icon="cancel",
                fg_color="brown",
                delay=1500  
            )
            return False

    def gather_data_from_form(self, table_name, id) : #-> Dict[str, Any]
        print("self.add_item_entries", self.add_item_entries)
        data = {table_name: {}}
        for field in self.add_item_entries[table_name].keys(): # don't use self.main.field_positions[table_name].keys() since some field deleted (if id_conv=1 for example)
            if not self.utils.is_primary_key(table_name, field):
                if self.utils.is_foreign_key(table_name, field):
                    if self.add_item_entries[table_name][field] : data[table_name][field] = self.add_item_entries[table_name][field].get_id()
                    else : data[table_name][field] = 1
                elif self.utils.is_image_field(table_name, field):
                    data[table_name][field] = self.add_item_entries[table_name][field]
                elif self.utils.is_boolean_field(table_name, field):
                    boolean_value = self.add_item_entries[table_name][field].get()
                    data[table_name][field] = 1 if boolean_value else 0
                else:
                    if self.add_item_entries[table_name][field]:
                        if isinstance(self.add_item_entries[table_name][field], ctk.CTkTextbox):
                            data[table_name][field] = self.add_item_entries[table_name][field].get("1.0", "end-1c")
                        else:
                            data[table_name][field] = self.add_item_entries[table_name][field].get()
                    else:
                        data[table_name][field] = None
        print("data", data)
        
        if table_name in self.main.list_of_table_name_with_displayed_cbbx_bitable.keys():
            for bitable_name in list(self.add_item_entries.keys())[1:]:
                still_in_same_bitable = False
                if not any(name in bitable_name for name in self.main.list_of_table_name_with_displayed_cbbx_bitable[table_name]):
                    data[bitable_name] = {}
                    for field in self.main.field_positions[bitable_name].keys(): data[bitable_name][field] = [] # don't put in the next loop
                    for field in self.main.field_positions[bitable_name].keys():
                        if self.utils.is_bitable_key(bitable_name, field):
                            # print(bitable_name, field)
                            if not still_in_same_bitable:
                                for entry in self.add_item_entries[bitable_name][field]:
                                    # avoid duplicate if tritable (multiply by 2 the number of id_{table_name} -> error
                                    data[bitable_name][f"id_{table_name}"].append(id)
                                    still_in_same_bitable = True
                            for entry in self.add_item_entries[bitable_name][field]:
                                if isinstance(entry, int): data[bitable_name][field].append(entry) #for {self.media.db_name}__image since image.image is inserted and i have to put the value of the id in the bitable
                                else : data[bitable_name][field].append(entry.get_id())
                        else :
                            for entry in self.add_item_entries[bitable_name][field]:
                                data[bitable_name][field].append(entry.get())
        print("data", data)
        
        return data

    def validate_data(self, data, table_name, id=None, include_files=False):
        if id is None : 
            query = f"SELECT MAX(id_{table_name}) FROM {table_name}"
            id = self.main.cursor.execute(query).fetchone()[0] + 1
            
        skip_empty_confirmation = False
        
        def validate_one_value(table_name, field, value, include_files=False):
            nonlocal skip_empty_confirmation
            
            if not include_files : 
                if (value is None or value == "" or value == "None" or 
                (value == 1 and self.utils.is_foreign_key(table_name, field))) and (table_name, field) not in [(table_name, "season_or_film_number"),
                (table_name, "season_or_film_name"), (table_name, "description"), (table_name, "next_volume_to_buy"), (table_name, "next_chapter_to_read"),
                (table_name, "youtube_link")]:
                
                    if not skip_empty_confirmation:
                        dialog = self.ui_manager.show_popup_message(
                            message=f"{self.utils.field_name_to_name(table_name, field)} is empty, \n do you want to continue?",
                            title="No value",
                            icon="question",
                            option_1="Yes",
                            option_2="No",
                            option_3="Yes All",
                            fg_color="grey",
                            button_width=150,
                            button_height=70,
                        )
                        
                        user_response = dialog.get()
                        
                        if user_response == "Yes":
                            pass
                        elif user_response == "Yes All":
                            skip_empty_confirmation = True
                            pass
                        else:
                            raise ValidationCancelled("User cancelled the operation")
            
            conditions = self.main.field_conditions[table_name].get(field)
            type = self.main.field_types[table_name].get(field)
            
            if value is None or value == "" or value == "None":
                if value == "None":
                    value = None
                return value
            # print(value, self.main.field_types[table_name].get(field))
            if type == "INTEGER":
                try:
                    value = int(value)
                except ValueError:
                    raise ValueError(f"{field} must be a valid integer")
            elif type == "DECIMAL":
                try:
                    value = float(value.replace(",", "."))
                except ValueError:
                    raise ValueError(f"{field} must be a valid float")

            for condition in conditions : 
                if condition == "(!)" or condition == "(path)":
                    if not self.is_unique(table_name, field, value, id):
                        raise ValueError(f"{field} must be unique")
                elif isinstance(condition, str) and "(" in condition and ")" in condition:
                    if condition == "(YYYY-MM-DD)":
                        try:
                            year, month, day = value.split("-")
                            if int(year) > 2030:
                                raise ValueError(f"{year} is above 2030")
                            if int(month) > 12:
                                raise ValueError(f"{month} is above 12")
                            if int(day) > 31:
                                raise ValueError(f"{day} is above 31")
                        except:
                            raise ValueError(f"{value} is not in format YYYY-MM-DD")
                            
                    elif condition == "(YYYY-MM)":
                        try:
                            year, month = value.split("-")
                            if int(year) > 2030:
                                raise ValueError(f"{year} is above 2030")
                            if int(month) > 12:
                                raise ValueError(f"{month} is above 12")
                        except:
                            raise ValueError(f"{value} is not in format YYYY-MM")
                            
                    elif condition == "(YYYY)":
                        try:
                            if int(value) > 2030:
                                raise ValueError(f"{value} is above 2030")
                        except:
                            raise ValueError(f"{value} is not in format YYYY")
                            
                    elif condition == "(HH-MM)":
                        try:
                            hours, minutes = value.split("-")
                            if int(hours) > 24:
                                raise ValueError(f"{hours} is above 24")
                            if int(minutes) > 60:
                                raise ValueError(f"{minutes} is above 60")
                        except:
                            raise ValueError(f"{value} is not in format HH-MM")
                            
                    elif condition == "(HH-MM-SS)":
                        try:
                            hours, minutes, secondes = value.split("-")
                            if int(hours) > 24:
                                raise ValueError(f"{hours} is above 24")
                            if int(minutes) > 60:
                                raise ValueError(f"{minutes} is above 60")
                            if int(secondes) > 60:
                                raise ValueError(f"{secondes} is above 60")
                        except:
                            raise ValueError(f"{value} is not in format HH-MM-SS")
                            
                    elif condition == "(url)":
                        if value[:8] != "https://":
                            raise ValueError(f"{value} is not an url")
                            
                    else:  # Handle number range validation
                        try:
                            min_val, max_val = map(int, condition[1:-1].split("-"))
                            if not isinstance(value, int):
                                value = int(value)  # Convert to int if not already
                            if not (min_val <= value <= max_val):
                                raise ValueError(f"{field} must be between {min_val} and {max_val}")
                        except ValueError as e:
                            # Only pass if it's not a range condition
                            if "-" not in condition:
                                pass
                            else:
                                # Re-raise the error for range validation failures
                                raise ValueError(f"{field} must be a valid number between {min_val} and {max_val}")
                            
            return value

        def fill_data(data, table_name, id):
            for field in self.main.field_positions[table_name].keys():
                if (field not in data[table_name].keys() or data[table_name][field] is None) and not self.utils.is_primary_key(table_name, field): # it can be a none despite the fact that it is a foreign key
                    if self.utils.is_foreign_key(table_name, field) : data[table_name][field] = 1
                    else : data[table_name][field] = None
                
            for bitable_name in self.utils.get_related_bitables(table_name):
                if bitable_name in data.keys():
                    foreign_table_name = self.utils.get_foreign_table_name_from_bitable_name(bitable_name, table_name)
                    for part_foreign_table_name in foreign_table_name.split("__"):
                        nb_row = len(data[bitable_name][f"id_{part_foreign_table_name}"])
                        if f"id_{table_name}" not in data[bitable_name] : data[bitable_name][f"id_{table_name}"] = nb_row*[id]
                        if None in data[bitable_name][f"id_{part_foreign_table_name}"] : data[bitable_name][f"id_{part_foreign_table_name}"] = nb_row*[1] # it can be a none despite the fact that it is a foreign key

        fill_data(data, table_name, id)
        
        for table_name, table_data in data.items():
            for field, value in table_data.items():
                if isinstance(value, list):
                    data[table_name][field] = [
                        validate_one_value(table_name, field, one_value, include_files=include_files)
                        for one_value in value
                    ]
                else:
                    data[table_name][field] = validate_one_value(table_name, field, value, include_files=include_files)
        
        return data 
               
                
    def is_unique(self, table_name, field, value, id):
        if id is None : 
            query = f"SELECT COUNT(*) FROM {table_name} WHERE {field} = ?"
            count = self.main.cursor.execute(query, (value,)).fetchone()[0]
            return count == 0
        else : 
            query = f"SELECT COUNT(*) FROM {table_name} WHERE {field} = ?"
            count = self.main.cursor.execute(query, (value,)).fetchone()[0]
            return count <= 1

    def save_data(self, table_name, data, edit, id=None, include_files=False):
        print("save_data", data)
        for table, table_data in data.items():
            if table == table_name:
                id = self.save_main_table_data(table, table_data, edit, id)
                # print("id", id)
        for table, table_data in data.items():
            if table != table_name:
                self.save_bitable_data(table_name, table, table_data, id, include_files=include_files)
                
    def save_main_table_data(self, table_name, table_data, edit, id):
        table = self.db_manager.get_table(table_name)
        if edit:
            table.update(table_data, {f"id_{table_name}": id})
            return id
        else:
            return(table.insert(table_data))

    def save_bitable_data(self, main_table, bitable_name, bitable_data, main_id, include_files=False):     
        # print("main_id", main_id)
        # print("bitable_data", bitable_data)
        if not include_files: print("Save the data of :", bitable_name)
        bitable = self.db_manager.get_table(bitable_name)
        
        # Get the primary key field name (assuming it's the first field)
        primary_key_field = list(bitable_data.keys())[0]  # e.g., 'id_video_game__curator'
        
        # Calculate number of rows from a non-empty field (not the primary key if it's empty)
        nb_rows = 0
        for field_data in bitable_data.values():
            if len(field_data) > nb_rows:
                nb_rows = len(field_data)
        
        # print(f"nb_rows calculated: {nb_rows}")
        
        # Get the maximum existing primary key value
        max_id_query = f"SELECT MAX({primary_key_field}) FROM {bitable_name}"
        max_id_result = self.main.cursor.execute(max_id_query).fetchone()[0]
        next_id = (max_id_result or 0) + 1  # Handle case where table is empty (max_id_result is None)
        
        # Generate primary keys for new records
        if not bitable_data[primary_key_field] or len(bitable_data[primary_key_field]) < nb_rows:
            # Create or extend the primary key list to match nb_rows
            bitable_data[primary_key_field] = list(range(next_id, next_id + nb_rows))
        else:
            # Fill in missing primary keys (None values)
            for i, pk in enumerate(bitable_data[primary_key_field]):
                if pk is None:
                    bitable_data[primary_key_field][i] = next_id
                    next_id += 1
        
        # print(f"Updated bitable_data: {bitable_data}")
        
        # Récupère les relations existantes
        existing_relations = set(self.main.cursor.execute(f"SELECT * FROM {bitable_name} WHERE id_{main_table} = ?", (main_id,)).fetchall())
        existing_relations = {tuple(relation) for relation in existing_relations}
        new_relations = set()
        print(nb_rows)
        print(bitable_data, "\n")
        
        for index in range(nb_rows):
            row = tuple(bitable_data[field][index] for field in bitable_data.keys())
            # print('row', row)
            # Now check if this is a valid relation (has required data)
            if row[1] is not None:  # Check if foreign key is not None
                new_relations.add(row)

        relations_to_delete = existing_relations - new_relations
        for row in relations_to_delete:
            dict_to_delete = dict(zip(bitable_data.keys(), row))
            dict_to_delete = {
                field: value for field, value in dict_to_delete.items() 
                if not self.main.utils.is_field(bitable_name, field)
            }
            bitable.delete(dict_to_delete, no_save=True)

        relations_to_add = new_relations - existing_relations
        for row in relations_to_add:
            dict_to_add = dict(zip(bitable_data.keys(), row))
            bitable.insert(dict_to_add, no_save=True)
        
        if not include_files and relations_to_delete!=set() and relations_to_delete!=set(): 
            print("Existing relations:", existing_relations)
            print("New relations:", new_relations)
            print("Relations to delete:", relations_to_delete)
            print("Relations to add:", relations_to_add)            
                
            with open(self.main.save_changes_db_file_path, "a", encoding="utf-8") as f:
                f.write(f"Files : {self.main.current_timestamp} \n")
                f.write(f"Main Id:  {main_id} \n")
                f.write(f"Main Table:  {main_table} \n")
                f.write(f"BiTable:  {bitable_name} \n")
                f.write(f"Existing relations:  {existing_relations} \n")
                f.write(f"New relations: {new_relations} \n")
                f.write(f"Relations to delete: {relations_to_delete} \n")
                f.write(f"Relations to add: {relations_to_add} \n \n")
        
        
        if self.main.db_name == "artwork": # checking for duplicate URLs across different sites for the same artist
            query= """
                SELECT 
                    a.id_artist,
                    as1.url,
                    GROUP_CONCAT(DISTINCT s.site) AS site_names,
                    COUNT(DISTINCT as1.id_site) AS duplicate_count
                FROM 
                    artist__site as1
                JOIN 
                    artist a ON as1.id_artist = a.id_artist
                JOIN 
                    site s ON as1.id_site = s.id_site
                WHERE 
                    as1.url IS NOT NULL
                GROUP BY 
                    a.id_artist, as1.url
                HAVING 
                    COUNT(DISTINCT as1.id_site) >= 2
                ORDER BY 
                    a.id_artist, duplicate_count DESC
                """ 
            
            if len(self.main.cursor.execute(query).fetchall())>0:
                self.ui_manager.show_popup_message(
                        message="Error: Two times the same url",
                        title="Error",
                        icon="cancel",
                        fg_color="brown",
                )
            
    def delete_and_actualize(self, panel_id, frame_button, table_name, id):
        # Créer une fenêtre de dialogue de confirmation avec boutons "Yes" et "No"
        dialog = self.ui_manager.show_popup_message(
            message=f"Are you sure you want to delete {self.utils.table_name_to_name(table_name)}?",
            title="Deletion Warning!",
            icon="warning",  # This could also be 'warning' or custom icon
            option_1="Yes",
            option_2="No",
            fg_color="brown",
            button_width=150,  
            button_height=70,  
        )
        
        user_response = dialog.get()

        if user_response == "Yes":
            try:
                table = self.db_manager.get_table(table_name)
                table.delete({f"id_{table_name}": id})
                            
                self.ui_manager.show_popup_message(
                    message=f"{self.utils.table_name_to_name(table_name)} deleted successfully!",
                    title="Success",
                    icon="check",
                    fg_color="green",
                    delay=1500,
                    return_to=lambda : self.navigate_to_id(panel_id, frame_button, table_name, id, direction="backward", update=False)
                )
            
            except Exception as e:
                self.ui_manager.show_popup_message(
                    message=f"Error during deletion: {str(e)}",
                    title="Error",
                    icon="cancel",
                    fg_color="brown",
                    delay=2000,
                )
        else:
            self.ui_manager.show_popup_message(
                message=f"Deletion canceled",
                title="Canceled",
                icon="cancel",
                fg_color="grey",
                delay=2000,
            )
            
    def select_image(self, table_name, field, image_preview, media_name__image=False):
        filetypes_string = " ".join(f"*{ext}" for ext in valid_extentions())
        file_path = filedialog.askopenfilename(filetypes=[("Image files", filetypes_string)])
        
        if file_path:
            relative_path = os.path.relpath(file_path, parent_directory)
            self.update_image_preview(relative_path, image_preview)
            
            if media_name__image:
                table = Table(self.main.db_path, "image", current_timestamp=self.main.current_timestamp)
                table.insert({"image":relative_path}, or_ignore=True)
                sql = f"SELECT image.id_image FROM image WHERE image.image=?"
                id_image = self.main.cursor.execute(sql, (relative_path,)).fetchone()[0]
                self.add_item_entries[f"{self.main.db_name}__image"]["id_image"] += [id_image]
                
                
                self.image_bitable_grid_col += 1
                if self.image_bitable_grid_col > 3:
                    self.image_bitable_grid_col = 0
                    self.image_bitable_grid_row += 1
                
                new_bitable_grid_frame = ctk.CTkFrame(self.image_bitable_grid, corner_radius=10)
                new_bitable_grid_frame.grid(row=self.image_bitable_grid_row, 
                                        column=self.image_bitable_grid_col, 
                                        padx=5, pady=5, 
                                        sticky="nsew")
                
                # Create new image field in the new grid cell
                table_name = self.main.db_name  # or however you get the current table name
                self.create_image_field(table_name, field, None, container=new_bitable_grid_frame, media_name__image=True)
            
            else : 
                # If the field doesn't exist or is not a list, initialize it
                if table_name not in self.add_item_entries or field not in self.add_item_entries[table_name]:
                    self.add_item_entries[table_name][field] = ["", ""]
                
                # Update the specific image slot
                self.add_item_entries[table_name][field] = relative_path
            
    def update_image_preview(self, relative_path, image_preview):
        file_path = os.path.join(parent_directory, relative_path)
        
        if is_pic_format(relative_path):
            # Handle image files
            image = Image.open(file_path)
            ctk_image = resize_img_length_goal(image, 400, dimension="height")
            image_preview.configure(image=ctk_image, text="")
            image_preview.image = ctk_image
        
        elif is_video_format(relative_path):
            # Handle video files
            cap = cv2.VideoCapture(file_path)
            if not cap.isOpened():
                print(f"Error opening video file: {relative_path}")
                return

            ret, frame = cap.read()
            if not ret:
                print(f"Error reading video frame: {relative_path}")
                cap.release()
                return

            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(frame_rgb)
            ctk_image = resize_img_length_goal(image, 400, dimension="height")
            image_preview.configure(image=ctk_image, text="")
            image_preview.image = ctk_image

            # Function to update video frames
            def update_frame():
                ret, frame = cap.read()
                if ret:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    image = Image.fromarray(frame_rgb)
                    ctk_image = resize_img_length_goal(image, 200, dimension="height")
                    image_preview.configure(image=ctk_image)
                    image_preview.image = ctk_image
                    image_preview.after(33, update_frame)  # Update every ~30 fps
                else:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset video to start
                    update_frame()

            # Start updating frames
            update_frame()
        
        else:
            print(f"Unsupported file format: {relative_path}")
            image_preview.configure(image=None, text="Unsupported file format")
            
                        
    # Helper methods
    def get_related_items(self, table_name, foreign_table_name, bitable_name, id): 
        list_part_foreign_table_name = foreign_table_name.split("__")  
        sub_select = ""
        sub_join = ""
        for part_foreign_table_name in list_part_foreign_table_name :
            sub_select += f"{part_foreign_table_name}.id_{part_foreign_table_name}, {part_foreign_table_name}.{part_foreign_table_name},"
            sub_join += f"""
            JOIN {part_foreign_table_name} ON {bitable_name}.id_{part_foreign_table_name} = {part_foreign_table_name}.id_{part_foreign_table_name}"""
            
        query = f"""
            SELECT {sub_select} {bitable_name}.*
            FROM {bitable_name}{sub_join}
            WHERE {bitable_name}.id_{table_name} = ?"""
                  
        if foreign_table_name in ["convention", "anime", "franchise"] : query = self.get_related_items_exception(query, getattr(self.button_manager, f"dropdown_{table_name}_query"))
        query = query.split("ORDER")[0]
        # print(query, (id,))       
         
        
        if foreign_table_name == "press":
            query += """
            ORDER BY 
                CASE WHEN press.press = 'Personal' THEN 0 ELSE 1 END,
                press.press"""
        elif table_name in self.main.to_sort.keys():
            if foreign_table_name in self.main.to_sort[table_name].keys():
                query += f"""
            ORDER BY {self.main.to_sort[table_name][foreign_table_name]}"""
            
        
        return self.main.cursor.execute(query, (id,)).fetchall()
    
    def get_related_items_exception(self, query, method):
        query2 = method() 
        join_and_where_part = " JOIN " + query.split("JOIN")[1].split("ORDER BY")[0].strip()
        query2_without_order = query2.split("ORDER BY")[0].strip()
        query = query2_without_order + join_and_where_part
        return(query)

    def edit_artwork_from_cbbx(self, panel_id, frame_button, frame, query, artwork_height, table_name_of_artwork):
        L_artwork, L_id_artwork, L_description = [], [], []
        
        for row in self.main.cursor.execute(query):
            file_path=row[1]
            if not (file_path is None or file_path==""):
                if is_pic_format(file_path) :
                    image = os.path.join(parent_directory, row[1])
                    img = Image.open(image)
                    img = resize_img_length_goal(img, artwork_height, dimension="height")

                elif is_video_format(file_path):
                    video = VideoFileClip(file_path)
                    video_frame = video.get_frame(0).astype(np.uint8)  # Changed variable name from frame to video_frame
                    img = Image.fromarray(video_frame)
                    img = resize_img_length_goal(img, artwork_height, dimension="height")
                    video.close()
                    
            L_artwork.append(img)
            L_id_artwork.append(row[0])
            L_description.append(row[2])
        
        L_data_artwork = [L_artwork, L_id_artwork, L_description]

        self.entry_manager = ImageAutocompleteCombobox(
            frame, 
            images=L_data_artwork, 
            command=lambda id: self.show_edit_item(panel_id, frame_button, table_name_of_artwork, id), 
            font=self.main.font_button, 
            font_list=self.default_font, 
            width=500, 
            dropdown_height=500, 
            dropdown_in_frame=True
        )
        self.entry_manager.pack(pady=5, padx=10)
        self.entry_manager.set(f"Edit {self.utils.table_name_to_name(table_name_of_artwork)}")
    
    def edit_text_from_cbbx(self, panel_id, frame_button, table_name, frame, query):
        L_id_artist, L_artist = [], []
        for row in self.main.cursor.execute(query):
            L_id_artist.append(row[0])
            L_artist.append(row[1])
        
        L = query.split(" ")
        table_name_of_artwork = L[L.index("FROM") + 1]
        table_name_of_artwork = table_name_of_artwork.strip()

        # Create a lambda that captures the selected ID and creates a route with it
        def create_route_with_id(selected_id):
            return Route(
                lambda pid, fb, pf: self.show_edit_item(pid, fb, pf, table_name_of_artwork, selected_id), 
                f"/edit_{table_name}_{selected_id}", 
                f"Edit {self.main.utils.table_name_to_name(table_name)}"
            )

        L_data_artist = [L_artist, L_id_artist]
        self.entry_manager = idStyledAutocompleteCombobox(
            frame, 
            values=L_data_artist, 
            command=lambda id: self.main.panel_manager.show_page(panel_id, create_route_with_id(id), push=True),
            font=self.main.font_button, 
            width=300, 
            dropdown_height=350
        )
        self.entry_manager.pack(pady=5, padx=10)
        self.entry_manager.set(f"Edit {self.utils.table_name_to_name(table_name_of_artwork)}")


    def display_artwork_of_artist(self, panel_id, frame_button, page_frame, table_name, id_artist):
        frame = ctk.CTkFrame(self.frame_main_content)
        frame.pack(side="bottom", fill="x")
        query = f"""
                SELECT artwork.id_artwork, 
                artwork.artwork, 
                artist.artist, 
                artwork.rating,
                NULL,
                NULL,
                NULL
                FROM artwork
                JOIN artist__artwork ON artist__artwork.id_artwork = artwork.id_artwork
                JOIN artist ON artist__artwork.id_artist = artist.id_artist
                WHERE artist.id_artist={id_artist}
                AND artwork.artwork IS NOT NULL
                GROUP BY artwork.id_artwork
                """
        self.main.display_manager.show_display_item_from_query(panel_id, frame_button, page_frame, table_name, query, frame_for_displaying_image=frame)

    def display_artwork_of_album(self, panel_id, frame_button, page_frame, table_name, id_album):
        frame = ctk.CTkFrame(self.frame_main_content)
        frame.pack(side="bottom", fill="x")
        query = f"""
                SELECT artwork.id_artwork, 
                artwork.artwork, 
                album.album, 
                NULL, 
                NULL, 
                artwork__album.order_index, 
                artwork__album.is_front
                FROM artwork
                JOIN artwork__album ON artwork__album.id_artwork = artwork.id_artwork
                JOIN album ON artwork__album.id_album = album.id_album
                WHERE album.id_album={id_album}
                AND artwork.artwork IS NOT NULL
                GROUP BY artwork.id_artwork
                ORDER BY artwork__album.order_index
                """
        self.main.display_manager.show_display_item_from_query(panel_id, frame_button, page_frame, table_name, query, frame_for_displaying_image=frame, id_album=id_album)


class DisplayManager:
    def __init__(self, main):
        self.main = main
        
        self.root = self.main.root
        self.utils = self.main.utils
        self.query_joiner = self.main.query_joiner
        self.db_manager = self.main.db_manager
        self.ui_manager = self.main.ui_manager
        self.add_edit_manager = self.main.add_edit_manager
        self.tk_manager = self.main.tk_manager
        self.button_manager = self.main.button_manager
        self.default_font = self.main.default_font

    def show_display_item(self, panel_id, frame_button, page_frame, table_name, **kwargs):        
        if table_name == "artwork": 
            query, kwargs = self.show_display_artwork(**kwargs)
        
        else : query = self.show_display_helper(table_name, **kwargs)
        
        self.show_display_item_from_query(panel_id, frame_button, page_frame, table_name, query, **kwargs)
        
    def show_display_item_from_query(self, panel_id, frame_button, page_frame, table_name, query, frame_for_displaying_image=None, **kwargs):
        print("is_img", kwargs.get("is_img", None))
        self.is_img = frame_for_displaying_image is not None or table_name=="artwork"
        if kwargs.get("is_img", None) is not None : self.is_img = kwargs.get("is_img", None)
        # print("self.add_to_album_dict initialisation", getattr(self, "add_to_album_dict", "MISSING"))
        self.rating_dict = {}
        self.deletion_dict = {}
        self.add_to_album_dict = {}
        self.order_in_album_dict = {}
        self.is_front_dict = {}
        self.deletion_from_album_dict = {}
        
        self.ui_manager.clear_frame(frame_button)
        
        if frame_for_displaying_image is None : 
            self.ui_manager.classical_display(page_frame)
            self.frame_main_content = self.main.frame_main_content
            
            # self.ui_manager.title(f"Display {self.utils.table_name_to_name(table_name)}")
            
            # Add cycling button for experience queries
            if kwargs.get("current_subquery"):
                current_subquery = kwargs.get("current_subquery")
                
                # Define the cycle order and button text
                if table_name in ["manga", "novel", "comic"]:
                    cycle_order = ["experience_in_progress", "to_reexperience", "to_read_buy"]
                    button_texts = {
                        "experience_in_progress": "In Progress",
                        "to_reexperience": "To Reexperience", 
                        "to_read_buy": "To Read/Buy"
                    }
                else:
                    cycle_order = ["experience_in_progress", "to_reexperience"]
                    button_texts = {
                        "experience_in_progress": "In Progress",
                        "to_reexperience": "To Reexperience"
                    }
                
                # Find next subquery in cycle
                current_index = cycle_order.index(current_subquery)
                next_index = (current_index + 1) % len(cycle_order)
                next_subquery = cycle_order[next_index]
                
                ctk.CTkButton(frame_button, text=f"To: {button_texts[next_subquery]}",
                        command=lambda: self.query_experience_buy(next_subquery), 
                        font=self.main.font_button).pack(side="right", padx=5)

            # Original button logic (if still needed)
            if kwargs.get("query_experience_buy_choice"):
                ctk.CTkButton(frame_button, text=self.utils.table_name_to_name(kwargs.get("query_experience_buy_choice")),
                        command=lambda: toggle_experience_buy(**kwargs), 
                        font=self.main.font_button).pack(side="right", padx=5)
                
                def toggle_experience_buy(**kwargs):
                    self.to_experience_buy(kwargs.get("query_experience_buy_choice"))
            
            add_button = ctk.CTkButton(frame_button, text=f"Add", font=self.main.font_button)
            route = Route(lambda pid, fb, pf: self.add_edit_manager.show_add_item(pid, fb, pf, table_name), f"/add_{table_name}", f"Add {self.main.utils.table_name_to_name(table_name)}")
            self.button_manager.create_classical_binding(add_button, panel_id, route)
            add_button.pack(side="right", padx=10)
                
            scroll_frame = ctk.CTkScrollableFrame(self.frame_main_content)
            scroll_frame.pack(side="bottom", fill="both", expand=True)
            
            def update(**kwargs): return self.update_display(panel_id, frame_button, page_frame, table_name, query, scroll_frame, **kwargs)
            
            filter_top_frame, filter_first_row_frame, sort_top_frame, sort_first_row_frame = self._create_display_layout(panel_id, frame_button, page_frame, update, table_name, **kwargs)
            self._create_dynamic_layout(filter_top_frame, filter_first_row_frame, sort_top_frame, sort_first_row_frame, table_name, cbbx_manager={}, **kwargs)

            if kwargs.get("update_now",False) : update(**kwargs)
       
        else : 
            self.frame_main_content = frame_for_displaying_image
            bigger_frame = ctk.CTkFrame(self.frame_main_content, fg_color="yellow")
            bigger_frame.pack(side="bottom", fill="both", expand=True)

            def update(**kwargs): return self.update_display(panel_id, frame_button, page_frame, table_name, query, bigger_frame, click_callback=True, no_cbbx=True, **kwargs)
            
            filter_top_frame, filter_first_row_frame, sort_top_frame, sort_first_row_framee = self._create_display_layout(panel_id, frame_button, page_frame, update, table_name, frame_for_displaying_image=frame_for_displaying_image, **kwargs)
            self.root.after(50, lambda: update(first_display=True, **kwargs))
            
            
    def _create_dynamic_layout(self, filter_top_frame, filter_first_row_frame, sort_top_frame, sort_first_row_frame, table_name, cbbx_manager : dict, **kwargs):
        parent_locals = locals()
        self.minimal_cbbx_width = 200
        
        list_of_table_name_without_bitable = self.utils.get_all_table_name_related_to_specified_table_name(table_name)
        
        dict_of_field_from_other_table = {}
        if self.main.db_name != "artwork":
            dict_of_field_from_other_table[f"{self.main.db_name}__experienced_date__person"] = ["early_dropout"]
        if self.main.db_name in ["film", "tv_series", "anime"]:
            dict_of_field_from_other_table[f"{self.main.db_name}__experienced_date__person"] += ["cinema"]
        
        flattened_fields_from_other_tables = []
        for table, fields in dict_of_field_from_other_table.items():
            for field in fields:
                flattened_fields_from_other_tables.append(f"{table}.{field}")
        display_in_cbbx_fields_from_other_tables = []
        for table, fields in dict_of_field_from_other_table.items():
            for field in fields:
                display_in_cbbx_fields_from_other_tables.append(field)
        
        list_of_field_name = self.utils.get_all_field_but_foreign_key(table_name)
        

        def create_new_row():
            new_row_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
            new_row_frame.pack(side="top", fill="x", padx=5, pady=(0,5))
            return new_row_frame

        def will_overflow(widget):
            total_width = sum(child.winfo_reqwidth() for child in self.current_filter_row_frame.winfo_children()) + widget.winfo_reqwidth()
            return total_width > self.root.winfo_width() - 20

        def create_control_buttons(parent_frame, table_name_or_field_name, widget, and_or_condition="AND", ASC_DESC=None, is_bitable_field=False):
            button_frame = ctk.CTkFrame(parent_frame, fg_color="pink")
            button_frame.pack(side="right", padx=5)
            
            def toggle_and_or():
                # Simply toggle the condition in the dictionary
                if is_bitable_field:
                    current_condition = self.entry_bitable_manager[table_name_or_field_name][widget][0]
                    new_condition = "OR" if current_condition == "AND" else "AND"
                    self.entry_bitable_manager[table_name_or_field_name][widget][0] = new_condition
                elif table_name_or_field_name in list_of_table_name_without_bitable:
                    current_condition = self.cbbx_manager[table_name_or_field_name][widget][0]
                    new_condition = "OR" if current_condition == "AND" else "AND"
                    self.cbbx_manager[table_name_or_field_name][widget][0] = new_condition
                else:
                    # Regular field entries don't have AND/OR toggle
                    return
                
                # Update button text
                toggle_btn.configure(text="∨" if new_condition == "OR" else "∧")
            
            def remove_cbbx(ASC_DESC=None):
                # Remove the widget from the appropriate dictionary
                if ASC_DESC : 
                    if widget in self.sort_manager[table_name_or_field_name]:
                        del self.sort_manager[table_name_or_field_name][widget]
                elif is_bitable_field:
                    if table_name_or_field_name in self.entry_bitable_manager:
                        if widget in self.entry_bitable_manager[table_name_or_field_name]:
                            del self.entry_bitable_manager[table_name_or_field_name][widget]
                elif table_name_or_field_name in list_of_table_name_without_bitable:
                    if widget in self.cbbx_manager[table_name_or_field_name]:
                        del self.cbbx_manager[table_name_or_field_name][widget]
                else:
                    if widget in self.entry_manager[table_name_or_field_name]:
                        del self.entry_manager[table_name_or_field_name][widget]
                
                # Remove the entire widget frame
                widget_frame = parent_frame
                widget_frame.destroy()
            
            if ASC_DESC is None : 
                # Add toggle button for tables and bitable fields (not for regular fields)
                if table_name_or_field_name in list_of_table_name_without_bitable or is_bitable_field:
                    toggle_btn = ctk.CTkButton(
                        button_frame, 
                        text="∨" if and_or_condition == "OR" else "∧", 
                        width=35, 
                        font=self.default_font, 
                        command=lambda : toggle_and_or()
                    )
                    toggle_btn.pack(side="left", padx=(2, 0))
                    
            remove_btn = ctk.CTkButton(
                button_frame, 
                text="-", 
                width=35, 
                font=self.default_font, 
                command=lambda : remove_cbbx(ASC_DESC=ASC_DESC)
            )
            remove_btn.pack(side="left", padx=(0, 2))
            
            return button_frame

        def handle_overflow(widget_frame, label, cbbx_or_entry, text=None, table_name_or_field_name=None, and_or_condition="AND", is_bitable_field=False):
            if will_overflow(label) or will_overflow(cbbx_or_entry):
                self.current_filter_row_frame = create_new_row()
                widget_frame.destroy()
                
                if text is None:
                    widget_frame, label, cbbx_or_entry = handle_table_name_cbbx(table_name_or_field_name, and_or_condition=and_or_condition)
                elif is_bitable_field:
                    widget_frame, label, cbbx_or_entry = handle_bitable_field_entry(table_name_or_field_name, text, and_or_condition=and_or_condition)
                else:
                    widget_frame, label, cbbx_or_entry = handle_table_name_entry(table_name_or_field_name, text)

            return widget_frame, cbbx_or_entry

        def cbbx_sup_eq_inf(sup_eq_inf_condition, field_or_table_name, entry_cbbx, is_bitable_field=False):
            if is_bitable_field:
                self.entry_bitable_manager[field_or_table_name][entry_cbbx][1] = sup_eq_inf_condition
            elif field_or_table_name in list_of_field_name:
                self.entry_manager[field_or_table_name][entry_cbbx] = sup_eq_inf_condition
            else:
                self.cbbx_manager[field_or_table_name][entry_cbbx][1] = sup_eq_inf_condition

        def cbbx_ASC_DESC(ASC_DESC, field_or_table_name, entry):
                self.sort_manager[field_or_table_name][entry] = ASC_DESC

        def handle_table_name_cbbx(table_name, and_or_condition="AND", sup_eq_inf_condition="="):
            label_and_value_frame = ctk.CTkFrame(self.current_filter_row_frame, fg_color="orange")
            label_and_value_frame.pack(side="left", padx=0, pady=0, fill="x", expand=True)
            
            label = ctk.CTkLabel(label_and_value_frame, text=f"{self.utils.table_name_to_name(table_name)}:", font=self.default_font)
            cbbx = self.button_manager.create_cbbx_from_table_name(label_and_value_frame, table_name, width=self.minimal_cbbx_width, pack=False, all_item=True)
            comparison_cbbx = StyledAutocompleteCombobox(
                        label_and_value_frame, 
                        font=self.default_font, 
                        values=[">=", "=", "<=", "∃", "∅"],
                        command=lambda sup_eq_inf_condition: cbbx_sup_eq_inf(sup_eq_inf_condition, table_name, cbbx),
                        dropdown_height=350, 
                        width=70, 
                        dropdown_in_frame=False, 
                        pack=False, 
                        all_item=True
                        )
            comparison_cbbx.set(sup_eq_inf_condition)
            
            label.pack(side="left", padx=5)
            comparison_cbbx.pack(side="left", padx=5)
            cbbx.pack(side="left", padx=5, fill="x", expand=True)
            
            # Create control buttons
            create_control_buttons(label_and_value_frame, table_name, cbbx, and_or_condition=and_or_condition)
            
            # Force geometry update
            label_and_value_frame.update_idletasks()
            
            return label_and_value_frame, label, cbbx

        def handle_table_name_entry(field_name, and_or_condition="AND", sup_eq_inf_condition="="):
            label_and_value_frame = ctk.CTkFrame(self.current_filter_row_frame)
            label_and_value_frame.pack(side="left", padx=0, pady=0)
            
            label = ctk.CTkLabel(label_and_value_frame, text=field_name, font=self.default_font)
            entry = ctk.CTkEntry(label_and_value_frame, font=self.default_font)
            
            comparison_cbbx = StyledAutocompleteCombobox(
                        label_and_value_frame, 
                        font=self.default_font, 
                        values=[">=", "=", "<=", "∃", "∅"],
                        command=lambda sup_eq_inf_condition: cbbx_sup_eq_inf(sup_eq_inf_condition, field_name, entry),
                        dropdown_height=350, 
                        width=70, 
                        dropdown_in_frame=False, 
                        pack=False, 
                        all_item=True
                        )
            comparison_cbbx.set(sup_eq_inf_condition)
            
            text_width = get_text_width("1000", self.default_font)
            entry_width = min(text_width + 20, 400)
            entry.configure(width=entry_width)
            
            label.pack(side="left", padx=5)
            comparison_cbbx.pack(side="left", padx=5)
            entry.pack(side="left", padx=5)
            
            # Create control buttons (no toggle for regular fields)
            create_control_buttons(label_and_value_frame, field_name, entry, and_or_condition=and_or_condition)
            
            # Force geometry update
            label_and_value_frame.update_idletasks()
            
            return label_and_value_frame, label, entry

        def handle_bitable_field_entry(bitable_field_key, display_text, and_or_condition="AND", sup_eq_inf_condition="="):
            """Handle fields from other tables (bitable fields)"""
            label_and_value_frame = ctk.CTkFrame(self.current_filter_row_frame, fg_color="green")
            label_and_value_frame.pack(side="left", padx=0, pady=0)
            
            label = ctk.CTkLabel(label_and_value_frame, text=display_text, font=self.default_font)
            entry = ctk.CTkEntry(label_and_value_frame, font=self.default_font)
            
            comparison_cbbx = StyledAutocompleteCombobox(
                        label_and_value_frame, 
                        font=self.default_font, 
                        values=[">=", "=", "<=", "∃", "∅"],
                        command=lambda sup_eq_inf_condition: cbbx_sup_eq_inf(sup_eq_inf_condition, bitable_field_key, entry, is_bitable_field=True),
                        dropdown_height=350, 
                        width=70, 
                        dropdown_in_frame=False, 
                        pack=False, 
                        all_item=True
                        )
            comparison_cbbx.set(sup_eq_inf_condition)
            
            text_width = get_text_width("1000", self.default_font)
            entry_width = min(text_width + 20, 400)
            entry.configure(width=entry_width)
            
            label.pack(side="left", padx=5)
            comparison_cbbx.pack(side="left", padx=5)
            entry.pack(side="left", padx=5)
            
            # Create control buttons with toggle for bitable fields
            create_control_buttons(label_and_value_frame, bitable_field_key, entry, and_or_condition=and_or_condition, is_bitable_field=True)
            
            # Force geometry update
            label_and_value_frame.update_idletasks()
            
            return label_and_value_frame, label, entry

        def handle_sorting_entry(field_or_table_name, ASC_DESC="ASC"):
            label_and_value_frame = ctk.CTkFrame(self.current_sort_row_frame)
            label_and_value_frame.pack(side="left", padx=0, pady=0)
            
            label = ctk.CTkLabel(label_and_value_frame, text=field_or_table_name, font=self.default_font)
            entry = ctk.CTkEntry(label_and_value_frame, font=self.default_font)
            
            comparison_cbbx = StyledAutocompleteCombobox(
                        label_and_value_frame, 
                        font=self.default_font, 
                        values=["ASC", "DESC"],
                        command=lambda ASC_DESC: cbbx_ASC_DESC(ASC_DESC, field_or_table_name, entry),
                        dropdown_height=350, 
                        width=110, 
                        dropdown_in_frame=False, 
                        pack=False, 
                        all_item=True
                        )
            comparison_cbbx.set(ASC_DESC)
            
            text_width = get_text_width("1", self.default_font)
            entry_width = min(text_width + 20, 400)
            entry.configure(width=entry_width)
            entry.insert(0, "1")
            
            label.pack(side="left", padx=5)
            comparison_cbbx.pack(side="left", padx=5)
            entry.pack(side="left", padx=5)
            
            # Create control buttons (no toggle for regular fields)
            create_control_buttons(label_and_value_frame, field_or_table_name, entry, ASC_DESC=ASC_DESC)
            
            # Force geometry update
            label_and_value_frame.update_idletasks()
            
            return label_and_value_frame, label, entry


        def handle_cbbx_and_entry(name, id_cbbx_or_entry, and_or_condition="AND", sup_eq_inf_condition="=", ASC_DESC="ASC"):
            cbbx_or_entry = all_values[id_cbbx_or_entry]
            if name == "filter":
                if id_cbbx_or_entry < len(list_of_field_name):
                    label_and_value_frame, label, entry = handle_table_name_entry(cbbx_or_entry, sup_eq_inf_condition=sup_eq_inf_condition)
                    label_and_value_frame, entry = handle_overflow(label_and_value_frame, label, entry, text=cbbx_or_entry)
                    
                    # Initialize field in entry_manager if it doesn't exist
                    if cbbx_or_entry not in self.entry_manager:
                        self.entry_manager[cbbx_or_entry] = {}
                    self.entry_manager[cbbx_or_entry][entry] = sup_eq_inf_condition
        
                    
                elif id_cbbx_or_entry < len(list_of_field_name) + len(list_of_table_name_without_bitable):
                    if len(self.cbbx_manager[cbbx_or_entry].keys())>=1 : and_or_condition = "OR"
                    label_and_value_frame, label, cbbx = handle_table_name_cbbx(cbbx_or_entry, and_or_condition=and_or_condition)
                    label_and_value_frame, cbbx = handle_overflow(label_and_value_frame, label, cbbx, table_name_or_field_name=cbbx_or_entry, and_or_condition=and_or_condition)
                    
                    # Initialize the table in cbbx if it doesn't exist
                    if cbbx_or_entry not in self.cbbx_manager:
                        self.cbbx_manager[cbbx_or_entry] = {}
                    self.cbbx_manager[cbbx_or_entry][cbbx] = [and_or_condition, sup_eq_inf_condition]
                    
                elif id_cbbx_or_entry < len(all_values):  # This is a bitable field (format: "table.field")
                    cbbx_or_entry = flattened_fields_from_other_tables[id_cbbx_or_entry-(len(list_of_field_name) + len(list_of_table_name_without_bitable))]
                    if len(self.entry_bitable_manager.get(cbbx_or_entry, {})) >= 1:
                        and_or_condition = "OR"
                        
                    label_and_value_frame, label, entry = handle_bitable_field_entry(cbbx_or_entry, all_values[id_cbbx_or_entry], and_or_condition=and_or_condition, sup_eq_inf_condition=sup_eq_inf_condition)
                    label_and_value_frame, entry = handle_overflow(label_and_value_frame, label, entry, text=cbbx_or_entry, table_name_or_field_name=cbbx_or_entry, and_or_condition=and_or_condition, is_bitable_field=True)
                    
                    # Initialize bitable field in self.entry_bitable_manager") if it doesn't exist
                    if cbbx_or_entry not in self.entry_bitable_manager:
                        self.entry_bitable_manager[cbbx_or_entry] = {}
                    self.entry_bitable_manager[cbbx_or_entry][entry] = [and_or_condition, sup_eq_inf_condition]
                    
                else:
                    print(f"Error: Unknown cbbx_or_entry: {cbbx_or_entry}")
                
            else : 
                label_and_value_frame, label, entry = handle_sorting_entry(cbbx_or_entry, ASC_DESC=ASC_DESC)
                label_and_value_frame, entry = handle_overflow(label_and_value_frame, label, entry, text=cbbx_or_entry)
                
                # Initialize the table in cbbx if it doesn't exist
                if cbbx_or_entry not in self.sort_manager:
                    self.sort_manager[cbbx_or_entry] = {}
                self.sort_manager[cbbx_or_entry][entry] = ASC_DESC
                    

        
        def _initialize_create_dynamic_layout():
            self.cbbx_manager = cbbx_manager
            self.entry_manager = {}
            self.entry_bitable_manager = {}
            self.sort_manager = {}
            self.current_filter_row_frame = filter_first_row_frame
            self.current_sort_row_frame = sort_first_row_frame
        
            cbbx = idStyledAutocompleteCombobox(
                filter_first_row_frame, 
                font=self.default_font, 
                values=[all_values, id_values],
                command=lambda id: handle_cbbx_and_entry("filter", id),
                dropdown_height=350, 
                width=450, 
                dropdown_in_frame=False, 
                pack=False, 
                all_item=True
            )
            cbbx.pack(side="left", padx=5)
        
            cbbx = idStyledAutocompleteCombobox(
                sort_first_row_frame, 
                font=self.default_font, 
                values=[all_values, id_values],
                command=lambda id: handle_cbbx_and_entry("sort", id),
                dropdown_height=350, 
                width=450, 
                dropdown_in_frame=False, 
                pack=False, 
                all_item=True
            )
            cbbx.pack(side="left", padx=5)
            
            # Initialize managers
            if not self.cbbx_manager:
                for table_name in list_of_table_name_without_bitable:
                    self.cbbx_manager[table_name] = {} # equivalent to self.sort_cbbx_manager[table_name] = {}
            else:
                # Recreate existing cbbx layout
                for_iteration = list(self.cbbx_manager.items())
                for table_name, dict_of_cbbx in for_iteration:
                    if dict_of_cbbx:  # Only process if there are comboboxes
                        for_iteration2 = list(dict_of_cbbx.items())
                        for cbbx_widget, (and_or_condition, sup_eq_inf_condition) in for_iteration2:
                            handle_cbbx_and_entry(table_name, and_or_condition=and_or_condition, sup_eq_inf_condition=sup_eq_inf_condition)
                            
            if not self.entry_manager:
                for field_name in list_of_field_name:
                    self.entry_manager[field_name] = {}
            else:
                # Recreate existing entry layout
                for_iteration = list(self.entry_manager.items())
                for field_name, dict_of_entry in for_iteration:
                    if dict_of_entry:  # Only process if there are entries
                        for_iteration2 = list(dict_of_entry.items())
                        for entry_widget, sup_eq_inf_condition in for_iteration2:
                            handle_cbbx_and_entry(field_name, sup_eq_inf_condition=sup_eq_inf_condition)
            
            # Initialize bitable entry manager
            if not hasattr(self, f'entry_bitable_manager') or not self.entry_bitable_manager:
                self.entry_bitable_manager = {}
                for bitable_field_key in flattened_fields_from_other_tables:
                    self.entry_bitable_manager[bitable_field_key] = {}
            else:
                # Recreate existing bitable entry layout
                for_iteration = list(self.entry_bitable_manager.items())
                for bitable_field_key, dict_of_entry in for_iteration:
                    if dict_of_entry:  # Only process if there are entries
                        for_iteration2 = list(dict_of_entry.items())
                        for entry_widget, (and_or_condition, sup_eq_inf_condition) in for_iteration2:
                            handle_cbbx_and_entry(bitable_field_key, and_or_condition=and_or_condition, sup_eq_inf_condition=sup_eq_inf_condition)
                            
            if not self.sort_manager:
                for value in all_values:
                    self.sort_manager[value] = {}
            else:
                # Recreate existing entry layout
                for_iteration = list(self.sort_manager.items())
                for value, dict_of_entry in for_iteration:
                    if dict_of_entry:  # Only process if there are entries
                        for_iteration2 = list(dict_of_entry.items())
                        for entry_widget, ASC_DESC in for_iteration2:
                            handle_cbbx_and_entry(value, ASC_DESC=ASC_DESC)
               
        # Create the main combobox with all options
        all_values = list_of_field_name + list_of_table_name_without_bitable + display_in_cbbx_fields_from_other_tables
        id_values = [i for i in range (0, len(all_values))]        
        _initialize_create_dynamic_layout()        
                        
                                                
    def _create_display_layout(self, panel_id, frame_button, page_frame, update, table_name, frame_for_displaying_image=None, **kwargs):
        # === MAIN TOP FRAME (for buttons and settings) ===
        top_frame = ctk.CTkFrame(self.frame_main_content, fg_color="transparent")
        top_frame.pack(side="top", fill="both", padx=0, pady=0)

        first_row_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        first_row_frame.pack(side="top", fill="x", padx=5, pady=0)

        update_button = ctk.CTkButton(first_row_frame, text="Update", command=lambda :update(**kwargs), font=self.main.font_button)
        update_button.pack(side="left", padx=(0, 5))
        
        if table_name == "franchise" : 
            ctk.CTkButton(first_row_frame, text="To: Max" if kwargs.get("max_franchise", False)==False else "To: Avg",
                    command=lambda: toggle_max_avg(**kwargs), 
                    font=self.main.font_button).pack(side="right", padx=15)
            
            def toggle_max_avg(**kwargs):
                self.show_display_item("franchise", best=kwargs.get("best",False), max_franchise=False if kwargs.get("max_franchise", True) else True,
                                        change_poster_rating=kwargs.get("change_poster_rating",False),
                                        change_title_rating=kwargs.get("change_title_rating",False), click_callback=kwargs.get("click_callback",False))
                
 
        if table_name == "album" and frame_for_displaying_image:
            add_to_album_button = ctk.CTkButton(first_row_frame, text="Add to Album", font=self.main.font_button)
            route = Route(lambda pid, fb, pf: self.main.display_manager.show_display_item(pid, fb, pf, "artwork", add_to_album=True, id_album = kwargs.get("id_album", None)), f"/add_artwork", f"Add Artwork to Album")
            self.button_manager.create_classical_binding(add_to_album_button, panel_id, route)
            add_to_album_button.pack(side="left", padx=(0, 5))

        ctk.CTkLabel(first_row_frame, text="Nb column:", font=self.default_font).pack(side="left", padx=5)
        self.cols_entry = ctk.CTkEntry(first_row_frame, width=50, font=self.default_font)
        nb_column = "3" if self.is_img else "5"
        if table_name in ["anime", "franchise"]: nb_column = "1"
        if kwargs.get("change_title_rating") or kwargs.get("change_poster_rating") : nb_column = str(max(1, int(nb_column)-1))
        self.cols_entry.pack(side="left", padx=5)
        self.cols_entry.insert(0, nb_column)
        
        self.max_items_entry = ctk.CTkEntry(first_row_frame, width=70, font=self.default_font)
        max_items = "20" if self.is_img else "100"
        if max_items == "100" and (kwargs.get("change_title_rating") or kwargs.get("change_poster_rating")) : max_items = "32"
        self.max_items_entry.pack(side="left", padx=5)
        self.max_items_entry.insert(0, max_items)
        
        self.ui_manager.register_top_frame(top_frame)

        # === FILTER TOP FRAME (for WHERE conditions) ===
        filter_top_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        filter_top_frame.pack(side="top", fill="both", padx=0, pady=(5,0))

        filter_first_row_frame = ctk.CTkFrame(filter_top_frame, fg_color="transparent")
        filter_first_row_frame.pack(side="top", fill="x", padx=5, pady=0)
        
        ctk.CTkLabel(filter_first_row_frame, text="Filter by:", width=100, font=self.default_font, anchor="w").pack(side="left", padx=5)

        # === SORT TOP FRAME (for ORDER BY conditions) ===
        sort_top_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        sort_top_frame.pack(side="top", fill="both", padx=0, pady=(5,0))

        sort_first_row_frame = ctk.CTkFrame(sort_top_frame, fg_color="transparent")
        sort_first_row_frame.pack(side="top", fill="x", padx=5, pady=5)
        
        ctk.CTkLabel(sort_first_row_frame, text="Sort by:", width=100, font=self.default_font, anchor="w").pack(side="left", padx=5)

        return filter_top_frame, filter_first_row_frame, sort_top_frame, sort_first_row_frame


    def update_display(self, panel_id, frame_button, page_frame, table_name, query, scroll_frame, **kwargs):
        if not kwargs.get("no_cbbx", False):
            print("self.cbbx_manager", self.cbbx_manager) 
            print("self.entry_manager",  self.entry_manager)
            print("self.entry_bitable_manager",  self.entry_bitable_manager)
            print("self.sort_manager",  self.sort_manager)
        self.no_PG = False
        id_album = kwargs.get("id_album", None)
        print(id_album)
        
        if table_name == "artist": kwargs["change_artwork_rating"]=True
        if table_name == "album": kwargs["change_artwork_in_album"]=True
            
        if table_name in ["artist", "album"]: table_name2 = "artwork"
        else : table_name2 = table_name
                
        table = self.db_manager.get_table(table_name)
        artwork__album_table = self.db_manager.get_table("artwork__album")
        
        if not kwargs.get("first_display", False):
            for id_artwork, entry in self.rating_dict.items():
                rating = entry.get()
                if self.main.db_name == "artwork" : table.update({"rating": rating}, {f"id_{table_name}": int(id_artwork)})
                else : 
                    table = self.db_manager.get_table(f"{table_name}__press")
                    id_press = self.main.cursor.execute("SELECT id_press FROM press WHERE press.press = 'Personal'").fetchone()[0]
                    try :
                        table.update({"rating": rating}, {f"id_{table_name}": int(id_artwork), f"id_press": id_press})
                    except : table.insert({f"id_{table_name}": int(id_artwork), f"id_press": id_press, "rating": rating})
                    

            for id_table_name, button in self.deletion_dict.items():
                DB(self.db_manager.path, current_timestamp=self.main.current_timestamp).delete_value_from_field_everywhere(f"id_{table_name}", int(id_table_name))
                
            if id_album:
                for id_artwork, button in self.add_to_album_dict.items():
                    print("self.add_to_album_dict", self.add_to_album_dict)
                    artwork__album_table.insert({"id_album": id_album, f"id_artwork": int(id_artwork)})
                
            for id_artwork, entry in self.order_in_album_dict.items():
                order = entry.get()
                artwork__album_table.update({"order_index": order}, {"id_album": id_album, "id_artwork": int(id_artwork)})
            
            if id_album :
                for id_artwork in self.main.cursor.execute(f"""SELECT id_artwork FROM artwork__album WHERE id_album={id_album}""").fetchall():
                    id_artwork =  id_artwork[0]       
                    if id_artwork in self.is_front_dict.keys():
                        artwork__album_table.update({"is_front": 1}, {"id_album": id_album, "id_artwork": int(id_artwork)})
                    else:
                        artwork__album_table.update({"is_front": 0}, {"id_album": id_album, "id_artwork": int(id_artwork)})
                
            for id_artwork, button in self.deletion_from_album_dict.items():
                artwork__album_table.delete({"id_album": id_album, "id_artwork": int(id_artwork)})
            
        self.rating_dict.clear()
        self.deletion_dict.clear()
        self.add_to_album_dict.clear()
        self.order_in_album_dict.clear()
        self.is_front_dict.clear()
        self.deletion_from_album_dict.clear()
        
        if table_name == "album" :
            if id_album :
                for id_artwork in self.main.cursor.execute(f"""SELECT id_artwork FROM artwork__album WHERE id_album={id_album} AND is_front = 1""").fetchall():        
                    self.is_front_dict[id_artwork[0]] = ""
                
        # print("add_to_album_dict clearance", self.add_to_album_dict)

        self.ui_manager.clear_frame(scroll_frame)
        self.tk_manager.destroy_all_tooltips()

        if type(self.cols_entry)==int: nb_cols=self.cols_entry
        else : nb_cols = int(self.cols_entry.get())
        if type(self.max_items_entry)==int: max_items=self.max_items_entry
        else : max_items = int(self.max_items_entry.get())

        if not kwargs.get("no_cbbx", False):
            # print(query)
            # print("before", query)
            # Filter out empty dictionaries first

            # Filter out empty dictionaries (add this after the existing ones)
            non_empty_cbbx_manager = {k: v for k, v in self.cbbx_manager.items() if v}
            non_empty_entry_manager = {k: v for k, v in self.entry_manager.items() if v}
            non_empty_entry_bitable_manager = {k: v for k, v in self.entry_bitable_manager.items() if v}
            non_empty_sort_manager = {k: v for k, v in self.sort_manager.items() if v}
            
            true_params = []
            # print(cbbx_id)
    
            
            cbbx_id = {table_name_cbbx: [cbbx.get_id() for cbbx in cbbx_dict.keys()] for table_name_cbbx, cbbx_dict in non_empty_cbbx_manager.items()}
            cbbx_value = {table_name_cbbx: [cbbx.get() for cbbx in cbbx_dict.keys()] for table_name_cbbx, cbbx_dict in non_empty_cbbx_manager.items()}
            
            if not "UNION ALL" in query and self.main.utils.is_foreign_key(table_name, "id_PG") : 
                if "PG" in cbbx_id.keys():  # by default put id_PG as SFW (so that it is not cringe) list_of_table_name_without_bitable
                    if cbbx_id["PG"] == [None]: 
                        cbbx_id["PG"] = [2]
                        cbbx_value["PG"] = ['Classique']
                        non_empty_cbbx_manager["PG"] = {"PG_ccbx": ["AND", "="]}
                if "PG" not in cbbx_id.keys() and "PG" != table_name: 
                        cbbx_id["PG"] = [2]
                        cbbx_value["PG"] = ['Classique']
                        non_empty_cbbx_manager["PG"] = {"PG_ccbx": ["AND", "="]}
                        self.no_PG = True
        
        
            # Handle bitable field conditions (add this after handling entry conditions)
            for (i, (bitable_field_key, entry_dict)) in enumerate(non_empty_entry_bitable_manager.items(), 0):
                bitable_name, field_name = bitable_field_key.split(".", 1)
                
                # Add join for the bitable if not already added
                if not any(bitable_name in key for key in non_empty_cbbx_manager.keys()):
                    bitable_table_name = self.utils.get_bitable_name_from_foreign_table_name(table_name, bitable_name)
                    query = self.query_joiner.add_join_bitable_to_query(query, table_name, bitable_table_name)
                
                next_one = "AND"
                for (j, (widget, (and_or_condition, sup_eq_inf_condition))) in enumerate(entry_dict.items(), 0):
                    widget_value = widget.get()
                    
                    if not (widget_value == "" or widget_value is None):
                        # Handle AND/OR logic for bitable fields
                        if next_one == "OR": 
                            and_or_condition, next_one = "OR", "AND"
                        
                        # Determine begin/end conditions
                        if i == 0 and j == 0 and not non_empty_cbbx_manager and not non_empty_entry_manager:
                            begin_condition = True
                            if and_or_condition == "OR": 
                                and_or_condition, next_one = "AND", "OR"
                        else: 
                            begin_condition = False
                            
                        if (i == len(non_empty_entry_bitable_manager.keys())-1 and 
                            j == len(entry_dict.keys())-1):
                            end_condition = True
                        else: 
                            end_condition = False
                        
                        # Add condition to query
                        query = self.query_joiner.add_table_name_condition_to_query(
                            query, 
                            bitable_name, 
                            field=field_name, 
                            and_or_condition=and_or_condition, 
                            sup_eq_inf_condition=sup_eq_inf_condition, 
                            begin_condition=begin_condition, 
                            end_condition=end_condition
                        )
                        
                        # Add parameters
                        if sup_eq_inf_condition not in ["∃", "∅"]:
                            if j == 0:
                                true_params += 3 * [widget_value]  # Standard 3-parameter pattern
                            else:
                                true_params += [widget_value]

                        
            print("non_empty_cbbx_manager", non_empty_cbbx_manager) 
            print("non_empty_entry_manager", non_empty_entry_manager)
            print("non_empty_filter_entry_bitable_manager", non_empty_entry_bitable_manager)  
            print("non_empty_sort_manager", non_empty_sort_manager) 
            print("cbbx_id", cbbx_id)
            print("cbbx_value", cbbx_value)
            # print(query)
                    

            # print(non_empty_cbbx_manager.keys())
            # Handle combobox conditions (foreign keys and bitables)
            for (i, foreign_table_name) in enumerate(non_empty_cbbx_manager.keys(), 0):
                next_one = "AND"
                # Only add the JOIN once per foreign table, regardless of how many comboboxes
                if self.utils.is_foreign_key(table_name, f"id_{foreign_table_name}"):
                    query = self.query_joiner.add_join_foreign_table_to_query(query, table_name, foreign_table_name)
                elif table_name!=foreign_table_name: 
                    print(table_name, foreign_table_name, self.utils.get_bitable_name_from_foreign_table_name(table_name, foreign_table_name))
                    query = self.query_joiner.add_join_bitable_to_query(query, table_name, self.utils.get_bitable_name_from_foreign_table_name(table_name, foreign_table_name))
                    
                for (j, (cbbx, (and_or_condition, sup_eq_inf_condition))) in enumerate(non_empty_cbbx_manager[foreign_table_name].items()):
                    # print("enumerate", (j, (cbbx, (and_or_condition, sup_eq_inf_condition))))
                    # Add interrogation marks for each instance of the combobox
                    if next_one == "OR": 
                        and_or_condition, next_one = "OR", "AND"
                    
                    if i == 0 and j == 0:
                        begin_condition = True
                        if and_or_condition == "OR": 
                            and_or_condition, next_one = "AND", "OR"
                    else: 
                        begin_condition = False
                        
                    if i == len(non_empty_cbbx_manager.keys())-1 and j == len(non_empty_cbbx_manager[foreign_table_name].keys())-1: 
                        end_condition = True
                    else: 
                        end_condition = False
                    
                    if sup_eq_inf_condition in ["∃", "∅"]:
                        query = self.query_joiner.add_table_name_condition_to_query(query, foreign_table_name, and_or_condition=and_or_condition, 
                                                                                    begin_condition=begin_condition, end_condition=end_condition, sup_eq_inf_condition=sup_eq_inf_condition)
                    else:
                        # Standard condition
                        query = self.query_joiner.add_table_name_condition_to_query(query, foreign_table_name, and_or_condition=and_or_condition, 
                                                                                    begin_condition=begin_condition, end_condition=end_condition, sup_eq_inf_condition=sup_eq_inf_condition)
                                        # print("after", query)
                              
            
            # Handle parameters for combobox conditions
            for foreign_table_name in non_empty_cbbx_manager.keys():
                for (j, (cbbx, (and_or_condition, sup_eq_inf_condition))) in enumerate(non_empty_cbbx_manager[foreign_table_name].items(),0):
                    if sup_eq_inf_condition not in ["∃", "∅"]:
                        ids = cbbx_id[foreign_table_name]
                        simple_id = ids[j]
                        values = cbbx_value[foreign_table_name]
                        value = values[j]
                        
                        true_param = value if sup_eq_inf_condition != "=" else simple_id 
                        if j==0 : true_params += 3*[true_param]  # Standard 3-parameter pattern
                        else : true_params += [true_param]

            # Handle entry conditions (field filters)
            for (i, (field_name, entry_dict)) in enumerate(non_empty_entry_manager.items(),0):
                for (j, (widget, sup_eq_inf_condition)) in enumerate(entry_dict.items(),0):
                    if i == 0 and j == 0:
                        begin_condition = True
                    else: 
                        begin_condition = False
                    if i == len(non_empty_entry_manager.keys())-1 and j == len(entry_dict.keys())-1: 
                        end_condition = True
                    else: 
                        end_condition = False
                    
                    widget_value = widget.get()
                    if not (widget_value == "" or widget_value is None):
                        query = self.query_joiner.add_table_name_condition_to_query(query, table_name, field=field_name, and_or_condition="AND", sup_eq_inf_condition=sup_eq_inf_condition, 
                                                                                    begin_condition=begin_condition, end_condition=end_condition)
                        
                        # Only add parameter if it's not ∃ or ∅ condition
                        if sup_eq_inf_condition not in ["∃", "∅"]:
                            if j==0 : true_params += 3*[widget_value]  # Standard 3-parameter pattern
                            else : true_params += [widget_value]


            for (i, (field_name_or_table_name, entry_dict)) in enumerate(non_empty_sort_manager.items(),0):
                if not any(field_name_or_table_name in key for key in list(non_empty_cbbx_manager.keys()) + list(non_empty_entry_manager.keys()) + list(non_empty_entry_bitable_manager.keys())):
                    if self.utils.is_foreign_key(table_name, f"id_{field_name_or_table_name}"):
                        query = self.query_joiner.add_join_foreign_table_to_query(query, table_name, field_name_or_table_name)
                    elif self.utils.is_field(table_name, field_name_or_table_name) or self.utils.is_primary_key(table_name, field_name_or_table_name):
                        continue
                    elif "." in field_name_or_table_name:
                            bitable_name, field_name = field_name_or_table_name.split(".", 1)
                            if not any(bitable_name in key for key in non_empty_cbbx_manager.keys()):
                                bitable_table_name = self.utils.get_bitable_name_from_foreign_table_name(table_name, bitable_name)
                                query = self.query_joiner.add_join_bitable_to_query(query, table_name, bitable_table_name)
                    elif table_name!=field_name_or_table_name: 
                        query = self.query_joiner.add_join_bitable_to_query(query, table_name, self.utils.get_bitable_name_from_foreign_table_name(table_name, field_name_or_table_name))

            for (i, (field_name_or_table_name, entry_dict)) in enumerate(non_empty_sort_manager.items(),0): # can't be put in the previous loop since there is a "continue"
                for (j, (widget, ASC_DESC)) in enumerate(entry_dict.items(),0):                    
                    widget_value = widget.get()
                    if not (widget_value == "" or widget_value is None):
                        query = self.query_joiner.add_sorting_to_query(query, table_name, field_name_or_table_name, ASC_DESC)          
            
            
            
            tuple_params = tuple(true_params)
            # print(true_params)
            # print(len(true_params))        
                    
            query = f"{query} LIMIT {max_items};"  
            print(query, tuple_params)
            # print(self.main.db_name)   
        
            items = self.main.cursor.execute(query, tuple_params).fetchall()
            # print(items)
            if kwargs.get("best", False) and self.main.db_name != "artwork": 
                query = self._add_coefficiented_rating(table_name)
                id_and_coefficiented_rating = self.main.cursor.execute(query).fetchall()
                # print(query)
                
                item_dict = {row[0]: row for row in items}  # key: id_artwork
                coeff_dict = {row[0]: row for row in id_and_coefficiented_rating}  # key: id_anime
                
                combined_results = []
                for item_id, item_row in item_dict.items():
                    coeff_row = coeff_dict.get(item_id, (None, None))  # Default if not found
                    coeff_rating = coeff_row[1] if kwargs.get("max_franchise", True) else coeff_row[2]
                    combined_row = item_row + (coeff_rating,)
                    combined_results.append(combined_row)
                
                # Sort by personal_rating (index 6) DESC, then total_sum_2 (index 7) DESC
                # Handle None values by putting them at the end
                def sort_key(row):
                    personal_rating = row[3] if row[3] is not None else float('-inf')
                    total_sum_2 = row[-1] if row[-1] is not None else float('-inf')
                    return (-personal_rating, -total_sum_2)  # Negative for DESC order
                
                combined_results.sort(key=sort_key)
                items = combined_results
            
        
        else : 
            query = f"{query} LIMIT {max_items};"     
            # print(query)
            items = self.main.cursor.execute(query, ()).fetchall()
        # print(items)
        main_grid, extra_items, max_width = self._update_helper(panel_id, frame_button, page_frame, items, nb_cols, scroll_frame)
        # print("main_grid", main_grid)
        if self.is_img :
            self._display_image_grid(panel_id, frame_button, page_frame, main_grid, extra_items, max_width, nb_cols, scroll_frame, table_name2, **kwargs)
        else:
            self._display_text_grid(panel_id, frame_button, page_frame, main_grid, extra_items, nb_cols, scroll_frame, table_name, **kwargs)        
       
    def _add_coefficiented_rating(self, table_name, debug_id=None):
        # Core query that calculates the coefficented rating using percentile approach
        core_query = f"""
            SELECT
                {self.main.db_name}.id_{self.main.db_name},
                CASE
                    WHEN Total_Sum IS NULL THEN NULL
                    ELSE ROUND(Total_Sum, 1)
                END AS Total_Sum_2
            FROM
                {self.main.db_name}
                LEFT JOIN (
                    -- Calculate average of percentile coefficients for each item
                    SELECT
                        a.id_{self.main.db_name},
                        AVG(coeff.rating_coeff) AS Total_Sum
                    FROM
                        {self.main.db_name} a
                        LEFT JOIN (
                            -- Pure percentile approach - scale independent
                            SELECT
                                ap.id_{self.main.db_name},
                                p.press,
                                ap.rating,
                                avg_r.Mean_Rating as mean_rating,
                                -- Percentile within each press source (0 to 1)
                                PERCENT_RANK() OVER (PARTITION BY p.id_press ORDER BY ap.rating) as percentile,
                                -- Convert percentile to score: 0-100 scale
                                (PERCENT_RANK() OVER (PARTITION BY p.id_press ORDER BY ap.rating)) * 100 AS rating_coeff
                            FROM
                                {self.main.db_name}__press ap
                                INNER JOIN press p 
                                    ON ap.id_press = p.id_press
                                INNER JOIN (
                                    -- Calculate average rating for each press source (kept for reference)
                                    SELECT
                                        p2.id_press,
                                        p2.press,
                                        AVG(ap2.rating) AS Mean_Rating
                                    FROM
                                        {self.main.db_name}__press ap2
                                        INNER JOIN press p2 
                                            ON ap2.id_press = p2.id_press
                                    WHERE
                                        p2.press <> 'Personal'
                                    GROUP BY
                                        p2.id_press,
                                        p2.press
                                ) avg_r 
                                    ON p.id_press = avg_r.id_press
                            WHERE
                                p.press <> 'Personal'
                        ) AS coeff 
                            ON a.id_{self.main.db_name} = coeff.id_{self.main.db_name}
                    GROUP BY
                        a.id_{self.main.db_name}
                ) AS total_sum 
                    ON {self.main.db_name}.id_{self.main.db_name} = total_sum.id_{self.main.db_name}
        """
        
        # Debug version with detailed coefficient information
        debug_query = f"""
            SELECT
                {self.main.db_name}.id_{self.main.db_name},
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
                {self.main.db_name}
                LEFT JOIN (
                    SELECT
                        a.id_{self.main.db_name},
                        AVG(coeff.rating_coeff) AS Total_Sum
                    FROM
                        {self.main.db_name} a
                        LEFT JOIN (
                            -- Pure percentile approach - scale independent
                            SELECT
                                ap.id_{self.main.db_name},
                                p.press,
                                ap.rating,
                                avg_r.Mean_Rating as mean_rating,
                                -- Percentile within each press source (0 to 1)
                                PERCENT_RANK() OVER (PARTITION BY p.id_press ORDER BY ap.rating) as percentile,
                                -- Convert percentile to score: 0-100 scale
                                (PERCENT_RANK() OVER (PARTITION BY p.id_press ORDER BY ap.rating)) * 100 AS rating_coeff
                            FROM
                                {self.main.db_name}__press ap
                                INNER JOIN press p ON ap.id_press = p.id_press
                                INNER JOIN (
                                    -- Calculate average rating for each press source (kept for reference)
                                    SELECT
                                        p2.id_press,
                                        p2.press,
                                        AVG(ap2.rating) AS Mean_Rating
                                    FROM
                                        {self.main.db_name}__press ap2
                                        INNER JOIN press p2 ON ap2.id_press = p2.id_press
                                    WHERE
                                        p2.press <> 'Personal'
                                    GROUP BY
                                        p2.id_press,
                                        p2.press
                                ) avg_r ON p.id_press = avg_r.id_press
                            WHERE
                                p.press <> 'Personal'
                        ) AS coeff ON a.id_{self.main.db_name} = coeff.id_{self.main.db_name}
                    GROUP BY
                        a.id_{self.main.db_name}
                ) AS total_sum ON {self.main.db_name}.id_{self.main.db_name} = total_sum.id_{self.main.db_name}
                -- Add the detailed coefficient data for debugging
                LEFT JOIN (
                    SELECT
                        ap.id_{self.main.db_name},
                        p.press,
                        ap.rating,
                        avg_r.Mean_Rating as mean_rating,
                        PERCENT_RANK() OVER (PARTITION BY p.id_press ORDER BY ap.rating) as percentile,
                        (PERCENT_RANK() OVER (PARTITION BY p.id_press ORDER BY ap.rating)) * 100 AS rating_coeff
                    FROM
                        {self.main.db_name}__press ap
                        INNER JOIN press p ON ap.id_press = p.id_press
                        INNER JOIN (
                            SELECT
                                p2.id_press,
                                p2.press,
                                AVG(ap2.rating) AS Mean_Rating
                            FROM
                                {self.main.db_name}__press ap2
                                INNER JOIN press p2 ON ap2.id_press = p2.id_press
                            WHERE
                                p2.press <> 'Personal'
                            GROUP BY
                                p2.id_press,
                                p2.press
                        ) avg_r ON p.id_press = avg_r.id_press
                    WHERE p.press <> 'Personal'
                ) AS coeff ON {self.main.db_name}.id_{self.main.db_name} = coeff.id_{self.main.db_name}
            WHERE {self.main.db_name}.id_{self.main.db_name} = {debug_id}
            ORDER BY coeff.press
        """
        
        # Use debug query if debug_id is provided
        if debug_id is not None:
            return debug_query
        
        if table_name != "franchise":
            # Direct query with ordering
            query = f"{core_query} ORDER BY Total_Sum_2 DESC"
        else:
            # Franchise aggregation wrapper
            query = f"""
            SELECT
                franchise.id_franchise,
                ROUND(MAX({self.main.db_name}_ratings.Total_Sum_2), 1) AS Max_Total_Sum_2,
                ROUND(AVG({self.main.db_name}_ratings.Total_Sum_2), 1) AS Total_Sum_2
            FROM
                franchise
                INNER JOIN {self.main.db_name} 
                    ON franchise.id_franchise = {self.main.db_name}.id_franchise
                INNER JOIN (
                    {core_query}
                ) AS {self.main.db_name}_ratings 
                    ON {self.main.db_name}.id_{self.main.db_name} = {self.main.db_name}_ratings.id_{self.main.db_name}
            GROUP BY
                franchise.id_franchise
            ORDER BY
                Total_Sum_2 DESC
            """
        
        return query    
        
        
            
    def _update_helper(self, panel_id, frame_button, page_frame, result_from_query, nb_cols, scroll_frame):
        nb_rows, remainder = divmod(len(result_from_query), nb_cols)
        main_grid = [result_from_query[i:i+nb_cols] for i in range(0, nb_cols*nb_rows, nb_cols)]
        extra_items = result_from_query[nb_cols*nb_rows:]

        # Multiple passes to ensure geometry is calculated
        for _ in range(3):
            self.root.update_idletasks()
        
        zoom = self.main.scaling
        max_width = scroll_frame.winfo_width()/zoom
        return main_grid, extra_items, max_width

    def _display_image_grid(self, panel_id, frame_button, page_frame, main_grid, extra_image, max_width, nb_cols, scroll_frame, table_name, **kwargs):
        # print("nb_cols", nb_cols)
        def get_image_dimensions(file_path):
            if is_pic_format(file_path):
                with Image.open(file_path) as img:
                    return img.width, img.height
            elif is_video_format(file_path):
                cap = cv2.VideoCapture(file_path)
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                cap.release()
                return width, height
            else:
                print(f"Unsupported file format: {file_path}")
                return 0, 0
            
        def place_label_frame(row, file_path, width, height, ctk_img):
            if is_pic_format(file_path):
                label = ctk.CTkLabel(row, image=ctk_img, text="", width=ctk_img._size[0], height=ctk_img._size[1])
                label.pack(side="left", padx=3)
                return label
            
            elif is_video_format(file_path):
                # Create a frame to hold the video with correct dimensions
                video_frame = ctk.CTkFrame(row, width=width, height=int(height))
                video_frame.pack(side="left", padx=3)
                video_frame.pack_propagate(False)  # Maintain the frame size

                # Create a label to display the video
                label = ctk.CTkLabel(video_frame, text="")
                label.pack(fill="both", expand=True)
                return label
     
        def display_row(row_image, fixed_height=None):
            if fixed_height is None:
                fixed_height = 1000
                L_get_image_dimensions = []
                for image_data in row_image : 
                    # print(image_data)
                    file_path = os.path.join(parent_directory, image_data[1])
                    print(file_path)
                    L_get_image_dimensions.append(get_image_dimensions(file_path)[0] * (fixed_height / get_image_dimensions(file_path)[1]))
                total_width = sum(L_get_image_dimensions)
                # print("total_width", total_width)
                scale = (max_width - nb_cols * 10) / total_width
                fixed_height *= scale
                if fixed_height>1000: fixed_height=1000

            row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            row.pack(fill="x", padx=0, pady=3)

            for image_data in row_image:
                file_path = os.path.join(parent_directory, image_data[1])
                original_width, original_height = get_image_dimensions(file_path)
                ratio = fixed_height / original_height
                new_width = int(original_width * ratio)
                
                label = self.ui_manager.show_1_image(file_path, new_width, fixed_height, lambda ctk_img: place_label_frame(row, file_path, new_width, fixed_height, ctk_img))
            
                # Apply interaction handlers
                target_widget = label 
                self._apply_image_interaction(panel_id, frame_button, page_frame, list(image_data), target_widget, table_name, new_width, fixed_height, **kwargs)
                
            return int(fixed_height)

        row_height = None
        for row in main_grid:
            row_height = display_row(row)
            # print("row height", row_height)

        if extra_image:
            display_row(extra_image, fixed_height=row_height)

    def _display_text_grid(self, panel_id, frame_button, page_frame, main_grid, extra_items, nb_cols, scroll_frame, table_name, **kwargs):
        container = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        container.grid(row=0, column=0, sticky="nsew")
        scroll_frame.grid_rowconfigure(0, weight=1)
        scroll_frame.grid_columnconfigure(0, weight=1)

        for col in range(nb_cols):
            container.grid_columnconfigure(col, weight=1, uniform="col")

        def display_row(items, row_index):
            for col_index, item_data in enumerate(items):
                frame = ctk.CTkFrame(container, fg_color=("gray85", "gray15"), corner_radius=8)
                frame.grid(row=row_index, column=col_index, padx=5, pady=5, sticky="nsew")
                
                label = ctk.CTkLabel(frame, text=item_data[1], font=self.default_font, anchor="w")
                label.pack(fill="both", expand=True, padx=10)

                self._apply_text_interaction(panel_id, frame_button, page_frame, item_data, label, table_name, **kwargs)

        for row_index, row in enumerate(main_grid):
            display_row(row, row_index)

        if extra_items:
            display_row(extra_items, len(main_grid))
                   
    def _apply_image_interaction(self, panel_id, frame_button, page_frame, img_data, label, table_name, width, height, **kwargs):
        # 0 id
        # 1 display
        # 2 mouse over
        # 3 rating
        # 4 album.id_album
        # 5 album.order
        # 6 album.is_front
        
        id_display, display_elt, hover_elt, rating, id_album, album_order, album_is_front = img_data
                
        # list_of_arg = ["id_display", "display_elt", "hover_elt", "rating", "id_album", "album_order", "album_is_front"]
        # for index, arg in enumerate(list_of_arg) : locals()[arg] = img_data[index] if len(img_data)<0 
        
        if kwargs.get("change_artwork_rating", False):
            self.tk_manager.change_artwork_rating(rating, id_display, label, self.rating_dict, self.deletion_dict)
        if kwargs.get("click_callback", False):
            self.tk_manager.click_callback(panel_id, frame_button, page_frame, id_display, label, table_name, relative_path=hover_elt)
        if kwargs.get("mouse_over", False):
            self.tk_manager.mouse_over(hover_elt, label)
        if kwargs.get("standalone_and_front_album", False):
            self.tk_manager.standalone_and_front_album(panel_id, frame_button, page_frame, img_data, label, width, height, table_name, **kwargs)
        elif kwargs.get("add_to_album"):
            self.tk_manager.add_to_album(id_display, label, self.add_to_album_dict)
        elif kwargs.get("change_artwork_in_album"):
            self.tk_manager.change_artwork_in_album(album_order, album_is_front, id_display, label, self.order_in_album_dict, self.is_front_dict, self.deletion_from_album_dict)

    def _apply_text_interaction(self, panel_id, frame_button, page_frame, item_data, label, table_name, **kwargs):
        # 0 id
        # 1 display
        # 2 mouse over
        # 3 rating
        id_display, display_elt, hover_elt, rating = item_data[0:4]
        
        if kwargs.get("change_title_rating", False):
            self.tk_manager.change_title_rating(rating, id_display, label, self.rating_dict, item_data[-1], **kwargs)

        if kwargs.get("mouse_over", False) and hover_elt:
            self.tk_manager.mouse_over(hover_elt, label) 
            
        if kwargs.get("best", False):
            if kwargs.get("click_callback", False):
                self.tk_manager.click_callback(panel_id, frame_button, page_frame, id_display, label, table_name) # click on the table of the mouse over (especially for detecting error)
        else : 
            if kwargs.get("click_callback", False):
                self.tk_manager.click_callback(panel_id, frame_button, page_frame, id_display, label, table_name, mouse_over=hover_elt)

    def show_display_artwork(self, **kwargs):
        best=kwargs.get("best")
        query = """
        SELECT 
            artwork.id_artwork, 
            artwork.artwork, 
            artist.artist, 
            artwork.rating,
            album.id_album,
            NULL,
            NULL
        FROM artwork
        LEFT JOIN artwork__album ON artwork.id_artwork = artwork__album.id_artwork AND artwork__album.is_front = 1
        LEFT JOIN album ON artwork__album.id_album = album.id_album
        LEFT JOIN artist__artwork ON artwork.id_artwork = artist__artwork.id_artwork
        LEFT JOIN artist ON artist__artwork.id_artist = artist.id_artist
        WHERE artwork.artwork IS NOT NULL
        AND artwork.id_artwork != 1
        AND(
            -- Either standalone (not in any album)
            NOT EXISTS (
                SELECT 1 
                FROM artwork__album aw_check 
                WHERE aw_check.id_artwork = artwork.id_artwork
            )
            -- Or is the front of an album
            OR artwork__album.is_front = 1
        )
        GROUP BY artwork.id_artwork, artwork.artwork, artwork__album.is_front, album.id_album, album.album
        """

        if best : query += """
        ORDER BY artwork.rating DESC"""
        else : query += """
        ORDER BY artwork.id_artwork DESC"""
        if kwargs.get("add_to_album", None) is None : kwargs["standalone_and_front_album"]=True
        
        return query, kwargs
   
    def show_display_artist(self, panel_id, frame_button, page_frame, **kwargs):
        table_name = "artist" #Left join in order to take those without artwork
        query = """  
            SELECT artist.id_artist, artist.artist, i.artwork,
                NULL,
                NULL,
                NULL,
                NULL
            FROM artist
            LEFT JOIN (
                SELECT aw1.id_artist, i1.artwork, i1.id_artwork
                FROM artwork i1
                JOIN artist__artwork aw1 ON aw1.id_artwork = i1.id_artwork
                WHERE i1.rating = (
                    SELECT MAX(i2.rating)
                    FROM artwork i2
                    JOIN artist__artwork aw2 ON aw2.id_artwork = i2.id_artwork
                    WHERE aw2.id_artist = aw1.id_artist
                )
                AND i1.id_artwork = (
                    SELECT MIN(i3.id_artwork)
                    FROM artwork i3
                    JOIN artist__artwork aw3 ON aw3.id_artwork = i3.id_artwork
                    WHERE aw3.id_artist = aw1.id_artist
                    AND i3.rating = i1.rating
                )
            ) i ON artist.id_artist = i.id_artist
            ORDER BY artist.artist
        """
        self.show_display_item_from_query(panel_id, frame_button, page_frame, table_name, query, **kwargs)

    def show_display_helper(self, table_name, **kwargs):
        best=kwargs.get("best")
        if table_name in ["convention", "anime", "franchise"] : 
            query = getattr(self.button_manager, f"dropdown_{table_name}_query")(**kwargs)
            if best : query = query.split("ORDER BY")[0]
        else : 
            query = f"""
                    SELECT {table_name}.id_{table_name},
                    {table_name}.{table_name},
                    {f"{table_name}.poster" if table_name == self.main.db_name and table_name!="artwork" else "NULL"},
                    {f"{table_name}__press.rating" if best else "NULL"},
                    NULL,
                    NULL,
                    NULL
                    FROM {table_name}"""
        if best and table_name!="franchise": query += f"""
                JOIN {table_name}__press ON {table_name}__press.id_{table_name} = {table_name}.id_{table_name}
                JOIN press ON {table_name}__press.id_press = press.id_press
                WHERE press = 'Personal'
                ORDER BY {table_name}__press.rating DESC, {table_name}.id_{table_name} DESC"""
        elif best and table_name=="franchise" : query += f"""
                JOIN anime ON anime.id_franchise = franchise.id_franchise
                JOIN anime__press ON anime__press.id_anime = anime.id_anime
                JOIN press ON anime__press.id_press = press.id_press
                WHERE press = 'Personal'
                {f"GROUP BY franchise.id_franchise" if best else ""}
                ORDER BY anime__press.rating DESC, anime.id_anime DESC"""
                
                
        # In case i want to comeback to rate by volume season though : 
        # If it's about preserving and recalling your feelings, then single overall ratings make much more sense.
        # When you're deciding whether to rewatch something years later, you're not thinking "was season 3 specifically good?"
        # - you're thinking "did I enjoy this show?" or "would I want to experience this again?" Your overall emotional takeaway from the entire series is what matters for that decision.
        # The mixed-quality problem you mentioned (great arc + terrible arc) actually resolves itself when you think about it this way. 
        # If a show had some rough patches but left you with positive feelings overall, that's a meaningful data point. 
        # If those bad parts really soured the whole experience, that's equally valid information for your future self.
        # Your gut reaction when you finish something - that immediate "wow, I loved that" or "eh, glad it's over" feeling - is probably the most useful thing to capture. 
        # It's what you'll want to remember when browsing your list later.        
        
        # best=kwargs.get("best")
        # if table_name in ["convention", "anime", "franchise"] : 
        #     query = getattr(self.button_manager, f"dropdown_{table_name}_query")(**kwargs)
        #     if best : query = query.split("ORDER BY")[0]
        # else : 
        #     if table_name in ["comic", "manga", "novel", "tv_series"]:
        #         # Determine the correct field name based on table
        #         from_field = "from_season" if table_name == "tv_series" else "from_volume"

        #         # Handle personal rating logic
        #         if kwargs.get('max_volume_season', True):
        #             # Take the best personal rating, or just the rating if from_field/to_included are NULL
        #             personal_rating_select = f"""
        #             CASE 
        #                 WHEN personal_ratings.{from_field} IS NULL OR personal_ratings.to_included IS NULL 
        #                 THEN personal_ratings.rating
        #                 ELSE MAX(personal_ratings.rating)
        #             END
        #             """
        #         else:
        #             # Calculate weighted average, or just the rating if from_field/to_included are NULL
        #             personal_rating_select = f"""
        #             CASE 
        #                 WHEN personal_ratings.{from_field} IS NULL OR personal_ratings.to_included IS NULL 
        #                 THEN personal_ratings.rating
        #                 ELSE SUM(personal_ratings.rating * 
        #                     (personal_ratings.to_included - personal_ratings.{from_field} + 1)) / 
        #                     MAX(personal_ratings.to_included)
        #             END
        #             """

        #         query = f"""
        #         SELECT {table_name}.id_{table_name},
        #             {table_name}.{table_name},
        #             {f"{table_name}.poster" if table_name == self.main.db_name and table_name != "artwork" else "NULL"},
        #             {f"press_ratings.rating" if best else "NULL"},
        #             {personal_rating_select} as personal_rating,
        #             NULL,
        #             NULL
        #         FROM {table_name}
        #         LEFT JOIN (
        #             SELECT {table_name}__press.id_{table_name}, 
        #                 {table_name}__press.rating,
        #                 {table_name}__press.{from_field},
        #                 {table_name}__press.to_included
        #             FROM {table_name}__press 
        #             JOIN press ON {table_name}__press.id_press = press.id_press 
        #             WHERE press.press = 'personal'
        #         ) personal_ratings ON {table_name}.id_{table_name} = personal_ratings.id_{table_name}
        #         {f'''LEFT JOIN (
        #             SELECT {table_name}__press.id_{table_name}, 
        #                 {table_name}__press.rating
        #             FROM {table_name}__press 
        #             JOIN press ON {table_name}__press.id_press = press.id_press 
        #             WHERE press.press != 'personal'
        #         ) press_ratings ON {table_name}.id_{table_name} = press_ratings.id_{table_name}''' if best else ""}
        #         """
        #     else : 
        #         query = f"""
        #                 SELECT {table_name}.id_{table_name},
        #                 {table_name}.{table_name},
        #                 {f"{table_name}.poster" if table_name == self.main.db_name and table_name!="artwork" else "NULL"},
        #                 {f"{table_name}__press.rating" if best else "NULL"},
        #                 NULL,
        #                 NULL,
        #                 NULL
        #                 FROM {table_name}"""
        # if best and table_name!="franchise": 
        #     query += f"""
        #         JOIN {table_name}__press ON {table_name}__press.id_{table_name} = {table_name}.id_{table_name}
        #         JOIN press ON {table_name}__press.id_press = press.id_press
        #         WHERE press = 'Personal'"""
        #     if table_name in ["comic", "manga", "novel", "tv_series"] : 
        #         query += f""",
        #         GROUP BY {table_name}.id_{table_name}, {table_name}.{table_name}"""
        #     query += f"""ORDER BY {table_name}__press.rating DESC, {table_name}.id_{table_name} DESC"""
        # elif best and table_name=="franchise" : 
        #     query += f"""
        #         JOIN anime ON anime.id_franchise = franchise.id_franchise
        #         JOIN anime__press ON anime__press.id_anime = anime.id_anime
        #         JOIN press ON anime__press.id_press = press.id_press
        #         WHERE press = 'Personal"""
        #     query += f""",
        #         GROUP BY franchise.id_franchise""" if best else ""
        #     query += f"""ORDER BY anime__press.rating DESC, anime.id_anime DESC"""
                
        return query  
        

    # Error / To complete
    def show_media_without_path(self, panel_id, frame_button, page_frame, **kwargs):
        table_name = self.main.db_name
        if table_name in ["convention", "anime", "franchise"] : 
            query = getattr(self.button_manager, f"dropdown_{table_name}_query")(**kwargs).split("ORDER")[0]
        else : 
            query = f"""
                SELECT {table_name}.id_{table_name}, {table_name}.{table_name if table_name != "artwork" else "id_artwork"}, NULL, NULL, NULL, NULL, NULL
                FROM {table_name}"""
        
        if table_name == "artwork" : 
            query += f"""
                    WHERE ({table_name}.artwork IS NULL
                    OR {table_name}.artwork = '')
                    AND {table_name}.id_{table_name} != 1
                    ORDER BY {table_name}.id_{table_name}
                """ 
        else :      
            query += f"""
                    WHERE ({table_name}.poster IS NULL
                    OR {table_name}.poster = '')
                    AND {table_name}.id_{table_name} != 1
                    ORDER BY {table_name}.id_{table_name}
                """ 
        self.show_display_item_from_query(panel_id, frame_button, page_frame, table_name, query, is_img=False, **kwargs)

    def to_buy_again(self, panel_id, frame_button, page_frame, **kwargs):
        table_name = "artwork"
        query = """
            SELECT artwork.id_artwork, artist.artist, artwork.artwork, NULL, NULL, NULL, NULL
            FROM artwork
            JOIN artist__artwork ON artist__artwork.id_artwork = artwork.id_artwork
            JOIN artist ON artist__artwork.id_artist = artist.id_artist
            WHERE artwork.artwork IS NOT NULL
            AND artwork.id_artwork != 1
            AND artwork.to_buy_again = 1
            ORDER BY artwork.id_artwork
            """ 
        self.show_display_item_from_query(panel_id, frame_button, page_frame, table_name, query, **kwargs)


    def subquery_media_to_complete (self):
        table_name = self.main.db_name
        if table_name in ["convention", "anime", "franchise"] : 
            query = getattr(self.button_manager, f"dropdown_{table_name}_query")(hover_elt=f"'{table_name}.to_complete wrong' as empty_field").split("ORDER")[0]
        else : 
            query = f"""
                SELECT {table_name}.id_{table_name}, {table_name}.{table_name}, '{table_name}.to_complete wrong' as empty_field, NULL, NULL, NULL, NULL
                FROM {table_name}"""
        query += f"""
            WHERE {table_name}.to_complete = 1
            AND {table_name}.id_{table_name} != 1
            """ 
        return query
        
    def subquery_media_without_rating(self, personal_rating=True):
        table_name = self.main.db_name
        if table_name in ["convention", "anime", "franchise"] : 
            query = getattr(self.button_manager, f"dropdown_{table_name}_query")(hover_elt=f"'{table_name}.rating_field wrong' as empty_field").split("ORDER")[0]
        else : 
            rating_field = 'personal_rating' if personal_rating else 'other_rating'
            query = f"""
                SELECT {table_name}.id_{table_name}, {table_name}.{table_name}, '{table_name}.{rating_field} wrong' as empty_field, NULL, NULL, NULL, NULL
                FROM {table_name}"""
        query += f"""
                WHERE NOT EXISTS (
                    SELECT 1 
                    FROM {table_name}__press 
                    JOIN press ON {table_name}__press.id_press = press.id_press
                    WHERE {table_name}__press.id_{table_name} = {table_name}.id_{table_name}
                    AND press.press {'=' if personal_rating else '!='} 'Personal'
                    AND {table_name}__press.rating IS NOT NULL 
                    AND {table_name}__press.rating != ''
                )
                AND {table_name}.id_{table_name} !=1
            """ 
        return query

    def show_media_with_empty_field(self, **kwargs):
        print(self.main.field_positions)
        table_name = self.main.db_name
        
        queries = []
        for i, (table, fields_dict) in enumerate(self.main.field_positions.items()):
            if not self.main.utils.is_bitable(table):
                for field in fields_dict.keys():
                    if (table, field) not in [(table_name, "description"), (table_name, "next_volume_to_buy"), (table_name, "next_chapter_to_read"),
                                              (table_name, "season_or_film_number"), (table_name, "season_or_film_name"), (table_name, "poster"), (table_name, "youtube_link")]:
                        if table in ["convention", "anime", "franchise"] : 
                            query = getattr(self.button_manager, f"dropdown_{table}_query")(hover_elt=f"'{table}.{field} wrong' as empty_field").split("ORDER")
                            query = query[0]
                        else:
                            query = f"""
                                SELECT {table}.id_{table}, {table}.{table}, '{table}.{field} wrong' as empty_field, NULL, NULL, NULL, NULL
                                FROM {table}"""
                        if self.main.utils.is_field(table, field) and not self.main.utils.is_boolean_field(table, field):
                            query += f"""
                            WHERE {table}.{field} is NULL OR {table}.{field}=0
                            AND {table}.id_{table} !=1 """
                            queries.append(query) 
                        if self.main.utils.is_foreign_key(table, field):
                            query += f"""
                            WHERE {table}.{field} = 1
                            AND {table}.id_{table} !=1 """
                            queries.append(query) 
            else :
                list_of_foreign_table_name = table.split("__")
                main_table = list_of_foreign_table_name[0]
                for field in fields_dict.keys():
                    # (f"{table_name}__experienced_date", "from_volume"), (f"{table_name}__experienced_date", "from_season"),
                    #                           (f"{table_name}__experienced_date", "to_included"),
                    if (table, field) not in [(f"{table_name}__press", "from_season"), (f"{table_name}__press", "from_volume"), (f"{table_name}__press", "to_included"),
                                            (f"{table_name}__curator", "time"), (f"{table_name}__curator", "importance"), (f"{table_name}__publisher", "id_publisher")]:
                        if main_table in ["convention", "anime", "franchise"] : 
                            query = getattr(self.button_manager, f"dropdown_{main_table}_query")(hover_elt=f"'{main_table}.{field} wrong' as empty_field").split("ORDER")
                            query = query[0]
                        else:
                            query = f"""
                                SELECT {main_table}.id_{main_table}, {main_table}.{main_table}, '{main_table}.{field} wrong' as empty_field, NULL, NULL, NULL, NULL
                                FROM {main_table}"""
                        query = self.main.query_joiner.add_join_bitable_to_query(query, main_table, table)
                        if self.main.utils.is_field(table, field) and not self.main.utils.is_boolean_field(table, field):
                            query += f"""
                            WHERE {table}.{field} is NULL OR {table}.{field}=0
                            AND {main_table}.id_{main_table} !=1 """
                            queries.append(query) 
                        if self.main.utils.is_foreign_key(table, field):
                            query += f"""
                            WHERE {table}.{field} = 1
                            AND {main_table}.id_{main_table} !=1 """
                            queries.append(query) 
        queries = queries[int(len(queries)/7):int(len(queries)/7)+1]
        if table_name == "artwork":
            to_add = f"""
                                    SELECT {table_name}.id_{table_name}, {table_name}.{table_name}, '{table_name}.{table_name} wrong' as empty_field, NULL, NULL, NULL, NULL
                                    FROM {table_name}""" 
            to_add += f"""
                                WHERE {table_name}.{table_name} is NULL OR {table_name}.{table_name}=0
                                AND {table_name}.id_{table_name} !=1 """
            if to_add not in queries: queries.append(to_add)
                                        
        for query in queries: print(query)
        final_query = "\nUNION ALL\n".join(queries)
        return final_query
     
    def show_media_with_empty_bitable(self, **kwargs):
        table_name = self.main.db_name
        queries = []
        for i, (table, fields_dict) in enumerate(self.main.field_positions.items()):
            if self.main.utils.is_bitable(table):
                list_of_foreign_table_name = table.split("__")
                main_table = list_of_foreign_table_name[0]
                if table not in [f"{table_name}__publisher", f"{table_name}__studio", f"{table_name}__image", f"{table_name}__curator", f"{table_name}__employee__job", f"{table_name}__experienced_date",
                                 "artist__convention", "artwork__album", "artwork__to_draw", "artwork__technique", "artwork__tag", "artwork__aesthetic", "artwork__ambiance", "artwork__fanart", "artwork__subject", "artwork__scene"]:
                    if main_table in ["convention", "anime", "franchise"] : 
                        query = getattr(self.button_manager, f"dropdown_{main_table}_query")(hover_elt=f"'{main_table}.{table} wrong' as empty_field").split("ORDER")
                        query = query[0]
                    else:
                        query = f"""
                            SELECT {main_table}.id_{main_table}, {main_table}.{main_table}, '{main_table}.{table} wrong' as empty_field, NULL, NULL, NULL, NULL
                            FROM {main_table}"""
                    query += f"""
                            WHERE NOT EXISTS (
                                SELECT 1 
                                FROM {table}
                                WHERE {table}.id_{main_table} = {main_table}.id_{main_table}
                            )
                        """ 
                    queries.append(query) 
   
        final_query = "\nUNION ALL\n".join(queries)
        return final_query

    def show_media_with_empty_field_bitable(self, panel_id, frame_button, page_frame, query=False, **kwargs):
        table_name = self.main.db_name
        queries = []                    
        # print("show_media_with_empty_field")
        # print(self.show_media_with_empty_field())
        queries.append(self.show_media_with_empty_field())                    
        # print("show_media_with_empty_bitable")
        # print(self.show_media_with_empty_bitable())
        queries.append(self.show_media_with_empty_bitable())
        if table_name != "artwork":
            queries.append(self.subquery_media_without_rating(personal_rating=True))
            queries.append(self.subquery_media_without_rating(personal_rating=False))                
            queries.append(self.subquery_media_to_complete())
        final_query = "\nUNION ALL\n".join(queries)
        if query : return final_query
        else : 
            final_query += f"""
            ORDER BY empty_field ASC"""
            self.show_display_item_from_query(panel_id, frame_button, page_frame, table_name, final_query, **kwargs)
           
           
    def same_poster_for_different_site(self):
        table_name = self.main.db_name
        front_image = "artwork" if table_name == "artwork" else "poster"
        print("front imag", front_image)
        query = f"""
            SELECT 
                MIN(t.id_{table_name}),
                GROUP_CONCAT(t.id_{table_name} ORDER BY t.id_{table_name}) AS id_list,
                'same_poster_for_different_site' as empty_field,
                NULL,
                NULL,
                NULL,
                NULL
            FROM 
                {table_name} as t
            WHERE 
                t.{front_image} IS NOT NULL 
                AND t.{front_image} != ''
            GROUP BY 
                t.{front_image}
            HAVING 
                COUNT(t.id_{table_name}) >= 2
            """ 
        return query
    
    def same_url_for_different_site(self):
        query = """
            SELECT 
                a.id_artist,
                as1.url,
                'artist. same_url_for_different_site wrong' as empty_field,
                NULL, 
                NULL,
                NULL,
                NULL
            FROM 
                artist__site as1
            JOIN 
                artist a ON as1.id_artist = a.id_artist
            JOIN 
                site s ON as1.id_site = s.id_site
            WHERE 
                as1.url IS NOT NULL
            GROUP BY 
                a.id_artist, as1.url
            HAVING 
                COUNT(DISTINCT as1.id_site) >= 2
            """ 
        return query

    def show_artwork_without_rating_to_draw(self, **kwargs):
        query = """
            SELECT artwork.id_artwork, artist.artist, 'artwork_without_rating_to_draw', NULL, NULL, NULL, NULL
            FROM artwork
            JOIN artist__artwork ON artist__artwork.id_artwork = artwork.id_artwork
            JOIN artist ON artist__artwork.id_artist = artist.id_artist
            JOIN artwork__to_draw ON artwork__to_draw.id_artwork = artwork.id_artwork
            JOIN to_draw ON artwork__to_draw.id_to_draw = to_draw.id_to_draw
            WHERE (artwork.rating_to_draw IS NULL
                OR artwork.rating_to_draw = "")
                AND to_draw.to_draw != "No"
            """ 
        return query

    def show_bad_association_url_to_site(self, **kwargs):        
        normalization_case = """
        LOWER(REPLACE(
            CASE
                WHEN s.site LIKE '% %' AND
                SUBSTR(s.site, LENGTH(s.site) - LENGTH(LTRIM(SUBSTR(s.site, INSTR(s.site, ' ') + 1), '0123456789')) + 1) =
                LTRIM(SUBSTR(s.site, INSTR(s.site, ' ') + 1), '0123456789') AND
                LENGTH(LTRIM(SUBSTR(s.site, INSTR(s.site, ' ') + 1), '0123456789')) = 0
                THEN SUBSTR(s.site, 1, INSTR(s.site, ' ') - 1)
                ELSE s.site
            END, ' ', ''
        ))"""

        query = f"""
        SELECT
            a.id_artist,
            s.site,
            'artist. bad_association_url_to_site wrong' as empty_field,
            NULL, NULL, NULL, NULL
        FROM artist__site ars
        JOIN artist a ON ars.id_artist = a.id_artist
        JOIN site s ON ars.id_site = s.id_site
        WHERE s.site NOT LIKE 'Site Perso%'
        AND NOT (
            -- Direct pattern matches
            LOWER(ars.url) LIKE '%' || {normalization_case} || '%'
            -- Special mappings
            OR ({normalization_case} = 'x' AND LOWER(ars.url) LIKE '%twitter%')
            OR ({normalization_case} = 'tumblr' AND LOWER(ars.url) LIKE '%t.me%')
            OR ({normalization_case} = 'bluesky' AND LOWER(ars.url) LIKE '%bsky%')
            OR ({normalization_case} = 'pixivfanbox' AND LOWER(ars.url) LIKE '%fanbox%')
            OR ({normalization_case} = 'tiktok' AND LOWER(ars.url) LIKE '%tiktok%')
        )
        """
        return query

    def show_artwork_mutiple_error(self, panel_id, frame_button, page_frame, **kwargs):
        table_name = "artwork"
        queries = []
        queries.append(self.show_bad_association_url_to_site())
        queries.append(self.show_artwork_without_rating_to_draw())
        queries.append(self.same_url_for_different_site())
        queries.append(self.same_poster_for_different_site())
        queries.append(self.show_media_with_empty_field_bitable(query=True))
        
        final_query = "\nUNION ALL\n".join(queries)
        final_query += f"""
            ORDER BY empty_field ASC"""
            
        self.show_display_item_from_query(panel_id, frame_button, page_frame, table_name, final_query, is_img=False, **kwargs)
        


    def query_experience_buy(self, panel_id, frame_button, page_frame, subquery_type="experience_in_progress"):
        """Display a single subquery type with cycling button"""
        table_name = self.main.db_name
        
        # Get ONLY the single query based on subquery_type (not combined)
        if subquery_type == "experience_in_progress":
            single_query = self.subquery_experience_in_progress()
        elif subquery_type == "to_reexperience":
            single_query = self.subquery_to_reexperience()
        elif subquery_type == "to_read_buy":
            single_query = self.subquery_to_read_buy()
        else:
            # Default fallback
            single_query = self.subquery_experience_in_progress()
            subquery_type = "experience_in_progress"
        
        # Show the display with ONLY the single subquery (not combined)
        self.show_display_item_from_query(panel_id, frame_button, page_frame, table_name, single_query, current_subquery=subquery_type)

    def subquery_to_read_buy(self, **kwargs):
        table_name = self.main.db_name
        if table_name == "anime" : 
            query = getattr(self.button_manager, f"dropdown_{table_name}_query")(hover_elt=f"""CASE 
                        WHEN {table_name}.next_chapter_to_read != "" AND {table_name}.next_chapter_to_read IS NOT NULL 
                        THEN 'the next chapter: ' || {table_name}.next_chapter_to_read
                        WHEN {table_name}.next_volume_to_buy != "" AND {table_name}.next_volume_to_buy IS NOT NULL 
                        THEN 'the next volume: ' || {table_name}.next_volume_to_buy
                    END as next_item_info""").split("ORDER")[0]
        else : 
            query = f"""
                SELECT {table_name}.id_{table_name}, 
                    {table_name}.{table_name}, 
                    CASE 
                        WHEN {table_name}.next_chapter_to_read != "" AND {table_name}.next_chapter_to_read IS NOT NULL 
                        THEN 'the next chapter: ' || {table_name}.next_chapter_to_read
                        WHEN {table_name}.next_volume_to_buy != "" AND {table_name}.next_volume_to_buy IS NOT NULL 
                        THEN 'the next volume: ' || {table_name}.next_volume_to_buy
                    END as next_item_info,
                    NULL, NULL, NULL, NULL
                FROM {table_name}"""
        query += f"""
            WHERE ({table_name}.next_volume_to_buy != "" AND {table_name}.next_volume_to_buy IS NOT NULL)
            OR ({table_name}.next_chapter_to_read != "" AND {table_name}.next_chapter_to_read IS NOT NULL)
            """ 
        return query
        
    def subquery_experience_in_progress(self, **kwargs):
        table_name = self.main.db_name
        
        if table_name == "anime":
            # Special case for anime: get both anime and franchise records
            anime_query = getattr(self.button_manager, f"dropdown_{table_name}_query")(hover_elt=f"'anime experience in progress'").split("ORDER")[0]
            anime_query += " WHERE anime.experience_in_progress = 1"
            
            franchise_query = getattr(self.button_manager, f"dropdown_franchise_query")(hover_elt=f"'franchise experience in progress'").split("ORDER")[0]
            franchise_query += " WHERE franchise.experience_in_progress = 1"
            
            query = f"{anime_query} UNION ALL {franchise_query}"
            
        else:
            query = f"""
                SELECT {table_name}.id_{table_name}, 
                    {table_name}.{table_name}, 
                    'experience in progress',
                    NULL, NULL, NULL, NULL
                FROM {table_name}
                WHERE {table_name}.experience_in_progress = 1"""
        
        return query
        
    def subquery_to_reexperience(self, **kwargs):
        table_name = self.main.db_name
        if table_name == "anime":
            query = getattr(self.button_manager, f"dropdown_franchise_query")(hover_elt=f"'franchsie to reexperience'").split("ORDER")[0]
        else : 
            query = f"""
                SELECT {table_name}.id_{table_name}, 
                    {table_name}.{table_name}, 
                    'to reexperience',
                    NULL, NULL, NULL, NULL
                FROM {table_name}"""
        query += f"""
            WHERE {table_name + ".to_reexperience = 1" if table_name not in ["anime"] else "franchise.to_reexperience = 1" }
            """ 
        return query

    # Keep the original method if needed for combined results    
    def query_experience_buy(self, panel_id, frame_button, page_frame, subquery_type="experience_in_progress"):
        """Display a single subquery type with cycling button"""
        table_name = self.main.db_name
        
        # Get ONLY the single query based on subquery_type (not combined)
        if subquery_type == "experience_in_progress":
            single_query = self.subquery_experience_in_progress()
        elif subquery_type == "to_reexperience":
            single_query = self.subquery_to_reexperience()
        elif subquery_type == "to_read_buy":
            single_query = self.subquery_to_read_buy()
        else:
            # Default fallback
            single_query = self.subquery_experience_in_progress()
            subquery_type = "experience_in_progress"
        
        # Show the display with ONLY the single subquery (not combined)
        # Make sure to pass all necessary parameters
        self.show_display_item_from_query(panel_id, frame_button, page_frame, 
            table_name, 
            single_query, 
            current_subquery=subquery_type,
            mouse_over=True,
            click_callback=True,
            update_now=True
        )


    # Program
    def opening_artist_url(self, panel_id, frame_button, page_frame):
        self.quit_requested = False
        def quit_callback():
            self.quit_requested = True 
            
        # Exclure les artistes qui ont au moins un site download_from
        query = """
            SELECT artist.id_artist, artist__site.url, artist__site.importance
            FROM artist__site
            JOIN artist ON artist__site.id_artist = artist.id_artist
            WHERE artist.id_artist != 1
            AND artist.id_artist NOT IN (
                SELECT DISTINCT id_artist
                FROM artist__site
                WHERE artist__site.download_from = True
            )
            ORDER BY artist.id_artist, artist__site.importance ASC;
        """
                
        artist_urls_raw = self.main.cursor.execute(query).fetchall()
        
        # Regrouper les urls par artiste
        artist_urls = {}
        for row in artist_urls_raw:
            if row[0] not in artist_urls:
                artist_urls[row[0]] = []
            artist_urls[row[0]].append(row[1])
        
        # Créer une fenêtre pour chaque artiste
        for artist_id, urls in artist_urls.items():
            # if int(artist_id) < 93: continue
            if self.quit_requested:
                break 

            for url in url:
                webbrowser.open(url.strip())
            self.tk_manager.click_callback(panel_id, frame_button, page_frame, artist_id, None, "artist", relative_path=None, wait_window=True)
            # print(artist_id)
        
    def delete_unreferenced_files(self):
        # --- Fonction pour lister les fichiers du répertoire ---
        def list_files(directory):
            files = []
            for root, _, filenames in os.walk(directory):  # Parcourt récursivement les fichiers
                for filename in filenames:
                    files.append(os.path.abspath(os.path.join(root, filename)))
            return files

        files = list_files(os.path.join(parent_directory, "Image", "Convention"))
        query = "SELECT 1 FROM artwork WHERE artwork = ?"
        for file in files:
            # Vérifie si le chemin existe dans la base de données
            self.main.cursor.execute(query, 13*(os.path.relpath(file, parent_directory),))
            result = self.main.cursor.fetchone()
            if not result:  # Si le fichier n'est pas trouvé dans la base
                dialog = self.ui_manager.show_popup_message(
                        message=f"Are you sur you want to delete this image: ",
                        title="No value",
                        icon="question",
                        option_1="Yes",
                        option_2="No",
                        # option_3="Yes All",
                        fg_color="grey",
                        button_width=150,
                        button_height=70,
                        image_path=f"{file}",
                    )
                user_response = dialog.get()
                
                if user_response == "Yes":
                    try:
                        send2trash(file)  # Supprime le fichier
                        self.main.history_of_deleted_files.add_entry(file)  # Enregistre le chemin dans le fichier d'historique
                        print(f"Fichier supprimé : {file}")
                    except Exception as e:
                        print(f"Erreur lors de la suppression de {file} : {e}")
                # elif user_response == "Yes All":
                #     skip_empty_confirmation = True
                #     pass
                else:
                    raise ValidationCancelled("User cancelled the operation")

                
        print(f"Nettoyage terminé. Consultez '{self.main.history_of_deleted_files_path}' pour l'historique des fichiers supprimés.")

    def include_files_into_DB(self):
        directory = os.path.join(parent_directory, "Image")
        try : 
            for sub_part in ["jdownload - deviantart"] : # ["selenium - threads", "jdownload - x", "jdownload - tumblr", "jdownload - pixiv", "jdownload - instagram", "jdownload - deviantart"]: #"selenium - site_perso", "selenium - artstation",
                subdirectory = os.path.join(directory, sub_part)
                for filename in os.listdir(subdirectory): 
                    print("include the file :", filename)
                    filename_without_id_artist = filename.split("id_artist_")[1]
                    id_artist, timecode_or_url, date, index, site_for_filename = filename_without_id_artist.split("_---_")
                    file_path = os.path.join(subdirectory, filename)
                    relative_path = os.path.relpath(file_path, parent_directory)
                    url = self.main.file_url_db.get_url_by_filename(filename)
                    if not self.main.cursor.execute( "SELECT * FROM artwork WHERE artwork = ?", (relative_path,)).fetchone():
                        data  = {"artwork": {"artwork":relative_path, "url": url}, "artist__artwork": {"id_artist": [int(id_artist)]}}
                        self.add_edit_manager.validate_data(data, "artwork", include_files=True)
                        self.add_edit_manager.save_data("artwork", data, edit=False, include_files=True)
                    # else : print("already included")
                    
                self.ui_manager.show_popup_message(
                    message=f"Files included successfully!",
                    title="Success",
                    icon="check",
                    fg_color="green",
                    delay=1500
                )
            
        except Exception as e: 
            self.ui_manager.show_popup_message(
                message=f"Error: {e}",
                title="Error",
                icon="cancel",
                fg_color="brown",
                delay=1500  
            )
                  

        
class UIManager:
    def __init__(self, main):
        self.main = main
        
        self.main.enter_increment = 1  # Start in fullscreen mode (state 1)
        initial_geometry = "1000x600"
        self.main.root.geometry(initial_geometry)
        if bool(self.main.root.attributes("-fullscreen")): pass
        else: self.main.root.attributes("-fullscreen", True)
        
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        ctk.set_widget_scaling(self.main.scaling)
        self.main.font_title = ("Helvetica", 50)
        self.main.font_menu = ("Helvetica", 42)
        self.main.font_button = ("Helvetica", 35)
        self.main.fg_color = ctk.ThemeManager.theme["CTk"]["fg_color"]
        self.main.default_font = ("Helvetica", 24)
        self.main.entry_font = ("Helvetica", 20)
        
    def update_binding(self, header):
        self.main.root.bind("<Escape>", lambda event, h=header: self.handle_escape(h))
        self.main.root.bind("<Return>", lambda event, h=header: self.handle_enter(h))

    def register_top_frame(self, top_frame):
        self.main.current_top_frame = top_frame
    
    def handle_enter(self, header):
        self.main.enter_increment = min(self.main.enter_increment + 1, 2)
        self.update_window_state(header)
        
        # Handle top frame visibility
        if self.main.enter_increment == 2 and self.main.current_top_frame:
            self.main.current_top_frame.pack_forget()
    
    def handle_escape(self, header):
        self.main.enter_increment = max(self.main.enter_increment - 1, 0)
        self.update_window_state(header)
        
    def update_window_state(self, header):
        # Always ensure fullscreen state is correct first
        if self.main.enter_increment >= 1:
            if bool(self.main.root.attributes("-fullscreen")): 
                pass
            else: 
                self.main.root.attributes("-fullscreen", True)
        else:
            if not bool(self.main.root.attributes("-fullscreen")): 
                pass
            else: 
                self.main.root.attributes("-fullscreen", False)
            self.main.root.geometry("1000x600")
            
        print("self.main.enter_increment", self.main.enter_increment)

        try:
            # Check if topbar is currently packed
            try:
                pack_info = self.main.panel_manager.topbar.pack_info()
                topbar_is_packed = bool(pack_info)
            except tk.TclError:
                topbar_is_packed = False
            
            # Check if header is currently packed (for the active panel)
            header_is_packed = False
            if self.main.panel_manager.active_id and self.main.panel_manager.active_id in self.main.panel_manager.panels:
                try:
                    header_pack_info = self.main.panel_manager.panels[self.main.panel_manager.active_id]["header"].pack_info()
                    header_is_packed = bool(header_pack_info)
                except tk.TclError:
                    header_is_packed = False
            
            # State 0: Window mode - show topbar and header
            if self.main.enter_increment == 0:
                if not topbar_is_packed:
                    # Pack before the body_container to ensure it stays at the top
                    self.main.panel_manager.topbar.pack(fill="x", before=self.main.panel_manager.body_container)
                
                # Show header for active panel
                if not header_is_packed and self.main.panel_manager.active_id:
                    active_panel = self.main.panel_manager.panels[self.main.panel_manager.active_id]
                    active_panel["header"].pack(fill="x", before=active_panel["content"])

            # State 1: Fullscreen - show topbar and header
            elif self.main.enter_increment == 1:
                if not topbar_is_packed:
                    # Pack before the body_container to ensure it stays at the top
                    self.main.panel_manager.topbar.pack(fill="x", before=self.main.panel_manager.body_container)
                
                # Show header for active panel
                if not header_is_packed and self.main.panel_manager.active_id:
                    active_panel = self.main.panel_manager.panels[self.main.panel_manager.active_id]
                    active_panel["header"].pack(fill="x", before=active_panel["content"])

            # State 2: Only main content - hide topbar and header
            elif self.main.enter_increment == 2: 
                if topbar_is_packed:
                    self.main.panel_manager.topbar.pack_forget()
                
                # Hide header for active panel
                if header_is_packed and self.main.panel_manager.active_id:
                    active_panel = self.main.panel_manager.panels[self.main.panel_manager.active_id]
                    active_panel["header"].pack_forget()

        except AttributeError:
            pass


    def classical_display(self, page_frame, scrollable_frame=False):                
        if scrollable_frame:
            self.main.frame_main_content = ctk.CTkScrollableFrame(page_frame)
        else:
            self.main.frame_main_content = ctk.CTkFrame(page_frame)
        self.main.frame_main_content.pack(side="top", fill="both", expand=True, padx=15, pady=(10,15)) 

        # Initialize window state based on current enter_increment
        # self.update_window_state()
        
    def clear(self):
        # print("clear", self.main.root)
        for widget in self.main.panel_manager.ui_content.winfo_children():
            if not isinstance(widget, CustomPopupMessagebox) : # /!\ do net get rid of this line, otherwise it could de self.main.panel_manager (since custompopumessagebox disappear by itself)
                widget.destroy()

    def clear_frame(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()

    def show_popup_message(self, delay=None, return_to=None, image_path=None, **kwargs):
        # Handle image if provided
        if image_path:
            kwargs.setdefault("width", 1200)
            kwargs.setdefault("height", 600)
            pil_image = Image.open(image_path)
            ctk_image = resize_img_length_goal(pil_image, 600, dimension="width")  # Adjust size as needed
            kwargs["ctk_image"] = ctk_image
        
        dialog = CustomPopupMessagebox(self.main, delay=delay, **kwargs)
        if return_to is not None:
            self.main.root.after(1500, return_to)
        return dialog
   
    def show_1_image(self, file_path, width, height, place_label_frame):
        print(file_path)
        
        # Stop any existing video updates
        if hasattr(self, 'current_after_id') and self.current_after_id:
            self.main.root.after_cancel(self.current_after_id)  # or use appropriate widget reference
            self.current_after_id = None
        
        # Close any existing video capture
        if hasattr(self, 'current_cap') and self.current_cap:
            self.current_cap.release()
            self.current_cap = None
        
        old_img_width, old_img_height = int(width), int(height)
        
        def update_frame(video_label, cap, freeze_frame=False):
            ret, frame = cap.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                resized = resize_to_fit(img, old_img_width, old_img_height)
                ctk_img = ctk.CTkImage(light_image=resized, size=img.size)
                video_label.configure(image=ctk_img)
                if not freeze_frame:
                    # Store the after_id so we can cancel it later
                    self.current_after_id = video_label.after(33, update_frame, video_label, cap)
            else:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset video to start
                update_frame(video_label, cap)
        
        if is_pic_format(file_path):
            img = Image.open(file_path)
            img = resize_to_fit(img, old_img_width, old_img_height)
            ctk_img = ctk.CTkImage(light_image=img, size=img.size)
            label = place_label_frame(ctk_img)
            
        elif is_video_format(file_path):
            cap = cv2.VideoCapture(file_path)
            if not cap.isOpened():
                print(f"Error opening video file: {file_path}")
                return
                
            # Store the current capture for cleanup
            self.current_cap = cap
            
            label = place_label_frame(None)
            
            ret, frame = cap.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                update_frame(label, cap, freeze_frame=False)
        
        else:
            print(f"Unsupported file format: {file_path}")
        return label

class ButtonManager:
    def __init__(self, main):
        self.main = main

    def create_cbbx_from_table_name(self, frame, table_name, all_item=False, pack=True, **kwargs):
        if table_name in ["convention", "anime", "franchise"] : 
            item_data = self.main.cursor.execute(getattr(self, f"dropdown_{table_name}_query")(**kwargs)).fetchall()
        else:
            query = f"SELECT id_{table_name}, {table_name} FROM {table_name} ORDER BY {table_name}"
            if table_name == "PG" : query = query.replace(f"ORDER BY {table_name}", "")
            item_data = self.main.cursor.execute(query).fetchall()
                
        if all_item:
            item_main_value = ["All"] + [row[1] for row in item_data]
            item_id = ["ALL"] + [row[0] for row in item_data]
        else:
            item_main_value = [row[1] for row in item_data]
            item_id = [row[0] for row in item_data]

        artist_combobox = idStyledAutocompleteCombobox(frame, values=[item_main_value, item_id], font=self.main.default_font, dropdown_in_frame=False, **kwargs)
        if pack: artist_combobox.pack(side="left", padx=5, fill="x", expand=True)
        return artist_combobox
    
    def dropdown_convention_query(self, hover_elt='NULL', **kwargs):
        query = f"""
            SELECT 
                convention.id_convention,
                convention_name.convention_name || ', ' || convention.date,
                {hover_elt},
                NULL, 
                NULL,
                NULL,
                NULL
            FROM convention
            JOIN convention_name ON convention_name.id_convention_name = convention.id_convention_name
            ORDER BY convention_name.convention_name, convention.date DESC
        """
        return (query)
    
    def dropdown_anime_query(self, hover_elt="NULL", **kwargs):
        query_add = ''
        list_of_language = ['VF', 'VA', 'VJ']
        for language in list_of_language: 
            query_add += f"""franchise.franchise_{language}
                    || ' ('  
                    || COALESCE(anime.season_or_film_number, '')
                    || ' - ' 
                    || type.type
                    || ') - ' 
                    || COALESCE(anime.season_or_film_name, '')"""
            if language != list_of_language[-1]:
                query_add += f"""
                    || ',   '
                    ||"""
        query = f"""
                SELECT 
                    anime.id_anime,
                    {query_add},
                    {hover_elt},
                    {"anime__press.rating" if kwargs.get("best") else "NULL"},
                    NULL,
                    NULL,
                    NULL
                FROM anime
                JOIN franchise ON franchise.id_franchise = anime.id_franchise
                JOIN type ON anime.id_type = type.id_type
                ORDER BY franchise.franchise_{list_of_language[0]}, anime.season_or_film_number
        """
        return (query)
     
    def dropdown_franchise_query(self, hover_elt="NULL", **kwargs):
        query_add = ''
        list_of_language = ['VF', 'VA', 'VJ']
        for language in list_of_language: 
            query_add += f"""franchise.franchise_{language}"""
            if language != list_of_language[-1]:
                query_add += f"""
                    || ',   '
                    ||"""
        function = "MAX" if kwargs.get("max_franchise") else "AVG"

        if kwargs.get("best"):
            if function == "AVG":
                rating_expr = f"""
                    CASE 
                        WHEN ROUND(AVG(anime__press.rating), 1) = 10.0 THEN 10 
                        ELSE ROUND(AVG(anime__press.rating), 1) 
                    END AS rating
                """
            else:  # MAX
                rating_expr = f"""
                    CASE 
                        WHEN MAX(anime__press.rating) = 10 THEN 10 
                        ELSE MAX(anime__press.rating) 
                    END AS rating
                """

        query = f"""
            SELECT 
                franchise.id_franchise,
                {query_add},
                {hover_elt},
                {rating_expr if kwargs.get("best") else "NULL"},
                NULL,
                NULL,
                NULL
            FROM franchise
            ORDER BY franchise.franchise_{list_of_language[0]}
        """
        return (query)
    
    def clickable_url(self, frame, url):
        button = ctk.CTkButton(frame, text=f"Internet", command=lambda : webbrowser.open(url), font=self.main.default_font)
        return(button)

    def open_image_full_via_windows_app(self, event, relative_path):
        if event.num == 3:  # Right click
            file_path = os.path.join(parent_directory, relative_path)
            if os.path.exists(file_path):
                try:
                    artwork = Image.open(file_path)
                    artwork.show()  # Opens in default viewer
                    pyautogui.press("f11")
                except Exception as e:
                    print(f"Error opening image: {e}")
            else:
                print(f"File {file_path} does not exist.")

    def create_classical_binding(self, button, panel_id, route):
        button.bind("<Button-1>", lambda e: self.main.panel_manager.show_page(panel_id, route, push=True))
        button.bind("<Button-2>", lambda e: self.main.panel_manager._open_in_new_panel_from(panel_id, route))

class CustomPopupMessagebox(CTkMessagebox):
    def __init__(self, main, root=None, delay=None, **kwargs):
        self.main = main
        kwargs.setdefault("button_color", None)
        kwargs.setdefault("button_hover_color", None)
        kwargs.setdefault("font", self.main.default_font)
        kwargs.setdefault("fg_color", None)
        kwargs.setdefault("width", 800)
        kwargs.setdefault("height", 400)
        ctk_image = kwargs.pop("ctk_image", None)
        
        super().__init__(root, **kwargs)
        
        if ctk_image:      
            image_label = ctk.CTkLabel(self, image=ctk_image, text="")
            image_label.grid(row=0, column=1, columnspan=2, pady=(10, 5), sticky="ew")
            self.main.grid_columnconfigure(0, weight=1)

        if delay : self.after(delay, self.destroy)
    


class ToolkitManager:
    def __init__(self, main):
        self.main = main
        self.root = main.root
        self.ui_manager = self.main.ui_manager
        self.button_manager = self.main.button_manager
        self.db_manager = self.main.db_manager
        self.add_edit_manager = self.main.add_edit_manager
        self.active_tooltips = []
        self.default_font = self.main.default_font
        
    def fade_in_tooltip(self, tooltip, alpha=0.0):
        if tooltip in self.active_tooltips:
            alpha += 0.1
            tooltip.attributes("-alpha", alpha)
            if alpha < 1.0:
                self.root.after(20, lambda: self.fade_in_tooltip(tooltip, alpha))    

    def destroy_all_tooltips(self, event=None):
        for tooltip in self.active_tooltips:
            tooltip.destroy()
        self.active_tooltips.clear()

    def show_toolkit(self, event, id_artist):
        self.destroy_all_tooltips()  # Ensure all existing tooltips are destroyed
        x, y = event.x_root, event.y_root
        tooltip = ctk.CTkToplevel(self.root) # utilisée pour des éléments d'interface utilisateur qui doivent apparaître au-dessus de la fenêtre principale
        tooltip.wm_overrideredirect(True) # Il doit apparaître sans décoration (pas de bordure ni de titre), positionné précisément là où nous le voulons
        tooltip.wm_geometry(f"+{x+10}+{y+10}")
        tooltip.configure(fg_color="#333333")  # Dark background
        tooltip.attributes("-alpha", 0.0)  # Start fully transparent

        if id_artist:
            if not has_valid_extentions(id_artist) :
                label = ctk.CTkLabel(tooltip, text=str(id_artist), text_color="#FFFFFF", 
                                    font=self.main.default_font, corner_radius=8)
                label.pack(padx=10, pady=5)

            else : 
                file_path = id_artist
                if is_pic_format(file_path):
                    # Handle image files
                    img = Image.open(os.path.join(parent_directory, file_path))
                    ctk_img = resize_img_length_goal(img, 200, dimension = "height")
                    label = ctk.CTkLabel(tooltip, image=ctk_img, text="", text_color="#FFFFFF", 
                                    font=self.main.default_font, corner_radius=8)
                    label.pack(padx=10, pady=5)
                
                elif is_video_format(file_path):
                    # Handle video files
                    cap = cv2.VideoCapture(file_path)

                    # Create a frame to hold the video with correct dimensions
                    video_frame = ctk.CTkFrame(tooltip)
                    label.pack(padx=10, pady=5)

                    # Create a label to display the video
                    video_label = ctk.CTkLabel(video_frame, text="")
                    video_label.pack(fill="both", expand=True)

                    # Start updating frames
                    update_frame(video_label, cap, freeze_frame = True)

        def update_frame(video_label, cap, freeze_frame=False):
            ret, frame = cap.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                ctk_img = resize_img_length_goal(img, 200, dimension = "height")
                video_label.configure(image=ctk_img)
                if not freeze_frame:
                    video_label.after(100, update_frame, video_label, cap)  # Update every ~30 fps
            else:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset video to start
                update_frame(video_label, cap)

        
        self.active_tooltips.append(tooltip)
        self.fade_in_tooltip(tooltip)

    def hide_toolkit(self, event):
        self.destroy_all_tooltips()

    def clear_all_label_binding(self, label):
        common_bindings = ["<Button-1>", "<Button-2>", "<Button-3>", "<Double-Button-1>", "<Enter>", "<Leave>"]
        for binding in common_bindings:
            try: label.unbind(binding)
            except: pass #ignore if binding doesn't exist 

    def mouse_over(self, hover_elt, label_to_bind):
        label_to_bind.unbind("<Enter>")
        label_to_bind.unbind("<Leave>")
        label_to_bind.bind("<Enter>", lambda event : self.show_toolkit(event, hover_elt))
        label_to_bind.bind("<Leave>", self.hide_toolkit)

    def click_callback(self, panel_id, frame_button, page_frame, id_display, label_to_bind, table_name, relative_path=None, wait_window=False, mouse_over=""):
        label_to_bind.unbind("<Button-1>")
        label_to_bind.unbind("<Button-2>")
        label_to_bind.unbind("<Button-3>")
        if mouse_over is not None and 'wrong' in mouse_over:
            table_name = mouse_over.split('.')[0]
            # print(table_name)
        route = Route(lambda pid, fb, pf: self.main.add_edit_manager.show_edit_item(pid, fb, pf, table_name, id_display), f"/edit_{table_name}_{id_display}", f"Edit {self.main.utils.table_name_to_name(table_name)}")
        if label_to_bind is None : self.main.add_edit_manager.show_edit_item(panel_id, frame_button, page_frame, table_name, id_display)
        else :    
            self.button_manager.create_classical_binding(label_to_bind, panel_id, route)     
            if relative_path:
                label_to_bind.bind("<Button-3>", lambda event: self.button_manager.open_image_full_via_windows_app(event, relative_path))  # Right click

    def change_artwork_rating(self, rating, id_display, label_to_bind, rating_dict, deletion_dict):
        entry = ctk.CTkEntry(label_to_bind, width=20, font=self.default_font)
        window_width = label_to_bind.winfo_reqwidth()
        entry.place(x=window_width - 55, rely=0, anchor="ne")
        entry.insert(0, str(rating))
        rating_dict[str(id_display)] = entry
        
        button = ctk.CTkButton(
            label_to_bind, 
            width=20, 
            font=self.default_font, 
            text="del",
            command=lambda item_id=str(id_display): self.mark_for_deletion(item_id, deletion_dict, button)
            )
        button.place(relx=1.0, rely=0, anchor="ne")
        
    def change_title_rating(self, rating, id_display, label_to_bind, rating_dict, coefficiented_rating, **kwargs):
        label_to_bind.update_idletasks()
        width=110
        if not kwargs.get("max_franchise",True): width+=15
        frame = ctk.CTkFrame(label_to_bind, width=width, fg_color=("gray89", "gray11"))
        frame.place(x=label_to_bind.winfo_width(), rely=0, anchor="ne")
        
        # Create entry with right-aligned text
        width=40
        if not kwargs.get("max_franchise",True): width+=15
        entry = ctk.CTkEntry(frame, width=width, height=20, font=self.main.default_font, justify="right")
        entry.pack(side="right", padx=(0, 5), pady=0)
        entry.insert(0, str(rating))
        rating_dict[str(id_display)] = entry
        
        # Create label with right-aligned text
        label = ctk.CTkLabel(frame, width=40, text=coefficiented_rating, font=self.default_font, anchor="e")
        label.pack(side="right", padx=(0, 5), pady=0)
        
        # Update and get required height
        frame.update_idletasks()
        required_height = frame.winfo_reqheight()
        
        # Now set fixed dimensions
        frame.configure(height=required_height)
        frame.pack_propagate(False)
        
        
        # Update and get required height
        entry.update_idletasks()
        required_height = entry.winfo_reqheight()
        
        # Now set fixed dimensions
        entry.configure(height=required_height-5)
        entry.pack_propagate(False)
        

    def mark_for_deletion(self, item_id, deletion_dict, button):
        if item_id in deletion_dict.keys():
            del deletion_dict[item_id]
            button.configure(fg_color=self.ui_manager.default_button_color)
        else :  
            deletion_dict[item_id] = button
            button.configure(fg_color="red")  # Highlight the item for deletion
            
            
    def add_to_album(self, id_display, label_to_bind, add_to_album_dict):
        button = ctk.CTkButton(
            label_to_bind, 
            width=20, 
            font=self.default_font, 
            text="add",
            command=lambda item_id=str(id_display): self.mark_to_add_to_album(item_id, add_to_album_dict, button)
            )
        button.place(relx=0, rely=0, anchor="nw")

    def mark_to_add_to_album(self, item_id, add_to_album_dict, button):
        if item_id in add_to_album_dict.keys():
            del add_to_album_dict[item_id]
            button.configure(fg_color=self.ui_manager.default_button_color)
        else :  
            # print("▶ Avant ajout au dict:", self.main.display_manager.add_to_album_dict)
            add_to_album_dict[item_id] = button
            # print("▶ Après ajout au dict:", self.main.display_manager.add_to_album_dict)
            button.configure(fg_color="green")  # Highlight the item for deletion
        # print("add_to_album_dict mark", add_to_album_dict)
             

    def change_artwork_in_album(self, order, is_front, id_display, label_to_bind, order_in_album_dict, is_front_dict, deletion_from_album_dict):
        entry = ctk.CTkEntry(label_to_bind, width=40, font=self.default_font)
        entry.place(relx=0, rely=0, y=35, anchor="nw")
        entry.insert(0, str(order))
        order_in_album_dict[id_display] = entry
        
        is_front_button = ctk.CTkButton(
            label_to_bind, 
            width=20, 
            font=self.default_font, 
            text="Front",
            command=lambda item_id=id_display: self.mark_for_front(item_id, is_front_dict, is_front_button)
            )
        is_front_button.place(relx=0, rely=0, anchor="nw")
        if is_front == 1 : is_front_button.configure(fg_color="green")
        
        del_button = ctk.CTkButton(
            label_to_bind, 
            width=20, 
            font=self.default_font, 
            text="del",
            command=lambda item_id=id_display: self.mark_for_deletion_from_album(item_id, deletion_from_album_dict, del_button)
            )
        del_button.place(relx=1.0, rely=0, anchor="ne")

    def mark_for_front(self, item_id, is_front_dict, button):
        # print("is_front_dict before", is_front_dict)
        if item_id in is_front_dict.keys():
            del is_front_dict[item_id]
            button.configure(fg_color=self.main.default_button_color)
        else :  
            is_front_dict[item_id] = button
            button.configure(fg_color="green")  # Highlight the item for deletion
        # print("is_front_dict after", is_front_dict)
            
    def mark_for_deletion_from_album(self, item_id, deletion_from_album_dict, button):
        if item_id in deletion_from_album_dict.keys():
            del deletion_from_album_dict[item_id]
            button.configure(fg_color=self.main.default_button_color)
        else :  
            deletion_from_album_dict[item_id] = button
            button.configure(fg_color="red")  # Highlight the item for deletion
            
    def standalone_and_front_album(self, panel_id, frame_button, page_frame, img_data, label, width, height, table_name, **kwargs):  
        id_album = img_data[4]
        id_artwork = img_data[0]
            
        label.unbind("<Button-2>")
        route = Route(lambda pid, fb, pf: self.main.add_edit_manager.show_edit_item(pid, fb, pf, "album", id_album), f"/edit_album_{id_album}", f"Edit Album")
        label.bind("<Button-2>", lambda e: self.main.panel_manager._open_in_new_panel_from(panel_id, route))
        
        # def show_display_artwork_of_an_album(pid, fb, pf):
        #     frame = ctk.CTkFrame(page_frame)
        #     frame.pack(side="bottom", fill="x")
        #     table_name = "artwork"
        #     query = f"""
        #         SELECT artwork.id_artwork, artwork.artwork, artist.artist, artwork.rating, NULL, NULL, NULL
        #         FROM artwork
        #         JOIN artist__artwork ON artwork.id_artwork = artist__artwork.id_artwork
        #         JOIN artist ON artist__artwork.id_artist = artist.id_artist
        #         JOIN artwork__album ON artwork.id_artwork = artwork__album.id_artwork
        #         JOIN album ON artwork__album.id_album = album.id_album
        #         WHERE artwork.artwork IS NOT NULL
        #         AND artwork.id_artwork != 1
        #         AND album.id_album = {id_album}
        #         GROUP BY artwork.id_artwork
        #         """
        #     self.main.display_manager.show_display_item_from_query(pid, fb, pf, table_name, query, frame_for_displaying_image=frame)
            
        # label.unbind("<Button-3>")
        # route = Route(lambda pid, fb, pf: show_display_artwork_of_an_album(pid, fb, pf), f"/artwork_of_an_album_{id_album}", f"Artwork of an Album")
        # label.bind("<Button-3>", lambda e: self.main.panel_manager._open_in_new_panel_from(panel_id, route))
        
        def place_label_frame(label, file_path, ctk_img):
            if is_pic_format(file_path): 
                label.configure(image=ctk_img)
            return label
        
        def update_display(current_index):
            # Update the image display
            current_image_id, file_path, rating = array_of_artwork_of_album[current_index]
            file_path = os.path.join(parent_directory, file_path)
            self.ui_manager.show_1_image(file_path, width, height, lambda ctk_img: place_label_frame(label, file_path, ctk_img))
            img_data[0] = current_image_id
            img_data[1] = file_path
            img_data[3] = rating
            self.main.display_manager._apply_image_interaction(img_data, label, table_name, width, height, **kwargs)
            
            # Update the counter label
            nb_artworks_label.configure(text=f"{current_index + 1}/{nb_artworks_in_album}")
            
            return current_index
        
        def next_artwork_of_the_album():
            nonlocal current_artwork_index # like a self.  but only for the method, not the entire class
            current_artwork_index = (current_artwork_index + 1) % len(array_of_artwork_of_album)
            update_display(current_artwork_index)
            
        def previous_artwork_of_the_album():
            nonlocal current_artwork_index
            current_artwork_index = (current_artwork_index - 1) % len(array_of_artwork_of_album)
            update_display(current_artwork_index)
        
        # Fixed SQL injection vulnerability
        list_of_artwork_of_album = self.main.cursor.execute("""
                                SELECT artwork.id_artwork, artwork.artwork, artwork.rating
                                FROM artwork
                                LEFT JOIN artwork__album ON artwork.id_artwork = artwork__album.id_artwork
                                LEFT JOIN album ON artwork__album.id_album = album.id_album
                                WHERE album.id_album = ?
                                ORDER BY artwork__album.order_index
                                """, (id_album,)).fetchall()
        nb_artworks_in_album = len(list_of_artwork_of_album)
        array_of_artwork_of_album = np.array(list_of_artwork_of_album)
        
        # Find current artwork index with error handling
        try:
            # Extract the first column (id_artwork) from the 2D array
            artwork_ids = array_of_artwork_of_album[:, 0]
            current_artwork_index = list(artwork_ids).index(str(id_artwork))
        except ValueError:
            # print(f"Artwork ID {id_artwork} not found in album {id_album}")
            return
        except IndexError:
            # print(f"Error accessing artwork data for album {id_album}")
            return
        
        nb_artworks_label = ctk.CTkLabel(label, text=f"{current_artwork_index + 1}/{nb_artworks_in_album}", font=self.default_font)
        nb_artworks_label.place(relx=0, rely=0, anchor="nw")

        slide_artwork_album_to_right_button = ctk.CTkButton(
            label, 
            width=20, 
            font=self.default_font, 
            text=">",
            command=next_artwork_of_the_album  # Removed lambda and parameters
        )
        slide_artwork_album_to_right_button.place(relx=1.0, rely=0.5, anchor="ne")
        
        slide_artwork_album_to_left_button = ctk.CTkButton(
            label, 
            width=20, 
            font=self.default_font, 
            text="<",
            command=previous_artwork_of_the_album  # Removed lambda and parameters
        )
        slide_artwork_album_to_left_button.place(relx=0, rely=0.5, anchor="nw")
   
class Utils:
    def __init__(self, main):
        self.main = main
        
    def is_primary_key(self, table_name, field):
        return "id_" in field and table_name == field.replace("id_", "") and field in self.main.field_positions[table_name].keys()
    
    def is_bitable_key(self, table_name, field):
        return "id_" in field and "__" in table_name and field in self.main.field_positions[table_name].keys()
    
    def is_foreign_key(self, table_name, field):
        return "id_" in field and table_name!=field.replace("id_", "") and field in self.main.field_positions[table_name].keys()

    def is_field(self, table_name, field):
        return not (self.is_primary_key(table_name, field) or self.is_foreign_key(table_name, field))

    def is_boolean_field(self, table_name, field):
        return self.main.field_types[table_name][field] == "BOOLEAN"

    def is_image_field(self, table_name, field):
        return "(path)" in self.main.field_conditions[table_name][field]

    def is_url_field(self, table_name, field):
        return "(url)" in self.main.field_conditions[table_name][field]


    def get_item_data(self, table_name, id):
        return self.main.cursor.execute(f"SELECT * FROM {table_name} WHERE id_{table_name}=?", (id,)).fetchone()

    def get_all_field(self, table_name):
        return self.main.field_positions[table_name].keys()

    def get_all_foreign_key(self, table_name):
        all_foreign_key = []
        for field in self.get_all_field(table_name):
            if self.is_foreign_key(table_name, field): all_foreign_key.append(field)
        return all_foreign_key
    
    def get_all_field_but_foreign_key(self, table_name):
        all_not_foreign_key = []
        for field in self.get_all_field(table_name):
            if not self.is_foreign_key(table_name, field): all_not_foreign_key.append(field)
        return all_not_foreign_key


    def is_bitable(self, table_name):
        return "__" in table_name
       
    def get_bitable_name_from_foreign_table_name(self, table_name, foreign_table_name):
        # print(table_name, foreign_table_name)
        foreign_parts = foreign_table_name.split("__")
        
        # Check each key to see if it contains table_name and all foreign_parts
        for key in self.main.field_positions.keys():
            key_parts = key.split("__")
            
            # Check if table_name is in the key parts
            has_table_name = table_name in key_parts
            # Check if all foreign_parts are in the key parts
            has_all_foreign_parts = all(part in key_parts for part in foreign_parts)
            
            if has_table_name and has_all_foreign_parts:
                return key
        
        print("No matching key found")
        return None
 
    def get_foreign_table_name_from_bitable_name(self, bitable_name, table_name):
        table_parts = bitable_name.split("__")
        return "__".join([part for part in table_parts if part != table_name])
    
    def get_related_bitables(self, table_name):
        return [bitable for bitable in self.main.field_positions.keys() if table_name in bitable and "__" in bitable]
    
    def get_all_table_name(self):
        return [table_name for table_name in self.main.field_positions.keys()]
    
    def get_all_table_name_without_bitable(self):
        return [table_name for table_name in self.main.field_positions.keys() if not self.is_bitable(table_name)]
    
    def get_all_foreign_table_name(self, table_name):
        return [table_name[3:] for table_name in self.get_all_foreign_key(table_name)]
    
    def get_all_table_name_related_to_specified_table_name(self, table_name):
        result = []
        for table in self.get_all_table_name_without_bitable():
            unique = True
            for bitable in self.get_related_bitables(table_name):
                if table in bitable and unique == True:
                    # print("bitable", table_name, table)
                    result.append(table)
                    unique = False
                # print([key.replace("id_", "") for key in self.main.field_positions[table_name].keys()])
                if table in [key.replace("id_", "") for key in self.main.field_positions[table_name].keys()] and unique == True:
                    # print("table", table_name, table)
                    result.append(table)
                    unique = False
        return result


    def field_name_to_name(self, table_name, field):
        if self.is_foreign_key(table_name, field):
            return field.split("id_")[1].replace("_", " ").title()
        else:
            conditions = self.main.field_conditions[table_name][field]
            name = f"{field.replace('_', ' ').title()}"
            for condition in conditions :
                name += f" {condition}"
            return  name

    def table_name_to_name(self, table_name):
        name = table_name.replace("_", " ").replace("tv", "TV")
        relevant_words = name.split(" ")
        processed_words = []
        for word in relevant_words:
            if word.isupper():
                processed_words.append(word)  # Keep uppercase as-is
            else:
                processed_words.append(word.title())  # Apply title case
        
        return " ".join(processed_words)

    def name_to_table_name(self, name): 
        name = name.strip()
        # Replace multiple spaces with a single space
        name = " ".join(name.split())
        table_name = name.lower().replace(" ", "_")
        
        return table_name

class DatabaseManager:
    def __init__(self, main, comparison_db_path = None):
        self.main = main
        
        self.main.conn = sqlite3.connect(self.main.db_path)
        self.main.cursor = self.main.conn.cursor()
        initialization = DB_initialization(os.path.basename(self.main.db_path).replace(".db", ""))
        self.main.field_positions, self.main.field_conditions, self.main.field_types = initialization.get_column_positions
        print(self.main.field_positions)
        print(self.main.field_conditions)
        print(self.main.field_types)
        self.main.backups_subdir = os.path.join(self.main.backups_dir, self.main.utils.table_name_to_name(os.path.basename(self.main.db_path).replace(".db", "")))
        
        try:
            self.main.db1 = self.main.conn
            # If a second database name is provided, use it
            if comparison_db_path:
                self.main.db2 = sqlite3.connect(comparison_db_path)
            else:
                # Otherwise, use the most recent backup as the comparison database
                list_of_subdir = [os.path.join(dirpath, dirname) for dirpath, dirnames, _ in os.walk(self.main.backups_subdir) for dirname in dirnames]
                if len(list_of_subdir) > 1:
                    comparison_db = os.path.join(self.main.backups_subdir, list_of_subdir[-2], os.path.basename(self.main.db_path))
                    self.main.db2 = sqlite3.connect(comparison_db)
                    # print(f"Using previous backup for comparison: {comparison_db}")
                else:
                    self.main.db2 = None
        except Exception as e:
            print(f"Error during database backup: {e}")
            raise    

    def get_table(self, table_name):
        return Table(self.main.db_path, table_name, current_timestamp=self.main.current_timestamp)

class SQLQueryJoiner:
    def __init__(self, main):
        self.main = main
        self.utils = self.main.utils
        
    def split_subqueries(self, query):
        i = 0
        while i < len(query):
            if query[i] == "(":
                # Look ahead to check if this is followed by SELECT
                look_ahead = query[i+1:i+50].strip()  # Take enough characters to find SELECT
                if look_ahead.startswith("SELECT"):
                    # Found a subquery, count parentheses until we find the matching closing one
                    count = 1  # Start with 1 for the opening parenthesis we just found
                    start_pos = i
                    
                    # Look backwards to remove any JOIN clause associated with this subquery
                    prev_text = query[:start_pos]
                    join_keywords = ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "LEFT OUTER JOIN", "RIGHT OUTER JOIN", "JOIN"]
                    
                    for join in join_keywords:
                        if prev_text.strip().endswith(join):
                            # Remove the JOIN clause
                            start_pos = start_pos - len(join) - 2 # for blank space since i use strip
                            break
                    
                    # Move forward until we find the matching closing parenthesis
                    i += 1
                    while i < len(query) and count > 0:
                        if query[i] == "(":
                            count += 1
                        elif query[i] == ")":
                            count -= 1
                        # print(query[i], count)
                        i += 1

                    # or query[i:].startswith("WHERE") added in order (display artist -> artist = ...) to work
                    while i < len(query)-1 and not (query[i:].startswith("ORDER") or query[i:].startswith("HAVING") or query[i:].startswith("GROUP") or query[i:].startswith("WHERE")) : 
                        i += 1
                    return query[:start_pos], query[start_pos:i], query[i:]
            i += 1
            
        i = 0
        join_bool=False
        while i < len (query):
            start_pos = i
            # Look backwards to remove any JOIN clause associated with this subquery
            prev_text = query[:start_pos]
            join_keywords = ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "LEFT OUTER JOIN", "RIGHT OUTER JOIN", "JOIN"]
            
            for join in join_keywords:
                if prev_text.strip().endswith(join):
                    # Remove the JOIN clause
                    start_pos = start_pos - len(join) - 2 # for blank space since i use strip
                    join_bool=True
                    break
            
            if join_bool:
                count = 0
                while i < len(query) and count != 3:
                    if query[i] == "=" and count==0:
                        count += 1
                    if query[i] == "." and count==1:
                        count += 1
                    if query[i] == " " and count==2:
                        count += 1
                    for join in join_keywords:
                        prev_text = query[:i]
                        if prev_text.strip().endswith(join):
                            count=0
                    i += 1
                return query[:start_pos], query[start_pos:i], query[i:]
            i += 1
            
        i = 0
        while i < len (query):
            start_pos = i
            prev_text = query[:i]
            if prev_text.strip().endswith("FROM"):
                # Remove the FROM clause
                start_pos = start_pos - len("FROM")
                
                count = 0
                while i < len(query) and count != 2:
                    if query[i] == " ":
                        count += 1
                    i += 1            
                return query[:start_pos], query[start_pos:i], query[i:]
            i += 1

    def verify_join_already_in_query(self, query, join_sentence):
        
        join_parts = join_sentence.split("JOIN")
        after_join_parts = join_parts[1]
        after_join_parts = after_join_parts.split()
        join_table = after_join_parts[0]
        
        # Find the ON condition parts
        # print(after_join_parts)
        try:
            condition = " ".join(after_join_parts[2:])
        except ValueError:
            return False
            
        # Split the condition into its parts
        try:
            left_side, right_side = condition.split("=")
            left_side = left_side.strip()
            right_side = right_side.strip()
        except ValueError:
            return False
            
        # Create the alternative condition by swapping sides
        alt_condition = f"{right_side} = {left_side}"
        
        # Create patterns to match both original and swapped conditions
        original_join = f"JOIN {join_table} ON {condition}"
        alternative_join = f"JOIN {join_table} ON {alt_condition}"
        
        # Check if either form exists in the query
        # print(f"{original_join}, {alternative_join}, {query}")
        # print(original_join in query, alternative_join in query)
        return original_join in query or alternative_join in query
        

    def add_join_bitable_to_query(self, query, table_name, bitable_name):   
        # print ("before query", "\n", query, "\n")  
        foreign_table_name = self.utils.get_foreign_table_name_from_bitable_name(bitable_name, table_name)
        primary_key = f"id_{table_name}"
        
        split_query = query.split(f"FROM {table_name}")
        Loop = []
        To_add = []
        
        # Add the first join from main table to bitable
        Loop.append(f" JOIN {bitable_name} ON {table_name}.{primary_key} = {bitable_name}.{primary_key}")
        
        # Handle foreign_table_name parts - loop through each part
        if foreign_table_name:
            foreign_parts = foreign_table_name.split("__")
            
            # Each foreign table part joins directly to the bitable (junction table)
            for part in foreign_parts:
                foreign_key = f"id_{part}"
                Loop.append(f" JOIN {part} ON {bitable_name}.{foreign_key} = {part}.{foreign_key}")
        
        # print("before remove", Loop)
        for join_sentence in Loop:
            # print("before remove", join_sentence)
            if not self.verify_join_already_in_query(split_query[1].strip(), join_sentence.strip()): 
                To_add.append(join_sentence)
        
        # print("L", To_add, "L")
        query = split_query[0] + f"FROM {table_name}" + "".join(To_add) + f"FROM {table_name}".join(split_query[1:])
        # print ("after query", "\n", query, "\n") 
        return query

    def add_join_foreign_table_to_query(self, query, table_name, foreign_table_name):
        Loop = []
        To_add = []
        split_query = query.split(f"FROM {table_name}")
        foreign_key = f"id_{foreign_table_name}"
        Loop.append(f" JOIN {foreign_table_name} ON {table_name}.{foreign_key} = {foreign_table_name}.{foreign_key}")
        print("before remove", Loop)
        for join_sentence in Loop:
            print("before remove", join_sentence)
            if not self.verify_join_already_in_query(split_query[1].strip(), join_sentence.strip()): 
                To_add.append(join_sentence)
        print("L", To_add, "L")
        return split_query[0] + f"FROM {table_name}" + "".join(To_add) + f"FROM {table_name}".join(split_query[1:])


    def add_table_name_condition_to_query(self, query, table_name_condition, field=None, and_or_condition="AND", begin_condition=False, end_condition=False, sup_eq_inf_condition="="):
        print("add_table_name_condition_to_query", query)
        print(table_name_condition, field, and_or_condition, begin_condition, end_condition, sup_eq_inf_condition)
        table_name_key = f"id_{table_name_condition}"
        
        # Handle special cases for ∃ (exists) and ∅ (empty/null) for foreign keys
        if sup_eq_inf_condition == "∃":
            # Something exists: foreign key is not 1 (assuming 1 is the "null" foreign key value)
            condition = f"( {table_name_condition}.{table_name_key + ' != 1' if field is None else field + ' IS NOT NULL'} )"
        elif sup_eq_inf_condition == "∅":
            # Nothing exists: foreign key is 1 (assuming 1 is the "null" foreign key value)
            condition = f"( {table_name_condition}.{table_name_key + ' = 1' if field is None else field + ' IS NULL'} )"
        elif field : # elif because otherwise ∃ doesn't apply and is "( ? IS NULL OR ? = 'ALL' OR experienced_date.experienced_date ∃ ? )"
            condition = f"( ? IS NULL OR ? = 'ALL' OR {table_name_condition}.{field} {sup_eq_inf_condition} ? )"
        else:
            if sup_eq_inf_condition != "=" : 
                # Fixed: Set condition instead of replacement
                condition = f"( ? IS NULL OR ? = 'ALL' OR {table_name_condition}.{table_name_condition} {sup_eq_inf_condition} ? )"
            else:
                # Standard condition with null checks
                condition = f"( ? IS NULL OR ? = 'ALL' OR {table_name_condition}.{table_name_key} {sup_eq_inf_condition} ? )"
                
        print("condition", condition)
        
        # Check if a similar condition already exists
        if sup_eq_inf_condition in ["∃", "∅"]:
            condition_to_check_list = []
            condition_to_check_list.append(condition[:-1])  # Remove the closing parenthesis
        else:
            condition_to_check_list = []
            for probable_sup_eq_inf_condition in ["<=", "=", ">="]:
                condition_to_check_list.append(f"{table_name_condition}.{table_name_key} {probable_sup_eq_inf_condition} ? )")
                condition_to_check_list.append(f"{table_name_condition}.{table_name_condition} {probable_sup_eq_inf_condition} ? )")
                condition_to_check_list.append(f"{table_name_condition}.{field} {probable_sup_eq_inf_condition} ? )")
        
        not_in_loop=True
        for condition_to_check in condition_to_check_list:
            if condition_to_check in query and not_in_loop==True:
                # Build replacement based on operator type
                if sup_eq_inf_condition == "∃":
                    if field is None : replacement = f"{table_name_condition}.{table_name_key} != 1 {and_or_condition} {table_name_condition}.{table_name_key} != 1 )"
                    else : replacement = f"{table_name_condition}.{field} IS NOT NULL {and_or_condition} {table_name_condition}.{field} IS NOT NULL )"
                elif sup_eq_inf_condition == "∅":
                    if field is None : replacement = f"{table_name_condition}.{table_name_key} = 1 {and_or_condition} {table_name_condition}.{table_name_key} = 1 )"
                    else : replacement = f"{table_name_condition}.{field} IS NULL {and_or_condition} {table_name_condition}.{field} IS NULL )"
                elif sup_eq_inf_condition != "=" : 
                    replacement = f"{condition_to_check[:-1]} {and_or_condition} {table_name_condition}.{table_name_key if field is None else field} {sup_eq_inf_condition} ? )"
                else:
                    if and_or_condition == "OR":
                        replacement = f"{condition_to_check[:-1]} {and_or_condition} {table_name_condition}.{table_name_key if field is None else field} {sup_eq_inf_condition} ? )"
                    elif and_or_condition == "AND":
                        if field : 
                            replacement = f"""{table_name_condition}.id_{table_name_condition} IN (
                                SELECT id_{table_name_condition} FROM {table_name_condition} WHERE {field} = ?
                                )"""
                            replacement +=f"""
                            AND {replacement} )"""
                        else : 
                            if self.main.utils.get_bitable_name_from_foreign_table_name(self.main.db_name, table_name_condition) is not None:
                                replacement = f"""{self.main.db_name}.id_{self.main.db_name} IN (
                                    SELECT id_{self.main.db_name} FROM {self.main.utils.get_bitable_name_from_foreign_table_name(self.main.db_name, table_name_condition)} WHERE {table_name_key} = ?
                                    )"""
                                replacement +=f"""
                                AND {replacement} )"""
                            else :
                                replacement = f"""{table_name_condition}.id_{table_name_condition} IN (
                                    SELECT id_{table_name_condition} FROM {table_name_condition} WHERE {table_name_key} = ?
                                    )"""
                                replacement +=f"""
                                AND {replacement} )"""

                
                if sup_eq_inf_condition in ["∃", "∅"]:
                    query = replacement.join(query.rsplit(condition_to_check + " )", 1))
                    not_in_loop = False
                else:
                    query = query.replace(condition_to_check, replacement)
                    # if and_or_condition == "AND" and sup_eq_inf_condition == "=": query = query.replace(" ? IS NULL OR ? = 'ALL' OR", "")
                    not_in_loop = False
            
        if not_in_loop:      
            print("not_in_loop")
            # First remove any subqueries to simplify the query
            before_sub_query, sub_query, after_sub_query = self.split_subqueries(query)
            # print("before_sub_query","\n", before_sub_query)
            # print("sub_query","\n", sub_query)
            # print("after_sub_query","\n", after_sub_query)
                        
            if "GROUP BY " in after_sub_query:
                item_to_split = "GROUP BY "
            elif "ORDER BY " in after_sub_query:
                item_to_split = "ORDER BY "
            else:
                item_to_split = ""
                
            query_order = after_sub_query.split(item_to_split) if item_to_split != "" else [after_sub_query, ""]
            
            if item_to_split == "GROUP BY " and not f"{self.main.db_name}.id_{self.main.db_name}" in query_order[1].split("ORDER BY")[0]:
                item_to_split += f"{self.main.db_name}.id_{self.main.db_name}, "
            elif item_to_split != "GROUP BY " : 
                if f"{self.main.db_name}.id_{self.main.db_name}" in before_sub_query:
                    item_to_split = "GROUP BY " + f"{self.main.db_name}.id_{self.main.db_name} " + item_to_split
            
            if "WHERE" in after_sub_query or "WHERE" in before_sub_query:
                print("where is in subquery")
                if begin_condition:
                    query_add = f"AND ("  # Remove the redundant and_or_condition here
                else:
                    query_add = f" {and_or_condition} "
                if end_condition:
                    condition += ") "
            else:
                print("where is NOT in subquery")
                query_add = " WHERE "
                            
            query = before_sub_query + sub_query + query_order[0] + query_add + condition + item_to_split + query_order[1]
        
        return query


    def add_bitable_condition_to_query(self, query, main_table_name, bitable_name, and_or_condition="AND", begin_condition=False, end_condition=False, sup_eq_inf_condition="="):
        """
        Handle bitable (n-n relation) conditions for ∃ and ∅ operators.
        This method should be called when dealing with many-to-many relationships.
        """
        main_table_key = f"id_{main_table_name}"
        
        if sup_eq_inf_condition == "∃":
            # Something exists: there should be at least one entry in the bitable with the main table's id
            condition = f"( EXISTS (SELECT 1 FROM {bitable_name} WHERE {bitable_name}.{main_table_key} = {main_table_name}.{main_table_key}) )"
        elif sup_eq_inf_condition == "∅":
            # Nothing exists: there should be no entries in the bitable with the main table's id
            condition = f"( NOT EXISTS (SELECT 1 FROM {bitable_name} WHERE {bitable_name}.{main_table_key} = {main_table_name}.{main_table_key}) )"
        else:
            # For standard operators, you might want to handle this differently based on your needs
            # This is a placeholder - adjust according to your bitable logic
            condition = f"( {bitable_name}.{main_table_key} IS NOT NULL )"
        
        # Similar logic to the other methods for adding the condition to the query
        before_sub_query, sub_query, after_sub_query = self.split_subqueries(query)
        
        if "GROUP BY " in after_sub_query:
            item_to_split = "GROUP BY "
        elif "ORDER BY " in after_sub_query:
            item_to_split = "ORDER BY "
        else:
            item_to_split = ""
            
        query_order = after_sub_query.split(item_to_split) if item_to_split != "" else [after_sub_query, ""]
        
        if "WHERE" in after_sub_query or "WHERE" in before_sub_query:
            if begin_condition:
                query_add = f"AND ("
            else:
                query_add = f" {and_or_condition} "
            if end_condition:
                condition += ") "
        else:
            query_add = " WHERE "
                        
        query = before_sub_query + sub_query + query_order[0] + query_add + condition + item_to_split + query_order[1]
        
        return query


    def add_sorting_to_query(self, query, table_name, field_name_or_table_name, ASC_DESC) :
        if field_name_or_table_name in self.main.field_positions[table_name]:
            sorting_table_name_and_field_name = f"{table_name}.{field_name_or_table_name}"
        elif field_name_or_table_name in self.main.field_positions:
            if field_name_or_table_name in ["convention", "anime", "franchise"] : 
                sorting_table_name_and_field_name = getattr(self.button_manager, f"dropdown_{table_name}_query")().split(",")[1].strip()
            else : 
                sorting_table_name_and_field_name = f"{field_name_or_table_name}.{field_name_or_table_name}"
        if "." in field_name_or_table_name:
            sorting_table_name_and_field_name = field_name_or_table_name
        if "ORDER BY " in query : 
            query = query.replace("ORDER BY ", f"ORDER BY {sorting_table_name_and_field_name} {ASC_DESC}, ")
        else : query += f"""
                ORDER BY {sorting_table_name_and_field_name} {ASC_DESC}"""
        return query 

class ValidationCancelled(Exception):
    pass
            

class Route:
    def __init__(self, ui_display_function, path, display_title):
        self.path, self.display_title, self.ui_display_function = path, display_title, ui_display_function or {}
    
    def __str__(self): return self.display_title
    def __eq__(self, other): return isinstance(other, Route) and self.path == other.path

class PanelHistory:
    def __init__(self, initial=None):
        self.entries, self.index = [], -1
        if initial: self.push(initial)

    def push(self, entry):
        if isinstance(entry, str):
            entry = Route(None, f"/{entry.lower()}", entry)
        if self.index < len(self.entries) - 1:
            self.entries = self.entries[:self.index + 1]
        self.entries.append(entry)
        self.index = len(self.entries) - 1

    def current(self): return self.entries[self.index] if 0 <= self.index < len(self.entries) else None
    def can_back(self): return self.index > 0
    def can_forward(self): return self.index < len(self.entries) - 1
    
    def back(self):
        if self.can_back():
            self.index -= 1
            return self.entries[self.index]
    
    def forward(self):
        if self.can_forward():
            self.index += 1
            return self.entries[self.index]

class PanelManager:
    def __init__(self, main):
        self.root = main.root
        self.main = main  # Store reference to main
        self.panels, self.active_id, self.page_cache = {}, None, {}

        self.topbar = ctk.CTkFrame(self.root)
        self.topbar.pack(fill="x")
        self.switcher = ctk.CTkFrame(self.topbar)
        self.switcher.pack(side="left", padx=5, pady=2)
        
        self.body_container = ctk.CTkFrame(self.root)
        self.body_container.pack(expand=True, fill="both")

    def create_panel(self, initial_route, parent_id=None):
        panel_id = str(uuid.uuid4())
        # Store both page content and frame button content
        self.page_cache[panel_id] = {'content': {}, 'frame_buttons': {}}

        frame = ctk.CTkFrame(self.body_container)
        frame.pack_forget()

        # Create header with frame button container
        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x")
        
        # Left side navigation
        nav_left = ctk.CTkButton(header, text="←", width=40, command=lambda: self.back(panel_id), font=self.main.font_button)
        nav_left.pack(side="left", padx=(6,4), pady=6)
        nav_right = ctk.CTkButton(header, text="→", width=40, command=lambda: self.forward(panel_id), font=self.main.font_button)
        nav_right.pack(side="left", padx=(0,8), pady=6)
        
        # Center title
        title_label = ctk.CTkLabel(header, text="", anchor="w")
        title_label.pack(pady=10)
        
        # Right side frame button - positioned with place()
        frame_button = ctk.CTkFrame(header, width=450, height=74, fg_color="transparent")
        frame_button.place(relx=1.0, x=-10, y=0, anchor="ne")
        frame_button.pack_propagate(False)
        
        ui_content = ctk.CTkFrame(frame)
        ui_content.pack(expand=True, fill="both")

        history = PanelHistory()
        if parent_id in self.panels:
            parent_hist = self.panels[parent_id]["history"]
            history.entries, history.index = parent_hist.entries.copy(), parent_hist.index

        self.panels[panel_id] = {
            "frame": frame, 
            "header": header, 
            "title_label": title_label,
            "nav_left": nav_left, 
            "nav_right": nav_right, 
            "content": ui_content, 
            "frame_button": frame_button,
            "history": history
        }
        
        self.show_page(panel_id, initial_route, push=True)
        self._switch_to(panel_id)
        return panel_id

    def close_panel(self, panel_id):
        if panel_id not in self.panels:
            return
        was_active = panel_id == self.active_id
        self.panels.pop(panel_id)["frame"].destroy()
        self.page_cache.pop(panel_id, None)
        
        if was_active:
            next_id = next(iter(self.panels.keys()), None)
            if next_id: self._switch_to(next_id)
        self._update_switcher()

    
    def show_page(self, panel_id, route, push=False):
        if panel_id not in self.panels:
            return
        
        panel = self.panels[panel_id]
        
        # Build hierarchical path
        if push and panel["history"].current():
            current_path = panel["history"].current().path
            # Create new route with concatenated path
            hierarchical_path = f"{current_path}/{route.path.lstrip('/')}"
            route = Route(route.ui_display_function, hierarchical_path, route.display_title)
        
        if push: panel["history"].push(route)

        # Update title
        panel["title_label"].configure(text=f"{route.display_title}", font=self.main.font_title)

        # Handle main content
        for widget in panel["content"].winfo_children():
            widget.pack_forget()
            
        for w in panel["frame_button"].winfo_children():
            w.pack_forget()                       # instead of pack_forget()

        # Create or restore content
        if route.path not in self.page_cache[panel_id]['content']:
            self._create_page_content(panel_id, route, panel["content"])
            self.main.ui_manager.update_binding(panel["header"])
            self.main.ui_manager.update_window_state(panel["header"])

        # Show cached main content
        self.page_cache[panel_id]['content'][route.path].pack(expand=True, fill="both")
        
        if route.path in self.page_cache[panel_id]['frame_buttons']:
            fb_content = self.page_cache[panel_id]['frame_buttons'][route.path]
            fb_content.pack(in_=panel["frame_button"], expand=True, fill="both")

            
            # Force immediate update
            panel["frame_button"].update_idletasks()
            fb_content.update_idletasks()
            
        self._update_nav_buttons(panel_id)
        self._update_switcher()
        print("show_page", panel["history"].entries, "\n",
            panel["history"].entries[panel["history"].index].path, panel["history"].index)
        for entry in panel["history"].entries:
            print("path", entry.path)    
    
    def _create_page_content(self, panel_id, route, parent_frame):
        # print("create page content", route.path, route.ui_display_function, route.display_title)
        page_frame = ctk.CTkFrame(parent_frame)
        
        frame_button_content = ctk.CTkFrame(self.panels[panel_id]["frame_button"], fg_color="transparent")
        
        if callable(route.ui_display_function):
            # print(f"DEBUG: Calling UI function...")
            route.ui_display_function(panel_id, frame_button_content, page_frame)
            # print(f"DEBUG: UI function completed")
        
        # Cache both frames
        self.page_cache[panel_id]['content'][route.path] = page_frame
        self.page_cache[panel_id]['frame_buttons'][route.path] = frame_button_content
        
        
        
        

    def back(self, panel_id):
        if panel_id in self.panels and (route := self.panels[panel_id]["history"].back()):
            self.show_page(panel_id, route, push=False)

    def forward(self, panel_id):
        if panel_id in self.panels and (route := self.panels[panel_id]["history"].forward()):
            self.show_page(panel_id, route, push=False)

    def _open_in_new_panel_from(self, from_panel_id, target_route):
        self._switch_to(self.create_panel(initial_route=target_route, parent_id=from_panel_id))

    def _update_nav_buttons(self, panel_id):
        if panel_id not in self.panels:
            return
        panel, hist = self.panels[panel_id], self.panels[panel_id]["history"]
        panel["nav_left"].configure(state="normal" if hist.can_back() else "disabled")
        panel["nav_right"].configure(state="normal" if hist.can_forward() else "disabled")

    def _update_switcher(self):
        for widget in self.switcher.winfo_children():
            widget.destroy()

        for pid, panel in self.panels.items():
            current_route = panel["history"].current()
            title = current_route.display_title if current_route else "New"
            
            row = ctk.CTkFrame(self.switcher)
            row.pack(side="left", padx=2, pady=2)

            btn = ctk.CTkButton(row, text=title[:12], width=90, command=lambda p=pid: self._switch_to(p), font=self.main.font_button)
            if pid == self.active_id:
                btn.configure(fg_color="green")
            btn.pack(side="left")

            ctk.CTkButton(row, text="✕", width=30, command=lambda p=pid: self.close_panel(p), font=self.main.font_button).pack(side="left", padx=(4,0))

    def _switch_to(self, panel_id):
        if panel_id not in self.panels:
            return
        if self.active_id in self.panels:
            self.panels[self.active_id]["frame"].pack_forget()
        
        self.active_id = panel_id
        self.panels[panel_id]["frame"].pack(expand=True, fill="both")
        self._update_nav_buttons(panel_id)
        self._update_switcher()

      

    
class ComparisonMain(Main):
    def __init__(self, root):
        self.root = root
        
        # If this is a subclass of another class, call the parent's __init__
        super().__init__(root)

    def __del__(self):
        # Close database connections
        if hasattr(self, "db1"):
            self.db1.close()
        if hasattr(self, "db2"):
            self.db2.close()

    def show_difference(self, back_function):
        frame = ctk.CTkFrame(self.root)
        frame.pack(fill=ctk.BOTH, expand=True, padx=20, pady=20)

        text_widget = ctk.CTkTextbox(frame, wrap=ctk.WORD, font=("Courier", 12))
        text_widget.pack(side=ctk.LEFT, fill=ctk.BOTH, expand=True)

        scrollbar = ctk.CTkScrollbar(frame, command=text_widget.yview)
        scrollbar.pack(side=ctk.RIGHT, fill=ctk.Y)

        text_widget.configure(yscrollcommand=scrollbar.set)

        differences = self.get_differences()
        text_widget.insert(ctk.END, differences)

        text_widget.configure(state=ctk.DISABLED)

        back_button = ctk.CTkButton(
            self.root, 
            text="Back", 
            command=back_function, 
            font=self.font_button
        )
        back_button.pack(pady=10)

    def get_differences(self):
        cursor1 = self.db1.cursor()
        cursor2 = self.db2.cursor()

        cursor1.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [table[0] for table in cursor1.fetchall()]

        differences = ""

        for table in tables:
            cursor1.execute(f"SELECT * FROM {table}")
            rows1 = cursor1.fetchall()

            cursor2.execute(f"SELECT * FROM {table}")
            rows2 = cursor2.fetchall()

            cursor1.execute(f"PRAGMA table_info({table})")
            columns = [col[1] for col in cursor1.fetchall()]

            differences += f"\n\n--- Table '{table}' ---\n"

            rows_dict1 = {row[0]: row for row in rows1}
            rows_dict2 = {row[0]: row for row in rows2}

            all_keys = set(rows_dict1.keys()) | set(rows_dict2.keys())

            for key in all_keys:
                row1 = rows_dict1.get(key, [None] * len(columns))
                row2 = rows_dict2.get(key, [None] * len(columns))

                if row1 != row2:
                    differences += f"\nRow with ID {key}:\n"
                    for col, val1, val2 in zip(columns, row1, row2):
                        if val1 != val2:
                            differences += f"{col}: {val2} -> {val1}\n"
                        else:
                            differences += f"{col}: {val2}\n"
                    differences += "-" * 40 + "\n"

        return differences if differences else "No differences found between the databases."
  
    
if __name__ == "__main__":
    # for (db_name, access_name) in [("anime", "Anime"), ("comic", "BD"), ("film", "Film"), ("manga", "Manga"), ("novel","Roman"), ("tv_series", "Série"), ("video_game", "Jeux Video")]: # ("anime", "Anime"), ("video_game", "Jeux Video"), ("film", "Film"), ("tv_series", "Série"), ("manga", "Manga"), ("comic", "BD"), ("novel","Roman")
    #     initialization = DB_initialization(db_name, access_name, create_and_import_the_DB_bool=True)
    
    root = ctk.CTk()
    # app = Main(root, db_name="artwork")
    app = ComparisonMain(root)
    app.run()