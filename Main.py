# parent_color = scroll_frame.cget("fg_color") 
# image.open(img) -> image.open(io.BytesIO(img)) & Db ini : image_byte = self._path_to_byte(image_path)
import customtkinter as ctk
import tkinter as tk
from tkinter import font as tkFont
import sqlite3
from PIL import Image
from tkinter import filedialog
import numpy as np
from copy import deepcopy
import ctypes
import webbrowser

import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
utils_directory = os.path.join(current_directory, "Utils")
sys.path.insert(1, utils_directory)
sys.path.insert(1, current_directory)

### TODO long term : query pour verif si pas de pb genre (enc cours pour vrai faux)
### TODO scaling dans display manager

from DB_utils import Table, DB
from AutocompleteCombobox import StyledAutocompleteCombobox, ImageAutocompleteCombobox, idStyledAutocompleteCombobox
from DB_initialization import DB_initialization
from Utils import is_path, table_name_to_name, resize_image

class Main:
    def __init__(self, master, test):
        self.master = master
        self.master.title("Image Manager")

        # Initialisation des managers
        self.db_manager = DatabaseManager(test)
        self.ui_manager = UIManager(self.master, self.db_manager)
        self.button_manager = ButtonManager(self.master, self.db_manager, self.ui_manager)
        self.add_edit_manager = AddEditManager(self.master, self.db_manager, self.ui_manager, self.button_manager, self.show_home)
        self.tk_manager = ToolkitManager(self.master, self.ui_manager, self.add_edit_manager)
        self.display_manager = DisplayManager(self.master, self.db_manager, self.ui_manager, self.button_manager, self.tk_manager)
        self.frame_home = self.ui_manager.frame_home
        self.frame_sidebar = self.ui_manager.frame_sidebar
        self.frame_main_content = self.ui_manager.frame_main_content
        self.frame_sidebar_bot = self.ui_manager.frame_sidebar_bot

        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font

        self.show_home() 
    
    def create_main_frame_buttons(self):
        main_frame = self.frame_main_content
        
        # Créer un cadre pour contenir tous les groupes de boutons
        buttons_frame = ctk.CTkScrollableFrame(main_frame)
        buttons_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Définir les groupes de boutons
        button_groups = {
            "Image": [
                ("Add Image", lambda: self.add_edit_manager.show_add_item("image")),
                ("Display Image Int", lambda: self.display_manager.show_display_image(mouse_over=True, click_callback=True)),
                ("Display Image", lambda: self.display_manager.show_display_image(mouse_over=False, click_callback=False)),
                ("Edit Image", self.create_edit_image_button)
            ],
            "Artist": [
                ("Add Artist", lambda: self.add_edit_manager.show_add_item("artist")),
                ("Display Artist Int", lambda: self.display_manager.show_display_artist(mouse_over=True, click_callback=True)),
                ("Edit Artist", lambda frame: self.create_edit_button_helper("artist", frame))    
            ],
            "Convention": [
                ("Add Convention", lambda: self.add_edit_manager.show_add_item("convention")),
                ("Display Conv", lambda: self.display_manager.show_display_convention(mouse_over=False, click_callback=True)),
                ("Add Conv Name", lambda: self.add_edit_manager.show_add_item("convention_name")),
                ("Display Conv Name", lambda: self.display_manager.show_display_helper('convention_name', mouse_over=False, click_callback=True)),
                ("Edit Conv", self.create_edit_convention_button),
                ("Edit Conv Name", lambda frame: self.create_edit_button_helper("convention_name", frame))    
            ],
            "Style / Genre": [
                ("Add Style", lambda: self.add_edit_manager.show_add_item("style")),
                ("Display Style", lambda: self.display_manager.show_display_helper('style', mouse_over=False, click_callback=True)),
                ("Add Genre", lambda: self.add_edit_manager.show_add_item("genre")),
                ("Display Genre", lambda: self.display_manager.show_display_helper('genre', mouse_over=False, click_callback=True)),
                ("Edit Style", lambda frame: self.create_edit_button_helper("style", frame)),
                ("Edit Genre", lambda frame: self.create_edit_button_helper("genre", frame)) 
            ],
            "PG": [
                ("Add PG", lambda: self.add_edit_manager.show_add_item("PG")),
                ("Display PG", lambda: self.display_manager.show_display_helper('PG', mouse_over=False, click_callback=True)),
                ("Edit PG", lambda frame: self.create_edit_button_helper("PG", frame)) 
            ],
            "Site": [
                ("Add Site", lambda: self.add_edit_manager.show_add_item("site")),
                ("Display Site", lambda: self.display_manager.show_display_helper('site', mouse_over=False, click_callback=True)),
                ("Edit Site", lambda frame: self.create_edit_button_helper("site", frame)) 
            ]
        }

        # Créer une grille de 2 colonnes
        for i, (group_name, buttons) in enumerate(button_groups.items()):
            col = i % 2
            row = i // 2

            group_frame = ctk.CTkFrame(buttons_frame)
            group_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

            # Ajouter le titre du groupe
            ctk.CTkLabel(group_frame, text=group_name, font=self.font_title).pack(pady=(0, 10))

            # Ajouter les boutons du groupe
            for text, command in buttons:
                if "Edit" in text:
                    command(group_frame) 
                else:                     
                    button = ctk.CTkButton(group_frame, text=text, command=command, width=180, height=30, font=self.font_button)
                    button.pack(pady=5)

        # Configurer le redimensionnement de la grille
        buttons_frame.grid_columnconfigure(0, weight=1)
        buttons_frame.grid_columnconfigure(1, weight=1)
        for i in range(len(button_groups) // 2 + 1):
            buttons_frame.grid_rowconfigure(i, weight=1)

    def create_edit_image_button(self, frame):
        query = '''
            SELECT i.id_image, i.image, a.artist 
            FROM image i
            JOIN artist a ON i.id_artist = a.id_artist
        '''
        self.add_edit_manager.edit_image_from_cbbx(frame, query, 50, "image")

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

    def show_home(self):
        self.ui_manager.clear_all()
        self.ui_manager.prepare_show("Home")
        
        button = ctk.CTkButton(self.frame_home, text="Home", command=self.show_home, width=180, anchor='center', font=self.font_button)
        button.pack(pady=10, padx=10, expand=True, fill='y')   
        
        self.scaling_and_appearance()
        
        welcome_label = ctk.CTkLabel(self.frame_main_content, text="Welcome to Image Manager", font=self.font_title)
        welcome_label.pack(pady=20)
        
        self.create_main_frame_buttons()

    def scaling_and_appearance(self):
        self.scaling_optionemenu = StyledAutocompleteCombobox (self.frame_sidebar_bot, font=self.font_button, values=["80%", "100%", "120%"], command=self.display_manager.change_scaling_event, width=158, dropdown_in_frame=True)
        self.scaling_optionemenu.pack(side="bottom", pady=10)
        self.scaling = "100%"
        self.scaling_optionemenu.set("Scaling")
        
        self.appearance_mode_optionemenu = StyledAutocompleteCombobox (self.frame_sidebar_bot, values=["Light", "Dark"], font=self.font_button, command=self.change_appearance_mode_event, width=158, dropdown_height=70, dropdown_in_frame=True)
        self.appearance_mode_optionemenu.pack(side="bottom", pady=10)  
        self.appearance_mode_optionemenu.set("Appearance") 

    def run(self):
        self.master.mainloop()
        
    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)


class ButtonManager:
    def __init__(self, master, db_manager, ui_manager):
        self.master = master
        self.db_manager = db_manager
        self.ui_manager = ui_manager
        self.path = db_manager.path
        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font

    def m_item_combobox(self, frame, table_name, all_item=False, **kwargs):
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

        artist_combobox = idStyledAutocompleteCombobox(frame, values=[item_main_value, item_id], font=self.default_font, dropdown_in_frame=False)
        artist_combobox.pack(side="left", padx=5, fill="x", expand=True)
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
    
    def clickable_url(self,frame, url):
        button = ctk.CTkButton(frame, text=f"Internet", command=lambda : webbrowser.open(url))
        return(button)


class AddEditManager:
    def __init__(self, master, db_manager, ui_manager, button_manager, show_home):
        self.master = master
        self.db_manager = db_manager
        self.ui_manager = ui_manager
        self.button_manager = button_manager
        self.show_home = show_home
        self.frame_main_content = self.ui_manager.frame_main_content
        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.default_font = self.ui_manager.default_font
        self.path = self.db_manager.path

        self.field_positions = self.db_manager.field_positions
        self.field_conditions = self.db_manager.field_conditions
        self.field_types = self.db_manager.field_types

        self.add_item_entries = {}
        self.ctklable_width = 160

    def show_add_item(self, table_name):
        self.ui_manager.prepare_show(f"Add {table_name_to_name(table_name)}")
        self.create_form(table_name)
        self.create_action_buttons(table_name)

    def show_edit_item(self, table_name, id):
        self.ui_manager.prepare_show(f"Edit {table_name_to_name(table_name)}")
        item_data = self.get_item_data(table_name, id)
        if item_data is None:
            print(f"{table_name_to_name(table_name)} not found!")
            return
        self.create_form(table_name, item_data)
        self.create_action_buttons(table_name, id)

    def create_form(self, table_name, item_data=None):
        form_frame = ctk.CTkFrame(self.frame_main_content)
        form_frame.pack(pady=20, padx=20, fill="x")
        
        fields = list(self.field_positions[table_name].keys())
        for index, field in enumerate(fields):
            if not (item_data is None and index == 0):  # Skip ID field when adding
                self.create_field(form_frame, table_name, field, item_data)

        self.handle_n_n_relations(form_frame, table_name, item_data)

    def create_field(self, form_frame, table_name, field, item_data):
        if self.is_image_field(table_name, field):
            self.create_image_field(field, item_data)
        else:
            row = ctk.CTkFrame(form_frame)
            row.pack(fill="x", pady=5, padx=5)
            label = self.get_field_label(table_name, field)
            ctk.CTkLabel(row, text=label, width=self.ctklable_width, font=self.default_font).pack(side="left", padx=5)
            
            if self.is_primary_key(table_name, field):
                self.create_primary_key_field(row, table_name, field, item_data)
            elif self.is_foreign_key(table_name, field):
                self.create_foreign_key_field(row, table_name, field, item_data)
            elif self.is_url_field(table_name, field):
                self.create_url_field(row, table_name, field, item_data)
            else:
                self.create_regular_field(row, table_name, field, item_data)

    def create_primary_key_field(self, row, table_name, field, item_data):
        entry = ctk.CTkLabel(row, text=str(item_data[self.field_positions[table_name][field]]), font=self.default_font)
        entry.pack(side="left", fill="x", padx=0)
        self.add_item_entries[field] = entry

    def create_url_field(self, row, table_name, field, item_data):
        button = self.button_manager.clickable_url(row, item_data[self.field_positions[table_name][field]])
        button.pack(side="left", fill="x", padx=0)

    def create_foreign_key_field(self, row, table_name, field, item_data):
        foreign_table = field.split("id_")[1]
        entry = self.button_manager.m_item_combobox(row, foreign_table, all_item=False)
        if item_data:
            foreign_value = self.get_foreign_key_value(foreign_table, field, item_data[self.field_positions[table_name][field]])
            entry.set_with_id(str(foreign_value))
        entry.pack(side="left", expand=True, fill="x", padx=0)    
        self.add_item_entries[field] = entry

    def create_image_field(self, field, item_data):
        self.image_preview = ctk.CTkLabel(self.frame_main_content, text="No image selected", width=200, height=200, font=self.font_button)
        self.image_preview.pack(pady=10)
        
        if item_data:
            self.selected_image_path = item_data[self.field_positions[field][field]]
            self.update_image_preview(self.selected_image_path)
        
        button_frame = ctk.CTkFrame(self.frame_main_content)
        button_frame.pack(pady=10)
        ctk.CTkButton(button_frame, text="Select Image", command=lambda: self.select_image(field), font=self.font_button).pack(side="left", padx=5)

    def create_regular_field(self, row, table_name, field, item_data):
        entry = ctk.CTkEntry(row, font=self.default_font)
        if item_data:
            entry.insert(0, item_data[self.field_positions[table_name][field]])
        entry.pack(side="left", expand=True, fill="x", padx=0)
        self.add_item_entries[field] = entry
    
    def handle_n_n_relations(self, form_frame, table_name, item_data):
        for bitable_name in self.get_related_bitables(table_name):
            other_table_name = self.get_other_table_name(bitable_name, table_name)
            self.create_n_n_relation_field(form_frame, table_name, other_table_name, item_data)

    def create_n_n_relation_field(self, form_frame, table_name, other_table_name, item_data):
        row = ctk.CTkFrame(form_frame)
        row.pack(fill="x", pady=5, padx=5)
        ctk.CTkLabel(row, text=table_name_to_name(other_table_name), width=self.ctklable_width, font=self.default_font).pack(side="left", padx=5)
        
        self.add_item_entries[other_table_name] = []
        
        if item_data:
            related_items = self.get_related_items(table_name, other_table_name, item_data[0])
            for item in related_items:
                self.create_n_n_entry(row, other_table_name, item[1], item[0])
        
        # Ajout d'un bouton pour créer une nouvelle entrée
        ctk.CTkButton(row, text="+", width=30, command=lambda: self.create_n_n_entry(row, other_table_name)).pack(side="left", padx=0)

    def create_n_n_entry(self, row, other_table_name, value=None, id_value=None):
        new_row = ctk.CTkFrame(row.master)
        new_row.pack(fill="x", pady=2, padx=(self.ctklable_width+15, 0))
        
        entry = self.button_manager.m_item_combobox(new_row, other_table_name, all_item=False)
        entry.pack(side="left", expand=True, fill="x", padx=0)
        
        if value and id_value:
            entry.set(value)
            entry.selected_id = id_value
        
        self.add_item_entries[other_table_name].append(entry)
        
        # Ajout d'un bouton pour supprimer cette entrée
        ctk.CTkButton(new_row, text="-", width=30, command=lambda: self.remove_n_n_entry(new_row, other_table_name, entry)).pack(side="left", padx=5)
        
        return entry

    def remove_n_n_entry(self, row, other_table_name, entry):
        self.add_item_entries[other_table_name].remove(entry)
        row.destroy()

    def create_action_buttons(self, table_name, id=None):
        button_frame = ctk.CTkFrame(self.frame_main_content)
        button_frame.pack(pady=10)
        
        action = "Update" if id else "Add"
        ctk.CTkButton(button_frame, text=f"{action} {table_name_to_name(table_name)}", 
                      command=lambda: self.add_or_edit_item(table_name, id), 
                      font=self.font_button).pack(side="left", padx=5)

        if id:
            ctk.CTkButton(button_frame, text=f"Delete {table_name_to_name(table_name)}", 
                          fg_color="red", command=lambda: self.delete_and_actualize(table_name, id), 
                          font=self.font_button).pack(side="left", padx=5)

    def add_or_edit_item(self, table_name, id=None):
        data = self.gather_form_data(table_name)
        
        try:
            self.validate_data(data)
            self.save_data(table_name, data, id)
            self.show_temporary_message(f"{'Updated' if id else 'Added'} successfully!")
        except ValueError as e:
            print(f"Error: {e}")

    def gather_form_data(self, table_name) : #-> Dict[str, Any]
        data = {table_name: {}}
        
        for field in self.field_positions[table_name].keys():
            if field in self.add_item_entries and not self.is_primary_key(table_name, field):
                if self.is_foreign_key(table_name, field):
                    data[table_name][field] = self.add_item_entries[field].get_id()
                elif self.is_image_field(table_name, field):
                    data[table_name][field] = self.selected_image_path
                else:
                    data[table_name][field] = self.add_item_entries[field].get()
        
        for bitable_name in self.get_related_bitables(table_name):
            other_table_name = self.get_other_table_name(bitable_name, table_name)
            data[other_table_name] = {"id_" + other_table_name: [entry.get_id() for entry in self.add_item_entries[other_table_name] if entry.get()]}
        
        return data

    def validate_data(self, data):
        for table_name, table_data in data.items():
            for field, value in table_data.items():
                if value is None or value == "":
                    raise ValueError(f"Please fill all fields for {table_name}")
                
                condition = self.field_conditions[table_name].get(field)
                if condition:
                    if condition == '(!)':
                        # Vérifier l'unicité du champ
                        if not self.is_unique(table_name, field, value):
                            raise ValueError(f"{field} must be unique")
                    elif isinstance(condition, str) and '(' in condition and ')' in condition:
                        try:
                            min_val, max_val = map(int, condition[1:-1].split('-'))
                            if not (min_val <= int(value) <= max_val):
                                raise ValueError(f"{field} must be between {min_val} and {max_val}")
                        except ValueError:
                            # Si la conversion en int échoue, on ignore cette condition
                            pass
                        if condition == "(url)":
                            if value[:8] != "https://" :
                                raise ValueError(f"{value} is not an url")
                        if condition == "(YYYY-MM-DD)":
                            try :
                                year, month, day = value.split("-")
                                if int(year) > 2030 : raise ValueError(f"{year} is above 2030")
                                if int(month) > 12 : raise ValueError(f"{month} is above 12")
                                if int(day) > 31 : raise ValueError(f"{day} is above 31")
                            except: raise ValueError (f'{value} is not in format YYYY-MM-DD')

    def is_unique(self, table_name, field, value):
        query = f"SELECT COUNT(*) FROM {table_name} WHERE {field} = ?"
        count = self.db_manager.cursor.execute(query, (value,)).fetchone()[0]
        return count == 0

    def save_data(self, table_name, data, id=None):
        for table, table_data in data.items():
            if table == table_name:
                self.save_main_table_data(table, table_data, id)
            else:
                self.save_related_table_data(table_name, table, table_data, id)

    def save_main_table_data(self, table_name, data, id):
        table = self.db_manager.get_table(table_name)
        if id:
            table.update(data, {f"id_{table_name}": id})
        else:
            table.insert(data)

    def save_related_table_data(self, main_table, related_table, data, main_id):
        bitable_name = f"{main_table}__{related_table}"
        if bitable_name not in self.field_positions:
            bitable_name = f"{related_table}__{main_table}"
        
        bitable = self.db_manager.get_table(bitable_name)
        
        # Récupère les relations existantes
        existing_relations = set(self.db_manager.cursor.execute(f"SELECT id_{related_table} FROM {bitable_name} WHERE id_{main_table} = ?", (main_id,)).fetchall())
        existing_relations = {relation[0] for relation in existing_relations}
        
        # Prépare les nouvelles relations
        new_relations = set()
        for entry in self.add_item_entries[related_table]:
            related_id = entry.get_id()
            if related_id:
                new_relations.add(related_id)
        
        # Supprime les relations qui n'existent plus
        relations_to_delete = existing_relations - new_relations
        for relation_id in relations_to_delete:
            bitable.delete({f"id_{main_table}": main_id, f"id_{related_table}": relation_id})
        
        # Ajoute les nouvelles relations
        relations_to_add = new_relations - existing_relations
        for relation_id in relations_to_add:
            bitable.insert({f"id_{main_table}": main_id, f"id_{related_table}": relation_id})
                
    def delete_and_actualize(self, table_name, id):
        table = self.db_manager.get_table(table_name)
        table.delete({f"id_{table_name}": id})
        self.show_temporary_message(f"{table_name_to_name(table_name)} deleted successfully!")

    def show_temporary_message(self, message):
        self.ui_manager.clear_main_content()
        message_frame = ctk.CTkFrame(self.frame_main_content, corner_radius=10)
        message_frame.pack(expand=True, padx=20, pady=20)
        ctk.CTkLabel(message_frame, text=message, font=self.font_title, text_color="blue").pack(padx=20, pady=20)
        self.master.after(1500, self.show_home)

    def select_image(self, field):
        filetypes_string = " ".join(f"*{ext}" for ext in self.ui_manager.valid_extensions)
        file_path = filedialog.askopenfilename(filetypes=[("Image files", filetypes_string)])
        if file_path:
            self.selected_image_path = file_path
            self.update_image_preview(file_path)
            self.add_item_entries[field] = file_path

    def update_image_preview(self, file_path):
        image = Image.open(file_path)
        ctk_image = resize_image(image, 200, dimension="height")
        self.image_preview.configure(image=ctk_image, text="")
        self.image_preview.image = ctk_image

    # Helper methods
    def is_primary_key(self, table_name, field):
        return "id_" in field and table_name == field.replace("id_", "")
    
    def is_foreign_key(self, table_name, field):
        return "id_" in field and table_name!=field.replace("id_", "")

    def is_image_field(self, table_name, field):
        return self.field_conditions[table_name][field] == "(path)"

    def is_url_field(self, table_name, field):
        return self.field_conditions[table_name][field] == "(url)"

    def get_field_label(self, table_name, field):
        if self.is_foreign_key(table_name, field):
            return field.split("id_")[1].replace("_", " ").title()
        else:
            condition = self.field_conditions[table_name][field]
            return f"{field.replace('_', ' ').title()} {condition}"

    def get_item_data(self, table_name, id):
        return self.db_manager.cursor.execute(f"SELECT * FROM {table_name} WHERE id_{table_name}=?", (id,)).fetchone()

    def get_foreign_key_value(self, table_name, field, id):
        if table_name=="convention":
            query = self.button_manager.dropdown_convention_query().split('ORDER')
            query = query[0].replace(f'{table_name}.id_{table_name},', '') + f"WHERE {table_name}.id_{table_name} = ?" + 'ORDER' + query[1]
        else : query = f"SELECT {table_name} FROM {table_name} WHERE {field} = ?"
        data = self.db_manager.cursor.execute(query, (id,)).fetchone()[0]
        return data

    def get_related_bitables(self, table_name):
        return [bitable for bitable in self.field_positions.keys() if table_name in bitable and '__' in bitable]

    def get_other_table_name(self, bitable_name, table_name):
        return bitable_name.replace("__", "").replace(table_name, "")
    
    def get_related_items(self, table_name, other_table_name, id):
        bitable_name = f"{table_name}__{other_table_name}"
        if bitable_name not in self.field_positions:
            bitable_name = f"{other_table_name}__{table_name}"
        
        query = f"""
            SELECT {other_table_name}.id_{other_table_name}, {other_table_name}.{other_table_name}
            FROM {other_table_name}
            JOIN {bitable_name} ON {bitable_name}.id_{other_table_name} = {other_table_name}.id_{other_table_name}
            WHERE {bitable_name}.id_{table_name} = ?
            ORDER BY {other_table_name}.{other_table_name}
        """
        
        if other_table_name=="convention":
            query = self.get_related_items_exception(query, self.button_manager.dropdown_convention_query)
        
        return self.db_manager.cursor.execute(query, (id,)).fetchall()
    
    def get_related_items_exception(self, query, method):
        query2 = method() 
        join_and_where_part = " JOIN " + query.split("JOIN")[1].split("ORDER BY")[0].strip()
        query2_without_order = query2.split("ORDER BY")[0].strip()
        query = query2_without_order + join_and_where_part
        return(query)

    def edit_image_from_cbbx(self, frame, query, image_height, table_name_of_image):
        L_image, L_id_image, L_description = [], [], []
        
        for row in self.db_manager.cursor.execute(query):
            img = Image.open(row[1])
            img = resize_image(img, image_height, dimension="height")
            L_image.append(img)
            L_id_image.append(row[0])
            L_description.append(row[2])
        
        L_data_image = [L_image, L_id_image, L_description]

        self.entry = ImageAutocompleteCombobox(
            frame, 
            images=L_data_image, 
            command=lambda id: self.show_edit_item(table_name_of_image, id), 
            font=self.font_button, 
            width=300, 
            dropdown_height=300
        )
        self.entry.pack(pady=5, padx=10)
        self.entry.set(f"Edit {table_name_to_name(table_name_of_image)}")
    
    def edit_text_from_cbbx(self, frame, query):
        L_id_artist, L_artist = [], []
        for row in self.db_manager.cursor.execute(query):
            L_id_artist.append(row[0])
            L_artist.append(row[1])
        
        L = query.split(" ")
        table_name_of_image = L[L.index("FROM") + 1]
        table_name_of_image = table_name_of_image.strip()

        L_data_artist = [L_artist, L_id_artist]
        self.entry = idStyledAutocompleteCombobox(
            frame, 
            values=L_data_artist, 
            command=lambda id: self.show_edit_item(table_name_of_image, id), 
            font=self.font_button, 
            width=300, 
            dropdown_height=350
        )
        self.entry.pack(pady=5, padx=10)
        self.entry.set(f"Edit {table_name_to_name(table_name_of_image)}")     


class DisplayManager:
    def __init__(self, master, db_manager, ui_manager, button_manager, tk_manager):
        self.master = master
        self.db_manager = db_manager
        self.ui_manager = ui_manager
        self.tk_manager = tk_manager
        self.button_manager = button_manager
        
        # UI elements
        self.frame_home = self.ui_manager.frame_home
        self.frame_sidebar = self.ui_manager.frame_sidebar
        self.frame_main_content = self.ui_manager.frame_main_content
        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font
        
        self.scaling = "100%"

    def show_display_item(self, table_name, query, params, all_combobox_table_name, is_image=True, **kwargs):
        self.ui_manager.prepare_show(f"Display {table_name_to_name(table_name)}")
        
        def update():
            return self.update_display(table_name, query, params, all_cbbx, scroll_frame, cols_entry, is_image, **kwargs)
        
        top_frame, cols_entry, scroll_frame = self._create_display_layout(update)

        all_cbbx = {}
        for table_name_cbbx in all_combobox_table_name:
            ctk.CTkLabel(top_frame, text=f"{table_name_to_name(table_name_cbbx)}:", font=self.default_font).pack(side="left", padx=5)
            all_cbbx[table_name_cbbx] = self.button_manager.m_item_combobox(top_frame, table_name_cbbx, all_item=True)

        update()
        self.master.bind("<Button-1>", lambda event: self.tk_manager.destroy_all_tooltips())

    def _create_display_layout(self, update):
        top_frame = ctk.CTkFrame(self.frame_main_content)
        top_frame.pack(fill="x", padx=10, pady=10)

        update_button = ctk.CTkButton(top_frame, text="Update", command=update, font=self.font_button)
        update_button.pack(side="left", padx=(0, 5))

        ctk.CTkLabel(top_frame, text="Nb column:", font=self.default_font).pack(side="left", padx=5)
        cols_entry = ctk.CTkEntry(top_frame, width=50, font=self.default_font)
        cols_entry.pack(side="left", padx=5)
        cols_entry.insert(0, "4")

        scroll_frame = ctk.CTkScrollableFrame(self.frame_main_content)
        scroll_frame.pack(fill="both", expand=True)

        return top_frame, cols_entry, scroll_frame

    def update_display(self, table_name, query, params, all_cbbx, scroll_frame, cols_entry, is_image, **kwargs):
        self.ui_manager.clear_frame(scroll_frame)
        self.tk_manager.destroy_all_tooltips()

        nb_cols = int(cols_entry.get())
        cbbx_id = {f"id_{table_name_cbbx}": cbbx.get_id() for table_name_cbbx, cbbx in all_cbbx.items()}
        true_params = [cbbx_id[param] for param in params]

        items = self.db_manager.cursor.execute(query, tuple(true_params)).fetchall()
        main_grid, extra_items, max_width = self._update_helper(items, nb_cols, scroll_frame)

        if is_image:
            self._display_image_grid(main_grid, extra_items, max_width, nb_cols, scroll_frame, table_name, **kwargs)
        else:
            self._display_text_grid(main_grid, extra_items, max_width, nb_cols, scroll_frame, table_name, **kwargs)

    def _update_helper(self, result_from_query, nb_cols, scroll_frame):
        nb_rows, remainder = divmod(len(result_from_query), nb_cols)
        main_grid = [result_from_query[i:i+nb_cols] for i in range(0, nb_cols*nb_rows, nb_cols)]
        extra_items = result_from_query[nb_cols*nb_rows:]

        self.frame_main_content.update_idletasks()
        zoom = int(self.scaling[:-1])/100
        max_width = scroll_frame.winfo_width()/zoom
        return main_grid, extra_items, max_width

    def _display_image_grid(self, main_grid, extra_image, max_width, nb_cols, scroll_frame, table_name, **kwargs):
        def display_row(row_image, fixed_height=None):
            if fixed_height is None:
                fixed_height = 1000
                total_width = sum(Image.open(img[2]).width * (fixed_height / Image.open(img[2]).height) for img in row_image)
                scale = (max_width - nb_cols * 10) / total_width
                fixed_height *= scale

            row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            row.pack(fill="x", padx=0, pady=5)

            for img_data in row_image:
                img = Image.open(img_data[2])
                ratio = fixed_height / img.height
                new_width = int(img.width * ratio)
                resized = img.resize((new_width, int(fixed_height)))
                ctk_img = ctk.CTkImage(light_image=resized, size=(new_width, int(fixed_height)))
                label = ctk.CTkLabel(row, image=ctk_img, text="", font=self.default_font)
                label.pack(side="left", padx=5)
            
                self._apply_image_interaction(img_data, label, table_name, **kwargs)
            return int(fixed_height)

        row_height = None
        for row in main_grid:
            row_height = display_row(row)

        if extra_image:
            display_row(extra_image, fixed_height=row_height)

    def _display_text_grid(self, main_grid, extra_items, max_width, nb_cols, scroll_frame, table_name, **kwargs):
        frames = [ctk.CTkFrame(scroll_frame, width=(max_width - nb_cols * 10)/nb_cols) for _ in range(nb_cols)]
        for frame in frames:
            frame.pack(side="left", fill="y", expand=True, padx=5, pady=0)
            frame.pack_propagate(False)

        def display_row(items):
            for index_col, item_data in enumerate(items):
                row = ctk.CTkFrame(frames[index_col], fg_color="transparent")
                row.pack(fill="x", padx=0, pady=5)
                label = ctk.CTkLabel(row, text=item_data[1], font=self.default_font)
                label.pack(side="left", padx=5)

                self._apply_text_interaction(item_data, label, table_name, **kwargs)

        for row in main_grid:
            display_row(row)

        if extra_items:
            display_row(extra_items)

    def _apply_image_interaction(self, img_data, label, table_name, **kwargs):
        if kwargs.get("mouse_over", True):
            self.tk_manager.m_mouse_over(img_data[3], img_data[0], label, table_name, self.tk_manager.show_toolkit, self.tk_manager.hide_toolkit)
        elif kwargs.get("click_callback", True):
            self.tk_manager.click_callback(img_data[0], label, table_name)

    def _apply_text_interaction(self, item_data, label, table_name, **kwargs):
        if kwargs.get("mouse_over", True):
            self.tk_manager.m_mouse_over(item_data[2], item_data[0], label, table_name, self.tk_manager.show_toolkit, self.tk_manager.hide_toolkit)
        elif kwargs.get("click_callback", True):
            self.tk_manager.click_callback(item_data[0], label, table_name)

    # Simplified display methods using the generic show_display_item method
    def show_display_image(self, **kwargs):
        table_name = "image"
        query = """
            SELECT i.id_image, i.id_artist, i.image, a.artist 
            FROM image i
            JOIN artist a ON i.id_artist = a.id_artist
            WHERE ? IS NULL OR ? = 'ALL' OR a.id_artist = ?
        """
        params = ("id_artist", "id_artist", "id_artist")
        all_combobox_table_name = ["artist"]
        self.show_display_item(table_name, query, params, all_combobox_table_name, is_image=True, **kwargs)

    def show_display_artist(self, **kwargs):
        table_name = "artist"
        query = """ 
            SELECT a.id_artist, a.artist, i.image
            FROM artist a
            LEFT JOIN (
                SELECT id_artist, image, id_image
                FROM image i1
                WHERE rating = (
                    SELECT MAX(rating)
                    FROM image i2
                    WHERE i2.id_artist = i1.id_artist
                )
                AND id_image = (
                    SELECT MIN(id_image)
                    FROM image i3
                    WHERE i3.id_artist = i1.id_artist
                    AND i3.rating = i1.rating
                )
            ) i ON a.id_artist = i.id_artist
            ORDER BY a.artist
        """
        params = ()
        all_combobox_table_name = []
        self.show_display_item(table_name, query, params, all_combobox_table_name, is_image=False, **kwargs)

    def show_display_convention(self, **kwargs):
        table_name = "convention"
        query = self.button_manager.dropdown_convention_query()
        params = ()
        all_combobox_table_name = []
        self.show_display_item(table_name, query, params, all_combobox_table_name, is_image=False, **kwargs)

    def show_display_helper(self, table_name, **kwargs):
        query = f" SELECT {table_name}.id_{table_name}, {table_name}.{table_name} FROM {table_name}"
        params = ()
        all_combobox_table_name = []
        self.show_display_item(table_name, query, params, all_combobox_table_name, is_image=False, **kwargs)

    def change_scaling_event(self, new_scaling: str):
        new_scaling_float = int(new_scaling.replace("%", "")) / 100
        ctk.set_widget_scaling(new_scaling_float)
        self.scaling = new_scaling
        

class ToolkitManager:
    def __init__(self, master, ui_manager, add_edit_manager):
        self.master = master
        self.ui_manager = ui_manager
        self.add_edit_manager = add_edit_manager
        self.active_tooltips = []
        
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
        
        if not is_path(id_artist, self.ui_manager.valid_extensions) :
            label = ctk.CTkLabel(tooltip, text=str(id_artist), text_color="#FFFFFF", 
                                font=self.ui_manager.default_font, corner_radius=8)
            label.pack(padx=10, pady=5)
        else : 
            image = Image.open(id_artist)
            ctk_img = resize_image(image, 200, dimension = "height")
            label = ctk.CTkLabel(tooltip, image=ctk_img, text="", text_color="#FFFFFF", 
                                font=self.ui_manager.default_font, corner_radius=8)
            label.pack(padx=10, pady=5)
        
        self.active_tooltips.append(tooltip)
        self.fade_in_tooltip(tooltip)

    def hide_toolkit(self, event):
        self.destroy_all_tooltips()

    def m_mouse_over(self, item_to_show, item_to_mouse_over, label_to_bind, table_name, m_show, m_hide, **kwargs):
        label_to_bind.bind("<Enter>", lambda event : m_show(event, item_to_show))
        label_to_bind.bind("<Leave>", m_hide)
        if kwargs.get("click_callback", True):
            label_to_bind.bind("<Button-1>", lambda event : self.add_edit_manager.show_edit_item(table_name, item_to_mouse_over))

    def click_callback(self, item_to_mouse_over, label_to_bind, table_name):
            label_to_bind.bind("<Button-1>", lambda event : self.add_edit_manager.show_edit_item(table_name, item_to_mouse_over))


class UIManager:
    def __init__(self, master, db_manager):
        self.master = master
        self.db_manager = db_manager
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.font_title = ("Helvetica", 34)
        self.font_button = ("Helvetica", 20)
        self.fg_color = ctk.ThemeManager.theme["CTk"]["fg_color"]
        self.default_font = ("Helvetica", 16)   
        self.valid_extensions = ['.jpg', '.png', '.jpeg', '.gif', '.bmp', '.webp']

        
        # Création de la mise en page principale
        self.master = master
        self.master.title("Image Manager")

        initial_geometry = "1000x600"
        self.master.geometry(initial_geometry)
        
        self.master.attributes('-fullscreen', True)
        self.master.bind("<Escape>", lambda event: self.exit_fullscreen(initial_geometry))

        
        self.frame_left_container = ctk.CTkFrame(self.master, width=200, corner_radius=0, fg_color="transparent")
        self.frame_left_container.pack(side="left", fill="y", padx=0, pady=0)
        
        self.frame_home = ctk.CTkFrame(self.frame_left_container, height=60)
        self.frame_home.pack(side="top", fill="x", padx=0, pady=0)

        self.frame_sidebar_bot = ctk.CTkFrame(self.frame_left_container)
        self.frame_sidebar_bot.pack(side="bottom", fill="both", padx=0, pady=0)
        
        self.frame_sidebar = ctk.CTkFrame(self.frame_left_container)
        self.frame_sidebar.pack(side="top", fill="both", expand=True, padx=0, pady=5)
        
        self.frame_title = ctk.CTkFrame(self.master, height=60)
        self.frame_title.pack(side="top", fill="x", padx=5, pady=0)
        
        self.frame_title.pack_propagate(False)  
        self.frame_home.pack_propagate(False)  
        
        self.frame_main_content = ctk.CTkFrame(self.master)
        self.frame_main_content.pack(side="top", fill="both", expand=True, padx=5, pady=5)

    def exit_fullscreen(self, geometry):
        self.master.attributes("-fullscreen", False)
        self.master.geometry(geometry)

    def clear_frame(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()
        
    def clear_main_content(self):
        self.clear_frame(self.frame_main_content)
            
    def clear_all(self):
        self.clear_frame(self.frame_sidebar)
        self.clear_frame(self.frame_sidebar_bot)
        self.clear_frame(self.frame_title)
        self.clear_frame(self.frame_main_content)
        self.clear_frame(self.frame_home)
        
    def clear_right(self):
        self.clear_frame(self.frame_title)
        self.clear_frame(self.frame_main_content)
  
    def title(self, text):
        ctk.CTkLabel(self.frame_title, text=text, font=self.font_title).pack(pady=10)
        
    def prepare_show(self, text):
        self.clear_right()
        self.title(text)


class DatabaseManager:
    def __init__(self, test : bool):
        db_path = 'test.db' if test else 'image.db'

        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.path=db_path
        initialization = DB_initialization(self.path)
        initialization.create_tables()

        if test :   
            table = Table ('test.db', "image")
            if not table.value_exists() : initialization.create_values()
        self.field_positions, self.field_conditions, self.field_types = initialization.get_column_positions()

    def get_table(self, table_name):
        return Table(self.path, table_name)


if __name__ == "__main__":
    root = ctk.CTk()
    app = Main(root, test=True)
    app.run()