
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
from send2trash import send2trash
import filecmp

import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
parent_directory = os.path.dirname(current_directory)
utils_directory = os.path.join(current_directory, "Utils")
sys.path.insert(1, utils_directory)
sys.path.insert(1, current_directory)

### DONE Gérer la création albums (avec nv fenetres et la transmissions du dict via les fenêtre)
### DONE Généralisation de l'utilisation de main
### DONE Slide button for album + open the whole album + manage binding for the sliding + manager size of the frame / img for an album
### DONE Afficher dans le bon ordre les images des albums
### DONE backups 
### DONE Au lieu d'avoir les n_n qui mettent du temps à s'afficher dans le display work (en appuyant sur plus) pourquoi pas avoir une liste de n_n qui remplace le +
### DONE Gérer dans la foulée le OR et AND des sql n_n
### DONE Gérer dans la foulée les field name avec > = < dans les sql
### DONE Bloquer l'affichage à 20 work / 50 text (display) et 30 dans les listes déroulantes
### DONE check for error in url ("artstation" should be in the url etc)
### DONE Transformer work.numerotation en decimal
### DONE Virer les null dans les bitables (et régler le problème pour que ca n'arrive plus)
### DONE que le bouton Add/Update soit remplacer par le bouton en hatu à droite "Add"
### DONE Automatiser la création de bouton dans le menu et améliorer son affichage


### TODO Continuer d'Automatiser la création de bouton dans le menu et améliorer son affichage
### TODO S'occuper de combler tous les programmes d'erreur
### TODO Reconstruire proprement les champ de DB (notamment avec les NOT NULL, les DEFAULT, et les cascade de PK)
### TODO top priority Patreon, twitch, youtube or other to buy
### TODO long term : query pour verif si pas de pb 
### TODO give up is_front? (Replace by the order_index)

from DB_utils import Table, DB, print_all_tables_and_columns
from AutocompleteCombobox import StyledAutocompleteCombobox, ImageAutocompleteCombobox, idStyledAutocompleteCombobox
from DB_initialization import DB_initialization
from Utils import is_path, resize_img_length_goal, get_text_width, is_pic_format, is_video_format, has_valid_extentions, valid_extentions, resize_to_fit
from Dl_work import Dl_work, FileToUrlDB, DeletedFilesDB

class Main:
    def __init__(self, master):
        # Opening the file that saves all the changes      
        self.current_directory = current_directory  
        self.history_of_deleted_files = DeletedFilesDB(os.path.join(parent_directory, "Ressources", "Work", "history_of_deleted_files.db"))
        self.file_url_db = FileToUrlDB(os.path.join(parent_directory, "Ressources", "Work", "filename_to_url.db"))
        self.history_of_deleted_files_path = os.path.join(parent_directory, "Ressources", "Work", "history_of_deleted_files.db")
        self.file_url_db_path = os.path.join(parent_directory, "Ressources", "Work", "filename_to_url.db")
        self.save_changes_db_file_path = os.path.join(parent_directory, "Ressources", "Work","save_changes_db_file.txt")
        self.work_db_path = os.path.join(parent_directory, "Ressources", "Work","work.db")
        self.backups()
        
        self.scaling = 1
        self.master = master
        self.self_main__history = []
        self.master_history = []
        self.navigation_manager = NavigationManager()
        self.db_manager = DatabaseManager(self, work2_db_path = None)
        self.ui_manager = UIManager(self)

        self.list_of_table_name_with_displayed_bitable = {"work":[], "artist":["work"], "convention":[]} # key are the tables that display all the bitable, value are exception in the bitable
        

        self.show_test_scaling()
        
    def initialisation(self, new_master=None, new_window=False):
        # print("initialisation", self.master)
        if new_master :self.master = new_master
        self.navigation_manager = NavigationManager(new_window=new_window)
        self.db_manager = DatabaseManager(self, work2_db_path = None)
        self.dl_work = Dl_work(self)
        self.ui_manager = UIManager(self)
        self.button_manager = ButtonManager(self)
        self.utils = Utils(self)
        self.query_joiner = SQLQueryJoiner(self)
        self.new_window = NewWindow(self)
        

        self.add_edit_manager = AddEditManager(self)
        self.tk_manager = ToolkitManager(self)
        self.display_manager = DisplayManager(self)
        ctk.set_appearance_mode(self.appearance_mode)
    

    def create_edit_work_button(self, frame):
        query = """
            SELECT work.id_work, work.work, a.artist 
            FROM work
            JOIN artist__work aw ON aw.id_work = aw.id_work
            JOIN artist a ON aw.id_artist = a.id_artist
            ORDER BY work.id_work DESC
            LIMIT 5
        """
        self.add_edit_manager.edit_work_from_cbbx(frame, query, 100, "work")

    def create_edit_artist_button(self, frame):
        query = """
            SELECT id_artist, artist 
            FROM artist 
        """
        self.add_edit_manager.edit_text_from_cbbx(frame, query)
        
    def create_edit_button_helper(self, table_name, frame):
        query = f"""
            SELECT id_{table_name}, {table_name} 
            FROM {table_name} 
        """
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

        button_groups = ["Choose the DB",
        {
            "Work": lambda: self.show_work_DB(),
        }
        ]
        self.navigation_manager.navigate_to(self.show_menu_helper, button_groups, show_choose_db=True)
           
    def show_work_tables(self, second_page=None, new_window=None):
        button_groups = ["Choose the group of tables", 
        {
            "Work ": ["Choose your group / table",
            {
                "Work": {},
                "Work Type": {},
                "Size": {},
                "Album": {},
                "To Draw": {},
                "Other Use": {},
                "Visual Description": ["Choose your table",
                {
                    "Ambiance": {},
                    "Aesthetic": {},
                    "Subject": {},
                    "Scene": {},
                    "Technique": {},
                    "Tag": {},
                    "Pg": {},
                    "Fanart": {},
                }],
            }],  
            "Artist ": ["Choose you table",
            {
                "Artist": {},
                "Production": {},
                "Site": {},
            }],
            "Convention ": ["Choose you table",
            {
                "Convention": {},
                "Convention Name": {
                    "Add Conv Name": lambda: self.add_edit_manager.show_add_item("convention_name"),
                    "Display Conv Name": lambda: self.display_manager.show_display_helper("convention_name", mouse_over=False, click_callback=True),
                    "Edit Conv Name": lambda frame: self.create_edit_button_helper("convention_name", frame)    
                },
            }],
        }]
        
        self.navigation_manager.navigate_to(self.show_menu_helper, button_groups, second_page=second_page, new_window=new_window)     
        
    def show_work_query(self, second_page=None):
        button_groups = ["Choose the query", 
            {
            "Best Work": lambda: self.display_manager.show_best_works(mouse_over=True, click_callback=True),
            "Work rating interface": lambda: self.display_manager.show_best_works(change_rating=True, click_callback=True),
            "Error / To complete" : ["Choose the error/complete checker",
                {
                "Same url for different site": lambda: self.display_manager.same_url_for_different_site(mouse_over=False, click_callback=True),
                "Work without Path": lambda: self.display_manager.show_work_without_path(mouse_over=False, click_callback=True),
                "Work without Rating": lambda: self.display_manager.show_work_without_rating(mouse_over=False, click_callback=True),
                "Work without Rating to draw but to draw": lambda: self.display_manager.show_work_without_rating_to_draw(mouse_over=False, click_callback=True),
                "Artist without Rating": lambda: self.display_manager.show_artist_without_rating(mouse_over=False, click_callback=True),
                "Association url to site": lambda: self.display_manager.show_bad_association_url_to_site(mouse_over=False, click_callback=True),
                "To buy again...": lambda: self.display_manager.to_buy_again(mouse_over=False, click_callback=True),
                }
                ],
            "Program" : ["Choose the program",
                {
                "Pg Opening Artists url" : lambda: self.display_manager.opening_artist_url(),
                "Pg Download Work" : lambda: self.dl_work.check_and_act(),
                "Pg Delete Unreferenced Files" : lambda: self.display_manager.delete_unreferenced_files(), #files in directory that are not link with any path in the DB
                "Pg Include Files into DB" : lambda: self.display_manager.include_files_into_DB(),
                }
                ],
            }
        ]
        
        self.navigation_manager.navigate_to(self.show_menu_helper, button_groups, second_page=second_page)

    def button_builder(self, table_name, **kwargs):
        button_groups = ["Choose your interaction"]
        dict_of_button = {}
        dict_of_button [f"Add {table_name}"] = lambda: self.add_edit_manager.show_add_item(self.utils.name_to_table_name(table_name))
        dict_of_button [f"Display {table_name}"] = lambda: self.display_manager.show_display_helper(self.utils.name_to_table_name(table_name), mouse_over=True, click_callback=True)
        if table_name != "Work" : dict_of_button [f"Edit {table_name}"] = lambda frame: self.create_edit_button_helper(self.utils.name_to_table_name(table_name), frame)
        else : dict_of_button [f"Edit {table_name}"] = lambda frame: self.create_edit_work_button(frame)
        button_groups.append(dict_of_button)
        return button_groups

    def show_menu_helper(self, button_groups, second_page=None, show_choose_db=False, new_window=None):   
        title_of_the_page, dict_of_button = button_groups  
        if new_window is None : new_window=self.master
        
        self.ui_manager.clear()           
        self.ui_manager.classical_display(scrollable_frame=True)
        self.ui_manager.title(title_of_the_page, initialisation_replace_db=True)
        
        def wrap_command(cmd):
            if callable(cmd):
                return lambda: self.navigation_manager.navigate_to(cmd)
            elif isinstance(cmd, list) or isinstance(cmd, dict):
                return lambda: self.navigation_manager.navigate_to(self.show_menu_helper, cmd)
            else:
                return cmd  # If it's not a function or dict, return as is
        
        if not show_choose_db:        
            # if new_window==self.master : self.ui_manager.clear()    
            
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
                        
                    if isinstance(value, list):
                        result = find_key_in_nested_dict(value[1], target_key)
                        if result is not None:
                            return result
                            
                return None
            
            if second_page : title_of_the_page, dict_of_button = find_key_in_nested_dict(dict_of_button, second_page)
        
        # Create buttons with fixed height
        for i, (group_name, buttons) in enumerate(dict_of_button.items()):
            col = i % 2
            row = i // 2
            
            group_frame = ctk.CTkFrame(self.frame_main_content, fg_color="transparent", height=200)  # Fixed height Frame
            group_frame.grid(row=row, column=col, padx=30, pady=20, sticky="nsew")
            
            if isinstance(buttons, list) or isinstance(buttons, dict):
                if isinstance(buttons, dict) : buttons = self.button_builder(group_name, **buttons)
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
                if group_name.startswith("Pg"): # doesn't go anywhere, simply launch the program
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
                    buttons(group_frame) # no need to wrap it with navigate_to bc it is already in the function edit_text_from_cbbx + no button needed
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
        self.frame_main_content.grid_columnconfigure(0, weight=1, uniform="col")
        self.frame_main_content.grid_columnconfigure(1, weight=1, uniform="col")
        
        # Configure rows to expand
        for i in range(len(dict_of_button) // 2 + len(dict_of_button) % 2):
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
        self.master.mainloop()
            
    def backups(self):
        # Create backup directory if it doesn't exist
        self.backup_dir = os.path.join(parent_directory, "Ressources", "Work", "backups")
        os.makedirs(self.backup_dir, exist_ok=True)
        
        # Generate a timestamp for the backup
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create backup filename
        backup_subdir = os.path.join(parent_directory, "Ressources", "Work", "backups", f"backup_{timestamp}")
        
        list_of_subdir = [os.path.join(dirpath, dirname) for dirpath, dirnames, _ in os.walk(self.backup_dir) for dirname in dirnames]
        if len(list_of_subdir)>=1:
            difference_bool = False #check if there's been any difference since the last backup, if not no need to create a new backup
            for file_path in [self.history_of_deleted_files_path, self.file_url_db_path, self.save_changes_db_file_path, self.work_db_path]:
                filename = os.path.relpath(file_path, os.path.join(parent_directory, "Ressources", "Work"))
                reference_subdir = sorted(list_of_subdir)[-1]
                backup_file_path = os.path.join(reference_subdir, filename)
                if not filecmp.cmp(file_path, backup_file_path):
                    difference_bool = True
        else : difference_bool = True
        
        if difference_bool:
            os.makedirs(backup_subdir, exist_ok=True)
            
            for file_path in [self.history_of_deleted_files_path, self.file_url_db_path, self.save_changes_db_file_path, self.work_db_path]:
                filename = os.path.relpath(file_path, parent_directory)
                backup_file_path = os.path.join(backup_subdir, filename)
                
                # Create a backup of the original files
                if os.path.exists(filename):
                    shutil.copy2(filename, backup_file_path)
                    # print(f"Created backup: {backup_file_path}")
     
    def change_master(self, new_master):
        self.master_history += [self.master]
        self.master = new_master
        
    def comeback_master(self):
        self.master = self.master_history.pop()
        print("new_window=False")
        self.initialisation(new_window=False)  
        
    def save_interesting_object_from_previous_window(self): # cannot deepcopy tkinter things
        pass
        # self.self_main__history += [self.main.display_manager]
        
    def retrieve_interesting_object_from_previous_window(self):
        pass
        # self.display_manager = self.self_main__history.pop()   
          
                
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
                # print("Remove the last instance")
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
        
        # print("__init__", "\n", NavigationManager._instances)
        # for index, instance in enumerate(NavigationManager._instances):
            # print(index, "instance.history", instance.history,"\n", "instance.current_page", instance.current_page, instance.current_args,"\n","\n")
            # print(index, "instance.current_page", instance.current_page, instance.current_args,"\n","\n")

    def navigate_to(self, page_function, *args, **kwargs):
        # print("pre_navigate_to", page_function, "\n", NavigationManager._instances)
        # for index, instance in enumerate(NavigationManager._instances):
            # print(index, "instance.history", instance.history,"\n", "instance.current_page", instance.current_page, instance.current_args,"\n","\n")
            # print(index, "instance.current_page", instance.current_page, instance.current_args,"\n","\n")
        if self.current_page:
            self.history.append((self.current_page, self.current_args, self.current_kwargs))
        self.current_page = page_function
        self.current_args = args
        self.current_kwargs = kwargs
        page_function(*args, **kwargs)
        # print("navigate_to", "\n", NavigationManager._instances)
        # for index, instance in enumerate(NavigationManager._instances):
            # print(index, "instance.history", instance.history,"\n", "instance.current_page", instance.current_page, instance.current_args,"\n","\n")
            # print(index, "instance.current_page", instance.current_page, instance.current_args,"\n","\n")

    def go_back(self):
        if self.history:
            previous_page, args, kwargs = self.history.pop()
            self.current_page = previous_page
            self.current_args = args
            self.current_kwargs = kwargs
            previous_page(*args, **kwargs)
            # print(self.history)

        # else:
        #     print("No previous page in history")
        # print("go_back", "\n", NavigationManager._instances)
        for index, instance in enumerate(NavigationManager._instances):
            # print(index, "instance.history", instance.history,"\n", "instance.current_page", instance.current_page, instance.current_args,"\n","\n")
            print(index, "instance.current_page", instance.current_page, instance.current_args,"\n","\n")

    def refresh(self):
        print("refresh", self.current_page, "---", self.current_args, "---", self.current_kwargs)
        if self.current_page: self.current_page(*self.current_args, **self.current_kwargs)
        # for index, instance in enumerate(NavigationManager._instances):
            # print(index, "instance.history", instance.history,"\n", "instance.current_page", instance.current_page, instance.current_args,"\n","\n")
            # print(index, "instance.current_page", instance.current_page, instance.current_args,"\n","\n")

    def clear_history(self):
        self.history.clear()
        self.current_page = None
        self.current_args = None
        self.current_kwargs = None
        # print("clear_history", "\n", NavigationManager._instances, "\n", self.history, "\n","\n")

class ButtonManager:
    def __init__(self, main):
        self.main = main

    def create_cbbx_from_table_name(self, frame, table_name, all_item=False, pack=True, **kwargs):
        if table_name == "convention":
            item_data = self.main.cursor.execute(self.dropdown_convention_query()).fetchall()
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
        button = ctk.CTkButton(frame, text=f"Internet", command=lambda : webbrowser.open(url), font=self.main.default_font)
        return(button)

    def open_image_full_via_windows_app(self, event, relative_path):
        if event.num == 3:  # Right click
            file_path = os.path.join(parent_directory, relative_path)
            if os.path.exists(file_path):
                try:
                    work = Image.open(file_path)
                    work.show()  # Opens in default viewer
                    pyautogui.press("f11")
                except Exception as e:
                    print(f"Error opening image: {e}")
            else:
                print(f"File {file_path} does not exist.")

class NewWindow:
    def __init__(self, main):
        self.main = main
        
    def show_in_new_window(self, self_main_display_manager=None):
        """_summary_

        Args:
            self (_type_): self=self.main.new_window
            self_main_display_manager (_type_): self dans display manager donc = self.main.display_manager

        Returns:
            _type_: _description_
        """
        if self_main_display_manager : print(">> Au début id_self_main_display_manager", id(self_main_display_manager))
        new_window_toplevel = ctk.CTkToplevel(master=self.main.master)
        new_window_toplevel.grab_set()  
        new_window_toplevel.geometry("800x600")
        self.main.save_interesting_object_from_previous_window()
        self.main.change_master(new_window_toplevel)   
        self.main.initialisation(new_master=new_window_toplevel, new_window=True)
        
        def on_closing():
            self.main.retrieve_interesting_object_from_previous_window()
            if self_main_display_manager : self.transfer_object_from_actual_to_previous_window(self_main_display_manager)
            self.main.comeback_master()
            new_window_toplevel.destroy()

        # Bind the on_closing function to window close event
        new_window_toplevel.protocol("WM_DELETE_WINDOW", on_closing)
        return new_window_toplevel, self.main
        
    def transfer_object_from_actual_to_previous_window(self, self_main_display_manager):
        if hasattr(self.main.display_manager, 'add_to_album_dict') : self_main_display_manager.add_to_album_dict = self.main.display_manager.add_to_album_dict

       
class AddEditManager:
    def __init__(self, main):        
        self.main = main
        self.master = self.main.master
        self.navigation_manager = self.main.navigation_manager
        self.utils = self.main.utils
        self.db_manager = self.main.db_manager
        self.ui_manager = self.main.ui_manager
        self.button_manager = self.main.button_manager
        self.new_window = self.main.new_window
        self.default_font = self.main.default_font

        self.ctklable_width = 250    
        
    def _show_add_edit_item(self):
        self.add_item_entries = {}
        self.ui_manager.clear()
        self.ui_manager.classical_display(scrollable_frame=True)
        self.frame_main_content = self.main.frame_main_content
        self.frame_title = self.main.frame_title
        self.frame_button = self.main.frame_button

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

    def create_form(self, table_name, item_data=None):
        form_frame = ctk.CTkFrame(self.frame_main_content, fg_color="transparent")
        form_frame.pack(pady=10, padx=5, fill="x")
        self.first_media_field = True
        
        fields = list(self.main.field_positions[table_name].keys())
        if "work" == table_name and item_data:        
            if 1 == item_data[self.main.field_positions["work"]["id_convention"]]:
                for field in ["id_size", "numerotation"] : fields.remove(field)
        self.add_item_entries[table_name] = {}
        for index, field in enumerate(fields):
            if not (item_data is None and index == 0):  # Skip ID field when adding
                self.create_field(form_frame, table_name, field, item_data)

        if table_name in self.main.list_of_table_name_with_displayed_bitable.keys():
            self.handle_n_n_relations(form_frame, table_name, item_data)

        if table_name == "artist" and item_data is not None:
            id_artist = item_data[self.main.field_positions[table_name]["id_artist"]]  
            self.display_work_of_artist(table_name, id_artist)
            
        if table_name == "album" and item_data is not None:
            id_album = item_data[self.main.field_positions[table_name]["id_album"]]  
            self.display_work_of_album(table_name, id_album)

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

            label_frame = ctk.CTkFrame(row, fg_color=("gray81", "gray19"))
            label_frame.pack(side="left",  padx=5, pady=0)
            label = self.utils.field_name_to_name(table_name, field)
            ctk.CTkLabel(label_frame, text=label, width=self.ctklable_width, font=self.default_font).pack(padx=2, pady=2)

            value_frame = ctk.CTkFrame(row, fg_color=("gray81", "gray19"), corner_radius=8)
            value_frame.pack(side="left", fill="both", expand=True, padx=5)
            # print(field)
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

    def create_foreign_key_field(self, row, table_name, field, item_data, bitable_name):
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

        edit_button = ctk.CTkButton(
            row, 
            text="Edit", 
            command=lambda: self.main.show_work_tables(second_page=self.utils.table_name_to_name(foreign_table)), # no need navigate to, already used in def of show_work_tables 
            width=100, 
            font=self.default_font
        )

        edit_button.bind("<Button-2>", lambda event: self.main.show_work_tables(second_page=self.utils.table_name_to_name(foreign_table),
            new_window=self.new_window.show_in_new_window()[0]))
        edit_button.pack(side="left", padx=5, pady=0)
        edit_button.pack(side="left", padx=5, pady=0)
           
    def get_foreign_key_value(self, table_name, field, id):
        if table_name=="convention":
            query = self.button_manager.dropdown_convention_query().split("ORDER")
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

    def create_media_field(self, table_name, field, item_data, preview_label=None, container=None, bitable_name=False):
        if container is None:
            container = ctk.CTkFrame(self.frame_main_content)
            container.pack(pady=10)
            
        # Use provided preview_label and container, or create default ones
        if preview_label is None:
            preview_label = ctk.CTkLabel(container, text="No work selected", width=200, height=200, font=self.main.font_button)
            preview_label.pack(pady=10)
        
        
        # Existing media field logic
        if item_data:
            selected_work_path = item_data[self.main.field_positions[table_name][field]]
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
                            font=self.main.font_button)
        button.pack(side="bottom", pady=5)

    def create_regular_field(self, row, table_name, field, item_data, bitable_name):
        entry = ctk.CTkEntry(row, font=self.default_font)
        if item_data:
            placeholder = str(item_data[self.main.field_positions[table_name][field]])
            if placeholder is None : placeholder = ""
            entry.insert(0, placeholder)
        entry.pack(side="left", expand=True, fill="x", padx=(5,0))
        if bitable_name : self.add_item_entries[table_name][field].append(entry)
        else : self.add_item_entries[table_name][field] = entry
    
    def handle_n_n_relations(self, form_frame, table_name, item_data):
        list_of_foreign_table_name = []
        for bitable_name in self.utils.get_related_bitables(table_name):
            if not any(name in bitable_name for name in self.main.list_of_table_name_with_displayed_bitable[table_name]):
                list_of_foreign_table_name.append(self.utils.get_foreign_table_name_from_bitable_name(bitable_name, table_name))
        
        if "work" == table_name and item_data:        
            if "Photography" == self.main.cursor.execute("SELECT work_type FROM work_type WHERE id_work_type = ?", (item_data[self.main.field_positions["work"]["id_work_type"]],)).fetchall()[0][0]:
                for table in ["aesthetic", "technique"] : list_of_foreign_table_name.remove(table)
            
        cbbx = StyledAutocompleteCombobox(
            form_frame, 
            font=self.default_font, 
            values=list_of_foreign_table_name,
            command=lambda foreign_table_name : self.create_n_n_relation_field(form_frame, table_name, foreign_table_name, item_data),
            dropdown_height=350, 
            width=250, 
            dropdown_in_frame=False, 
            pack=False, 
            all_item=True
        )
        cbbx.pack(side="left", padx=5)
            
            

    def create_n_n_relation_field(self, form_frame, table_name, foreign_table_name, item_data):
        bitable_name = self.utils.get_bitable_name_from_foreign_table_name (table_name, foreign_table_name)
        row = ctk.CTkFrame(form_frame, fg_color="transparent")
        row.pack(fill="x", pady=5, padx=0)

        label_frame = ctk.CTkFrame(row, fg_color=("gray81", "gray19"))
        label_frame.pack(side="left", anchor="n", padx=5, pady=5)
        label = self.utils.table_name_to_name(foreign_table_name)
        ctk.CTkLabel(label_frame, text=label, width=self.ctklable_width, font=self.default_font).pack(padx=2, pady=2)

        self.add_item_entries[bitable_name] = {}
        fields = list(self.main.field_positions[bitable_name].keys())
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
            command=lambda: self.main.show_work_tables(second_page=self.utils.table_name_to_name(foreign_table_name)), # no need navigate to, already used in def of show_work_tables 
            width=100, 
            font=self.default_font
        )

        edit_button.bind("<Button-2>", lambda event: self.main.show_work_tables(second_page=self.utils.table_name_to_name(foreign_table_name),
            new_window=self.new_window.show_in_new_window()[0]))
        edit_button.pack(side="left", padx=5, pady=0)
        edit_button.pack(side="left", padx=5, pady=0)

        if related_item:
            id_value, value = related_item[0], related_item[1]
            entry.set(value)
            entry.selected_id = id_value

            fields = list(self.main.field_positions[bitable_name].keys())
            for field in fields:
                if not self.utils.is_bitable_key(bitable_name, field):
                    self.create_field(secondary_entry_frame, bitable_name, field, related_item[2:], bitable_name=True)
        else:
            fields = list(self.main.field_positions[bitable_name].keys())
            for field in fields:
                if not self.utils.is_bitable_key(bitable_name, field):
                    self.create_field(secondary_entry_frame, bitable_name, field, None, bitable_name=True)

        self.add_item_entries[bitable_name][f"id_{foreign_table_name}"].append(entry)

        return entry

    def remove_n_n_entry(self, row, bitable_name, foreign_table_name, entry):
        # Supprimer l'entrée de la liste
        index = self.add_item_entries[bitable_name][f"id_{foreign_table_name}"].index(entry)
        for field in self.add_item_entries[bitable_name].keys():
            table_name = self.utils.get_foreign_table_name_from_bitable_name(bitable_name, foreign_table_name)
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
        if id:
            ctk.CTkButton(self.frame_button, text=f"+", width=100,
                        command=lambda: self.navigation_manager.navigate_to(show_add_item_with_a_save_before, table_name, id), 
                        font=self.main.font_button).pack(side="right", padx=5)
            
            ctk.CTkButton(self.frame_button, text=f"Del", width=100,
                        fg_color="brown", command=lambda: self.delete_and_actualize(table_name, id), 
                        font=self.main.font_button).pack(side="right", padx=5)
            
            nav_frame = ctk.CTkFrame(self.frame_button, fg_color="transparent")
            nav_frame.pack(side="right", padx=10)
            ctk.CTkButton(nav_frame, text="<", 
                        command=lambda: self.navigate_to_id (table_name, id, direction="backward"),
                        font=self.main.font_button, width=30).pack(side="left", padx=(5,2))

            ctk.CTkButton(nav_frame, text=">", 
                        command=lambda: self.navigate_to_id (table_name, id, direction="forward"),
                        font=self.main.font_button, width=30).pack(side="left", padx=(2,5))
            
            def show_add_item_with_a_save_before(table_name, id):
                update_success = self.add_or_edit_item(table_name, id)
                if not update_success:
                    return  # Stop if update failed
                else : self.master.after(1600, lambda: self.navigation_manager.navigate_to(self.show_add_item, table_name)) 

        action = "Update" if id else "Add"
        ctk.CTkButton(self.frame_button, text=f"{action}", # {self.utils.table_name_to_name(table_name)}", 
                    command=lambda: self.handle_button_action(table_name, id, **kwargs), 
                    font=self.main.font_button).pack(side="right", padx=5)
        
        def quit(quit_callback): quit_callback()
        quit_callback = kwargs.get("opening_artist_url", None)
        if quit_callback : 
            site_button = ctk.CTkButton(self.frame_main_content, text="QUIT", command=lambda: quit(quit_callback), font=self.main.font_button)
            site_button.pack(padx=10, pady=5)


    def handle_button_action(self, table_name, id, **kwargs):
        try:
            self.add_or_edit_item(table_name, id)                
        except ValidationCancelled:
            pass

    def navigate_to_id(self, table_name, current_id, direction="forward", update=True, on_complete=None):
        def find_new_id():
            # Put the code that should run after the popup here
            error = True
            if direction == "forward":
                id_range = range(current_id + 1, current_id + 101)
            else:
                id_range = range(current_id - 1, current_id - 101, -1)
            
            for new_id in id_range:
                if self.check_id_exists(table_name, new_id): return new_id
                else : return None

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
                else : self.master.after(1600, lambda: self.navigation_manager.navigate_to(self.show_edit_item, table_name, new_id)) 
                
            # Wait for the popup message to disappear (1500ms + a small buffer)
            self.master.after(1600, lambda: raise_error_if_no_new_id(new_id))
            return  # Stop here to prevent immediate execution


    def check_id_exists(self, table_name, id):
        try:
            query = f"SELECT COUNT(*) FROM {table_name} WHERE id_{table_name} = ?"
            count = self.main.cursor.execute(query, (id,)).fetchone()[0]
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

    def gather_data_from_form(self, table_name, id) : #-> Dict[str, Any]
        data = {table_name: {}}
        for field in self.add_item_entries[table_name].keys(): # don't use self.main.field_positions[table_name].keys() since some field deleted (if id_conv=1 for example)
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
        # print("data", data)
        
        if table_name in self.main.list_of_table_name_with_displayed_bitable.keys():
            for bitable_name in list(self.add_item_entries.keys())[1:]:
                if not any(name in bitable_name for name in self.main.list_of_table_name_with_displayed_bitable[table_name]):
                    data[bitable_name] = {}
                    for field in self.main.field_positions[bitable_name].keys():
                        data[bitable_name][field] = []
                    for field in self.main.field_positions[bitable_name].keys():
                        if self.utils.is_bitable_key(bitable_name, field):
                            for entry in self.add_item_entries[bitable_name][field]:
                                data[bitable_name][f"id_{table_name}"].append(id)
                                data[bitable_name][field].append(entry.get_id())
                        else :
                            for entry in self.add_item_entries[bitable_name][field]:
                                data[bitable_name][field].append(entry.get())
        # print("data", data)
        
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
            
            condition = self.main.field_conditions[table_name].get(field)
            type = self.main.field_types[table_name].get(field)
            
            if value is None or value == "" or value == "None":
                if value == "None":
                    value = None
                return value
                
            if type == "INTEGER":
                try:
                    value = int(value)
                except ValueError:
                    raise ValueError(f"{field} must be a valid integer")
                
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
                    nb_row = len(data[bitable_name][f"id_{foreign_table_name}"])
                    if f"id_{table_name}" not in data[bitable_name] : data[bitable_name][f"id_{table_name}"] = nb_row*[id]
                    if None in data[bitable_name][f"id_{foreign_table_name}"] : data[bitable_name][f"id_{foreign_table_name}"] = nb_row*[1] # it can be a none despite the fact that it is a foreign key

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
        # print("save_data", data)
        for table, table_data in data.items():
            if table == table_name:
                id = self.save_main_table_data(table, table_data, edit, id)
                print("id", id)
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
        # if not include_files : print("Save the data of :", bitable_name)
        bitable = self.db_manager.get_table(bitable_name)
        
        # Récupère les relations existantes
        existing_relations = set(self.main.cursor.execute(f"SELECT * FROM {bitable_name} WHERE id_{main_table} = ?", (main_id,)).fetchall())
        existing_relations = {tuple(relation) for relation in existing_relations}
        if not include_files : print("Existing relations:", existing_relations)

        new_relations = set()
        nb_rows = len(next(iter(bitable_data.values())))  # Get the number of rows
        for index in range(nb_rows):
            row = tuple(bitable_data[field][index] for field in bitable_data.keys())
            if row[1] is not None and row[1]!=1 : new_relations.add(row)
        if not include_files : print("New relations:", new_relations)

        relations_to_delete = existing_relations - new_relations
        if not include_files : print("Relations to delete:", relations_to_delete)
        for row in relations_to_delete:
            dict_to_delete = dict(zip(bitable_data.keys(), row))
            bitable.delete(dict_to_delete)

        relations_to_add = new_relations - existing_relations
        if not include_files : print("Relations to add:", relations_to_add)
        for row in relations_to_add:
            dict_to_add = dict(zip(bitable_data.keys(), row))
            bitable.insert(dict_to_add) 

        with open(self.main.save_changes_db_file_path, "a", encoding="utf-8") as f:
            f.write(f"Main Id:  {main_id} \n")
            f.write(f"Main Table:  {main_table} \n")
            f.write(f"BiTable:  {bitable_name} \n")
            f.write(f"Existing relations:  {existing_relations} \n")
            f.write(f"New relations: {new_relations} \n")
            f.write(f"Relations to delete: {relations_to_delete} \n")
            f.write(f"Relations to add: {relations_to_add} \n \n")
        
        
        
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
        filetypes_string = " ".join(f"*{ext}" for ext in valid_extentions())
        file_path = filedialog.askopenfilename(filetypes=[("Work files", filetypes_string)])
        
        if file_path:
            relative_path = os.path.relpath(file_path, self.main.current_directory)
            
            # If the field doesn't exist or is not a list, initialize it
            if table_name not in self.add_item_entries or field not in self.add_item_entries[table_name]:
                self.add_item_entries[table_name][field] = ["", ""]
            
            # Update the specific image slot
            self.add_item_entries[table_name][field] = relative_path
            
            # Update the corresponding preview
            self.update_work_preview(relative_path, work_preview)

    def update_work_preview(self, relative_path, work_preview):
        file_path = os.path.join(parent_directory, relative_path)
        
        if is_pic_format(relative_path):
            # Handle work files
            work = Image.open(file_path)
            ctk_work = resize_img_length_goal(work, 400, dimension="height")
            work_preview.configure(image=ctk_work, text="")
            work_preview.work = ctk_work
        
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
            work = Image.fromarray(frame_rgb)
            ctk_work = resize_img_length_goal(work, 400, dimension="height")
            work_preview.configure(image=ctk_work, text="")
            work_preview.work = ctk_work

            # Function to update video frames
            def update_frame():
                ret, frame = cap.read()
                if ret:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    work = Image.fromarray(frame_rgb)
                    ctk_work = resize_img_length_goal(work, 200, dimension="height")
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
                        
    # Helper methods
    def get_related_items(self, table_name, foreign_table_name, id):
        bitable_name = f"{table_name}__{foreign_table_name}"
        if bitable_name not in self.main.field_positions:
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
        
        related_items = self.main.cursor.execute(query, (id,)).fetchall()
        
        return related_items
    
    def get_related_items_exception(self, query, method):
        query2 = method() 
        join_and_where_part = " JOIN " + query.split("JOIN")[1].split("ORDER BY")[0].strip()
        query2_without_order = query2.split("ORDER BY")[0].strip()
        query = query2_without_order + join_and_where_part
        return(query)

    def edit_work_from_cbbx(self, frame, query, work_height, table_name_of_work):
        L_work, L_id_work, L_description = [], [], []
        
        for row in self.main.cursor.execute(query):
            file_path=row[1]
            if not (file_path is None or file_path==""):
                if is_pic_format(file_path) :
                    image = os.path.join(parent_directory, row[1])
                    img = Image.open(image)
                    img = resize_img_length_goal(img, work_height, dimension="height")

                elif is_video_format(file_path):
                    video = VideoFileClip(file_path)
                    video_frame = video.get_frame(0).astype(np.uint8)  # Changed variable name from frame to video_frame
                    img = Image.fromarray(video_frame)
                    img = resize_img_length_goal(img, work_height, dimension="height")
                    video.close()
                    
            L_work.append(img)
            L_id_work.append(row[0])
            L_description.append(row[2])
        
        L_data_work = [L_work, L_id_work, L_description]

        self.entry_manager = ImageAutocompleteCombobox(
            frame, 
            images=L_data_work, 
            command=lambda id: self.show_edit_item(table_name_of_work, id), 
            font=self.main.font_button, 
            font_list=self.default_font, 
            width=500, 
            dropdown_height=500, 
            dropdown_in_frame=True
        )
        self.entry_manager.pack(pady=5, padx=10)
        self.entry_manager.set(f"Edit {self.utils.table_name_to_name(table_name_of_work)}")
    
    def edit_text_from_cbbx(self, frame, query):
        L_id_artist, L_artist = [], []
        for row in self.main.cursor.execute(query):
            L_id_artist.append(row[0])
            L_artist.append(row[1])
        
        L = query.split(" ")
        table_name_of_work = L[L.index("FROM") + 1]
        table_name_of_work = table_name_of_work.strip()

        L_data_artist = [L_artist, L_id_artist]
        self.entry_manager = idStyledAutocompleteCombobox(
            frame, 
            values=L_data_artist, 
            command=lambda id: self.navigation_manager.navigate_to(self.show_edit_item, table_name_of_work, id), 
            font=self.main.font_button, 
            width=300, 
            dropdown_height=350
        )
        self.entry_manager.pack(pady=5, padx=10)
        self.entry_manager.set(f"Edit {self.utils.table_name_to_name(table_name_of_work)}")     


    def display_work_of_artist(self, table_name, id_artist):
        frame = ctk.CTkFrame(self.frame_main_content)
        frame.pack(side="bottom", fill="x")
        query = f"""
                SELECT work.id_work, artist.id_artist, work.work, artist.artist, work.rating
                FROM work
                JOIN artist__work ON artist__work.id_work = work.id_work
                JOIN artist ON artist__work.id_artist = artist.id_artist
                WHERE artist.id_artist={id_artist}
                AND work.work IS NOT NULL
                GROUP BY work.id_work
                """
        self.main.display_manager.show_display_item(table_name, query, frame_for_displaying_work=frame)

    def display_work_of_album(self, table_name, id_album):
        frame = ctk.CTkFrame(self.frame_main_content)
        frame.pack(side="bottom", fill="x")
        query = f"""
                SELECT work.id_work, album.id_album, work.work, album.album, work__album.order_index, work__album.is_front
                FROM work
                JOIN work__album ON work__album.id_work = work.id_work
                JOIN album ON work__album.id_album = album.id_album
                WHERE album.id_album={id_album}
                AND work.work IS NOT NULL
                GROUP BY work.id_work
                ORDER BY work__album.order_index
                """
        self.main.display_manager.show_display_item(table_name, query, frame_for_displaying_work=frame, id_album=id_album)


class DisplayManager:
    def __init__(self, main):
        self.main = main
        
        self.master = self.main.master
        self.navigation_manager = self.main.navigation_manager
        self.utils = self.main.utils
        self.query_joiner = self.main.query_joiner
        self.db_manager = self.main.db_manager
        self.ui_manager = self.main.ui_manager
        self.add_edit_manager = self.main.add_edit_manager
        self.tk_manager = self.main.tk_manager
        self.button_manager = self.main.button_manager
        self.new_window = self.main.new_window
        self.default_font = self.main.default_font

    def show_display_item(self, table_name, query, is_work=None, frame_for_displaying_work=None, **kwargs):
        if is_work is None : is_work = frame_for_displaying_work is not None or table_name=="work"
        # print("self.add_to_album_dict initialisation", getattr(self, "add_to_album_dict", "MISSING"))
        self.rating_dict = {}
        self.deletion_dict = {}
        self.add_to_album_dict = {}
        self.order_in_album_dict = {}
        self.is_front_dict = {}
        self.deletion_from_album_dict = {}
        
        if frame_for_displaying_work is None : 
            self.ui_manager.clear()           
            self.ui_manager.classical_display()
            self.frame_main_content = self.main.frame_main_content
            self.frame_title = self.main.frame_title
            self.frame_button = self.main.frame_button
            self.ui_manager.title(f"Display {self.utils.table_name_to_name(table_name)}")

            ctk.CTkButton(self.main.frame_button, text=f"Add", 
                        command=lambda: self.navigation_manager.navigate_to(self.add_edit_manager.show_add_item, table_name), 
                        font=self.main.font_button).pack(side="right", padx=10)
                
            def update(**kwargs): return self.update_display(table_name, query, scroll_frame, is_work, **kwargs)
            
            top_frame, first_row_frame = self._create_display_layout(update, is_work, table_name, **kwargs)
            self._create_dynamic_layout(top_frame, first_row_frame, table_name, is_work, cbbx_manager={}, **kwargs)

            scroll_frame = ctk.CTkScrollableFrame(self.frame_main_content)
            scroll_frame.pack(side="bottom", fill="both", expand=True)
       
        else : 
            self.frame_main_content = frame_for_displaying_work
            bigger_frame = ctk.CTkFrame(self.frame_main_content)
            bigger_frame.pack(side="bottom", fill="both", expand=True)

            def update(**kwargs): return self.update_display(table_name, query, bigger_frame, is_work, click_callback=True, no_cbbx=True, **kwargs)
            
            top_frame, first_row_frame = self._create_display_layout(update, is_work, table_name, **kwargs)
            update(first_display=True, **kwargs)

    def _create_dynamic_layout(self, top_frame, first_row_frame, table_name, is_work, cbbx_manager : dict, **kwargs):
        self.minimal_cbbx_width = 200
        self.cbbx_manager = cbbx_manager
        self.entry_manager = {}
        self.current_row_frame = first_row_frame
        list_of_table_name_without_bitable = self.utils.get_all_table_name_without_bitable()
        # if is_work : list_of_table_name_without_bitable.remove(table_name)  
        list_of_field_name = self.utils.get_all_field_but_foreign_key(table_name)

        def create_new_row():
            new_row_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
            new_row_frame.pack(side="top", fill="x", padx=5, pady=(0,5))
            return new_row_frame

        def will_overflow(widget):
            total_width = sum(child.winfo_reqwidth() for child in self.current_row_frame.winfo_children()) + widget.winfo_reqwidth()
            return total_width > self.master.winfo_width() - 20

        def create_control_buttons(parent_frame, table_name_or_field_name, widget, and_or_condition="AND", sup_eq_inf_condition="="):
            button_frame = ctk.CTkFrame(parent_frame, fg_color="pink")
            button_frame.pack(side="right", padx=5)
            
            def toggle_and_or():
                # Simply toggle the condition in the dictionary
                current_condition = self.cbbx_manager[table_name_or_field_name][widget]
                new_condition = "OR" if current_condition == "AND" else "AND"
                self.cbbx_manager[table_name_or_field_name][widget] = new_condition
                
                # Update button text
                toggle_btn.configure(text="∨" if new_condition == "OR" else "∧")
            
            def remove_cbbx():
                # Remove the combobox from the dictionary
                if table_name_or_field_name in list_of_table_name_without_bitable :
                    if widget in self.cbbx_manager[table_name_or_field_name]:
                        del self.cbbx_manager[table_name_or_field_name][widget]
                else : 
                    if widget in self.entry_manager[table_name_or_field_name]:
                        del self.entry_manager[table_name_or_field_name][widget]
                
                # Remove the entire widget frame (parent of button_frame)
                widget_frame = parent_frame  # This is the label_and_value_frame
                widget_frame.destroy()
                
            if table_name_or_field_name in list_of_table_name_without_bitable :
                toggle_btn = ctk.CTkButton(
                    button_frame, 
                    text="∨" if and_or_condition == "OR" else "∧", 
                    width=35, 
                    font=self.default_font, 
                    command=toggle_and_or
                )
                toggle_btn.pack(side="left", padx=(2, 0))
                
            remove_btn = ctk.CTkButton(
                button_frame, 
                text="-", 
                width=35, 
                font=self.default_font, 
                command=remove_cbbx
            )
            
            remove_btn.pack(side="left", padx=(0, 2))
            
            return button_frame

        def handle_overflow(widget_frame, label, cbbx_or_entry, text=None, table_name_or_field_name=None, and_or_condition="AND"):
            if will_overflow(label) or will_overflow(cbbx_or_entry):
                self.current_row_frame = create_new_row()
                widget_frame.destroy()
                
                if text is None:
                    widget_frame, label, cbbx_or_entry = handle_table_name_cbbx(table_name_or_field_name, and_or_condition=and_or_condition)
                else:
                    widget_frame, label, cbbx_or_entry = handle_table_name_entry(table_name_or_field_name, text)

            return widget_frame, cbbx_or_entry

        def handle_table_name_cbbx(table_name, and_or_condition="AND"):
            label_and_value_frame = ctk.CTkFrame(self.current_row_frame, fg_color="orange")
            label_and_value_frame.pack(side="left", padx=0, pady=0, fill="x", expand=True)
            
            label = ctk.CTkLabel(label_and_value_frame, text=f"{self.utils.table_name_to_name(table_name)}:", font=self.default_font)
            cbbx = self.button_manager.create_cbbx_from_table_name(label_and_value_frame, table_name, width=self.minimal_cbbx_width, pack=False, all_item=True)
            
            label.pack(side="left", padx=5)
            cbbx.pack(side="left", padx=5, fill="x", expand=True)
            
            # Create control buttons - pass the actual combobox reference
            create_control_buttons(label_and_value_frame, table_name, cbbx, and_or_condition=and_or_condition)
            
            # Force geometry update
            label_and_value_frame.update_idletasks()
            
            return label_and_value_frame, label, cbbx

        def handle_table_name_entry(field_name, sup_eq_inf_condition="="):
            label_and_value_frame = ctk.CTkFrame(self.current_row_frame, fg_color="blue")
            label_and_value_frame.pack(side="left", padx=0, pady=0)
            
            label = ctk.CTkLabel(label_and_value_frame, text=field_name, font=self.default_font)
            
            # Create the comparison operator combobox
            def cbbx_sup_eq_inf(sup_eq_inf_condition):
                self.entry_manager[field_name][entry] = sup_eq_inf_condition
            
            comparison_cbbx = StyledAutocompleteCombobox(
                        label_and_value_frame, 
                        font=self.default_font, 
                        values=[">=", "=", "<="],
                        command=cbbx_sup_eq_inf,
                        dropdown_height=350, 
                        width=70, 
                        dropdown_in_frame=False, 
                        pack=False, 
                        all_item=True
                        )
            comparison_cbbx.set(sup_eq_inf_condition)
            
            entry = ctk.CTkEntry(label_and_value_frame, font=self.default_font)
            
            text_width = get_text_width("1000", self.default_font)
            entry_width = min(text_width + 20, 400)
            entry.configure(width=entry_width)
            
            label.pack(side="left", padx=5)
            comparison_cbbx.pack(side="left", padx=5)
            entry.pack(side="left", padx=5)
            
            # Create control buttons (only remove button for entries)
            create_control_buttons(label_and_value_frame, field_name, entry, sup_eq_inf_condition=sup_eq_inf_condition)
            
            # Force geometry update
            label_and_value_frame.update_idletasks()
            
            return label_and_value_frame, label, entry

        def handle_cbbx_and_entry(cbbx_or_entry, and_or_condition="AND", sup_eq_inf_condition="="):
            if cbbx_or_entry in list_of_table_name_without_bitable:
                if len(self.cbbx_manager[cbbx_or_entry].keys())>=1 : and_or_condition = "OR"
                label_and_value_frame, label, cbbx = handle_table_name_cbbx(cbbx_or_entry, and_or_condition=and_or_condition)
                label_and_value_frame, cbbx = handle_overflow(label_and_value_frame, label, cbbx, table_name_or_field_name=cbbx_or_entry, and_or_condition=and_or_condition)
                
                # Initialize the table in cbbx if it doesn't exist
                if cbbx_or_entry not in self.cbbx_manager:
                    self.cbbx_manager[cbbx_or_entry] = {}
                
                self.cbbx_manager[cbbx_or_entry][cbbx] = and_or_condition
                
            elif cbbx_or_entry in list_of_field_name:
                label_and_value_frame, label, entry = handle_table_name_entry(cbbx_or_entry, sup_eq_inf_condition=sup_eq_inf_condition)
                label_and_value_frame, entry = handle_overflow(label_and_value_frame, label, entry, text=cbbx_or_entry)
                self.entry_manager[cbbx_or_entry][entry] = sup_eq_inf_condition
            else:
                print(f"Error: Unknown cbbx_or_entry: {cbbx_or_entry}")

        # Create the main combobox
        cbbx = StyledAutocompleteCombobox(
            first_row_frame, 
            font=self.default_font, 
            values=list_of_table_name_without_bitable + list_of_field_name,
            command=handle_cbbx_and_entry,
            dropdown_height=350, 
            width=250, 
            dropdown_in_frame=False, 
            pack=False, 
            all_item=True
        )
        cbbx.pack(side="left", padx=5)
        
        if not self.cbbx_manager:
            for table_name in list_of_table_name_without_bitable:
                self.cbbx_manager[table_name] = {}
        else:
            # Recreate existing layout
            for_iteration = list(self.cbbx_manager.items())
            for table_name, dict_of_cbbx in for_iteration:
                if dict_of_cbbx:  # Only process if there are comboboxes
                    for_iteration2 = list(dict_of_cbbx.items())
                    for cbbx_widget, and_or_condition in for_iteration2:
                        handle_cbbx_and_entry(table_name, and_or_condition=and_or_condition)
                        
        if not self.entry_manager:
            for field_name in list_of_field_name:
                self.entry_manager[field_name] = {}
        else:
            # Recreate existing layout
            for_iteration = list(self.entry_manager.items())
            for field_name, dict_of_entry in for_iteration:
                if dict_of_entry:  # Only process if there are comboboxes
                    for_iteration2 = list(dict_of_entry.items())
                    for entry_widget, sup_eq_inf_condition in for_iteration2:
                        handle_cbbx_and_entry(table_name, sup_eq_inf_condition=sup_eq_inf_condition)
                                
        
    def _create_display_layout(self, update, is_work, table_name, **kwargs):
        top_frame = ctk.CTkFrame(self.frame_main_content, fg_color="transparent")
        top_frame.pack(side="top", fill="both", padx=0, pady=0)

        first_row_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        first_row_frame.pack(side="top", fill="x", padx=5, pady=0)

        update_button = ctk.CTkButton(first_row_frame, text="Update", command=lambda :update(**kwargs), font=self.main.font_button)
        update_button.pack(side="left", padx=(0, 5))
        
        if table_name == "album" :
            def add_to_album() :
                main = self.new_window.show_in_new_window(self)[1]
                main.navigation_manager.navigate_to(main.display_manager.show_display_work, add_to_album=True)
            add_to_album_button = ctk.CTkButton(first_row_frame, text="Add to Album", command=add_to_album, font=self.main.font_button)
            add_to_album_button.pack(side="left", padx=(0, 5))

        ctk.CTkLabel(first_row_frame, text="Nb column:", font=self.default_font).pack(side="left", padx=5)
        self.cols_entry = ctk.CTkEntry(first_row_frame, width=50, font=self.default_font)
        nb_column = "4" if is_work else "5"
        self.cols_entry.pack(side="left", padx=5)
        self.cols_entry.insert(0, nb_column)
        
        self.max_items_entry = ctk.CTkEntry(first_row_frame, width=50, font=self.default_font)
        max_items = "20" if is_work else "50"
        self.max_items_entry.pack(side="left", padx=5)
        self.max_items_entry.insert(0, max_items)
        
        self.ui_manager.register_top_frame(top_frame)

        return top_frame, first_row_frame

    def update_display(self, table_name, query, scroll_frame, is_work, **kwargs):
        # print("self.cbbx_manager, self.entry_manager", self.cbbx_manager, self.entry_manager)
        id_album = kwargs.get("id_album", None)
        
        if table_name == "artist": kwargs["change_rating"]=True
        if table_name == "album": kwargs["change_work_in_album"]=True
            
        if table_name in ["artist", "album"]: table_name2 = "work"
        else : table_name2 = table_name
                
        table = self.db_manager.get_table(table_name)
        work__album_table = self.db_manager.get_table("work__album")
        
        if not kwargs.get("first_display", False):
            for id_work, entry in self.rating_dict.items():
                rating = entry.get()
                table.update({"rating": rating}, {f"id_{table_name}": int(id_work)})

            for id_table_name, button in self.deletion_dict.items():
                DB(self.db_manager.path).delete_value_from_field_everywhere(f"id_{table_name}", int(id_table_name))
                
            for id_work, button in self.add_to_album_dict.items():
                work__album_table.insert({"id_album": id_album, f"id_work": int(id_work)})
                
            for id_work, entry in self.order_in_album_dict.items():
                order = entry.get()
                work__album_table.update({"order_index": order}, {"id_album": id_album, "id_work": int(id_work)})
            
            if id_album :
                for id_work in self.main.cursor.execute(f"""SELECT id_work FROM work__album WHERE id_album={id_album}""").fetchall():
                    id_work =  id_work[0]       
                    if id_work in self.is_front_dict.keys():
                        work__album_table.update({"is_front": 1}, {"id_album": id_album, "id_work": int(id_work)})
                    else:
                        work__album_table.update({"is_front": 0}, {"id_album": id_album, "id_work": int(id_work)})
                
            for id_work, button in self.deletion_from_album_dict.items():
                work__album_table.delete({"id_album": id_album, "id_work": int(id_work)})
              
        self.rating_dict.clear()
        self.deletion_dict.clear()
        self.add_to_album_dict.clear()
        self.order_in_album_dict.clear()
        self.is_front_dict.clear()
        self.deletion_from_album_dict.clear()
        
        if table_name == "album" :
            if id_album :
                for id_work in self.main.cursor.execute(f"""SELECT id_work FROM work__album WHERE id_album={id_album} AND is_front = 1""").fetchall():        
                    self.is_front_dict[id_work[0]] = ""
                
        # print("add_to_album_dict clearance", self.add_to_album_dict)

        self.ui_manager.clear_frame(scroll_frame)
        self.tk_manager.destroy_all_tooltips()

        if type(self.cols_entry)==int: nb_cols=self.cols_entry
        else : nb_cols = int(self.cols_entry.get())
        if type(self.max_items_entry)==int: max_items=self.max_items_entry
        else : max_items = int(self.max_items_entry.get())

        if not kwargs.get("no_cbbx", False):
            cbbx_id = {f"id_{table_name_cbbx}": [cbbx.get_id() for cbbx in cbbx_list] for table_name_cbbx, cbbx_list in self.cbbx_manager.items()}
            # print("cbbx_id", cbbx_id)
            # print(query)
            
            # print("before", query)
            # print("self.cbbx_manager", self.cbbx_manager)
            # Filter out empty dictionaries first
            non_empty_cbbx_manager = {k: v for k, v in self.cbbx_manager.items() if v}
            non_empty_entry_manager = {k: v for k, v in self.entry_manager.items() if v}

            for (i, foreign_table_name) in enumerate(non_empty_cbbx_manager.keys(), 0):
                next_one = "AND"
                # Only add the JOIN once per foreign table, regardless of how many comboboxes
                if self.utils.is_foreign_key(table_name, f"id_{foreign_table_name}"):
                    query = self.query_joiner.add_join_foreign_table_to_query(query, table_name, foreign_table_name)
                elif table_name!=foreign_table_name: 
                    query = self.query_joiner.add_join_bitable_to_query(query, table_name, self.utils.get_bitable_name_from_foreign_table_name(table_name, foreign_table_name))
                    
                for (j, (cbbx, and_or_condition)) in enumerate(non_empty_cbbx_manager[foreign_table_name].items()):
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
                        
                    query = self.query_joiner.add_table_name_condition_to_query(query, foreign_table_name, and_or_condition=and_or_condition, begin_condition=begin_condition, end_condition=end_condition)        #         print("after query", query)
                    # print("after", query)
                        
            if "id_PG" in cbbx_id.keys():  # by default put id_PG as SFW (so that it is not cringe) list_of_table_name_without_bitable
                if cbbx_id["id_PG"] == [None]: cbbx_id["id_PG"] = [2]
            if cbbx_id == {}: 
                if "PG" in self.cbbx_manager.keys() and "PG" != table_name: 
                    cbbx_id["id_PG"] = [2]
                    query = self.query_joiner.add_join_foreign_table_to_query(query, table_name, "PG")
                    # print(query)
                    query = self.query_joiner.add_table_name_condition_to_query(query, "PG")
            # print(query)
                    
            true_params = []
            # print(cbbx_id)
            for foreign_key, _id in cbbx_id.items():
                values = cbbx_id[foreign_key]
                if values != [] :
                    value = values[0]
                    true_params += 3*[value]
                for value in values[1:] : 
                    true_params += [value]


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
                    if not (widget.get()=="" or widget.get is None) :
                        query = self.query_joiner.add_field_name_condition_to_query(query, table_name, field_name, and_or_condition="AND", sup_eq_inf_condition=sup_eq_inf_condition, begin_condition=begin_condition, end_condition=end_condition)
                        true_params += [widget.get()]
    
            
            tuple_params = tuple(true_params)
            # print(true_params)
            # print(len(true_params))        
                    
            query = f"{query} LIMIT {max_items};"     
            print(query, tuple_params)
            print(len(true_params))
        
            items = self.main.cursor.execute(query, tuple_params).fetchall()
        
        else : 
            query = f"{query} LIMIT {max_items};"     
            print(query)
            items = self.main.cursor.execute(query, ()).fetchall()
        # print(items)
        main_grid, extra_items, max_width = self._update_helper(items, nb_cols, scroll_frame)

        if is_work :
            self._display_work_grid(main_grid, extra_items, max_width, nb_cols, scroll_frame, table_name2, **kwargs)
        else:
            self._display_text_grid(main_grid, extra_items, nb_cols, scroll_frame, table_name, **kwargs)

        # print("▶ update_display end, add_to_album_dict =", self.add_to_album_dict)
        
    def _update_helper(self, result_from_query, nb_cols, scroll_frame):
        nb_rows, remainder = divmod(len(result_from_query), nb_cols)
        main_grid = [result_from_query[i:i+nb_cols] for i in range(0, nb_cols*nb_rows, nb_cols)]
        extra_items = result_from_query[nb_cols*nb_rows:]

        self.frame_main_content.update_idletasks()
        zoom = self.main.scaling
        scroll_frame.update()
        max_width = scroll_frame.winfo_width()/zoom
        return main_grid, extra_items, max_width

    def _display_work_grid(self, main_grid, extra_media, max_width, nb_cols, scroll_frame, table_name, **kwargs):
        # print("nb_cols", nb_cols)
        def get_media_dimensions(file_path):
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
     
        def display_row(row_media, fixed_height=None):
            if fixed_height is None:
                fixed_height = 1000
                L_get_media_dimensions = []
                for media_data in row_media : 
                    # print(media_data)
                    file_path = os.path.join(parent_directory, media_data[2])
                    print(file_path)
                    L_get_media_dimensions.append(get_media_dimensions(file_path)[0] * (fixed_height / get_media_dimensions(file_path)[1]))
                total_width = sum(L_get_media_dimensions)
                scale = (max_width - nb_cols * 10) / total_width
                fixed_height *= scale
                if fixed_height>1000: fixed_height=1000

            row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            row.pack(fill="x", padx=0, pady=3)

            for media_data in row_media:
                file_path = os.path.join(parent_directory, media_data[2])
                original_width, original_height = get_media_dimensions(file_path)
                ratio = fixed_height / original_height
                new_width = int(original_width * ratio)
                
                label = self.ui_manager.show_1_work(file_path, new_width, fixed_height, lambda ctk_img: place_label_frame(row, file_path, new_width, fixed_height, ctk_img))
            
                # Apply interaction handlers
                target_widget = label 
                self._apply_work_interaction(list(media_data), target_widget, table_name, new_width, fixed_height, **kwargs)
                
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
                   
    def _apply_work_interaction(self, img_data, label, table_name, width, height, **kwargs):
        if kwargs.get("mouse_over", False) and len(img_data)>3:
            self.tk_manager.mouse_over(img_data[3], label)
        if kwargs.get("click_callback", False):
            self.tk_manager.click_callback(img_data[0], label, table_name, relative_path=img_data[2])
        if kwargs.get("standalone_and_front_album", False):
            if img_data[5] : self.tk_manager.standalone_and_front_album(img_data, label, width, height, table_name)
        elif kwargs.get("change_rating", False):
            self.tk_manager.change_rating(img_data[4], img_data[0], label, self.rating_dict, self.deletion_dict)
        elif kwargs.get("add_to_album"):
            self.tk_manager.add_to_album(img_data[0], label, self.add_to_album_dict)
        elif kwargs.get("change_work_in_album"):
            self.tk_manager.change_work_in_album(img_data[4], img_data[5], img_data[0], label, self.order_in_album_dict, self.is_front_dict, self.deletion_from_album_dict)


    def _apply_text_interaction(self, item_data, label, table_name, **kwargs):
        if kwargs.get("mouse_over", False) and len(item_data)>2:
            self.tk_manager.mouse_over(item_data[2], label) 
        elif kwargs.get("click_callback", False):
            self.tk_manager.click_callback(item_data[0], label, table_name)

    def show_display_work(self, best=False, **kwargs):
        table_name = "work"
        query = """
        SELECT 
            work.id_work, 
            artist.id_artist, 
            work.work, 
            artist.artist, 
            work.rating,
            album.id_album
        FROM work
        LEFT JOIN work__album ON work.id_work = work__album.id_work AND work__album.is_front = 1
        LEFT JOIN album ON work__album.id_album = album.id_album
        LEFT JOIN artist__work ON work.id_work = artist__work.id_work
        LEFT JOIN artist ON artist__work.id_artist = artist.id_artist
        WHERE work.work IS NOT NULL
        AND work.id_work != 1
        AND(
            -- Either standalone (not in any album)
            NOT EXISTS (
                SELECT 1 
                FROM work__album aw_check 
                WHERE aw_check.id_work = work.id_work
            )
            -- Or is the front of an album
            OR work__album.is_front = 1
        )
        GROUP BY work.id_work, work.work, work__album.is_front, album.id_album, album.album
        """

        if best : query += "ORDER BY work.rating DESC, artist.id_artist DESC"
        else : query += "ORDER BY work.id_work DESC"
        list_of_field_name = {"Numerotation =": "", "Rating >=": 1, "Rating <=": 6, "To_buy_again =":""}
        
        self.show_display_item(table_name, query, standalone_and_front_album=True, **kwargs)
        
    def show_best_works(self, **kwargs): self.show_display_work(best=True, **kwargs)
        

    # Error / To complete
    def same_url_for_different_site(self, **kwargs):
        table_name = "artist"
        query = """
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
        self.show_display_item(table_name, query, **kwargs)

    def show_work_without_path(self, **kwargs):
        table_name = "work"
        query = """
            SELECT work.id_work, work.id_work
            FROM work
            WHERE work.work IS NULL
            ORDER BY work.id_work
            """ 
        self.show_display_item(table_name, query, is_work=False, **kwargs)

    def show_artist_without_rating(self, **kwargs):
        table_name = "artist"
        query = """
            SELECT id_artist, artist
            FROM artist
            WHERE rating IS NULL
            ORDER BY id_artist
            """ 
        self.show_display_item(table_name, query, **kwargs)

    def show_work_without_rating_to_draw(self, **kwargs):
        table_name = "work"
        query = """
            SELECT work.id_work, artist.artist
            FROM work
            JOIN artist__work ON artist__work.id_work = work.id_work
            JOIN artist ON artist__work.id_artist = artist.id_artist
            JOIN work__to_draw ON work__to_draw.id_work = work.id_work
            JOIN to_draw ON work__to_draw.id_to_draw = to_draw.id_to_draw
            WHERE (work.rating_to_draw IS NULL
                OR work.rating_to_draw = "")
                AND to_draw.to_draw != "No"
            ORDER BY work.id_work
            """ 
        self.show_display_item(table_name, query, **kwargs)

    def show_work_without_rating(self, **kwargs):
        table_name = "work"
        query = """
            SELECT work.id_work, artist.artist
            FROM work
            JOIN artist__work ON artist__work.id_work = work.id_work
            JOIN artist ON artist__work.id_artist = artist.id_artist
            WHERE work.rating IS NULL
            ORDER BY work.id_work
            """ 
        self.show_display_item(table_name, query, **kwargs)

    def show_bad_association_url_to_site(self, **kwargs):
        table_name = "artist"
        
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
            ars.url,
            s.site,
            'Invalid' AS url_validation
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
        ORDER BY a.id_artist
        """

        self.show_display_item(table_name, query, **kwargs)

    def to_buy_again(self, **kwargs):
        table_name = "work"
        query = """
            SELECT work.id_work, artist.artist, work.work
            FROM work
            JOIN artist__work ON artist__work.id_work = work.id_work
            JOIN artist ON artist__work.id_artist = artist.id_artist
            WHERE work.work IS NOT NULL
            AND work.id_work != 1
            AND work.to_buy_again = 1
            ORDER BY work.id_work
            """ 
        self.show_display_item(table_name, query, **kwargs)

    # Program
    def opening_artist_url(self):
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
            if int(artist_id) < 93: continue
            if self.quit_requested:
                break 

            for url in url:
                webbrowser.open(url.strip())
            self.tk_manager.click_callback(artist_id, None, "artist", relative_path=None, wait_window=True)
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
        query = "SELECT 1 FROM work WHERE work = ?"
        for i in range (2, 14):
            query += f"OR work{i} = ?" 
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
                    if not self.main.cursor.execute( "SELECT * FROM work WHERE work = ?", (relative_path,)).fetchone():
                        data  = {"work": {"work":relative_path, "url": url}, "artist__work": {"id_artist": [int(id_artist)]}}
                        self.add_edit_manager.validate_data(data, "work", include_files=True)
                        self.add_edit_manager.save_data("work", data, edit=False, include_files=True)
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
            

    def show_display_artist(self, **kwargs):
        table_name = "artist"
        query = """ 
            SELECT artist.id_artist, artist.artist, i.work
            FROM artist
            LEFT JOIN (
                SELECT aw1.id_artist, i1.work, i1.id_work
                FROM work i1
                JOIN artist__work aw1 ON aw1.id_work = i1.id_work
                WHERE i1.rating = (
                    SELECT MAX(i2.rating)
                    FROM work i2
                    JOIN artist__work aw2 ON aw2.id_work = i2.id_work
                    WHERE aw2.id_artist = aw1.id_artist
                )
                AND i1.id_work = (
                    SELECT MIN(i3.id_work)
                    FROM work i3
                    JOIN artist__work aw3 ON aw3.id_work = i3.id_work
                    WHERE aw3.id_artist = aw1.id_artist
                    AND i3.rating = i1.rating
                )
            ) i ON artist.id_artist = i.id_artist
            ORDER BY artist.artist;
        """
        self.show_display_item(table_name, query, **kwargs)

    def show_display_convention(self, **kwargs):
        table_name = "convention"
        query = self.button_manager.dropdown_convention_query()
        self.show_display_item(table_name, query, **kwargs)

    def show_display_helper(self, table_name, **kwargs):
        query = f" SELECT {table_name}.id_{table_name}, {table_name}.{table_name} FROM {table_name}"
        self.show_display_item(table_name, query, **kwargs)
      

class ToolkitManager:
    def __init__(self, main):
        self.main = main
        self.master = main.master
        self.navigation_manager = self.main.navigation_manager
        self.ui_manager = self.main.ui_manager
        self.button_manager = self.main.button_manager
        self.db_manager = self.main.db_manager
        self.add_edit_manager = self.main.add_edit_manager
        self.new_window = self.main.new_window
        self.active_tooltips = []
        self.default_font = self.main.default_font
        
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
            if not has_valid_extentions(id_artist) :
                label = ctk.CTkLabel(tooltip, text=str(id_artist), text_color="#FFFFFF", 
                                    font=self.main.default_font, corner_radius=8)
                label.pack(padx=10, pady=5)

            else : 
                file_path = id_artist
                if is_pic_format(file_path):
                    # Handle image files
                    img = Image.open(file_path)
                    ctk_img = resize_img_length_goal(img, 200, dimension = "height")
                    label = ctk.CTkLabel(tooltip, image=ctk_img, text="", text_color="#FFFFFF", 
                                    font=self.ui_manager.default_font, corner_radius=8)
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

    def mouse_over(self, item_to_show, label_to_bind):
        label_to_bind.unbind("<Enter>")
        label_to_bind.unbind("<Leave>")
        label_to_bind.bind("<Enter>", lambda event : self.show_toolkit(event, item_to_show))
        label_to_bind.bind("<Leave>", self.hide_toolkit)

    def click_callback(self, item_to_mouse_over, label_to_bind, table_name, relative_path=None, wait_window=False):
        label_to_bind.unbind("<Button-1>")
        label_to_bind.unbind("<Button-2>")
        label_to_bind.unbind("<Button-3>")
        def custom_show_in_new_window (wait_window=False):
            main = self.new_window.show_in_new_window(self)[1]
            # print("custom_show_in_new_window", self.ui_manager.master)
            main.navigation_manager.navigate_to(main.add_edit_manager.show_edit_item, table_name, item_to_mouse_over)
            if wait_window: 
                ctk.CTkButton(main.frame_main_content, text="QUIT", font=self.default_font).pack()
                self.master.wait_window(main.master)

        if label_to_bind is None : custom_show_in_new_window(wait_window=wait_window)
        else :             
            label_to_bind.bind("<Button-1>", lambda event: self.navigation_manager.navigate_to(self.add_edit_manager.show_edit_item, table_name, item_to_mouse_over))
            label_to_bind.bind("<Button-2>", lambda event: custom_show_in_new_window())
            if relative_path:
                label_to_bind.bind("<Button-3>", lambda event: self.button_manager.open_image_full_via_windows_app(event, relative_path))  # Right click

    def change_rating(self, rating, item_to_mouse_over, label_to_bind, rating_dict, deletion_dict):
        entry = ctk.CTkEntry(label_to_bind, width=20, font=self.default_font)
        entry.place(relx=0, rely=0, anchor="nw")
        entry.insert(0, str(rating))
        rating_dict[str(item_to_mouse_over)] = entry
        
        button = ctk.CTkButton(
            label_to_bind, 
            width=20, 
            font=self.default_font, 
            text="del",
            command=lambda item_id=str(item_to_mouse_over): self.mark_for_deletion(item_id, deletion_dict, button)
            )
        button.place(relx=1.0, rely=0, anchor="ne")

    def mark_for_deletion(self, item_id, deletion_dict, button):
        if item_id in deletion_dict.keys():
            del deletion_dict[item_id]
            button.configure(fg_color=self.ui_manager.default_button_color)
        else :  
            deletion_dict[item_id] = button
            button.configure(fg_color="red")  # Highlight the item for deletion
            
            
    def add_to_album(self, item_to_mouse_over, label_to_bind, add_to_album_dict):
        button = ctk.CTkButton(
            label_to_bind, 
            width=20, 
            font=self.default_font, 
            text="add",
            command=lambda item_id=str(item_to_mouse_over): self.mark_to_add_to_album(item_id, add_to_album_dict, button)
            )
        button.place(relx=0, rely=0, anchor="nw")

    def mark_to_add_to_album(self, item_id, add_to_album_dict, button):
        if item_id in add_to_album_dict.keys():
            del add_to_album_dict[item_id]
            button.configure(fg_color=self.ui_manager.default_button_color)
        else :  
            print("▶ Avant ajout au dict:", self.main.display_manager.add_to_album_dict)
            add_to_album_dict[item_id] = button
            print("▶ Après ajout au dict:", self.main.display_manager.add_to_album_dict)
            button.configure(fg_color="green")  # Highlight the item for deletion
        print("add_to_album_dict mark", add_to_album_dict)
             

    def change_work_in_album(self, order, is_front, item_to_mouse_over, label_to_bind, order_in_album_dict, is_front_dict, deletion_from_album_dict):
        entry = ctk.CTkEntry(label_to_bind, width=40, font=self.default_font)
        entry.place(relx=0, rely=0, y=35, anchor="nw")
        entry.insert(0, str(order))
        order_in_album_dict[item_to_mouse_over] = entry
        
        is_front_button = ctk.CTkButton(
            label_to_bind, 
            width=20, 
            font=self.default_font, 
            text="Front",
            command=lambda item_id=item_to_mouse_over: self.mark_for_front(item_id, is_front_dict, is_front_button)
            )
        is_front_button.place(relx=0, rely=0, anchor="nw")
        if is_front == 1 : is_front_button.configure(fg_color="green")
        
        del_button = ctk.CTkButton(
            label_to_bind, 
            width=20, 
            font=self.default_font, 
            text="del",
            command=lambda item_id=item_to_mouse_over: self.mark_for_deletion_from_album(item_id, deletion_from_album_dict, del_button)
            )
        del_button.place(relx=1.0, rely=0, anchor="ne")

    def mark_for_front(self, item_id, is_front_dict, button):
        print("is_front_dict before", is_front_dict)
        if item_id in is_front_dict.keys():
            del is_front_dict[item_id]
            button.configure(fg_color=self.main.default_button_color)
        else :  
            is_front_dict[item_id] = button
            button.configure(fg_color="green")  # Highlight the item for deletion
        print("is_front_dict after", is_front_dict)
            
    def mark_for_deletion_from_album(self, item_id, deletion_from_album_dict, button):
        if item_id in deletion_from_album_dict.keys():
            del deletion_from_album_dict[item_id]
            button.configure(fg_color=self.main.default_button_color)
        else :  
            deletion_from_album_dict[item_id] = button
            button.configure(fg_color="red")  # Highlight the item for deletion
            
    def standalone_and_front_album(self, img_data, label, width, height, table_name):  
        id_album = img_data[5]
        id_work = img_data[0]
        
        def show_display_work_of_an_album(frame):
            table_name = "work"
            query = f"""
                SELECT work.id_work, artist.id_artist, work.work, artist.artist, work.rating
                FROM work
                LEFT JOIN artist__work ON work.id_work = artist__work.id_work
                LEFT JOIN artist ON artist__work.id_artist = artist.id_artist
                LEFT JOIN work__album ON work.id_work = work__album.id_work
                LEFT JOIN album ON work__album.id_album = album.id_album
                WHERE work.work IS NOT NULL
                AND work.id_work != 1
                AND album.id_album = {id_album}
                GROUP BY work.id_work
                """
            self.main.display_manager.show_display_item(table_name, query, frame_for_displaying_work=frame)
            
        def on_backspace(): 
            print("open")
            # No condition needed - only the focused label will receive this event
            new_window=self.new_window.show_in_new_window()[0]
            show_display_work_of_an_album(new_window)
            
        # def on_enter():
        #     print(label)
        #     label.focus_set()  # Give focus to the hovered label
            
        # label.configure(takefocus=True)
        label.unbind("<Button-2>")
        label.bind("<Button-2>", lambda event: on_backspace())
        # label.bind("<Enter>", lambda event: on_enter)
        
        def place_label_frame(label, file_path, ctk_img):
            if is_pic_format(file_path): 
                label.configure(image=ctk_img)
            return label
        
        def update_display(current_index):
            # Update the image display
            current_work_id, file_path = array_of_work_of_album[current_index]
            self.ui_manager.show_1_work(file_path, width, height, lambda ctk_img: place_label_frame(label, file_path, ctk_img), update_from_album=True)
            img_data[0] = current_work_id
            img_data[2] = file_path
            self.main.display_manager._apply_work_interaction(img_data, label, table_name, width, height, mouse_over=True, click_callback=True)
            
            # Update the counter label
            nb_works_label.configure(text=f"{current_index + 1}/{nb_works_in_album}")
            
            return current_index
        
        def next_work_of_the_album():
            nonlocal current_work_index # like a self.  but only for the method, not the entire class
            current_work_index = (current_work_index + 1) % len(array_of_work_of_album)
            update_display(current_work_index)
            
        def previous_work_of_the_album():
            nonlocal current_work_index
            current_work_index = (current_work_index - 1) % len(array_of_work_of_album)
            update_display(current_work_index)
        
        # Fixed SQL injection vulnerability
        list_of_work_of_album = self.main.cursor.execute("""
                                SELECT work.id_work, work.work
                                FROM work
                                LEFT JOIN work__album ON work.id_work = work__album.id_work
                                LEFT JOIN album ON work__album.id_album = album.id_album
                                WHERE album.id_album = ?
                                ORDER BY work__album.order_index
                                """, (id_album,)).fetchall()
        
        nb_works_in_album = len(list_of_work_of_album)
        array_of_work_of_album = np.array(list_of_work_of_album)
        
        # Find current work index with error handling
        try:
            current_work_index = list(array_of_work_of_album[:,0]).index(str(id_work))
        except ValueError:
            print(f"Work ID {id_work} not found in album {id_album}")
            return
        
        nb_works_label = ctk.CTkLabel(label, text=f"{current_work_index + 1}/{nb_works_in_album}", font=self.default_font)
        nb_works_label.place(relx=0, rely=0, anchor="nw")

        slide_work_album_to_right_button = ctk.CTkButton(
            label, 
            width=20, 
            font=self.default_font, 
            text=">",
            command=next_work_of_the_album  # Removed lambda and parameters
        )
        slide_work_album_to_right_button.place(relx=1.0, rely=0.5, anchor="ne")
        
        slide_work_album_to_left_button = ctk.CTkButton(
            label, 
            width=20, 
            font=self.default_font, 
            text="<",
            command=previous_work_of_the_album  # Removed lambda and parameters
        )
        slide_work_album_to_left_button.place(relx=0, rely=0.5, anchor="nw")
        
        
class UIManager:
    def __init__(self, main):
        self.main = main
        
        self.main.enter_increment = 1  # Start in fullscreen mode (state 1)
        initial_geometry = "1000x600"
        self.main.master.geometry(initial_geometry)
        if bool(self.main.master.attributes("-fullscreen")): pass
        else: self.main.master.attributes("-fullscreen", True)
        
        self.main.master.bind("<Escape>", self.handle_escape)
        self.main.master.bind("<Return>", self.handle_enter) 
        
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        ctk.set_widget_scaling(self.main.scaling)
        self.main.font_title = ("Helvetica", 50)
        self.main.font_button = ("Helvetica", 35)
        self.main.fg_color = ctk.ThemeManager.theme["CTk"]["fg_color"]
        self.main.default_font = ("Helvetica", 24)

    def register_top_frame(self, top_frame):
        self.main.current_top_frame = top_frame
    
    def handle_enter(self, event):
        self.main.enter_increment = min(self.main.enter_increment + 1, 2)
        self.update_window_state()
        
        # Handle top frame visibility
        if self.main.enter_increment == 2 and self.main.current_top_frame:
            self.main.current_top_frame.pack_forget()
    
    def handle_escape(self, event):
        self.main.enter_increment = max(self.main.enter_increment - 1, 0)
        self.update_window_state()
        
        # Handle top frame visibility
        if self.main.current_top_frame:
            self.main.current_top_frame.pack(side="top", fill="both", padx=0, pady=0)

    def update_window_state(self):
        # Always ensure fullscreen state is correct first
        if self.main.enter_increment >= 1:
            if bool(self.main.master.attributes("-fullscreen")): pass
            else: self.main.master.attributes("-fullscreen", True)
        else:
            if not bool(self.main.master.attributes("-fullscreen")): pass
            else: self.main.master.attributes("-fullscreen", False)
            self.main.master.geometry("1000x600")

        try:
            # First, unpack both frames if they exist
            try:
                self.main.frame_top_frame.pack_forget()
            except AttributeError:
                pass
                
            try:
                self.main.frame_main_content.pack_forget()
            except AttributeError:
                pass

            # State 0: Window mode
            if self.main.enter_increment == 0:
                self.main.frame_top_frame.configure(height=90)
                self.main.frame_top_frame.pack(side="top", fill="x", padx=15, pady=(15,0))
                self.main.frame_main_content.pack(side="top", fill="both", expand=True, padx=15, pady=(10,15))

            # State 1: Fullscreen
            elif self.main.enter_increment == 1:
                self.main.frame_top_frame.configure(height=90)
                self.main.frame_top_frame.pack(side="top", fill="x", padx=15, pady=(15,0))
                self.main.frame_main_content.pack(side="top", fill="both", expand=True, padx=15, pady=(10,15))

            # State 2: Only main content
            elif self.main.enter_increment == 2:
                self.main.frame_top_frame.configure(height=0)
                self.main.frame_main_content.pack(side="top", fill="both", expand=True, padx=15, pady=(10,15))

        except AttributeError:
            # If frames don't exist yet, just maintain fullscreen state
            pass

    def classical_display(self, scrollable_frame=False): 
        self.main.frame_top_frame = ctk.CTkFrame(self.main.master, height=90)
        self.main.frame_top_frame.pack(side="top", fill="x", padx=15, pady=(15,0))
        self.main.frame_top_frame.pack_propagate(False)  
        
        self.main.frame_home_width = 300
        self.main.frame_home = ctk.CTkFrame(self.main.frame_top_frame, width=self.main.frame_home_width, fg_color="transparent")
        self.main.frame_home.pack(side="left", padx=10, pady=0)
        self.main.frame_home.pack_propagate(False)  
        
        self.main.frame_button = ctk.CTkFrame(self.main.frame_top_frame, width=500, fg_color="transparent")
        self.main.frame_button.pack(side="right", padx=10, pady=0)
        self.main.frame_button.pack_propagate(False)  
        
        self.main.frame_title = ctk.CTkFrame(self.main.frame_top_frame, width=600, height=90)
        self.main.frame_title.pack(padx=20, pady=8)
        self.main.frame_title.pack_propagate(False)  
        
        if scrollable_frame:
            self.main.frame_main_content = ctk.CTkScrollableFrame(self.main.master)
        else:
            self.main.frame_main_content = ctk.CTkFrame(self.main.master)
        self.main.frame_main_content.pack(side="top", fill="both", expand=True, padx=15, pady=(10,15))

        # Initialize window state based on current enter_increment
        self.update_window_state()
        
    def clear(self):
        # print("clear", self.main.master)
        for widget in self.main.master.winfo_children():
            if not isinstance(widget, CustomPopupMessagebox) : # /!\ do net get rid of this line, otherwise it could de self.main.master (since custompopumessagebox disappear by itself)
                widget.destroy()

    def clear_frame(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()
        
    def clear_main_content(self):
        self.clear_frame(self.main.frame_main_content)
            
    def clear_all(self):
        self.clear_frame(self.main.frame_title)
        self.clear_frame(self.main.frame_main_content)
        
    def clear_right(self):
        self.clear_frame(self.main.frame_title)
        self.clear_frame(self.main.frame_main_content)
  
    def title(self, text, initialisation_replace_db=False):
        ctk.CTkLabel(self.main.frame_title, text=text, font=self.main.font_title).pack(pady=10)
        if initialisation_replace_db : ctk.CTkButton(self.main.frame_home, text="Ini", command=lambda : self.main.show_test_scaling(), font=self.main.font_button, corner_radius=20, width = self.main.frame_home_width/3-2).pack(side="left", fill="both", expand=True, padx=(0,2), pady=5)
        else : ctk.CTkButton(self.main.frame_home, text="Ressources", command=lambda : self.main.show_choose_db(), font=self.main.font_button, corner_radius=20, width = self.main.frame_home_width/3-2).pack(side="left", fill="both", expand=True, padx=(0,2), pady=5)
        ctk.CTkButton(self.main.frame_home, text="Back", command=lambda : self.main.navigation_manager.go_back(), font=self.main.font_button, corner_radius=20, width = self.main.frame_home_width/3-4).pack(side="left", fill="both", expand=True, padx=(2,2), pady=5)
        button = ctk.CTkButton(self.main.frame_home, text="🔄", command=lambda : self.main.navigation_manager.refresh(), font=self.main.font_button, corner_radius=20, width = self.main.frame_home_width/3-2)
        button.pack(side="left", fill="both", expand=True, padx=(2,0), pady=5)
        
        self.main.default_button_color = button.cget("fg_color") 

    def show_popup_message(self, delay=None, return_to=None, image_path=None, **kwargs):
        # Handle image if provided
        if image_path:
            kwargs.setdefault("width", 1200)
            kwargs.setdefault("height", 600)
            try:
                # Load image using PIL and create CTkImage
                pil_image = Image.open(image_path)
                ctk_image = resize_img_length_goal(pil_image, 600, dimension="width")  # Adjust size as needed
                kwargs["ctk_image"] = ctk_image
            except Exception as e:
                print(f"Error loading image: {e}")
        
        dialog = CustomPopupMessagebox(self.main, delay=delay, **kwargs)
        if return_to is not None:
            self.main.master.after(1500, return_to)
        return dialog
   
    def show_1_work(self, file_path, width, height, place_label_frame, update_from_album=False):
        print(file_path)
        
        # Stop any existing video updates
        if hasattr(self, 'current_after_id') and self.current_after_id:
            self.main.master.after_cancel(self.current_after_id)  # or use appropriate widget reference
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

      

class Utils:
    def __init__(self, main):
        self.main = main
        
    def is_primary_key(self, table_name, field):
        # print(field, table_name, self.main.field_positions[table_name])
        # print("id_" in field and table_name == field.replace("id_", "") and field in self.main.field_positions[table_name].keys())
        return "id_" in field and table_name == field.replace("id_", "") and field in self.main.field_positions[table_name].keys()
    
    def is_bitable_key(self, table_name, field):
        return "id_" in field and "__" in table_name and field in self.main.field_positions[table_name].keys()
    
    def is_foreign_key(self, table_name, field):
        return "id_" in field and table_name!=field.replace("id_", "") and field in self.main.field_positions[table_name].keys()

    def is_boolean_field(self, table_name, field):
        return self.main.field_types[table_name][field] == "BOOLEAN"

    def is_media_field(self, table_name, field):
        return self.main.field_conditions[table_name][field] == "(path)"

    def is_url_field(self, table_name, field):
        return self.main.field_conditions[table_name][field] == "(url)"


    def get_item_data(self, table_name, id):
        return self.main.cursor.execute(f"SELECT * FROM {table_name} WHERE id_{table_name}=?", (id,)).fetchone()

    def get_all_field(self, table_name):
        return self.main.field_positions[table_name].keys()

    def get_all_foreign_key (self, table_name):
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
       
    def get_bitable_name_from_foreign_table_name (self, table_name, foreign_table_name):
        bitable_name = f"{table_name}__{foreign_table_name}" if f"{table_name}__{foreign_table_name}" in self.main.field_positions.keys() else f"{foreign_table_name}__{table_name}"
        return bitable_name
 
    def get_foreign_table_name_from_bitable_name(self, bitable_name, table_name):
        return bitable_name.replace("__", "").replace(table_name, "")
   
    def get_related_bitables(self, table_name):
        return [bitable for bitable in self.main.field_positions.keys() if table_name in bitable and "__" in bitable]
    
    def get_all_table_name(self):
        return [table_name for table_name in self.main.field_positions.keys()]
    
    def get_all_table_name_without_bitable(self):
        return [table_name for table_name in self.main.field_positions.keys() if not self.is_bitable(table_name)]


    def field_name_to_name(self, table_name, field):
        if self.is_foreign_key(table_name, field):
            return field.split("id_")[1].replace("_", " ").title()
        else:
            condition = self.main.field_conditions[table_name][field]
            return f"{field.replace('_', ' ').title()} {condition}"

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
        name = " ".join(name.split())
        table_name = name.lower().replace(" ", "_")
        
        return table_name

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
                        i += 1
        
                    while i < len(query)-1 and not (query[i:].startswith("ORDER") or query[i:].startswith("HAVING") or query[i:].startswith("GROUP")) :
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
        foreign_key = f"id_{foreign_table_name}"
        primary_key = f"id_{table_name}"
        
        split_query = query.split(f"FROM {table_name}")
        Loop = []
        To_add = []
        Loop.append(f" LEFT JOIN {bitable_name} ON {table_name}.{primary_key} = {bitable_name}.{primary_key}")
        Loop.append(f" LEFT JOIN {foreign_table_name} ON {bitable_name}.{foreign_key} = {foreign_table_name}.{foreign_key}")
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
        # print("before remove", Loop)
        for join_sentence in Loop:
            # print("before remove", join_sentence)
            if not self.verify_join_already_in_query(split_query[1].strip(), join_sentence.strip()): 
                To_add.append(join_sentence)
        # print("L", To_add, "L")
        return split_query[0] + f"FROM {table_name}" + "".join(To_add) + f"FROM {table_name}".join(split_query[1:])

    def add_table_name_condition_to_query(self, query, table_name_condition, and_or_condition="AND", begin_condition=False, end_condition=False):
        table_name_key = f"id_{table_name_condition}"
        condition = f"( ? IS NULL OR ? = 'ALL' OR {table_name_condition}.{table_name_key} = ? )"
        
        if condition[:-1] in query:
            replacement = f"{table_name_condition}.{table_name_key} = ? {and_or_condition} {table_name_condition}.{table_name_key} = ? )"
            
            before_sub_query, sub_query, after_sub_query = self.split_subqueries(query)
            if "WHERE" in after_sub_query or "WHERE" in before_sub_query:
                if end_condition:
                    replacement += ") "
            
            query = replacement.join(query.rsplit(f"{table_name_condition}.{table_name_key} = ? )",1))
            
        else:
            # First remove any subqueries to simplify the query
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
                    query_add = f"AND ("  # Remove the redundant and_or_condition here
                else:
                    query_add = f" {and_or_condition} "
                if end_condition:
                    condition += ") "
            else:
                query_add = " WHERE "
                            
            query = before_sub_query + sub_query + query_order[0] + query_add + condition + item_to_split + query_order[1]
        
        return query

    def add_field_name_condition_to_query(self, query, table_name, field_name, and_or_condition="AND", begin_condition=False, end_condition=False, sup_eq_inf_condition="="):
        condition = f"( {table_name}.{field_name} {sup_eq_inf_condition} ? )"
        
        if condition[:-1] in query:
            replacement = f"{table_name}.{field_name} {sup_eq_inf_condition} ? {and_or_condition} {table_name}.{field_name} = ? )"
            
            before_sub_query, sub_query, after_sub_query = self.split_subqueries(query)
            if "WHERE" in after_sub_query or "WHERE" in before_sub_query:
                if end_condition:
                    replacement += ") "
            
            query = replacement.join(query.rsplit(f"{table_name}.{field_name} = ? )",1))
            
        else:
            # First remove any subqueries to simplify the query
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
                    query_add = f"AND ("  # Remove the redundant and_or_condition here
                else:
                    query_add = f" {and_or_condition} "
                if end_condition:
                    condition += ") "
            else:
                query_add = " WHERE "
                            
            query = before_sub_query + sub_query + query_order[0] + query_add + condition + item_to_split + query_order[1]
        
        return query

class DatabaseManager:
    def __init__(self, main, work2_db_path = None):
        self.main = main
        
        self.main.conn = sqlite3.connect(self.main.work_db_path)
        self.main.cursor = self.main.conn.cursor()
        initialization = DB_initialization(self.main.work_db_path)
        self.main.field_positions, self.main.field_conditions, self.main.field_types = initialization.get_column_positions
        
        try:
            self.main.db1 = self.main.conn
            # If a second database name is provided, use it
            if work2_db_path:
                self.main.db2 = sqlite3.connect(work2_db_path)
            else:
                # Otherwise, use the most recent backup as the comparison database
                list_of_subdir = [os.path.join(dirpath, dirname) for dirpath, dirnames, _ in os.walk(self.main.backup_dir) for dirname in dirnames]
                if len(list_of_subdir) > 1:
                    comparison_db = os.path.join(self.main.backup_dir, list_of_subdir[-2], "work.db")
                    self.main.db2 = sqlite3.connect(comparison_db)
                    # print(f"Using previous backup for comparison: {comparison_db}")
                else:
                    self.main.db2 = None
        
        except Exception as e:
            print(f"Error during database backup: {e}")
            raise    

    def get_table(self, table_name):
        return Table(self.main.work_db_path, table_name)


class CustomPopupMessagebox(CTkMessagebox):
    def __init__(self, main, master=None, delay=None, **kwargs):
        self.main = main
        kwargs.setdefault("button_color", None)
        kwargs.setdefault("button_hover_color", None)
        kwargs.setdefault("font", self.main.default_font)
        kwargs.setdefault("fg_color", None)
        kwargs.setdefault("width", 800)
        kwargs.setdefault("height", 400)
        ctk_image = kwargs.pop("ctk_image", None)
        
        super().__init__(master, **kwargs)
        
        if ctk_image:      
            image_label = ctk.CTkLabel(self, image=ctk_image, text="")
            image_label.grid(row=0, column=1, columnspan=2, pady=(10, 5), sticky="ew")
            self.main.grid_columnconfigure(0, weight=1)

        if delay : self.after(delay, self.destroy)
        
class ValidationCancelled(Exception):
    pass

class ComparisonMain(Main):
    def __init__(self, master):
        self.master = master
        
        # If this is a subclass of another class, call the parent's __init__
        super().__init__(master)

    def __del__(self):
        # Close database connections
        if hasattr(self, "db1"):
            self.db1.close()
        if hasattr(self, "db2"):
            self.db2.close()

    def show_work_DB(self):
        # Override only the show_work_DB method to add the difference button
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
            command=self.show_work_query, 
            corner_radius=0
        )
        self.left_button.grid(row=0, column=0, sticky="nsew")

        self.middle_button = ctk.CTkButton(
            home_frame, 
            text="Table", 
            font=("Arial", 100), 
            command=self.show_work_tables, 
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
            command=self.show_work_DB, 
            font=self.main.font_button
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
    app = ComparisonMain(root)
    app.run()

    