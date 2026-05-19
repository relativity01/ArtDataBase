
# parent_color = scroll_frame.cget("fg_color") 
# image.open(img) -> image.open(io.BytesIO(img)) & Db ini : image_byte = self._path_to_byte(image_path)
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
import myjdapi

import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
utils_directory = os.path.join(current_directory, "Utils")
sys.path.insert(1, utils_directory)
sys.path.insert(1, current_directory)

### TODO check for error in website ("artstation" should be in the url etc)
### TODO artstation : https://fanelia.artstation.com/ not www.artstation.com/fanelia (do the same thing with tumblr)
### TODO top priority Patreon, twitch, youtube or other to buy
### TODO long term : query pour verif si pas de pb genre (enc cours pour vrai faux)
### TODO optimiser
### TODO create a code that fill the id void  (no more 1->3->9 ...) berefull with bitable

from DB_utils import Table, DB, print_all_tables_and_columns
from AutocompleteCombobox import StyledAutocompleteCombobox, ImageAutocompleteCombobox, idStyledAutocompleteCombobox
from DB_initialization import DB_initialization
from Utils import is_path, resize_image, get_text_width
from Dl_work import Dl_work

class Main:
    def __init__(self, master, db_name):
        self.master = master
        self.master_history = []
        self.db_name = db_name
        self.navigation_manager = NavigationManager()
        self.db_manager = DatabaseManager(self.db_name)
        self.ui_manager = UIManager(self, self.navigation_manager, self.db_manager)

        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font

        self.show_test_scaling()
        
    def initialisation(self, new_window=False):
        print("initialisation", self.master)
        self.navigation_manager = NavigationManager(new_window=new_window)
        self.db_manager = DatabaseManager(self.db_name)
        self.dl_work = Dl_work(self)
        self.ui_manager = UIManager(self, self.navigation_manager, self.db_manager, scaling=self.scaling)
        self.button_manager = ButtonManager(self, self.db_manager, self.ui_manager)
        self.utils = Utils(self.db_manager)
        self.query_joiner = SQLQueryJoiner(self.utils)
        self.list_of_table_name_with_displayed_bitable = ["work", "artist", "convention"]
        self.add_edit_manager = AddEditManager(self, self.navigation_manager, self.utils, self.db_manager, self.ui_manager, self.button_manager)
        self.tk_manager = ToolkitManager(self, self.navigation_manager, self.ui_manager, self.button_manager, self.db_manager, self.add_edit_manager)
        self.display_manager = DisplayManager(self, self.navigation_manager, self.utils, self.query_joiner, self.db_manager, self.ui_manager, self.button_manager, self.add_edit_manager, self.tk_manager, self.scaling)
        ctk.set_appearance_mode(self.appearance_mode)
        return self

    def create_edit_work_button(self, frame):
        query = '''
            SELECT i.id_work, i.work, a.artist 
            FROM work i
            JOIN artist a ON i.id_artist = a.id_artist
            ORDER BY i.id_work DESC
        '''
        self.add_edit_manager.edit_work_from_cbbx(frame, query, 100, "work")

    def create_edit_artist_button(self, frame):
        query = '''
            SELECT id_artist, artist 
            FROM artist 
        '''
        self.add_edit_manager.edit_text_from_cbbx(frame, query)
        
    def create_edit_button_helper(self, table_name, frame):
        query = f'''
            SELECT id_{table_name}, {table_name} 
            FROM {table_name} 
        '''
        self.add_edit_manager.edit_text_from_cbbx(frame, query)
        
    def create_edit_convention_button(self, frame):
        query = self.button_manager.dropdown_convention_query()
        self.add_edit_manager.edit_text_from_cbbx(frame, query)

    def show_test_scaling(self):
        self.ui_manager.clear() 
        frame = ctk.CTkFrame(self.master, fg_color="transparent")
        frame.pack(expand=True)
        label = ctk.CTkLabel(frame, text="Ce texte doit toucher les deux extrémités", font=("Helvetica", 106))
        label.pack(anchor="center", pady=40)
        
        self.scaling_and_appearance(frame)
        
        validate_button = ctk.CTkButton(frame, text="Confirm", font=("Helvetica", 40), command= lambda : self.show_choose_db(), corner_radius=20, border_spacing=20)
        validate_button.pack(side="bottom", pady=50)

    def show_choose_db(self):
        self.ui_manager.clear() 
        self.initialisation(new_window=True) #first instance of windows manager is useless but no pb (it's the easier way to deal with a bug of mine)
        
        frame_home = ctk.CTkFrame(self.master, fg_color="transparent")
        frame_home.pack(fill="x", pady=(20, 20))
        
        choose_db_button = ctk.CTkButton(
            frame_home, 
            command=lambda: self.show_test_scaling(),
            text="Initialisation",
            font=self.font_title,
            corner_radius=20,
            border_spacing=20,
            width=400
        )
        choose_db_button.pack()

        button_groups = {
            "Artist": lambda: self.show_artist(),
        }
        
        self.navigation_manager.navigate_to(self.show_menu_helper, button_groups, show_choose_db=True)


    def show_artist(self):
        self.ui_manager.clear()
        
        home_frame = ctk.CTkFrame(self.master)
        home_frame.pack(fill=ctk.BOTH, expand=True)

        home_frame.grid_columnconfigure(0, weight=1, uniform="col")
        home_frame.grid_columnconfigure(1, weight=1, uniform="col")
        home_frame.grid_columnconfigure(2, weight=1, uniform="col")
        home_frame.grid_rowconfigure(0, weight=1)

        self.left_button = ctk.CTkButton(home_frame, text="Query", font=("Arial", 100), command=lambda: self.show_artist_query(), corner_radius=0)
        self.left_button.grid(row=0, column=0, sticky="nsew")

        self.middle_button = ctk.CTkButton(home_frame, text="Table", font=("Arial", 100), command=lambda: self.show_artist_table(), corner_radius=0)
        self.middle_button.grid(row=0, column=1, sticky="nsew")

        self.right_button = ctk.CTkButton(home_frame, text="Diff", font=("Arial", 100), command=lambda: self.show_artist_difference(), corner_radius=0)
        self.right_button.grid(row=0, column=2, sticky="nsew")

    def show_artist_difference(self): return
           
    def show_artist_table(self, second_page=None, new_window=None):
        button_groups = {
            "Work ": {
                "Work": {
                    "Add Work": lambda: self.add_edit_manager.show_add_item("work"),
                    "Display Work Int": lambda: self.display_manager.show_display_work(mouse_over=True, click_callback=True),
                    "Display Work": lambda: self.display_manager.show_display_work(mouse_over=False, click_callback=False),
                    # "Edit Work": self.create_edit_work_button
                },
                "Work Type": {
                    "Add Work Type": lambda: self.add_edit_manager.show_add_item("work_type"),
                    "Display Work Type": lambda: self.display_manager.show_display_helper('work_type', mouse_over=False, click_callback=True),
                    "Edit Work Type": lambda frame: self.create_edit_button_helper("work_type", frame) 
                },
                "Size": {
                    "Add Size": lambda: self.add_edit_manager.show_add_item("size"),
                    "Display Size": lambda: self.display_manager.show_display_helper('size', mouse_over=False, click_callback=True),
                    "Edit Size": lambda frame: self.create_edit_button_helper("size", frame) 
                },
                "To Draw": {
                    "Add To Draw": lambda: self.add_edit_manager.show_add_item("to_draw"),
                    "Display To Draw": lambda: self.display_manager.show_display_helper('to_draw', mouse_over=False, click_callback=True),
                    "Edit To Draw": lambda frame: self.create_edit_button_helper("to_draw", frame) 
                },
                "Other Use": {
                    "Add Other Use": lambda: self.add_edit_manager.show_add_item("other_use"),
                    "Display Other Use": lambda: self.display_manager.show_display_helper('other_use', mouse_over=False, click_callback=True),
                    "Edit Other Use": lambda frame: self.create_edit_button_helper("other_use", frame) 
                },
                "Visual Description": {
                    "Ambiance": {
                        "Add Ambiance": lambda: self.add_edit_manager.show_add_item("ambiance"),
                        "Display Ambiance": lambda: self.display_manager.show_display_helper('ambiance', mouse_over=False, click_callback=True),
                        "Edit Ambiance": lambda frame: self.create_edit_button_helper("ambiance", frame)
                    },
                    "Aesthetic": {
                        "Add Aesthetic": lambda: self.add_edit_manager.show_add_item("aesthetic"),
                        "Display Aesthetic": lambda: self.display_manager.show_display_helper('aesthetic', mouse_over=False, click_callback=True),
                        "Edit Aesthetic": lambda frame: self.create_edit_button_helper("aesthetic", frame)
                    },
                    "Subject": {
                        "Add Subject": lambda: self.add_edit_manager.show_add_item("subject"),
                        "Display Subject": lambda: self.display_manager.show_display_helper('subject', mouse_over=False, click_callback=True),
                        "Edit Subject": lambda frame: self.create_edit_button_helper("subject", frame)
                    },
                    "Scene": {
                        "Add Scene": lambda: self.add_edit_manager.show_add_item("scene"),
                        "Display Scene": lambda: self.display_manager.show_display_helper('scene', mouse_over=False, click_callback=True),
                        "Edit Scene": lambda frame: self.create_edit_button_helper("scene", frame)
                    },
                    "Technique": {
                        "Add Technique": lambda: self.add_edit_manager.show_add_item("technique"),
                        "Display Technique": lambda: self.display_manager.show_display_helper('technique', mouse_over=False, click_callback=True),
                        "Edit Technique": lambda frame: self.create_edit_button_helper("technique", frame)
                    },
                    "Tag": {
                        "Add Tag": lambda: self.add_edit_manager.show_add_item("tag"),
                        "Display Tag": lambda: self.display_manager.show_display_helper('tag', mouse_over=False, click_callback=True),
                        "Edit Tag": lambda frame: self.create_edit_button_helper("tag", frame)
                    },
                    "Pg": {
                    "Add PG": lambda: self.add_edit_manager.show_add_item("PG"),
                    "Display PG": lambda: self.display_manager.show_display_helper('PG', mouse_over=False, click_callback=True),
                    "Edit PG": lambda frame: self.create_edit_button_helper("PG", frame) 
                    },
                    "Fanart": {
                    "Add Fanart": lambda: self.add_edit_manager.show_add_item("fanart"),
                    "Display Fanart": lambda: self.display_manager.show_display_helper('fanart', mouse_over=False, click_callback=True),
                    "Edit Fanart": lambda frame: self.create_edit_button_helper("fanart", frame) 
                    },
                },
            } ,  
            "Artist ": {
                "Artist": {
                    "Add Artist": lambda: self.add_edit_manager.show_add_item("artist"),
                    "Display Artist Int": lambda: self.display_manager.show_display_artist(mouse_over=True, click_callback=True),
                    "Edit Artist": lambda frame: self.create_edit_button_helper("artist", frame)   
                },
                "Production": {
                    "Add Production": lambda: self.add_edit_manager.show_add_item("production"),
                    "Display Production": lambda: self.display_manager.show_display_helper('production', mouse_over=False, click_callback=True),
                    "Edit Production": lambda frame: self.create_edit_button_helper("production", frame)
                },
                "Site": {
                    "Add Site": lambda: self.add_edit_manager.show_add_item("site"),
                    "Display Site": lambda: self.display_manager.show_display_helper('site', mouse_over=False, click_callback=True),
                    "Edit Site": lambda frame: self.create_edit_button_helper("site", frame)
                },
            },
            "Convention ": {
                "Convention": {
                    "Add Convention": lambda: self.add_edit_manager.show_add_item("convention"),
                    "Display Conv": lambda: self.display_manager.show_display_convention(mouse_over=False, click_callback=True),
                    "Edit Conv": self.create_edit_convention_button,
                },
                "Convention Name": {
                    "Add Conv Name": lambda: self.add_edit_manager.show_add_item("convention_name"),
                    "Display Conv Name": lambda: self.display_manager.show_display_helper('convention_name', mouse_over=False, click_callback=True),
                    "Edit Conv Name": lambda frame: self.create_edit_button_helper("convention_name", frame)    
                },
            },
        }
        
        self.navigation_manager.navigate_to(self.show_menu_helper, button_groups, second_page=second_page, new_window=new_window)     
        
    def show_artist_query(self, second_page=None):
        button_groups = {
            "Best Work": lambda: self.display_manager.show_best_works(mouse_over=True, click_callback=True),
            "Error / To complete" : {
                "Work rating interface": lambda: self.display_manager.show_best_works(change_rating=True, click_callback=True),
                "Work without Path": lambda: self.display_manager.show_work_without_path(mouse_over=False, click_callback=True),
                "Work without Rating": lambda: self.display_manager.show_work_without_rating(mouse_over=False, click_callback=True),
                "Work without Rating to draw but to draw": lambda: self.display_manager.show_work_without_rating_to_draw(mouse_over=False, click_callback=True),
                "Artist without Rating": lambda: self.display_manager.show_artist_without_rating(mouse_over=False, click_callback=True),
                "Association url to website": lambda: self.display_manager.show_bad_association_url_to_website(mouse_over=False, click_callback=True),
                },
            "Program" : {
                "Pg Opening Artists Website" : lambda: self.display_manager.opening_artist_website(),
                "Pg Download Work" : lambda: self.dl_work.dl_work(),
                "Pg Delete Unreferenced Files" : lambda: self.display_manager.delete_unreferenced_files() #files in directory that are not link with any path in the DB
                },
        }
        
        self.navigation_manager.navigate_to(self.show_menu_helper, button_groups, second_page=second_page)


    def show_menu_helper(self, button_groups, second_page=None, show_choose_db=False, new_window=None):     
        if new_window is None : new_window=self.master
        def wrap_command(cmd):
            if callable(cmd):
                return lambda: self.navigation_manager.navigate_to(cmd)
            elif isinstance(cmd, dict):
                return lambda: self.navigation_manager.navigate_to(self.show_menu_helper, cmd)
            else:
                return cmd  # If it's not a function or dict, return as is
        
        if not show_choose_db:     
            print(new_window, self.master)    
            frame_home = ctk.CTkFrame(new_window, fg_color="transparent")    
            if new_window==self.master : self.ui_manager.clear()    

            # Creating a frame for the "Choose DB" button
            frame_home = ctk.CTkFrame(new_window, fg_color="transparent")
            frame_home.pack(fill="x", pady=(20, 20))
            
            button_frame = ctk.CTkFrame(frame_home, fg_color="transparent")
            button_frame.pack()
            
            def find_key_in_nested_dict(dictionary, target_key):
                """
                Recursively search for a key in a nested dictionary and return its value.
                
                Args:
                    dictionary (dict): The nested dictionary to search in
                    target_key (str): The key to search for
                
                Returns:
                    The value associated with the key if found, None otherwise
                """
                if not isinstance(dictionary, dict):
                    return None
                    
                for key, value in dictionary.items():
                    if key == target_key:
                        return value
                        
                    if isinstance(value, dict):
                        result = find_key_in_nested_dict(value, target_key)
                        if result is not None:
                            return result
                            
                return None
            
            if second_page : button_groups = find_key_in_nested_dict(button_groups, second_page)
            
            # "Choose DB" button
            choose_db_button = ctk.CTkButton(
                button_frame, 
                command=lambda: self.navigation_manager.navigate_to(self.show_choose_db),
                text="Choose DB",
                font=self.font_title,
                corner_radius=20,
                border_spacing=20,
                width=400
            )
            choose_db_button.grid(row=0, column=0, padx=10)
            
            # "Back" button
            back_button = ctk.CTkButton(
                button_frame, 
                text="Back", 
                command=lambda : self.navigation_manager.go_back(), 
                font=self.font_title,
                corner_radius=20,
                border_spacing=20,
                width=400
            )
            back_button.grid(row=0, column=1, padx=10)
        
        scrollable_frame = ctk.CTkScrollableFrame(new_window)
        scrollable_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        # Create buttons with fixed height
        for i, (group_name, buttons) in enumerate(button_groups.items()):
            col = i % 2
            row = i // 2
            
            group_frame = ctk.CTkFrame(scrollable_frame, fg_color="transparent", height=200)  # Fixed height Frame
            group_frame.grid(row=row, column=col, padx=30, pady=20, sticky="nsew")
            
            if isinstance(buttons, dict):
                button = ctk.CTkButton(
                    group_frame, 
                    text=group_name, 
                    command=wrap_command(buttons),
                    font=self.font_title,
                    corner_radius=20,
                    border_spacing=20,
                    width=400,
                    height=200  # Fixed button height
                )
                button.pack(pady=5, fill="both", expand=True)
            else:
                if group_name.startswith("Pg"):
                    button = ctk.CTkButton(
                        group_frame, 
                        text=group_name, 
                        command=buttons,
                        font=self.font_title,
                        corner_radius=20,
                        border_spacing=20,
                        width=400,
                        height=200  # Fixed button height
                    )
                    button.pack(pady=5, fill="both", expand=True)
                elif "Edit" in group_name:
                    buttons(group_frame)  # Assuming this is a function that creates buttons
                else:
                    button = ctk.CTkButton(
                        group_frame, 
                        text=group_name, 
                        command=wrap_command(buttons),
                        font=self.font_title,
                        corner_radius=20,
                        border_spacing=20,
                        width=400,
                        height=200  # Fixed button height
                    )
                    button.pack(pady=5, fill="both", expand=True)


        # Configure columns to have equal weight()
        scrollable_frame.grid_columnconfigure(0, weight=1, uniform="col")
        scrollable_frame.grid_columnconfigure(1, weight=1, uniform="col")
        
        # Configure rows to expand
        for i in range(len(button_groups) // 2 + len(button_groups) % 2):
            scrollable_frame.grid_rowconfigure(i, weight=1)



    def change_master(self, new_master):
        self.master_history += [self.master]
        self.master = new_master
        main = self.initialisation(new_window=True)
        return main
        
    def comeback_master(self):
        self.master = self.master_history.pop()
        print("new_window=False")
        self.initialisation(new_window=False)
        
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
        self.master.mainloop()
            
class NavigationManager:
    _instances = []  # Class variable to store all navigation instances

    def __init__(self, new_window=True):
        if new_window:
            print("new window", "\n")
            # Create a new history list for new window
            self.history = []
            self.current_page = None
            self.current_args = None
            self.current_kwargs = None
            NavigationManager._instances.append(self)
        else:
            print("remove window", "\n")
            # Remove the last instance
            if len(NavigationManager._instances) >= 1:
                print("Remove the last instance")
                NavigationManager._instances.pop()  # Remove last window
            
            # Get history from the previous window (if it exists)
            if NavigationManager._instances:
                print("Get history from the previous window")
                previous = NavigationManager._instances[-1]
                self.history = previous.history.copy()
                self.current_page = previous.current_page
                self.current_args = previous.current_args
                self.current_kwargs = previous.current_kwargs
            else:
                print("Start Fresh")
                # If no previous window exists, start fresh
                self.history = []
                self.current_page = None
                self.current_args = None
                self.current_kwargs = None
        
        print("__init__", "\n", NavigationManager._instances)
        for index, instance in enumerate(NavigationManager._instances):
            print(index, "instance.history", instance.history,"\n", "instance.current_page", instance.current_page, instance.current_args,"\n","\n")

    def navigate_to(self, page_function, *args, **kwargs):
        print("pre_navigate_to", page_function, "\n", NavigationManager._instances)
        for index, instance in enumerate(NavigationManager._instances):
            print(index, "instance.history", instance.history,"\n", "instance.current_page", instance.current_page, instance.current_args,"\n")
        if self.current_page:
            self.history.append((self.current_page, self.current_args, self.current_kwargs))
        self.current_page = page_function
        self.current_args = args
        self.current_kwargs = kwargs
        page_function(*args, **kwargs)
        print("navigate_to", "\n", NavigationManager._instances)
        for index, instance in enumerate(NavigationManager._instances):
            print(index, "instance.history", instance.history,"\n", "instance.current_page", instance.current_page, instance.current_args,"\n","\n")

    def go_back(self):
        if self.history:
            previous_page, args, kwargs = self.history.pop()
            self.current_page = previous_page
            self.current_args = args
            self.current_kwargs = kwargs
            previous_page(*args, **kwargs)
            print(self.history)

        else:
            print("No previous page in history")
        print("go_back", "\n", NavigationManager._instances)
        for index, instance in enumerate(NavigationManager._instances):
            print(index, "instance.history", instance.history,"\n", "instance.current_page", instance.current_page, instance.current_args,"\n","\n")

    def refresh(self):
        if self.current_page:
            self.current_page(*self.current_args, **self.current_kwargs)
        print("refresh", "\n", NavigationManager._instances)
        for index, instance in enumerate(NavigationManager._instances):
            print(index, "instance.history", instance.history,"\n", "instance.current_page", instance.current_page, instance.current_args,"\n","\n")

    def clear_history(self):
        self.history.clear()
        self.current_page = None
        self.current_args = None
        self.current_kwargs = None
        # print("clear_history", "\n", NavigationManager._instances, "\n", self.history, "\n","\n")

class ButtonManager:
    def __init__(self, main, db_manager, ui_manager):
        self.base_path = current_directory
        
        self.main = main
        self.master = main.master
        self.db_manager = db_manager
        self.ui_manager = ui_manager
        self.path = db_manager.path
        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font

    def create_cbbx_from_table_name(self, frame, table_name, all_item=False, pack=True, **kwargs):
        if table_name == "convention":
            item_data = self.db_manager.cursor.execute(self.dropdown_convention_query()).fetchall()
        else:
            query = f"SELECT id_{table_name}, {table_name} FROM {table_name} ORDER BY {table_name}"
            if table_name == "PG" : query = query.replace(f'ORDER BY {table_name}', "")
            item_data = self.db_manager.cursor.execute(query).fetchall()
                
        if all_item:
            item_main_value = ["All"] + [row[1] for row in item_data]
            item_id = ["ALL"] + [row[0] for row in item_data]
        else:
            item_main_value = [row[1] for row in item_data]
            item_id = [row[0] for row in item_data]

        artist_combobox = idStyledAutocompleteCombobox(frame, values=[item_main_value, item_id], font=self.default_font, dropdown_in_frame=False, **kwargs)
        if pack: artist_combobox.pack(side="left", padx=5, fill="x", expand=True)
        return artist_combobox
    
    def dropdown_convention_query(self):
        query = """
            SELECT 
                convention.id_convention,
                convention_name.convention_name || ', ' || convention.date
            FROM convention
            JOIN convention_name ON convention_name.id_convention_name = convention.id_convention_name
            ORDER BY convention_name.convention_name, convention.date DESC
        """
        return (query)
    
    def clickable_url(self, frame, url):
        button = ctk.CTkButton(frame, text=f"Internet", command=lambda : webbrowser.open(url), font=self.default_font)
        return(button)

    def show_in_new_window(self):
        new_window_toplevel = ctk.CTkToplevel(master=self.master)
        new_window_toplevel.grab_set()  
        new_window_toplevel.geometry("800x600")
        
        main = self.main.change_master(new_window_toplevel)            
        
        def on_closing():
            print("comeback_master")
            self.main.comeback_master()
            new_window_toplevel.destroy()

        # Bind the on_closing function to window close event
        new_window_toplevel.protocol("WM_DELETE_WINDOW", on_closing)
        return new_window_toplevel, main

    def open_image_full_via_windows_app(self, event, relative_path):
        if event.num == 3:  # Right click
            file_path = os.path.join(self.base_path, relative_path)
            if os.path.exists(file_path):
                try:
                    work = Image.open(file_path)
                    work.show()  # Opens in default viewer
                    pyautogui.press('f11')
                except Exception as e:
                    print(f"Error opening image: {e}")
            else:
                print(f"File {file_path} does not exist.")



class AddEditManager:
    def __init__(self, main, navigation_manager, utils, db_manager, ui_manager, button_manager):
        self.base_path = current_directory
        
        self.main = main
        self.master = self.main.master
        self.navigation_manager = navigation_manager
        self.utils = utils
        self.db_manager = db_manager
        self.ui_manager = ui_manager
        self.button_manager = button_manager
        
        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font
        
        self.field_positions = self.db_manager.field_positions
        self.field_conditions = self.db_manager.field_conditions

        self.ctklable_width = 250    
        self.path = self.db_manager.path
        
    def _show_add_edit_item(self):
        self.add_item_entries = {}
        self.L_delete_if_photography = []
        self.L_delete_if = []
        self.ui_manager.clear()
        self.ui_manager.classical_display(scrollable_frame=True)
        self.frame_main_content = self.ui_manager.frame_main_content
        self.frame_title = self.ui_manager.frame_title
        self.frame_button = self.ui_manager.frame_button

    def show_add_item(self, table_name):
        self._show_add_edit_item()
        self.ui_manager.title(f"Add {self.utils.table_name_to_name(table_name)}")
        self.create_form(table_name)
        self.create_action_buttons(table_name)

    def show_edit_item(self, table_name, id, **kwargs):   
        # print("show_edit_item", self.ui_manager.master)
        self._show_add_edit_item()
        self.ui_manager.title(f"Edit {self.utils.table_name_to_name(table_name)}")
        item_data = self.utils.get_item_data(table_name, id)
        if item_data is None:
            print(f"{self.utils.table_name_to_name(table_name)} not found!")
            return
        self.create_form(table_name, item_data)
        self.create_action_buttons(table_name, id, **kwargs)
        self.delete_if_photography(table_name, id)
        self.delete_if_no_convention(table_name, id)


    def create_form(self, table_name, item_data=None):
        form_frame = ctk.CTkFrame(self.frame_main_content, fg_color="transparent")
        form_frame.pack(pady=10, padx=5, fill="x")
        self.first_media_field = True
        
        fields = list(self.field_positions[table_name].keys())
        self.add_item_entries[table_name] = {}
        for index, field in enumerate(fields):
            if not (item_data is None and index == 0):  # Skip ID field when adding
                self.create_field(form_frame, table_name, field, item_data)

        if table_name in self.main.list_of_table_name_with_displayed_bitable:
            self.handle_n_n_relations(form_frame, table_name, item_data)

        if table_name == "artist" and item_data is not None:
            id_artist = item_data[self.field_positions[table_name]["id_artist"]]  
            self.display_work_of_artists(table_name, id_artist)

    def create_field(self, form_frame, table_name, field, item_data, bitable_name=False):
        if self.utils.is_media_field(table_name, field):
            if self.first_media_field: 
                self.create_media_field(table_name, field, item_data, bitable_name=bitable_name)
                
                # Create a main grid for media fields
                self.media_grid = ctk.CTkFrame(self.frame_main_content)
                self.media_grid.pack(fill="both", expand=True, padx=10, pady=10)
                self.media_grid.grid_columnconfigure((0,1,2,3), weight=1)
                self.media_grid.grid_rowconfigure((0,1,2), weight=1)
                
                # Track media field positions
                self.media_grid_row = 0
                self.media_grid_col = 0
                self.first_media_field = False
                
            else:
                # Grid media fields
                grid_frame = ctk.CTkFrame(self.media_grid, corner_radius=10)
                grid_frame.grid(row=self.media_grid_row, 
                                column=self.media_grid_col, 
                                padx=5, pady=5, 
                                sticky="nsew")
                
                # Modify create_media_field to use grid frame
                self.create_media_field(table_name, field, item_data, container=grid_frame)
                
                # Update grid position
                self.media_grid_col += 1
                if self.media_grid_col > 3:
                    self.media_grid_col = 0
                    self.media_grid_row += 1
        
        else:
            row = ctk.CTkFrame(form_frame, fg_color="transparent")
            row.pack(fill="x", pady=5, padx=0)
            
            self.L_delete_if.append([table_name, field, row])

            label_frame = ctk.CTkFrame(row, fg_color=("gray81", "gray19"))
            label_frame.pack(side="left",  padx=5, pady=0)
            label = self.utils.field_name_to_name(table_name, field)
            ctk.CTkLabel(label_frame, text=label, width=self.ctklable_width, font=self.default_font).pack(padx=2, pady=2)

            value_frame = ctk.CTkFrame(row, fg_color=("gray81", "gray19"), corner_radius=8)
            value_frame.pack(side="left", fill="both", expand=True, padx=5)
            print(field)
            if self.utils.is_primary_key(table_name, field):
                self.create_primary_key_field(value_frame, table_name, field, item_data, bitable_name=bitable_name)
            elif self.utils.is_foreign_key(table_name, field):
                self.create_foreign_key_field(value_frame, table_name, field, item_data, bitable_name=bitable_name)
            elif self.utils.is_url_field(table_name, field):
                self.create_url_field(value_frame, table_name, field, item_data, bitable_name=bitable_name)
            elif self.utils.is_boolean_field(table_name, field):
                self.create_boolean_field(value_frame, table_name, field, item_data, bitable_name=bitable_name)
            else: self.create_regular_field(value_frame, table_name, field, item_data, bitable_name=bitable_name)

    def create_primary_key_field(self, row, table_name, field, item_data, bitable_name):
        entry = ctk.CTkLabel(row, text=str(item_data[self.field_positions[table_name][field]]), font=self.default_font)
        entry.pack(side="left", fill="x", padx=(5,0))
        if bitable_name : self.add_item_entries[table_name][field].append(entry)
        else : self.add_item_entries[table_name][field] = entry

    def create_url_field(self, row, table_name, field, item_data, bitable_name):
        if item_data : url = item_data[self.field_positions[table_name][field]]
        else : url = None
        button = self.button_manager.clickable_url(row, url)
        button.pack(side="left", fill="x", padx=5)
        self.create_regular_field(row, table_name, field, item_data, bitable_name)

    def create_foreign_key_field(self, row, table_name, field, item_data, bitable_name):
        foreign_table = field.split("id_")[1]
        entry = self.button_manager.create_cbbx_from_table_name(row, foreign_table, all_item=False)
        
        if item_data:
            foreign_value = self.get_foreign_key_value(
                foreign_table, 
                field, 
                item_data[self.field_positions[table_name][field]]
            )
            entry.set_with_id(str(foreign_value))
            
        entry.pack(side="left", expand=True, fill="x", padx=(5,0))
        
        if bitable_name:
            self.add_item_entries[table_name][field].append(entry)
        else:
            self.add_item_entries[table_name][field] = entry                       

        edit_button = ctk.CTkButton(
            row, 
            text="Edit", 
            command=lambda: self.main.show_artist_table(second_page=self.utils.table_name_to_name(foreign_table)), # no need navigate to, already used in def of show_artist_table 
            width=100, 
            font=self.default_font
        )

        edit_button.bind('<Button-2>', lambda event: self.main.show_artist_table(second_page=self.utils.table_name_to_name(foreign_table),
            new_window=self.button_manager.show_in_new_window()[0]))
        edit_button.pack(side="left", padx=5, pady=0)
        edit_button.pack(side="left", padx=5, pady=0)
           
    def get_foreign_key_value(self, table_name, field, id):
        if table_name=="convention":
            query = self.button_manager.dropdown_convention_query().split('ORDER')
            query = query[0].replace(f'{table_name}.id_{table_name},', '') + f"WHERE {table_name}.id_{table_name} = ?" + 'ORDER' + query[1]
        else : query = f"SELECT {table_name} FROM {table_name} WHERE {field} = ?"
        # print(query, (id,), self.db_manager.cursor.execute(query, (id,)).fetchone())
        data = self.db_manager.cursor.execute(query, (id,)).fetchone()[0]
        return data
    
    def create_boolean_field(self, row, table_name, field, item_data, bitable_name):
        var = ctk.BooleanVar()
        if item_data:
            var.set(bool(item_data[self.field_positions[table_name][field]]))
        checkbox = ctk.CTkCheckBox(row, text="", variable=var, font=self.default_font)
        checkbox.pack(side="left", padx=(5,0))
        if bitable_name : self.add_item_entries[table_name][field].append(var)
        else : self.add_item_entries[table_name][field] = var

    def create_media_field(self, table_name, field, item_data, preview_label=None, container=None, bitable_name=False):
        if container is None:
            container = ctk.CTkFrame(self.frame_main_content)
            container.pack(pady=10)
            
        # Use provided preview_label and container, or create default ones
        if preview_label is None:
            preview_label = ctk.CTkLabel(container, text="No work selected", width=200, height=200, font=self.font_button)
            preview_label.pack(pady=10)
        
        
        # Existing media field logic
        if item_data:
            selected_work_path = item_data[self.field_positions[table_name][field]]
        else : 
            selected_work_path = None
        if bitable_name:
            self.add_item_entries[table_name][field].append(selected_work_path)
        else:
            self.add_item_entries[table_name][field] = selected_work_path
            
        if selected_work_path : self.update_work_preview(selected_work_path, preview_label)
        
        # Button within the container
        button = ctk.CTkButton(container, 
                            text="Select Work", 
                            command=lambda: self.select_work(table_name, field, preview_label), 
                            font=self.font_button)
        button.pack(side="bottom", pady=5)

    def create_regular_field(self, row, table_name, field, item_data, bitable_name):
        entry = ctk.CTkEntry(row, font=self.default_font)
        if item_data:
            placeholder = str(item_data[self.field_positions[table_name][field]])
            if placeholder is None : placeholder = ""
            entry.insert(0, placeholder)
        entry.pack(side="left", expand=True, fill="x", padx=(5,0))
        if bitable_name : self.add_item_entries[table_name][field].append(entry)
        else : self.add_item_entries[table_name][field] = entry
    
    def handle_n_n_relations(self, form_frame, table_name, item_data):
        for bitable_name in self.utils.get_related_bitables(table_name):
            foreign_table_name = self.utils.get_foreign_table_name(bitable_name, table_name)
            self.create_n_n_relation_field(form_frame, bitable_name, table_name, foreign_table_name, item_data)

    def create_n_n_relation_field(self, form_frame, bitable_name, table_name, foreign_table_name, item_data):
        row = ctk.CTkFrame(form_frame, fg_color="transparent")
        row.pack(fill="x", pady=5, padx=0)

        label_frame = ctk.CTkFrame(row, fg_color=("gray81", "gray19"))
        label_frame.pack(side="left", anchor="n", padx=5, pady=5)
        label = self.utils.table_name_to_name(foreign_table_name)
        ctk.CTkLabel(label_frame, text=label, width=self.ctklable_width, font=self.default_font).pack(padx=2, pady=2)

        self.add_item_entries[bitable_name] = {}
        fields = list(self.field_positions[bitable_name].keys())
        for field in fields:
            self.add_item_entries[bitable_name][field] = []

        # Create a container for the entries
        entries_plus_container = ctk.CTkFrame(row, fg_color="transparent")
        entries_plus_container.pack(side="left", fill="x", expand=True, padx=(5,0), pady=0)
        
        entries_container = ctk.CTkFrame(entries_plus_container, fg_color="transparent")
        entries_container.pack(side="top", fill="x", expand=True, padx=0, pady=0)

        if item_data:
            related_items = self.get_related_items(table_name, foreign_table_name, item_data[0])
            if related_items == []:
                self.create_n_n_entry(entries_container, bitable_name, foreign_table_name)
            else:
                for related_item in related_items:
                    self.create_n_n_entry(entries_container, bitable_name, foreign_table_name, related_item)
        else : self.create_n_n_entry(entries_container, bitable_name, foreign_table_name)

        # Ajout d'un bouton pour créer une nouvelle entrée
        ctk.CTkButton(entries_plus_container, text="+", width=35, font=self.default_font, command=lambda: self.create_n_n_entry(entries_container, bitable_name, foreign_table_name)).pack(side="top", anchor="w", padx=(5,0), pady=0)

    def create_n_n_entry(self, container, bitable_name, foreign_table_name, related_item=None):
        new_container = ctk.CTkFrame(container, fg_color=("gray89", "gray11"))
        new_container.pack(fill="x", pady=(0,10), padx=(0,5))

        minus_frame = ctk.CTkFrame(new_container, fg_color="transparent", corner_radius=8)
        minus_frame.pack(side="left", anchor="n", pady=0)

        ctk.CTkButton(minus_frame, text="-", width=35, font=self.default_font, command=lambda: self.remove_n_n_entry(new_container, bitable_name, foreign_table_name, entry)).pack(side="left", padx=(5,0), pady=5)
        
        secondary_entry_frame = ctk.CTkFrame(new_container, fg_color="transparent", corner_radius=8)
        secondary_entry_frame.pack(side="left", fill="x", pady=0, expand=True)

        row = ctk.CTkFrame(secondary_entry_frame, fg_color="transparent")
        row.pack(fill="x", pady=0, padx=0)
        
        label_frame = ctk.CTkFrame(row, fg_color=("gray81", "gray19"))
        label_frame.pack(side="left", anchor="n", padx=5, pady=5)
        label = self.utils.table_name_to_name(foreign_table_name)
        ctk.CTkLabel(label_frame, text=label, width=self.ctklable_width, font=self.default_font).pack(padx=2, pady=2)

        value_frame = ctk.CTkFrame(row, fg_color="transparent")
        value_frame.pack(side="left", fill="both", expand=True, padx=5, pady=0)
        entry = self.button_manager.create_cbbx_from_table_name(value_frame, foreign_table_name, all_item=False)
        entry.pack(side="top", expand=True, fill="x", padx=0, pady=0)         

        edit_button = ctk.CTkButton(
            row, 
            text="Edit", 
            command=lambda: self.main.show_artist_table(second_page=self.utils.table_name_to_name(foreign_table_name)), # no need navigate to, already used in def of show_artist_table 
            width=100, 
            font=self.default_font
        )

        edit_button.bind('<Button-2>', lambda event: self.main.show_artist_table(second_page=self.utils.table_name_to_name(foreign_table_name),
            new_window=self.button_manager.show_in_new_window()[0]))
        edit_button.pack(side="left", padx=5, pady=0)
        edit_button.pack(side="left", padx=5, pady=0)

        if related_item:
            id_value, value = related_item[0], related_item[1]
            entry.set(value)
            entry.selected_id = id_value

            fields = list(self.field_positions[bitable_name].keys())
            for field in fields:
                if not self.utils.is_bitable_key(bitable_name, field):
                    self.create_field(secondary_entry_frame, bitable_name, field, related_item[2:], bitable_name=True)
        else:
            fields = list(self.field_positions[bitable_name].keys())
            for field in fields:
                if not self.utils.is_bitable_key(bitable_name, field):
                    self.create_field(secondary_entry_frame, bitable_name, field, None, bitable_name=True)

        self.add_item_entries[bitable_name][f"id_{foreign_table_name}"].append(entry)
        self.L_delete_if_photography.append([new_container, bitable_name, foreign_table_name, entry])

        return entry

    def remove_n_n_entry(self, row, bitable_name, foreign_table_name, entry):
        # Supprimer l'entrée de la liste
        index = self.add_item_entries[bitable_name][f"id_{foreign_table_name}"].index(entry)
        for field in self.add_item_entries[bitable_name].keys():
            table_name = self.utils.get_foreign_table_name(bitable_name, foreign_table_name)
            if not self.utils.is_primary_key(table_name, field):
                self.add_item_entries[bitable_name][field].pop(index)
        
        # Supprimer le widget row
        parent_frame = row.master  # Obtenir le frame parent
        row.destroy()
        
        # Vérifier si le parent n'a plus d'enfants
        remaining_children = parent_frame.winfo_children()
        if not remaining_children:  # Si plus aucun enfant
            parent_frame.destroy()  # Supprimer le frame parent


    def create_action_buttons(self, table_name, id=None, **kwargs):
        button_frame = ctk.CTkFrame(self.frame_main_content)
        button_frame.pack(pady=10)
        
        action = "Update" if id else "Add"
        if id : 
            ctk.CTkButton(button_frame, text=f"{action} {self.utils.table_name_to_name(table_name)}", 
                        command=lambda: self.handle_button_action(table_name, id, **kwargs), 
                        font=self.font_button).pack(side="left", padx=10)
        else: 
            ctk.CTkButton(button_frame, text=f"{action} {self.utils.table_name_to_name(table_name)}", 
                        command=lambda: self.handle_button_action(table_name, id, **kwargs), 
                        font=self.font_button).pack(side="left", padx=10)
        
        def quit(quit_callback): quit_callback()
        quit_callback = kwargs.get("opening_artist_website", None)
        if quit_callback : 
            site_button = ctk.CTkButton(self.frame_main_content, text="QUIT", command=lambda: quit(quit_callback), font=self.font_button)
            site_button.pack(padx=10, pady=5)

        ctk.CTkButton(self.frame_button, text=f"Add", width=100,
                    command=lambda: self.show_add_item(table_name), 
                    font=self.font_button).pack(side="right", padx=10)

        if id:
            ctk.CTkButton(self.frame_button, text=f"Del", width=100,
                        fg_color="brown", command=lambda: self.delete_and_actualize(table_name, id), 
                        font=self.font_button).pack(side="right", padx=10)
            
            nav_frame = ctk.CTkFrame(self.frame_button, fg_color="transparent")
            nav_frame.pack(side="right", padx=10)
            ctk.CTkButton(nav_frame, text="<", 
                        command=lambda: self.navigation_manager.navigate_to(self.navigate_to_id, table_name, id, direction="backward"),  # On spécifie direction "backward"
                        font=self.font_button, width=30).pack(side="left", padx=5)

            ctk.CTkButton(nav_frame, text=">", 
                        command=lambda:self.navigation_manager.navigate_to(self.navigate_to_id, table_name, id, direction="forward"),  # On spécifie direction "forward"
                        font=self.font_button, width=30).pack(side="left", padx=5)

    def handle_button_action(self, table_name, id, **kwargs):
        try:
            self.add_or_edit_item(table_name, id)                
        except ValidationCancelled:
            pass

    def navigate_to_id(self, table_name, current_id, direction="forward", update=True):
        def continue_processing(error):
            # Put the code that should run after the popup here
            error = True
            if direction == "forward":
                id_range = range(current_id + 1, current_id + 101)
            else:
                id_range = range(current_id - 1, current_id - 101, -1)
            
            for new_id in id_range:
                if self.check_id_exists(table_name, new_id):
                    self.show_edit_item(table_name, new_id)
                    error = False
                    return new_id

            if error:
                self.ui_manager.show_popup_message(
                    message="Error: No valid ID found",
                    title="Error",
                    icon="cancel",
                    fg_color="brown",
                    delay=1500  
                )
                return None

        
        if update:
            update_success = self.add_or_edit_item(table_name, current_id)
            if not update_success:
                return  # Stop if update failed
            
            # Wait for the popup message to disappear (1500ms + a small buffer)
            self.master.after(1600, lambda: continue_processing(error=True))
            return  # Stop here to prevent immediate execution


    def check_id_exists(self, table_name, id):
        try:
            query = f"SELECT COUNT(*) FROM {table_name} WHERE id_{table_name} = ?"
            count = self.db_manager.cursor.execute(query, (id,)).fetchone()[0]
            return count > 0
        except sqlite3.Error as e:
            return False

    def add_or_edit_item(self, table_name, id=None):
        try:
            data = self.gather_form_data(table_name, id)
            self.validate_data(data, id)
            self.save_data(table_name, data, id)
            
            return_to = self.show_add_item(table_name) if not id else None
            self.ui_manager.show_popup_message(
                message=f"{'Updated' if id else 'Added'} successfully!",
                title="Success",
                icon="check",
                fg_color="green",
                delay=1500,
                return_to = return_to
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

    def gather_form_data(self, table_name, id) : #-> Dict[str, Any]
        data = {table_name: {}}
        for field in self.field_positions[table_name].keys():
            if not self.utils.is_primary_key(table_name, field):
                if self.utils.is_foreign_key(table_name, field):
                    if self.add_item_entries[table_name][field] : data[table_name][field] = self.add_item_entries[table_name][field].get_id()
                    else : data[table_name][field] = 1
                elif self.utils.is_media_field(table_name, field):
                    data[table_name][field] = self.add_item_entries[table_name][field]
                elif self.utils.is_boolean_field(table_name, field):
                    boolean_value = self.add_item_entries[table_name][field].get()
                    data[table_name][field] = 1 if boolean_value else 0
                else:
                    if self.add_item_entries[table_name][field] : data[table_name][field] = self.add_item_entries[table_name][field].get()
                    else : data[table_name][field] = None
        
        if table_name in self.main.list_of_table_name_with_displayed_bitable:
            for bitable_name in self.utils.get_related_bitables(table_name):
                data[bitable_name] = {}
                for field in self.utils.field_positions[bitable_name].keys():
                    data[bitable_name][field] = []
                for field in self.utils.field_positions[bitable_name].keys():
                    if self.utils.is_bitable_key(bitable_name, field):
                        for entry in self.add_item_entries[bitable_name][field]:
                            if id is None : 
                                query = f"SELECT MAX(id_{table_name}) FROM {table_name}"
                                id = self.db_manager.cursor.execute(query).fetchone()[0] + 1
                            data[bitable_name][f"id_{table_name}"].append(id)
                            data[bitable_name][field].append(entry.get_id())
                    else :
                        for entry in self.add_item_entries[bitable_name][field]:
                            data[bitable_name][field].append(entry.get())
        return data

    def validate_data(self, data, id):
        skip_empty_confirmation = False
        
        def validate_one_value(table_name, field, value):
            nonlocal skip_empty_confirmation
            
            if (value is None or value == "" or value == "None" or 
                (value == 1 and self.utils.is_foreign_key(table_name, field))):
                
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
            
            condition = self.field_conditions[table_name].get(field)
            type = self.db_manager.field_types[table_name].get(field)
            
            if value is None or value == "" or value == "None":
                if value == "None":
                    value = None
                return value
                
            if type == "INTEGER":
                try:
                    value = int(value)
                except ValueError:
                    raise ValueError(f"{field} must be a valid integer")
                
            if condition == '(!)' or condition == "(path)":
                if not self.is_unique(table_name, field, value, id):
                    raise ValueError(f"{field} must be unique")
            elif isinstance(condition, str) and '(' in condition and ')' in condition:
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
                        raise ValueError(f'{value} is not in format YYYY-MM-DD')
                        
                elif condition == "(YYYY-MM)":
                    try:
                        year, month = value.split("-")
                        if int(year) > 2030:
                            raise ValueError(f"{year} is above 2030")
                        if int(month) > 12:
                            raise ValueError(f"{month} is above 12")
                    except:
                        raise ValueError(f'{value} is not in format YYYY-MM')
                        
                elif condition == "(YYYY)":
                    try:
                        if int(value) > 2030:
                            raise ValueError(f"{value} is above 2030")
                    except:
                        raise ValueError(f'{value} is not in format YYYY')
                        
                elif condition == "(HH-MM)":
                    try:
                        hours, minutes = value.split("-")
                        if int(hours) > 24:
                            raise ValueError(f"{hours} is above 24")
                        if int(minutes) > 60:
                            raise ValueError(f"{minutes} is above 60")
                    except:
                        raise ValueError(f'{value} is not in format HH-MM')
                        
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
                        raise ValueError(f'{value} is not in format HH-MM-SS')
                        
                elif condition == "(url)":
                    if value[:8] != "https://":
                        raise ValueError(f"{value} is not an url")
                        
                else:  # Handle number range validation
                    try:
                        min_val, max_val = map(int, condition[1:-1].split('-'))
                        if not isinstance(value, int):
                            value = int(value)  # Convert to int if not already
                        if not (min_val <= value <= max_val):
                            raise ValueError(f"{field} must be between {min_val} and {max_val}")
                    except ValueError as e:
                        # Only pass if it's not a range condition
                        if '-' not in condition:
                            pass
                        else:
                            # Re-raise the error for range validation failures
                            raise ValueError(f"{field} must be a valid number between {min_val} and {max_val}")
                        
            return value

        # Process all fields in all tables
        for table_name, table_data in data.items():
            for field, value in table_data.items():
                if isinstance(value, list):
                    data[table_name][field] = [
                        validate_one_value(table_name, field, one_value)
                        for one_value in value
                    ]
                else:
                    data[table_name][field] = validate_one_value(table_name, field, value)
        
        return data 
               
                
    def is_unique(self, table_name, field, value, id):
        if id is None : 
            query = f"SELECT COUNT(*) FROM {table_name} WHERE {field} = ?"
            count = self.db_manager.cursor.execute(query, (value,)).fetchone()[0]
            return count == 0
        else : 
            query = f"SELECT COUNT(*) FROM {table_name} WHERE {field} = ?"
            count = self.db_manager.cursor.execute(query, (value,)).fetchone()[0]
            return count <= 1

    def save_data(self, table_name, data, id=None):
        for table, table_data in data.items():
            if table == table_name:
                self.save_main_table_data(table, table_data, id)
            else:
                self.save_bitable_data(table_name, table, table_data, id)

    def save_main_table_data(self, table_name, data, id):
        table = self.db_manager.get_table(table_name)
        if id:
            table.update(data, {f"id_{table_name}": id})
        else:
            table.insert(data)

    def save_bitable_data(self, main_table, bitable_name, data, main_id):        
        bitable = self.db_manager.get_table(bitable_name)
        
        # Récupère les relations existantes
        existing_relations = set(self.db_manager.cursor.execute(f"SELECT * FROM {bitable_name} WHERE id_{main_table} = ?", (main_id,)).fetchall())
        existing_relations = {tuple(relation) for relation in existing_relations}
        print("Existing relations:", existing_relations)

        new_relations = set()
        nb_rows = len(next(iter(data.values())))  # Get the number of rows
        for index in range(nb_rows):
            row = tuple(data[field][index] for field in data.keys())
            new_relations.add(row)
        print("New relations:", new_relations)

        relations_to_delete = existing_relations - new_relations
        print("Relations to delete:", relations_to_delete)
        for row in relations_to_delete:
            dict_to_delete = dict(zip(data.keys(), row))
            bitable.delete(dict_to_delete)

        relations_to_add = new_relations - existing_relations
        print("Relations to add:", relations_to_add)
        for row in relations_to_add:
            dict_to_add = dict(zip(data.keys(), row))
            bitable.insert(dict_to_add) 
                    
    def delete_and_actualize(self, table_name, id):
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
                    return_to=lambda : self.navigate_to_id(table_name, id, direction="backward", update=False)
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
            
    def select_work(self, table_name, field, work_preview):
        filetypes_string = " ".join(f"*{ext}" for ext in self.ui_manager.valid_extensions)
        file_path = filedialog.askopenfilename(filetypes=[("Work files", filetypes_string)])
        
        if file_path:
            relative_path = os.path.relpath(file_path, self.base_path)
            
            # If the field doesn't exist or is not a list, initialize it
            if table_name not in self.add_item_entries or field not in self.add_item_entries[table_name]:
                self.add_item_entries[table_name][field] = ['', '']
            
            # Update the specific image slot
            self.add_item_entries[table_name][field] = relative_path
            
            # Update the corresponding preview
            self.update_work_preview(relative_path, work_preview)

    def update_work_preview(self, relative_path, work_preview):
        file_path = os.path.join(self.base_path, relative_path)
        
        if relative_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.heic')):
            # Handle work files
            work = Image.open(file_path)
            ctk_work = resize_image(work, 400, dimension="height")
            work_preview.configure(image=ctk_work, text="")
            work_preview.work = ctk_work
        
        elif relative_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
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
            work = Image.fromarray(frame_rgb)
            ctk_work = resize_image(work, 400, dimension="height")
            work_preview.configure(image=ctk_work, text="")
            work_preview.work = ctk_work

            # Function to update video frames
            def update_frame():
                ret, frame = cap.read()
                if ret:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    work = Image.fromarray(frame_rgb)
                    ctk_work = resize_image(work, 200, dimension="height")
                    work_preview.configure(image=ctk_work)
                    work_preview.work = ctk_work
                    work_preview.after(33, update_frame)  # Update every ~30 fps
                else:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset video to start
                    update_frame()

            # Start updating frames
            update_frame()
        
        else:
            print(f"Unsupported file format: {relative_path}")
            work_preview.configure(image=None, text="Unsupported file format")

    def delete_if_photography(self, table_name, id):
        data = self.gather_form_data(table_name, id)
        if "work" in data.keys():
            if "Photography" == self.db_manager.cursor.execute("SELECT work_type FROM work_type WHERE id_work_type = ?", (data["work"]["id_work_type"],)).fetchall()[0][0]:
                for argument_list in self.L_delete_if_photography:
                    foreign_table_name = argument_list[2]
                    row = argument_list[0]
                    if foreign_table_name in ["aesthetic", "technique"]:
                        parent_frame = row.master
                        grand_parent_frame = parent_frame.master
                        grand_grand_parent_frame = grand_parent_frame.master
                        self.ui_manager.clear_frame(row)
                        self.ui_manager.clear_frame(parent_frame)
                        self.ui_manager.clear_frame(grand_parent_frame)
                        self.ui_manager.clear_frame(grand_grand_parent_frame)
                        grand_parent_frame.destroy()
                        
    def delete_if_no_convention(self, table_name, id):
        data = self.gather_form_data(table_name, id)
        if "work" in data.keys():
            if 1 == data["work"]["id_convention"]:
                for argument_list in self.L_delete_if:
                    table_name, field, row = argument_list
                    if table_name == "work" and (field=="id_size" or field=="numerotation"): 
                        self.add_item_entries[table_name][field]=None
                        row.destroy() 

    # Helper methods
    def get_related_items(self, table_name, foreign_table_name, id):
        bitable_name = f"{table_name}__{foreign_table_name}"
        if bitable_name not in self.field_positions:
            bitable_name = f"{foreign_table_name}__{table_name}"
        
        query = f"""
            SELECT {foreign_table_name}.id_{foreign_table_name}, {foreign_table_name}.{foreign_table_name}, {bitable_name}.*
            FROM {foreign_table_name}
            JOIN {bitable_name} ON {bitable_name}.id_{foreign_table_name} = {foreign_table_name}.id_{foreign_table_name}
            WHERE {bitable_name}.id_{table_name} = ?
            ORDER BY {foreign_table_name}.{foreign_table_name}
        """
        
        if foreign_table_name=="convention":
            query = self.get_related_items_exception(query, self.button_manager.dropdown_convention_query)
        
        related_items = self.db_manager.cursor.execute(query, (id,)).fetchall()
        
        return related_items
    
    def get_related_items_exception(self, query, method):
        query2 = method() 
        join_and_where_part = " JOIN " + query.split("JOIN")[1].split("ORDER BY")[0].strip()
        query2_without_order = query2.split("ORDER BY")[0].strip()
        query = query2_without_order + join_and_where_part
        return(query)

    def edit_work_from_cbbx(self, frame, query, work_height, table_name_of_work):
        L_work, L_id_work, L_description = [], [], []
        
        for row in self.db_manager.cursor.execute(query):
            file_path=row[1]
            if not (file_path is None or file_path==""):
                if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.webp', '.heic')) :
                    image = os.path.join(current_directory, row[1])
                    img = Image.open(image)
                    img = resize_image(img, work_height, dimension="height")

                elif file_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                    video = VideoFileClip(file_path)
                    video_frame = video.get_frame(0).astype(np.uint8)  # Changed variable name from frame to video_frame
                    img = Image.fromarray(video_frame)
                    img = resize_image(img, work_height, dimension="height")
                    video.close()
                    
            L_work.append(img)
            L_id_work.append(row[0])
            L_description.append(row[2])
        
        L_data_work = [L_work, L_id_work, L_description]

        self.entry = ImageAutocompleteCombobox(
            frame, 
            images=L_data_work, 
            command=lambda id: self.show_edit_item(table_name_of_work, id), 
            font=self.font_button, 
            font_list=self.default_font, 
            width=500, 
            dropdown_height=500, 
            dropdown_in_frame=True
        )
        self.entry.pack(pady=5, padx=10)
        self.entry.set(f"Edit {self.utils.table_name_to_name(table_name_of_work)}")
    
    def edit_text_from_cbbx(self, frame, query):
        L_id_artist, L_artist = [], []
        for row in self.db_manager.cursor.execute(query):
            L_id_artist.append(row[0])
            L_artist.append(row[1])
        
        L = query.split(" ")
        table_name_of_work = L[L.index("FROM") + 1]
        table_name_of_work = table_name_of_work.strip()

        L_data_artist = [L_artist, L_id_artist]
        self.entry = idStyledAutocompleteCombobox(
            frame, 
            values=L_data_artist, 
            command=lambda id: self.navigation_manager.navigate_to(self.show_edit_item, table_name_of_work, id), 
            font=self.font_button, 
            width=300, 
            dropdown_height=350
        )
        self.entry.pack(pady=5, padx=10)
        self.entry.set(f"Edit {self.utils.table_name_to_name(table_name_of_work)}")     


    def display_work_of_artists(self, table_name, id_artist):
        frame = ctk.CTkFrame(self.frame_main_content)
        frame.pack(side="bottom", fill="x")
        query = f"""
                SELECT work.id_work, work.id_artist, work.work, artist.artist, work.rating
                FROM work
                JOIN artist ON artist.id_artist = work.id_artist
                WHERE work.id_artist={id_artist}
                GROUP BY work.id_work
                """
        self.main.display_manager.show_display_item(table_name, query, None, None, is_work=True, frame_of_work_of_artists=frame)


class DisplayManager:
    def __init__(self, main, navigation_manager, utils, query_joiner, db_manager, ui_manager, button_manager, add_edit_manager, tk_manager, scaling):
        self.main = main
        self.master = main.master
        self.navigation_manager = navigation_manager
        self.utils = utils
        self.query_joiner = query_joiner
        self.db_manager = db_manager
        self.ui_manager = ui_manager
        self.add_edit_manager = add_edit_manager
        self.tk_manager = tk_manager
        self.button_manager = button_manager
        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font
        
        self.scaling = scaling

    def show_display_item(self, table_name, query, all_cbbx_table_name, all_entry_condition, is_work=False, frame_of_work_of_artists=None, **kwargs):
        self.rating_dict = {}
        self.deletion_dict = {}
        if frame_of_work_of_artists is None:
            if not is_work and table_name not in all_cbbx_table_name: all_cbbx_table_name = [table_name] + all_cbbx_table_name
            if f"if_{table_name}" not in all_entry_condition: 
                new_entry = {f"id_{table_name} =": ""}
                print(type(new_entry))  # Should be <class 'dict'>
                print(type(all_entry_condition))  # Should also be <class 'dict'>
                all_entry_condition = {**new_entry, **all_entry_condition} #put it at the first position
            self.ui_manager.clear()
            self.ui_manager.classical_display()
            self.ui_manager.title(f"Display {self.utils.table_name_to_name(table_name)}")
            
            self.frame_main_content = self.ui_manager.frame_main_content

            ctk.CTkButton(self.ui_manager.frame_button, text=f"Add", 
                        command=lambda: self.navigation_manager.navigate_to(self.add_edit_manager.show_add_item, table_name), 
                        font=self.font_button).pack(side="right", padx=10)
                
            # Store references at class level
            self.current_all_cbbx = {}
            self.current_all_entry = {}
            self.init_query = query
            self.current_query = query
            self.plus_button = False
                
            def update():
                return self.update_display(table_name, self.current_query, self.current_all_cbbx, self.current_all_entry, scroll_frame, cols_entry, is_work, all_cbbx_table_name, **kwargs)
            
            top_frame, first_row_frame, cols_entry = self._create_display_layout(update, is_work)
        
            add_button = ctk.CTkButton(first_row_frame, text="+", width=35, font=self.default_font)
            add_button.pack(side="left")
            def on_click():
                add_button.destroy()  # Fait disparaître le bouton
                self._create_dynamic_layout(top_frame, first_row_frame, table_name, all_cbbx_table_name, all_entry_condition)
            add_button.configure(command=on_click) 
            
            self.master.bind("<Button-1>", lambda event: self.tk_manager.destroy_all_tooltips())

            scroll_frame = ctk.CTkScrollableFrame(self.frame_main_content)
            scroll_frame.pack(side="bottom", fill="both", expand=True)
       
        else : 
            self.frame_main_content = frame_of_work_of_artists
            bigger_frame = ctk.CTkFrame(self.frame_main_content)
            bigger_frame.pack(side="bottom", fill="both", expand=True)

        if frame_of_work_of_artists is not None : 
            def update():
                self.update_display(table_name, query, {}, {}, bigger_frame, 5, is_work, [], change_rating=True, click_callback=True, frame_of_work_of_artists=frame_of_work_of_artists, **kwargs)
            top_frame, first_row_frame, cols_entry = self._create_display_layout(update, is_work)
            update()

    def _create_dynamic_layout(self, top_frame, first_row_frame, table_name, all_cbbx_table_name, all_entry_condition):
        self.plus_button = True
        self.minimal_cbbx_width = 200
        all_cbbx = {}
        all_entry = {}
        current_row_frame = first_row_frame

        def create_new_row():
            new_row_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
            new_row_frame.pack(side="top", fill="x", padx=5, pady=(0,5))
            return new_row_frame

        def will_overflow(current_row_frame, widget):
            total_width = sum(child.winfo_reqwidth() for child in current_row_frame.winfo_children()) + widget.winfo_reqwidth()
            return total_width > self.master.winfo_width() - 20

        def create_control_buttons(parent_frame, table_name_cbbx):
            button_frame = ctk.CTkFrame(parent_frame, fg_color="pink")
            button_frame.pack(side="left", padx=5)
            
            def add_new_cbbx():
                # print("\n", "press on +")
                new_table_names = list(all_cbbx_table_name)
                current_indices = [i for i, name in enumerate(new_table_names) if name == table_name_cbbx]
                last_index = current_indices[-1] if current_indices else -1
                new_table_names.insert(last_index + 1, table_name_cbbx)
                
                clear_layout()
                self._create_dynamic_layout(top_frame, first_row_frame, table_name, new_table_names, all_entry_condition)
            
            def remove_last_cbbx():
                current_indices = [i for i, name in enumerate(all_cbbx_table_name) if name == table_name_cbbx]
                if len(current_indices) > 1:
                    new_table_names = list(all_cbbx_table_name)
                    index_to_remove = current_indices[-1]
                    new_table_names.pop(index_to_remove)
                    
                    clear_layout()
                    self._create_dynamic_layout(top_frame, first_row_frame, new_table_names, all_entry_condition)
            
            add_btn = ctk.CTkButton(button_frame, text="+", width=35, font=self.default_font, command=add_new_cbbx)
            remove_btn = ctk.CTkButton(button_frame, text="-", width=35, font=self.default_font, command=remove_last_cbbx)
            remove_btn.pack(side="left", padx=(0, 2))
            add_btn.pack(side="left", padx=(2, 0))
            
            return button_frame

        def clear_layout():
            # Clear all existing frames except first_row_frame
            for child in top_frame.winfo_children():
                if child != first_row_frame:
                    child.destroy()
            # Clear first_row_frame
            for child in first_row_frame.winfo_children():
                if isinstance(child, ctk.CTkFrame):
                    child.destroy()

        def handle_overflow(current_row_frame, label_and_value_frame, label, cbbx_or_entry, text=None, table_name_cbbx=None):
            if will_overflow(current_row_frame, label) or will_overflow(current_row_frame, cbbx_or_entry):
                current_row_frame = create_new_row()
                label_and_value_frame.destroy()
                
                if text is None:
                    label_and_value_frame, label, cbbx_or_entry = handle_table_name_cbbx(current_row_frame, table_name_cbbx)
                else:
                    label_and_value_frame, label, cbbx_or_entry = handle_table_name_entry(current_row_frame, text)

            return current_row_frame, label_and_value_frame, cbbx_or_entry

        def handle_table_name_cbbx(current_row_frame, table_name_cbbx):
            label_and_value_frame = ctk.CTkFrame(current_row_frame, fg_color="orange")
            label_and_value_frame.pack(side="left", padx=0, pady=0, fill="x", expand=True)
            
            label = ctk.CTkLabel(label_and_value_frame, text=f"{self.utils.table_name_to_name(table_name_cbbx)}:", font=self.default_font)
            cbbx = self.button_manager.create_cbbx_from_table_name(label_and_value_frame, table_name_cbbx, width=self.minimal_cbbx_width, pack=False, all_item=True)
            
            label.pack(side="left", padx=5)
            cbbx.pack(side="left", padx=5, fill="x", expand=True)
            
            # Create control buttons after the combobox is packed
            create_control_buttons(label_and_value_frame, table_name_cbbx)
            
            # Force geometry update
            label_and_value_frame.update_idletasks()
            
            return label_and_value_frame, label, cbbx

        def handle_table_name_entry(current_row_frame, text):
            label_and_value_frame = ctk.CTkFrame(current_row_frame, fg_color="blue")
            label_and_value_frame.pack(side="left", padx=0, pady=0)
            
            label = ctk.CTkLabel(label_and_value_frame, text=text, font=self.default_font)
            entry = ctk.CTkEntry(label_and_value_frame, font=self.default_font)
            entry.insert(0, f"{all_entry_condition[text]}")
            
            text_width = get_text_width(all_entry_condition[text], self.default_font)
            entry_width = min(text_width + 20, 400)
            entry.configure(width=entry_width)
            
            label.pack(side="left", padx=5)
            entry.pack(side="left", padx=5)
            
            # Force geometry update
            label_and_value_frame.update_idletasks()
            
            return label_and_value_frame, label, entry

        def no_oversize_cbbx(table_name_cbbx, cbbx):
            if not cbbx.winfo_exists():
                return cbbx
                
            text = f"{self.utils.table_name_to_name(table_name_cbbx)}:"
            button_frame = [widget for widget in cbbx.master.winfo_children()][-1]
            button_frame.destroy()
            cbbx.destroy()
            
            label_and_value_frame = cbbx.master
            label_and_value_frame.pack_forget()
            label_and_value_frame.configure(width=get_text_width(text, self.default_font) + 400 + 5*2)
            label_and_value_frame.pack(side="left", padx=0, pady=0)
            
            new_cbbx = self.button_manager.create_cbbx_from_table_name(label_and_value_frame, table_name_cbbx, width=self.minimal_cbbx_width, pack=False, all_item=True)
            new_cbbx.pack(side="left", padx=5)
            
            if table_name_cbbx is not None:
                create_control_buttons(label_and_value_frame, table_name_cbbx)
                
            return new_cbbx

        # Create initial layout
        for table_name_cbbx in all_cbbx_table_name:
            all_cbbx[table_name_cbbx] = []
        for table_name_cbbx in all_cbbx_table_name:
            label_and_value_frame, label, cbbx = handle_table_name_cbbx(current_row_frame, table_name_cbbx)
            current_row_frame, label_and_value_frame, cbbx = handle_overflow(
                current_row_frame, label_and_value_frame, label, cbbx, table_name_cbbx=table_name_cbbx
            )
            all_cbbx[table_name_cbbx].append(cbbx)
        
        # Adjust size immediately if needed
        for table_name_cbbx in all_cbbx_table_name:
            top_frame.update_idletasks()
            for index, cbbx in enumerate(all_cbbx[table_name_cbbx]):
                if cbbx.winfo_exists() and cbbx.winfo_width() > 500:
                    new_cbbx = no_oversize_cbbx(table_name_cbbx, cbbx)
                    all_cbbx[table_name_cbbx].insert(index, new_cbbx)

        # Now create entries after all comboboxes are properly sized
        for text in all_entry_condition:
            label_and_value_frame, label, entry = handle_table_name_entry(current_row_frame, text)
            current_row_frame, label_and_value_frame, entry = handle_overflow(
                current_row_frame, label_and_value_frame, label, entry, text=text
            )
            all_entry[text] = entry
            
        self.current_all_cbbx = all_cbbx
        self.current_all_entry = all_entry       

        # print("before", self.init_query)
        query = self.init_query
        for foreign_table_name in self.current_all_cbbx.keys():
            # Only add the JOIN once per foreign table, regardless of how many comboboxes
            if self.utils.is_foreign_key(table_name, f"id_{foreign_table_name}"):
                query = self.query_joiner.add_join_foreign_table_to_query(query, table_name, foreign_table_name)
            elif table_name!=foreign_table_name: 
                query = self.query_joiner.add_join_bitable_to_query(query, table_name, self.utils.get_bitable_name(table_name, foreign_table_name))
            # Add interrogation marks for each instance of the combobox
            for i in range(len(self.current_all_cbbx[foreign_table_name])):
                query = self.query_joiner.add_interrogation_to_query(query, foreign_table_name)
        
        
        # print("after", query)
        self.current_query = query
                
        
    def _create_display_layout(self, update, is_work):
        top_frame = ctk.CTkFrame(self.frame_main_content, fg_color="transparent")
        top_frame.pack(side="top", fill="both", padx=0, pady=0)

        first_row_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        first_row_frame.pack(side="top", fill="x", padx=5, pady=0)

        update_button = ctk.CTkButton(first_row_frame, text="Update", command=update, font=self.font_button)
        update_button.pack(side="left", padx=(0, 5))

        ctk.CTkLabel(first_row_frame, text="Nb column:", font=self.default_font).pack(side="left", padx=5)
        cols_entry = ctk.CTkEntry(first_row_frame, width=50, font=self.default_font)
        nb_column = "4" if is_work else "5"
        cols_entry.pack(side="left", padx=5)
        cols_entry.insert(0, nb_column)
        
        self.ui_manager.register_top_frame(top_frame)

        return top_frame, first_row_frame, cols_entry

    def update_display(self, table_name, query, all_cbbx, all_entry, scroll_frame, cols_entry, is_work, all_cbbx_table_name, frame_of_work_of_artists=None, **kwargs):
        if frame_of_work_of_artists is None : table_name2 = table_name
        else : table_name2 = "work"
        
        table = self.db_manager.get_table(table_name2)
        
        for id, entry in self.rating_dict.items():
            rating = entry.get()
            table.update({"rating": rating}, {f"id_{table_name2}": int(id)})

        for id, button in self.deletion_dict.items():
            table.delete({f"id_{table_name2}": int(id)})
            
        self.rating_dict.clear()
        self.deletion_dict.clear()

        self.ui_manager.clear_frame(scroll_frame)
        self.tk_manager.destroy_all_tooltips()

        if type(cols_entry)==int: nb_cols=cols_entry
        else : nb_cols = int(cols_entry.get())

        cbbx_id = {f"id_{table_name_cbbx}": [cbbx.get_id() for cbbx in cbbx_list] for table_name_cbbx, cbbx_list in all_cbbx.items()}
        # print("cbbx_id", cbbx_id)
        if "id_PG" in cbbx_id.keys():  # by default put id_PG as SFW (so that it is not cringe) all_cbbx_table_name
            if cbbx_id["id_PG"] == [None]: cbbx_id["id_PG"] = [2]
        if cbbx_id == {}: 
            if "PG" in all_cbbx_table_name and "PG" != table_name: 
                cbbx_id["id_PG"] = [2]
                query = self.query_joiner.add_join_foreign_table_to_query(query, table_name, "PG")
                query = self.query_joiner.add_interrogation_to_query(query, "PG")
                
        true_params = []
        for foreign_key, _id in cbbx_id.items():
            values = cbbx_id[foreign_key]
            value = values[0]
            true_params += 3*[value] + (len(values)-1)*[value]
        tuple_params = tuple(true_params)
        # print(true_params)
        # print(len(true_params))

        for label, entry in all_entry.items():
            if not (entry.get()=="" or entry.get is None) :
                if "GROUP BY" in query: query = query.replace("GROUP BY", f"AND {table_name}.{label.lower()}{entry.get()} GROUP BY")
                elif "ORDER BY" in query: query = query.replace("ORDER BY", f"AND {table_name}.{label.lower()}{entry.get()} ORDER BY")
        print(query, tuple_params)
        print(len(true_params))
        
        items = self.db_manager.cursor.execute(query, tuple_params).fetchall()
        main_grid, extra_items, max_width = self._update_helper(items, nb_cols, scroll_frame)

        if is_work :
            self._display_work_grid(main_grid, extra_items, max_width, nb_cols, scroll_frame, table_name, frame_of_work_of_artists=frame_of_work_of_artists, **kwargs)
        else:
            self._display_text_grid(main_grid, extra_items, nb_cols, scroll_frame, table_name, **kwargs)

    def _update_helper(self, result_from_query, nb_cols, scroll_frame):
        nb_rows, remainder = divmod(len(result_from_query), nb_cols)
        main_grid = [result_from_query[i:i+nb_cols] for i in range(0, nb_cols*nb_rows, nb_cols)]
        extra_items = result_from_query[nb_cols*nb_rows:]

        self.frame_main_content.update_idletasks()
        zoom = self.scaling
        max_width = scroll_frame.winfo_width()/zoom
        return main_grid, extra_items, max_width

    def _display_work_grid(self, main_grid, extra_media, max_width, nb_cols, scroll_frame, table_name, **kwargs):
        def get_media_dimensions(file_path):
            print(file_path)
            if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.heic')):
                with Image.open(file_path) as img:
                    return img.width, img.height
            elif file_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                cap = cv2.VideoCapture(file_path)
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                cap.release()
                return width, height
            else:
                print(f"Unsupported file format: {file_path}")
                return 0, 0
    
        def update_frame(new_width, fixed_height, video_label, cap, freeze_frame=False):
            ret, frame = cap.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                resized = img.resize((new_width, int(fixed_height)))
                ctk_img = ctk.CTkImage(light_image=resized, size=(new_width, int(fixed_height)))
                video_label.configure(image=ctk_img)
                if not freeze_frame:
                    video_label.after(100, update_frame, new_width, fixed_height, video_label, cap)  # Update every ~30 fps
            else:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset video to start
                update_frame(new_width, fixed_height, video_label, cap)
            
        def display_row(row_media, fixed_height=None):
            if fixed_height is None:
                fixed_height = 1000
                total_width = sum(
                    get_media_dimensions(os.path.join(current_directory, img[2]))[0] * (fixed_height / get_media_dimensions(os.path.join(current_directory, img[2]))[1])
                    for img in row_media
                )
                scale = (max_width - nb_cols * 10) / total_width
                fixed_height *= scale

            row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            row.pack(fill="x", padx=0, pady=3)

            for media_data in row_media:
                file_path = os.path.join(current_directory, media_data[2])
                original_width, original_height = get_media_dimensions(file_path)
                ratio = fixed_height / original_height
                new_width = int(original_width * ratio)

                if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.webp', '.heic')):
                    # Handle image files
                    img = Image.open(file_path)
                    resized = img.resize((new_width, int(fixed_height)))
                    ctk_img = ctk.CTkImage(light_image=resized, size=(new_width, int(fixed_height)))
                    label = ctk.CTkLabel(row, image=ctk_img, text="")
                    label.pack(side="left", padx=3)
                
                elif file_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                    # Handle video files
                    cap = cv2.VideoCapture(file_path)

                    if not cap.isOpened():
                        print(f"Error opening video file: {file_path}")
                        continue

                    # Create a frame to hold the video with correct dimensions
                    video_frame = ctk.CTkFrame(row, width=new_width, height=int(fixed_height))
                    video_frame.pack(side="left", padx=3)
                    video_frame.pack_propagate(False)  # Maintain the frame size

                    # Create a label to display the video
                    video_label = ctk.CTkLabel(video_frame, text="")
                    video_label.pack(fill="both", expand=True)

                    # Start updating frames
                    update_frame(new_width, fixed_height, video_label, cap, freeze_frame = True)
                
                else:
                    print(f"Unsupported file format: {file_path}")
            
                # Apply interaction handlers
                target_widget = label if not file_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')) else video_label
                self._apply_work_interaction(media_data, target_widget, table_name, **kwargs)
                
            return int(fixed_height)

        row_height = None
        for row in main_grid:
            row_height = display_row(row)

        if extra_media:
            display_row(extra_media, fixed_height=row_height)

    def _display_text_grid(self, main_grid, extra_items, nb_cols, scroll_frame, table_name, **kwargs):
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
                
                label = ctk.CTkLabel(frame, text=item_data[1], font=self.default_font)
                label.pack(fill="both", expand=True)

                self._apply_text_interaction(item_data, label, table_name, **kwargs)

        for row_index, row in enumerate(main_grid):
            display_row(row, row_index)

        if extra_items:
            display_row(extra_items, len(main_grid))
                   
    def _apply_work_interaction(self, img_data, label, table_name, **kwargs):
        if kwargs.get("frame_of_work_of_artists", None) is None : table_name = table_name
        else : table_name = "work"
        if kwargs.get("change_rating", False):
            self.tk_manager.change_rating(img_data[4], img_data[0], label, self.rating_dict, self.deletion_dict)
        if kwargs.get("click_callback", False):
            self.tk_manager.click_callback(img_data[0], label, table_name, relative_path=img_data[2])
        elif kwargs.get("m_mouse_over", False):
            self.tk_manager.m_mouse_over(img_data[3], img_data[0], label, table_name, relative_path=img_data[2])

    def _apply_text_interaction(self, item_data, label, table_name, **kwargs):
        if kwargs.get("click_callback", False):
            self.tk_manager.click_callback(item_data[0], label, table_name)
        elif kwargs.get("mouse_over", False):
            self.tk_manager.m_mouse_over(item_data[2], item_data[0], label, table_name)

    # Simplified display methods using the generic show_display_item method
    def show_display_work(self, **kwargs):
        table_name = "work"
        all_foreign_key = self.utils.get_all_foreign_key(table_name)
        bitables = self.utils.get_related_bitables(table_name)
        query = """
            SELECT work.id_work, work.id_artist, work.work, artist.artist, work.rating
            FROM work
            JOIN artist ON artist.id_artist = work.id_artist
            WHERE work.work IS NOT NULL
            AND work.id_work != 1
            GROUP BY work.id_work
            """
        query, all_cbbx_table_name = self.show_display_helper_helper(table_name, query, all_foreign_key, bitables)
        query += "ORDER BY work.id_work DESC"
        all_entry_condition = {"Numerotation =": "", "Rating >=": 1, "Rating <=": 6}
        
        self.show_display_item(table_name, query, all_cbbx_table_name, all_entry_condition, is_work=True, **kwargs)
        
    def show_best_works(self, **kwargs):
        table_name = "work"
        all_foreign_key = self.utils.get_all_foreign_key(table_name)
        bitables = self.utils.get_related_bitables(table_name)
        
        query = """
            SELECT work.id_work, work.id_artist, work.work, artist.artist, work.rating
            FROM work
            JOIN artist ON artist.id_artist = work.id_artist
            WHERE work.work IS NOT NULL
            AND work.id_work != 1
            GROUP BY work.id_work, work.id_artist, work.work, artist.artist
            ORDER BY work.rating DESC, artist.id_artist DESC
            """
            #  AND work.work LIKE '%.mp4'
        query, all_cbbx_table_name = self.show_display_helper_helper(table_name, query, all_foreign_key, bitables)
        all_entry_condition = {"Numerotation =": "", "Rating >=": 1, "Rating <=": 6}
        
        self.show_display_item(table_name, query, all_cbbx_table_name, all_entry_condition, is_work=True, **kwargs)

    def show_work_without_path(self, **kwargs):
        table_name = "work"
        query = """
            SELECT work.id_work, work.id_work
            FROM work
            JOIN artist ON work.id_artist = artist.id_artist
            WHERE work.work IS NULL
            GROUP BY work.id_work
            ORDER BY work.id_work
            """ 
        self.show_display_item(table_name, query, [], {}, {}, **kwargs)

    def show_artist_without_rating(self, **kwargs):
        table_name = "artist"
        query = """
            SELECT id_artist, artist
            FROM artist
            WHERE rating IS NULL
            ORDER BY id_artist
            """ 
        self.show_display_item(table_name, query, [], {}, {}, **kwargs)

    def show_bad_association_url_to_website(self, **kwargs):
        table_name = "artist"
        query = """
            SELECT 
                a.id_artist,
                as.website,
                s.site_name,
                CASE 
                    -- Skip validation for "Site Perso"
                    WHEN s.site_name = 'Site Perso' THEN 'Skipped'
                    ELSE
                        CASE 
                            WHEN LOWER(as.website) LIKE CONCAT('%',
                                LOWER(
                                    CASE
                                        -- Remove ' 2' from site_name if present
                                        WHEN s.site_name LIKE '% 2' 
                                            THEN LEFT(s.site_name, LENGTH(s.site_name) - 2)
                                        ELSE s.site_name
                                    END
                                ), '.com%') 
                            THEN 'Valid'
                            ELSE 'Invalid'
                        END
                END AS url_validation
            FROM artist__site as
            JOIN artist a ON as.id_artist = a.id_artist
            JOIN site s ON as.id_site = s.id_site
            ORDER BY a.id_artist;
            """ 
        self.show_display_item(table_name, query, [], {}, {}, **kwargs)


    def show_work_without_rating(self, **kwargs):
        table_name = "work"
        query = """
            SELECT work.id_work, artist.artist
            FROM work
            JOIN artist ON work.id_artist = artist.id_artist
            WHERE work.rating IS NULL
            ORDER BY work.id_work
            """ 
        self.show_display_item(table_name, query, [], {}, {}, **kwargs)

    def show_work_without_rating_to_draw(self, **kwargs):
        table_name = "work"
        query = """
            SELECT work.id_work, artist.artist
            FROM work
            JOIN artist ON work.id_artist = artist.id_artist
            JOIN work__to_draw ON work__to_draw.id_work = work.id_work
            JOIN to_draw ON work__to_draw.id_to_draw = to_draw.id_to_draw
            WHERE (work.rating_to_draw IS NULL
                OR work.rating_to_draw = '')
                AND to_draw.to_draw != 'No'
            ORDER BY work.id_work
            """ 
        self.show_display_item(table_name, query, [], {}, {}, **kwargs)

    def opening_artist_website(self):
        self.quit_requested = False
        def quit_callback():
            self.quit_requested = True 
            
        # Exclure les artistes qui ont au moins un site download_from
        query = """
            SELECT artist.id_artist, artist__site.website, artist__site.importance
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
                
        artist_sites_raw = self.db_manager.cursor.execute(query).fetchall()
        
        # Regrouper les websites par artiste
        artist_sites = {}
        for row in artist_sites_raw:
            if row[0] not in artist_sites:
                artist_sites[row[0]] = []
            artist_sites[row[0]].append(row[1])
        
        # Créer une fenêtre pour chaque artiste
        for artist_id, websites in artist_sites.items():
            if int(artist_id) < 93: continue
            if self.quit_requested:
                break 

            for site in websites:
                webbrowser.open(site.strip())
            self.tk_manager.click_callback(artist_id, None, "artist", relative_path=None, wait_window=True)
            print(artist_id)
        
    def delete_unreferenced_files(self):
        history_file = os.path.join(current_directory, "history_of_deleted_files.txt")
        with open(history_file, "w") as history:
            history.write("Fichiers supprimés :\n\n")

        # --- Fonction pour lister les fichiers du répertoire ---
        def list_files(directory):
            files = []
            for root, _, filenames in os.walk(directory):  # Parcourt récursivement les fichiers
                for filename in filenames:
                    files.append(os.path.abspath(os.path.join(root, filename)))
            return files

        files = list_files(os.path.join("Image", "Convention"))
        with open(history_file, "a") as history:  # Ouvre le fichier d'historique en mode ajout
            query = "SELECT 1 FROM work WHERE work = ?"
            for i in range (2, 14):
                query += f"OR work{i} = ?" 
            for file in files:
                # Vérifie si le chemin existe dans la base de données
                self.db_manager.cursor.execute(query, 13*(os.path.relpath(file, current_directory),))
                result = self.db_manager.cursor.fetchone()
                if not result:  # Si le fichier n'est pas trouvé dans la base
                    try:
                        os.remove(file)  # Supprime le fichier
                        history.write(f"{file}\n")  # Enregistre le chemin dans le fichier d'historique
                        print(f"Fichier supprimé : {file}")
                    except Exception as e:
                        print(f"Erreur lors de la suppression de {file} : {e}")
                
        print(f"Nettoyage terminé. Consultez '{history_file}' pour l'historique des fichiers supprimés.")



    def show_display_artist(self, **kwargs):
        table_name = "artist"
        query = """ 
            SELECT artist.id_artist, artist.artist, i.work
            FROM artist
            LEFT JOIN (
                SELECT id_artist, work, id_work
                FROM work i1
                WHERE rating = (
                    SELECT MAX(rating)
                    FROM work i2
                    WHERE i2.id_artist = i1.id_artist
                )
                AND id_work = (
                    SELECT MIN(id_work)
                    FROM work i3
                    WHERE i3.id_artist = i1.id_artist
                    AND i3.rating = i1.rating
                )
            ) i ON artist.id_artist = i.id_artist
            ORDER BY artist.artist
        """
        all_cbbx_table_name = []
        all_entry_condition = {}
        self.show_display_item(table_name, query, all_cbbx_table_name, all_entry_condition, is_work=False, **kwargs)

    def show_display_convention(self, **kwargs):
        table_name = "convention"
        query = self.button_manager.dropdown_convention_query()
        all_cbbx_table_name = []
        all_entry_condition = {}
        self.show_display_item(table_name, query, all_cbbx_table_name, all_entry_condition, is_work=False, **kwargs)

    def show_display_helper(self, table_name, **kwargs):
        query = f" SELECT {table_name}.id_{table_name}, {table_name}.{table_name} FROM {table_name}"
        all_cbbx_table_name = []
        all_entry_condition = {}
        self.show_display_item(table_name, query, all_cbbx_table_name, all_entry_condition, is_work=False, **kwargs)

    def show_display_helper_helper(self, table_name, query, all_foreign_key, bitables):
        all_cbbx_table_name = []

        for foreign_key in all_foreign_key:
            foreign_table_name = foreign_key.replace("id_", "")
            all_cbbx_table_name.append(foreign_table_name)
        
        for bitable_name in bitables:
            foreign_table_name = self.utils.get_foreign_table_name(bitable_name, table_name)
            foreign_key = f"id_{foreign_table_name}"   
            all_cbbx_table_name.append(foreign_table_name)
            
        return (query, all_cbbx_table_name)
      

class ToolkitManager:
    def __init__(self, main, navigation_manager, ui_manager, button_manager, db_manager, add_edit_manager):
        self.main = main
        self.master = main.master
        self.navigation_manager = navigation_manager
        self.ui_manager = ui_manager
        self.button_manager = button_manager
        self.db_manager = db_manager
        self.add_edit_manager = add_edit_manager
        self.active_tooltips = []
        self.base_path = current_directory
        self.default_font = self.button_manager.default_font
        
    def fade_in_tooltip(self, tooltip, alpha=0.0):
        if tooltip in self.active_tooltips:
            alpha += 0.1
            tooltip.attributes("-alpha", alpha)
            if alpha < 1.0:
                self.master.after(20, lambda: self.fade_in_tooltip(tooltip, alpha))    

    def destroy_all_tooltips(self, event=None):
        for tooltip in self.active_tooltips:
            tooltip.destroy()
        self.active_tooltips.clear()

    def show_toolkit(self, event, id_artist):
        self.destroy_all_tooltips()  # Ensure all existing tooltips are destroyed
        x, y = event.x_root, event.y_root
        tooltip = ctk.CTkToplevel(self.master) # utilisée pour des éléments d'interface utilisateur qui doivent apparaître au-dessus de la fenêtre principale
        tooltip.wm_overrideredirect(True) # Il doit apparaître sans décoration (pas de bordure ni de titre), positionné précisément là où nous le voulons
        tooltip.wm_geometry(f"+{x+10}+{y+10}")
        tooltip.configure(fg_color="#333333")  # Dark background
        tooltip.attributes("-alpha", 0.0)  # Start fully transparent

        if id_artist:
            if not id_artist.lower().endswith(tuple(self.ui_manager.valid_extensions)) :
                label = ctk.CTkLabel(tooltip, text=str(id_artist), text_color="#FFFFFF", 
                                    font=self.ui_manager.default_font, corner_radius=8)
                label.pack(padx=10, pady=5)

            else : 
                file_path = id_artist
                if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.webp', '.heic')):
                    # Handle image files
                    img = Image.open(file_path)
                    ctk_img = resize_image(img, 200, dimension = "height")
                    label = ctk.CTkLabel(tooltip, image=ctk_img, text="", text_color="#FFFFFF", 
                                    font=self.ui_manager.default_font, corner_radius=8)
                    label.pack(padx=10, pady=5)
                
                elif file_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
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
                ctk_img = resize_image(img, 200, dimension = "height")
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

    def m_mouse_over(self, item_to_show, item_to_mouse_over, label_to_bind, table_name, relative_path=None, **kwargs):
        label_to_bind.bind("<Enter>", lambda event : self.show_toolkit(event, item_to_show))
        label_to_bind.bind("<Leave>", self.hide_toolkit)
        if kwargs.get("click_callback", True):
            self.click_callback(item_to_mouse_over, label_to_bind, table_name, relative_path=relative_path)

    def click_callback(self, item_to_mouse_over, label_to_bind, table_name, relative_path=None, wait_window=False):
        def custom_show_in_new_window (wait_window=False):
            main = self.button_manager.show_in_new_window()[1]
            # print("custom_show_in_new_window", self.ui_manager.master)
            main.navigation_manager.navigate_to(main.add_edit_manager.show_edit_item, table_name, item_to_mouse_over)
            if wait_window: 
                ctk.CTkButton(main.ui_manager.frame_main_content, text="QUIT", font=self.ui_manager.default_font).pack()
                self.master.wait_window(main.master)

        if label_to_bind is None : custom_show_in_new_window(wait_window=wait_window)
        else :             
            label_to_bind.bind("<Button-1>", lambda event: self.navigation_manager.navigate_to(self.add_edit_manager.show_edit_item, table_name, item_to_mouse_over))
            label_to_bind.bind('<Button-2>', lambda event: custom_show_in_new_window())
            if relative_path:
                label_to_bind.bind("<Button-3>", lambda event: self.button_manager.open_image_full_via_windows_app(event, relative_path))  # Right click

    def change_rating(self, rating, item_to_mouse_over, label_to_bind, rating_dict, deletion_dict):
        entry = ctk.CTkEntry(label_to_bind, width=20, font=self.default_font)
        entry.place(relx=1.0, rely=0, anchor="ne")
        entry.insert(0, str(rating))
        rating_dict[str(item_to_mouse_over)] = entry
        
        button = ctk.CTkButton(
            label_to_bind, 
            width=20, 
            font=self.default_font, 
            text='del',
            command=lambda item_id=str(item_to_mouse_over): self.mark_for_deletion(item_id, deletion_dict, button)
            )
        button.place(relx=0, rely=0, anchor="nw")

    def mark_for_deletion(self, item_id, deletion_dict, button):
        print("ok")
        if item_id in deletion_dict.keys():
            del deletion_dict[item_id]
            button.configure(fg_color=self.ui_manager.default_button_color)
        else :  
            deletion_dict[item_id] = button
            button.configure(fg_color="red")  # Highlight the item for deletion
            
        
class UIManager:
    def __init__(self, main, navigation_manager, db_manager, scaling=1):
        self.main = main
        self.master = main.master
        # print("__init__", self.master)
        self.navigation_manager = navigation_manager
        self.db_manager = db_manager
        self.valid_extensions = ['.png', '.jpg', '.jpeg', '.bmp', '.webp', '.heic', '.mp4', '.avi', '.mov', '.mkv']

        self.enter_increment = 1  # Start in fullscreen mode (state 1)
        initial_geometry = "1000x600"
        self.master.geometry(initial_geometry)
        if bool(self.master.attributes('-fullscreen')): pass
        else: self.master.attributes('-fullscreen', True)
        
        self.master.bind("<Escape>", self.handle_escape)
        self.master.bind("<Return>", self.handle_enter)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        ctk.set_widget_scaling(scaling)
        self.font_title = ("Helvetica", 50)
        self.font_button = ("Helvetica", 35)
        self.fg_color = ctk.ThemeManager.theme["CTk"]["fg_color"]
        self.default_font = ("Helvetica", 24)

    def register_top_frame(self, top_frame):
        self.current_top_frame = top_frame
    
    def handle_enter(self, event):
        self.enter_increment = min(self.enter_increment + 1, 2)
        self.update_window_state()
        
        # Handle top frame visibility
        if self.enter_increment == 2 and self.current_top_frame:
            self.current_top_frame.pack_forget()
    
    def handle_escape(self, event):
        self.enter_increment = max(self.enter_increment - 1, 0)
        self.update_window_state()
        
        # Handle top frame visibility
        if self.current_top_frame:
            self.current_top_frame.pack(side="top", fill="both", padx=0, pady=0)

    def update_window_state(self):
        # Always ensure fullscreen state is correct first
        if self.enter_increment >= 1:
            if bool(self.master.attributes('-fullscreen')): pass
            else: self.master.attributes('-fullscreen', True)
        else:
            if not bool(self.master.attributes('-fullscreen')): pass
            else: self.master.attributes('-fullscreen', False)
            self.master.geometry("1000x600")

        try:
            # First, unpack both frames if they exist
            try:
                self.frame_top_frame.pack_forget()
            except AttributeError:
                pass
                
            try:
                self.frame_main_content.pack_forget()
            except AttributeError:
                pass

            # State 0: Window mode
            if self.enter_increment == 0:
                self.frame_top_frame.configure(height=90)
                self.frame_top_frame.pack(side="top", fill="x", padx=15, pady=(15,0))
                self.frame_main_content.pack(side="top", fill="both", expand=True, padx=15, pady=(10,15))

            # State 1: Fullscreen
            elif self.enter_increment == 1:
                self.frame_top_frame.configure(height=90)
                self.frame_top_frame.pack(side="top", fill="x", padx=15, pady=(15,0))
                self.frame_main_content.pack(side="top", fill="both", expand=True, padx=15, pady=(10,15))

            # State 2: Only main content
            elif self.enter_increment == 2:
                self.frame_top_frame.configure(height=0)
                self.frame_main_content.pack(side="top", fill="both", expand=True, padx=15, pady=(10,15))

        except AttributeError:
            # If frames don't exist yet, just maintain fullscreen state
            pass

    def classical_display(self, scrollable_frame: int = False): 
        self.frame_top_frame = ctk.CTkFrame(self.master, height=90)
        self.frame_top_frame.pack(side="top", fill="x", padx=15, pady=(15,0))
        self.frame_top_frame.pack_propagate(False)  
        
        self.frame_home_width = 300
        self.frame_home = ctk.CTkFrame(self.frame_top_frame, width=self.frame_home_width, fg_color="transparent")
        self.frame_home.pack(side="left", padx=10, pady=0)
        self.frame_home.pack_propagate(False)  
        
        self.frame_button = ctk.CTkFrame(self.frame_top_frame, width=350, fg_color="transparent")
        self.frame_button.pack(side="right", padx=10, pady=0)
        self.frame_button.pack_propagate(False)  
        
        self.frame_title = ctk.CTkFrame(self.frame_top_frame, width=600, height=90)
        self.frame_title.pack(padx=20, pady=8)
        self.frame_title.pack_propagate(False)  
        
        if scrollable_frame:
            self.frame_main_content = ctk.CTkScrollableFrame(self.master)
        else:
            self.frame_main_content = ctk.CTkFrame(self.master)
        self.frame_main_content.pack(side="top", fill="both", expand=True, padx=15, pady=(10,15))

        # Initialize window state based on current enter_increment
        self.update_window_state()
        
    def enter_fullscreen(self):
        self.master.attributes('-fullscreen', True)
        self.is_fullscreen = True

    def exit_fullscreen(self, event=None):
        self.master.attributes("-fullscreen", False)
        self.is_fullscreen = False
        
    def clear(self):
        # print("clear", self.master)
        for widget in self.master.winfo_children():
            if not isinstance(widget, CustomPopupMessagebox) : # /!\ do net get rid of this line, otherwise it could de self.master (since custompopumessagebox disappear by itself)
                widget.destroy()

    def clear_frame(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()
        
    def clear_main_content(self):
        self.clear_frame(self.frame_main_content)
            
    def clear_all(self):
        self.clear_frame(self.frame_title)
        self.clear_frame(self.frame_main_content)
        
    def clear_right(self):
        self.clear_frame(self.frame_title)
        self.clear_frame(self.frame_main_content)
  
    def title(self, text):
        ctk.CTkLabel(self.frame_title, text=text, font=self.font_title).pack(pady=10)
        ctk.CTkButton(self.frame_home, text="DB", command=lambda : self.main.show_choose_db(), font=self.font_button, corner_radius=20, width = self.frame_home_width/3-2).pack(side="left", fill="both", expand=True, padx=(0,2), pady=5)
        ctk.CTkButton(self.frame_home, text="Back", command=lambda : self.main.navigation_manager.go_back(), font=self.font_button, corner_radius=20, width = self.frame_home_width/3-4).pack(side="left", fill="both", expand=True, padx=(2,2), pady=5)
        button = ctk.CTkButton(self.frame_home, text="🔄", command=lambda : self.main.navigation_manager.refresh(), font=self.font_button, corner_radius=20, width = self.frame_home_width/3-2)
        button.pack(side="left", fill="both", expand=True, padx=(2,0), pady=5)
        
        self.default_button_color = button.cget("fg_color") 

    def show_popup_message(self, delay=None, return_to=None, **kwargs):
        dialog = CustomPopupMessagebox(self.default_font, delay=delay, **kwargs)
        if return_to is not None:
            self.master.after(1500, return_to)
        return dialog
        

class Utils:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        
        self.field_positions = self.db_manager.field_positions
        self.field_conditions = self.db_manager.field_conditions
        self.field_types = self.db_manager.field_types
        
    def is_primary_key(self, table_name, field):
        return "id_" in field and table_name == field.replace("id_", "") and field in self.field_positions[table_name].keys()
    
    def is_bitable_key(self, table_name, field):
        return "id_" in field and "__" in table_name and field in self.field_positions[table_name].keys()
    
    def is_foreign_key(self, table_name, field):
        return "id_" in field and table_name!=field.replace("id_", "") and field in self.field_positions[table_name].keys()

    def is_boolean_field(self, table_name, field):
        return self.field_types[table_name][field] == "BOOLEAN"

    def is_media_field(self, table_name, field):
        return self.field_conditions[table_name][field] == "(path)"

    def is_url_field(self, table_name, field):
        return self.field_conditions[table_name][field] == "(url)"

    def field_name_to_name(self, table_name, field):
        if self.is_foreign_key(table_name, field):
            return field.split("id_")[1].replace("_", " ").title()
        else:
            condition = self.field_conditions[table_name][field]
            return f"{field.replace('_', ' ').title()} {condition}"

    def get_item_data(self, table_name, id):
        return self.db_manager.cursor.execute(f"SELECT * FROM {table_name} WHERE id_{table_name}=?", (id,)).fetchone()

    def get_all_field(self, table_name):
        return self.field_positions[table_name].keys()

    def get_all_foreign_key (self, table_name):
        all_foreign_key = []
        for field in self.get_all_field(table_name):
            if self.is_foreign_key(table_name, field): all_foreign_key.append(field)
        return all_foreign_key
    
    def get_bitable_name (self, table_name, foreign_table_name):
        bitable_name = f"{table_name}__{foreign_table_name}" if f"{table_name}__{foreign_table_name}" in self.field_positions.keys() else f"{foreign_table_name}__{table_name}"
        return bitable_name

    def is_bitable(self, table_name):
        return "__" in table_name
    
    def get_related_bitables(self, table_name):
        return [bitable for bitable in self.field_positions.keys() if table_name in bitable and '__' in bitable]

    def get_foreign_table_name(self, bitable_name, table_name):
        return bitable_name.replace("__", "").replace(table_name, "")
    

    def table_name_to_name(self, table_name):
        name = table_name.replace("_"," ")
        name = name.split(" ")
        for index, caracter in enumerate(name):
            if caracter!="":
                break
        return (" ".join(name[index:])).title()
    
    def name_to_table_name(self, name): 
        name = name.strip()
        # Replace multiple spaces with a single space
        name = ' '.join(name.split())
        table_name = name.lower().replace(' ', '_')
        
        return table_name

class SQLQueryJoiner:
    def __init__(self, utils):
        self.utils = utils
        
    def split_subqueries(self, query):
        # Convert to uppercase for easier SELECT detection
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
                        i += 1
                    
                    count = 0
                    while i < len(query) and count != 3:
                        if query[i] == "=" and count==0:
                            count += 1
                        if query[i] == "." and count==1:
                            count += 1
                        if query[i] == " " and count==2:
                            count += 1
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
        query = query.upper()
        join_sentence = join_sentence.upper()
        
        # Extract the table names and conditions from the join sentence
        join_parts = join_sentence.split()
        if len(join_parts) < 4:  # Basic validation
            return False
            
        # Extract the table name after JOIN
        join_table = join_parts[1]
        
        # Find the ON condition parts
        try:
            on_index = join_parts.index("ON")
            condition = " ".join(join_parts[on_index + 1:])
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
        return original_join in query or alternative_join in query
        

    def add_join_bitable_to_query(self, query, table_name, bitable_name):        
        foreign_table_name = self.utils.get_foreign_table_name(bitable_name, table_name)
        foreign_key = f"id_{foreign_table_name}"
        primary_key = f"id_{table_name}"
        
        split_query = query.split(f"FROM {table_name}")
        L = []
        L.append(f" LEFT JOIN {bitable_name} ON {table_name}.{primary_key} = {bitable_name}.{primary_key}")
        L.append(f" LEFT JOIN {foreign_table_name} ON {bitable_name}.{foreign_key} = {foreign_table_name}.{foreign_key}")
        for join_sentence in L:
            if self.verify_join_already_in_query(split_query[1], join_sentence): L.remove(join_sentence)
        
        return split_query[0] + f"FROM {table_name}" + "".join(L) + split_query[1]

    def add_join_foreign_table_to_query(self, query, table_name, foreign_table_name):
        L = []
        split_query = query.split(f"FROM {table_name}")
        foreign_key = f"id_{foreign_table_name}"
        L.append(f" JOIN {foreign_table_name} ON {table_name}.{foreign_key} = {foreign_table_name}.{foreign_key}")
        for join_sentence in L:
            if self.verify_join_already_in_query(split_query[1], join_sentence): L.remove(join_sentence)
    
        return split_query[0] + f"FROM {table_name}" + "".join(L) + split_query[1]

    def add_interrogation_to_query(self, query, table_name_condition):
        table_name_key = f"id_{table_name_condition}"
        condition = f"( ? IS NULL OR ? = 'ALL' OR {table_name_condition}.{table_name_key} = ? )"
        
        # For AND condition (& sign)
        
        # EXISTS (SELECT 1 FROM work__ambiance wa1 
        #         JOIN ambiance a1 ON wa1.id_ambiance = a1.id_ambiance 
        #         WHERE wa1.id_work = work.id_work AND a1.id_ambiance = ?)
        # AND 
        # EXISTS (SELECT 1 FROM work__ambiance wa2 
        #         JOIN ambiance a2 ON wa2.id_ambiance = a2.id_ambiance 
        #         WHERE wa2.id_work = work.id_work AND a2.id_ambiance = ?)
        
        if condition in query:
            query = query.replace(condition, condition.replace(")", f"OR {table_name_condition}.{table_name_key} = ? )"))
        
        else :
            # First remove any subqueries to simplify the query
            # print ("query", "\n", query, "\n")
            before_sub_query, sub_query, after_sub_query = self.split_subqueries(query)
            # print("split_query", "\n", before_sub_query, "\n", sub_query, "\n", after_sub_query, "\n")
            
            
            if "GROUP BY " in after_sub_query:
                item_to_split = "GROUP BY "
            elif "ORDER BY " in after_sub_query:
                item_to_split = "ORDER BY "
            else:
                item_to_split = ""
                
            query_order = after_sub_query.split(item_to_split) if item_to_split != "" else [after_sub_query, ""]
            
            if "WHERE" in after_sub_query:
                query_add = " AND "
            else:
                query_add = " WHERE "
                            
            # print("add_interrogation_to_query", "\n", before_sub_query, "\n",sub_query, "\n", query_order[0], "\n", query_add, "\n", condition, "\n", item_to_split, "\n", query_order[1])
            query = before_sub_query + sub_query + query_order[0] + query_add + condition + item_to_split + query_order[1]
        return query


class DatabaseManager:
    def __init__(self, db_name : bool):
        db_path = f"{db_name}.db"

        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.path=db_path
        initialization = DB_initialization(self.path)
        self.field_positions, self.field_conditions, self.field_types = initialization.get_column_positions

    def get_table(self, table_name):
        return Table(self.path, table_name)


class CustomPopupMessagebox(CTkMessagebox):
    def __init__(self, default_font, master=None, delay=None, **kwargs):
        kwargs.setdefault("button_color", None)
        kwargs.setdefault("button_hover_color", None)
        kwargs.setdefault("font", default_font)
        kwargs.setdefault("fg_color", None)
        kwargs.setdefault("width", 800)
        kwargs.setdefault("height", 400)
        
        super().__init__(master, **kwargs)

        if delay : self.after(delay, self.destroy)
        
class ValidationCancelled(Exception):
    pass


class ComparisonMain(Main):
    def __init__(self, master, db_name1, db_name2=None):
        self.master = master
        self.db_name1 = db_name1
        
        # Create backup directory if it doesn't exist
        backup_dir = os.path.join(current_directory, "db_backups")
        os.makedirs(backup_dir, exist_ok=True)
        
        # Generate a timestamp for the backup
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create backup filename
        backup_filename = f"{db_name1}_{timestamp}.db"
        backup_path = os.path.join(backup_dir, backup_filename)
        
        # Create a backup of the original database
        try:
            # If the original database exists, create a copy
            if os.path.exists(f"{db_name1}.db"):
                shutil.copy2(f"{db_name1}.db", backup_path)
                print(f"Created backup: {backup_path}")
            
            # Connect to the original database
            self.db1 = sqlite3.connect(f"{db_name1}.db")
            
            # If a second database name is provided, use it
            if db_name2:
                self.db2 = sqlite3.connect(f"{db_name2}.db")
            else:
                # Otherwise, use the most recent backup as the comparison database
                backup_files = sorted([f for f in os.listdir(backup_dir) if f.startswith(db_name1) and f.endswith('.db')])
                
                # If there are previous backups, use the second most recent as db2
                if len(backup_files) > 1:
                    comparison_db = os.path.join(backup_dir, backup_files[-2])
                    self.db2 = sqlite3.connect(comparison_db)
                    print(f"Using previous backup for comparison: {comparison_db}")
                else:
                    self.db2 = None
        
        except Exception as e:
            print(f"Error during database backup: {e}")
            raise
        
        # If this is a subclass of another class, call the parent's __init__
        super().__init__(master, db_name1)

    def __del__(self):
        # Close database connections
        if hasattr(self, 'db1'):
            self.db1.close()
        if hasattr(self, 'db2'):
            self.db2.close()

    def show_artist(self):
        # Override only the show_artist method to add the difference button
        self.ui_manager.clear()
        
        home_frame = ctk.CTkFrame(self.master)
        home_frame.pack(fill=ctk.BOTH, expand=True)
        
        home_frame.grid_columnconfigure((0, 1, 2), weight=1, uniform="col")
        home_frame.grid_rowconfigure(0, weight=1)

        # Reuse the same buttons from parent class
        self.left_button = ctk.CTkButton(
            home_frame, 
            text="Query", 
            font=("Arial", 100), 
            command=self.show_artist_query, 
            corner_radius=0
        )
        self.left_button.grid(row=0, column=0, sticky="nsew")

        self.middle_button = ctk.CTkButton(
            home_frame, 
            text="Table", 
            font=("Arial", 100), 
            command=self.show_artist_table, 
            corner_radius=0
        )
        self.middle_button.grid(row=0, column=1, sticky="nsew")

        # Add the new difference button
        self.right_button = ctk.CTkButton(
            home_frame, 
            text="Difference", 
            font=("Arial", 100), 
            command=self.show_difference, 
            corner_radius=0
        )
        self.right_button.grid(row=0, column=2, sticky="nsew")

    def show_difference(self):
        self.ui_manager.clear()

        frame = ctk.CTkFrame(self.master)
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
            self.master, 
            text="Back", 
            command=self.show_artist, 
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
    # db_path = f"work.db"
    # path=db_path
    # initialization = DB_initialization(path, import_values_from_jbdownloader_instagram=True)
    
    root = ctk.CTk()
    # app = Main(root, db_name="work")
    app = ComparisonMain(root, db_name1="work")
    app.run()

    