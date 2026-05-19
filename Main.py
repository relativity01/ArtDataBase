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

import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
utils_directory = os.path.join(current_directory, "Utils")
sys.path.insert(1, utils_directory)
sys.path.insert(1, current_directory)

### TODO convention 446

from DB_utils import Table, DB
from AutocompleteCombobox import StyledAutocompleteCombobox, ImageAutocompleteCombobox, idStyledAutocompleteCombobox
from DB_initialization import DB_initialization
from Utils import is_path, table_name_to_name, resize_image
from Utils_unity import change_scaling_event, change_appearance_mode_event

class Main:
    def __init__(self, master, test):
        self.master = master
        self.master.title("Image Manager")

        # Initialisation des managers
        self.db_manager = DatabaseManager(test)
        self.ui_manager = UIManager(self.master, self.db_manager)
        self.button_manager = ButtonManager(self.master, self.db_manager, self.ui_manager)
        self.add_edit_manager = AddEditManager(self.master, self.db_manager, self.ui_manager, self.button_manager)
        self.tk_manager = ToolkitManager(self.master, self.ui_manager, self.add_edit_manager)
        self.display_manager = DisplayManager(self.master, self.db_manager, self.ui_manager, self.button_manager, self.tk_manager)
        self.frame_home = self.ui_manager.frame_home
        self.frame_sidebar = self.ui_manager.frame_sidebar
        self.frame_main_content = self.ui_manager.frame_main_content

        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font

        self.show_home()

    def create_sidebar_buttons(self):
        button = ctk.CTkButton(self.frame_home, text="Home", command=self.show_home, width=180, anchor='center', font=self.font_button)
        button.pack(pady=10, padx=10, expand=True, fill='y')
    
        buttons = [
            ("Add Image", lambda: self.add_edit_manager.show_add_item("images")),
            ("Display Images Int", lambda: self.display_manager.show_display_images(mouse_over=True, click_callback=True)),
            ("Display Images", lambda: self.display_manager.show_display_images(mouse_over=False, click_callback=False)),
            ("Add Author", lambda: self.add_edit_manager.show_add_item("authors")),
            ("Display Authors Int", lambda : self.display_manager.show_display_authors(mouse_over=True, click_callback=True)),
            ("Add Convention", lambda: self.add_edit_manager.show_add_item("conventions")),
            ("Display Conv", lambda : self.display_manager.show_display_conventions(mouse_over=False, click_callback=False))
        ]

        for text, command in buttons:
            button = ctk.CTkButton(self.ui_manager.frame_sidebar, text=text, command=command, width=180, height=30, font=self.font_button)
            button.pack(pady=5, padx=10)   
       

        query = '''
                SELECT i.id_image, i.image, a.author 
                FROM images i
                JOIN authors a ON i.id_author__images = a.id_author
                '''
        self.button_manager.edit_image_from_cbbx(query, 50, "images")


        query = '''
                SELECT id_author, author 
                FROM authors 
                '''
        self.button_manager.edit_text_from_cbbx(query)


        self.scaling_and_appearance()
    
    def show_home(self):
        self.ui_manager.clear_all()
        self.ui_manager.prepare_show("Home")
        
        self.create_sidebar_buttons()
        welcome_label = ctk.CTkLabel(self.frame_main_content, text="Welcome to Image Manager", font=self.font_title)
        welcome_label.pack(expand=True, fill="y")

    def scaling_and_appearance(self):
        self.scaling_optionemenu = StyledAutocompleteCombobox (self.frame_sidebar, font=self.font_button, values=["80%", "100%", "120%"], command=change_scaling_event, width=158, dropdown_in_frame=True)
        self.scaling_optionemenu.pack(side="bottom", pady=10)
        self.scaling_optionemenu.set("Scaling")
        
        self.appearance_mode_optionemenu = StyledAutocompleteCombobox (self.frame_sidebar, values=["Light", "Dark"], font=self.font_button, command=change_appearance_mode_event, width=158, dropdown_height=70, dropdown_in_frame=True)
        self.appearance_mode_optionemenu.pack(side="bottom", pady=10)  
        self.appearance_mode_optionemenu.set("Appearance") 

    def run(self):
        self.master.mainloop()


class ButtonManager:
    def __init__(self, master, db_manager, ui_manager):
        self.master = master
        self.db_manager = db_manager
        self.ui_manager = ui_manager
        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font

    def m_item_combobox(self, frame, table, all_item=False):
        item_data = self.db_manager.cursor.execute(f"SELECT id_{table[:-1]}, {table[:-1]} FROM {table} ORDER BY {table[:-1]}").fetchall()
        if all_item :
            item_main_value = ["All"] + [row[1] for row in item_data]
            item_id = ["ALL"] + [row[0] for row in item_data]
        else : 
            item_main_value = [row[1] for row in item_data]
            item_id = [row[0] for row in item_data]  # 0 represents no selection
        author_combobox = idStyledAutocompleteCombobox(frame, values=[item_main_value, item_id], width=150, font=self.default_font)
        author_combobox.pack(side="left", padx=5)
        return(author_combobox)

    def delete_item(self, table_name, id):
        self.db_manager.cursor.execute(f"DELETE FROM {table_name} WHERE id_image=?", (id,))
        self.db_manager.conn.commit()

        self.ui_manager.clear_frame(self.frame_main_content)
        name = table_name_to_name(table_name, title=True)
        ctk.CTkLabel(self.ui_manager.frame_main_content, text=f"{name} Deleted.", font=self.default_font).pack(pady=20)

    def select_image(self):
        filetypes_string = " ".join(f"*{ext}" for ext in self.ui_manager.valid_extensions)
        file_path = filedialog.askopenfilename(filetypes=[("Image files", filetypes_string)])
        if file_path:
            self.selected_image_path = file_path
            image = Image.open(file_path)
            ctk_image = resize_image(image, 200, dimension = "height")
            self.image_preview.configure(image=ctk_image, text="")
            self.image_preview.image = ctk_image


    def edit_image_from_cbbx(self, query, image_height, table_name_of_image):
        """ query - 0:id image, 1 image, 2 description (auteur)"""
        L_image = []
        L_id_image = []
        L_description = []
        
        for row in self.db_manager.cursor.execute(query):
            img = Image.open(row[1])
            img = resize_image(img, image_height, dimension="height")
            L_image.append(img)
            L_id_image.append(row[0])
            L_description.append(row[2])
        
        L_data_images = [L_image, L_id_image, L_description]

        self.entry = ImageAutocompleteCombobox(
            self.ui_manager.frame_sidebar, 
            images=L_data_images, 
            command=lambda id: self.add_edit_manager.show_edit_item(table_name_of_image, id), 
            font=self.font_button, 
            width=180, 
            dropdown_height=300
        )
        self.entry.pack(pady=10, padx=10)
        self.entry.set(f"Edit {table_name_of_image}")
    
    def edit_text_from_cbbx(self, query):
        L_id_author, L_author = [], []
        for row in self.db_manager.cursor.execute(query):
            L_id_author.append(row[0])
            L_author.append(row[1])
        
        L=query.split(" ")
        table_name_of_image = L[L.index("FROM")+1]

        L_data_authors = [L_author, L_id_author]
        self.entry = idStyledAutocompleteCombobox(
            self.ui_manager.frame_sidebar, 
            values=L_data_authors, 
            command=lambda id: self.add_edit_manager.show_edit_item(table_name_of_image, id), 
            font=self.font_button, 
            width=180, 
            dropdown_height=300
        )
        self.entry.pack(pady=10, padx=10)
        self.entry.set(f"Edit {table_name_to_name(table_name_of_image)}")
                   

class AddEditManager:    
    def __init__(self, master, db_manager, ui_manager, button_manager):
        self.master = master
        self.db_manager = db_manager
        self.ui_manager = ui_manager
        self.button_manager = button_manager
        self.frame_home = self.ui_manager.frame_home
        self.frame_sidebar = self.ui_manager.frame_sidebar
        self.frame_main_content = self.ui_manager.frame_main_content
        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font

        self.field_positions, self.field_conditions, self.field_types = self.db_manager.field_positions, self.db_manager.field_conditions, self.db_manager.field_types 
    
    def show_add_item(self, table_name):
        name = table_name_to_name(table_name, title=True)
        self.ui_manager.prepare_show(f"Add {name}")
        button_frame = self.field_showed(table_name, None, edit=False)
        if button_frame is None : 
            button_frame = ctk.CTkFrame(self.frame_main_content)
            button_frame.pack(pady=10)
        ctk.CTkButton(button_frame, text=f"Add {name}", command=lambda : self.add_or_edit_item(table_name), font=self.font_button).pack(side="left", padx=5)
    
    def show_edit_item(self, table_name, id):
        name = table_name_to_name(table_name, title=True)
        self.ui_manager.prepare_show(f"Edit {name}")
        item_data = self.db_manager.cursor.execute(f"SELECT * FROM {table_name} WHERE id_{table_name[:-1]}={id}").fetchone()
        if item_data is None:
            print(f"{name} not found!")
            return
        item_data = list(item_data)
        
        # Create a frame for the top bar with a delete button
        top_bar_frame = ctk.CTkFrame(self.frame_main_content)
        top_bar_frame.pack(fill="x", padx=20, pady=10)
        delete_button = ctk.CTkButton(top_bar_frame, text=f"Delete {name}", fg_color="red", command=lambda: self.delete_and_actualize(table_name, id), font=self.font_button)
        delete_button.pack(side="left", padx=5)   
        
        button_frame = self.field_showed(table_name, item_data, edit=True)

        if button_frame is None : 
            button_frame = ctk.CTkFrame(self.frame_main_content)
            button_frame.pack(pady=10)
        ctk.CTkButton(button_frame, text=f"Update {name}", command=lambda: self.add_or_edit_item(table_name, id=id), font=self.font_button).pack(side="left", padx=5)

    def add_or_edit_item(self, table_name, id=None):
        fields = self.field_positions[table_name].keys()
        fields = list(fields)
        fields = fields[1:]
        
        dict_item={}
        L=[]
        for field in fields:
            if "__" in field:
                id_field = field.split("__")[0]
                field2 = id_field.split("id_")[1]
                table = field2 + "s"
                if self.field_conditions[table][field2]!="(path)":
                    dict_item[field] = self.add_item_entries[field].get_id()
                else : dict_item[field] = self.selected_image_path
            else : 
                if self.field_conditions[table_name][field]!="(path)":
                    dict_item[field] = self.add_item_entries[field].get()
                else : 
                    dict_item[field] = self.selected_image_path
                table=table_name
                field2=field
            try : 
                condition=self.field_conditions[table][field2]
                index_=condition.index("-")
                min=int(condition[1:index_])
                try:
                    max=int(condition[index_+1:-1])
                    if not min <= int(dict_item[field]) <= max:
                        raise ValueError(f"Rating must be between {min} and {max}.")
                except ValueError as e:
                    print(f"Rating must be int: {e}")
                    return
            except: pass
                
        
        if id is not None:
            dict_copy=deepcopy(dict_item)
            for index, value in enumerate(list(dict_item.values())):
                if value is None :
                    if "__" not in list(dict_item.keys())[index]:
                        print(list(dict_item.keys())[index], index, list(dict_item.keys()))
                        print(dict_copy)
                        raise ValueError ("Please fill all fields and select an image.")
                    else :
                        print("pre-del", dict_item)
                        del dict_copy[list(dict_item.keys())[index]]
                        print(index, )
                        print("pre-del", dict_item)
        else: 
            if not all(list(dict_item.values())):
                print(dict_item)
                print("Please fill all fields and select an image.")
                return
        
        try:
            table = Table(self.path, table_name)
            if id is not None:
                print("ok")
                table.update(dict_copy, {f"id_{table_name[:-1]}":id})
            else :
                table.insert(dict_item)
            print(f"{table_name_to_name(table_name)} added successfully!")
            self.show_add_item(table_name)  # Reset the form
        except Exception as e:
            print(f"Error adding image: {e}")    

    def field_showed(self, table_name, fields_data: list, edit: bool):
        form_frame = ctk.CTkFrame(self.frame_main_content)
        form_frame.pack(pady=20, padx=20, fill="x")
        button_frame=None
        field_conditions, field_positions = deepcopy(self.field_conditions), deepcopy(self.field_positions)

        fields = field_positions[table_name].keys()
        fields=list(fields)
        
        self.add_item_entries = {}
        for index, field in enumerate(fields):
            if index!=0 or edit==True:
                foreign_key=False
                if "__" in field:
                    foreign_key = True
                    id_field = field.split("__")[0]
                    field2 = id_field.split("id_")[1]
                    table = field2 + "s"
                    condition = field_conditions[table][field2]
                    label = field2.replace("_", " ")
                    
                    # Récupérer les données dans le cas de l'édition
                    if edit:
                        data = fields_data[index]
                        data2 = self.db_manager.cursor.execute(f"SELECT {field2} FROM {table} WHERE {id_field} = ?", (data,)).fetchone()[0]
                else:
                    table = table_name
                    condition = field_conditions[table][field]
                    label = field.replace("_", " ")
                    
                    if edit:
                        data2 = fields_data[field_positions[table][field]]
                    field2=field
                
                # Display
                if field_conditions[table][field2] != "(path)":
                    label = label.title() + " " + condition
                    # Création de la ligne dans le formulaire
                    row = ctk.CTkFrame(form_frame)
                    row.pack(fill="x", pady=5)
                    ctk.CTkLabel(row, text=label, width=120, font=self.default_font).pack(side="left", padx=5)
                    # Gestion de l'entrée selon si c'est une édition ou un ajout
                    if foreign_key:
                        if not edit:
                            entry = self.button_manager.m_item_combobox(row, table, all_item=False)
                        else : 
                            entry = self.button_manager.m_item_combobox(row, table, all_item=False)
                            entry.set(str(data2))
                    elif edit:
                        if "Id" in label:
                            entry = ctk.CTkLabel(row, text="  " + str(data2), anchor="w", font=self.default_font)
                        else:
                            entry = ctk.CTkEntry(row, font=self.default_font)
                            entry.insert(0, data2)  # Pré-remplir le champ avec les données existantes
                    else:
                        entry = ctk.CTkEntry(row, font=self.default_font)  # Champ vide pour ajout
                    entry.pack(side="left", expand=True, fill="x", padx=5)

                    self.add_item_entries[field] = entry
                    
                else :
                    self.image_preview = ctk.CTkLabel(self.frame_main_content, text="No image selected", width=200, height=200, font=self.font_button)
                    self.image_preview.pack(pady=10)
                    
                    if edit :
                        self.selected_image_path=data2
                        img = Image.open(data2) 
                        ctk_image = resize_image (img, 200, dimension = "height")
                        self.image_preview.configure(image=ctk_image, text="")
                        self.image_preview.image = ctk_image  
                    
                    button_frame = ctk.CTkFrame(self.frame_main_content)
                    button_frame.pack(pady=10)
                    ctk.CTkButton(button_frame, text="Select Image", command=self.button_manager.select_image, font=self.font_button).pack(side="left", padx=5)
        return(button_frame)

    def delete_and_actualize(self, table_name, id):
        self.button_manager.delete_item(table_name, id)
        self.show_edit_item(table_name, id)


class DisplayManager:
    def __init__(self, master, db_manager, ui_manager, button_manager, tk_manager):
        self.master = master
        self.db_manager = db_manager
        self.ui_manager = ui_manager
        self.tk_manager = tk_manager
        self.button_manager = button_manager
        self.frame_home = self.ui_manager.frame_home
        self.frame_sidebar = self.ui_manager.frame_sidebar
        self.frame_main_content = self.ui_manager.frame_main_content
        self.font_title = self.ui_manager.font_title
        self.font_button = self.ui_manager.font_button
        self.fg_color = self.ui_manager.fg_color
        self.default_font = self.ui_manager.default_font

    def show_display_images(self, **kwargs):
        table_name = "images"
        query = """
            SELECT i.id_image, i.id_author__images, i.image, a.author 
            FROM images i
            JOIN authors a ON i.id_author__images = a.id_author
            WHERE ? IS NULL OR ? = 'ALL' OR a.id_author = ?
        """
        params = ("id_author", "id_author", "id_author")
        all_combobox_table_name = ["authors"]
        return self.show_display_item_images(table_name, query, params, all_combobox_table_name, **kwargs)

    def show_display_authors(self, **kwargs):
        table_name = "authors"
        query = """ 
            SELECT a.id_author, a.author, i.image
            FROM authors a
            LEFT JOIN (
                SELECT id_author__images, image, id_image
                FROM images i1
                WHERE rating = (
                    SELECT MAX(rating)
                    FROM images i2
                    WHERE i2.id_author__images = i1.id_author__images
                )
                AND id_image = (
                    SELECT MIN(id_image)
                    FROM images i3
                    WHERE i3.id_author__images = i1.id_author__images
                    AND i3.rating = i1.rating
                )
            ) i ON a.id_author = i.id_author__images
            ORDER BY a.author
        """
        params = ()
        all_combobox_table_name = []
        return self.show_display_item_text(table_name, query, params, all_combobox_table_name, **kwargs)

    def show_display_conventions(self, **kwargs):
        table_name = "conventions"
        query = """ 
            SELECT c.id_convention, c.convention
            FROM conventions c
        """
        params = ()
        all_combobox_table_name = []
        return self.show_display_item_text(table_name, query, params, all_combobox_table_name, **kwargs)

    def show_display_item_images(self, table_name, query, params, all_combobox_table_name, **kwargs):
        self.ui_manager.prepare_show(f"Display {table_name_to_name(table_name)}")
        def update():
            return self.update_display_images(query, params, all_cbbx, scroll_frame, cols_entry, **kwargs)
        top_frame, cols_entry, scroll_frame = self.show_display_item(update)

        all_cbbx = {}
        for table_name_cbbx in all_combobox_table_name:
            ctk.CTkLabel(top_frame, text=f"{table_name_to_name(table_name_cbbx)}:", font=self.default_font).pack(side="left", padx=5)
            all_cbbx[table_name_cbbx] = self.button_manager.m_item_combobox(top_frame, table_name_cbbx, all_item=True)

        update()
        self.master.bind("<Button-1>", lambda event: self.tk_manager.destroy_all_tooltips())

    def show_display_item_text(self, table_name, query, params, all_combobox_table_name, **kwargs):
        self.ui_manager.prepare_show(f"Display {table_name_to_name(table_name)}")
        def update():
            return self.update_display_text(query, params, all_cbbx, scroll_frame, cols_entry, **kwargs)
        top_frame, cols_entry, scroll_frame = self.show_display_item(update)

        all_cbbx = {}
        for table_name_cbbx in all_combobox_table_name:
            ctk.CTkLabel(top_frame, text=f"{table_name_to_name(table_name_cbbx)}:", font=self.default_font).pack(side="left", padx=5)
            all_cbbx[table_name_cbbx] = self.self.button_manager.m_item_combobox(top_frame, table_name_cbbx, all_item=True)

        update()
        self.master.bind("<Button-1>", lambda event: self.tk_manager.destroy_all_tooltips())

    def show_display_item(self, update):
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

    def update_display_images(self, query, params, all_cbbx, scroll_frame, cols_entry, **kwargs):
        self.ui_manager.clear_frame(scroll_frame)  # Utilisez self.clear_frame au lieu de self.clear_frame
        self.tk_manager.destroy_all_tooltips() 

        nb_cols = int(cols_entry.get())

        cbbx_id={}
        for table_name, cbbx in all_cbbx.items():
            cbbx_id["id_"+table_name[:-1]]=cbbx.get_id()
        true_params=[]
        for param in params:
            true_params.append(cbbx_id[param])
        tuple(true_params)

        items = self.db_manager.cursor.execute(query, true_params).fetchall()
        main_grid, extra_images, max_width = self.update_helper(items, nb_cols, scroll_frame)

        def display_row(row_images, fixed_height=None):
            if fixed_height is None:
                fixed_height = 1000
                total_width = sum(Image.open(img[2]).width * (fixed_height / Image.open(img[2]).height) for img in row_images)
                scale = (max_width - nb_cols * 10) / total_width
                fixed_height *= scale

            row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            row.pack(fill="x", padx=0, pady=5)

            for img_data in row_images:
                img = Image.open(img_data[2])
                ratio = fixed_height / img.height
                new_width = int(img.width * ratio)
                resized = img.resize((new_width, int(fixed_height)))
                ctk_img = ctk.CTkImage(light_image=resized, size=(new_width, int(fixed_height)))
                label = ctk.CTkLabel(row, image=ctk_img, text="", font=self.default_font)
                label.pack(side="left", padx=5)
                
            if kwargs.get("mouse_over", True): self.tk_manager.m_mouse_over(img_data[3], img_data[0], label, "images", self.tk_manager.show_toolkit, self.tk_manager.hide_toolkit, **kwargs)
            return int(fixed_height)

        row_height = None
        for row in main_grid:
            row_height = display_row(row)

        if extra_images:
            display_row(extra_images, fixed_height=row_height)    

    def update_display_text(self, query, params, all_cbbx, scroll_frame, cols_entry, **kwargs):
        self.ui_manager.clear_frame(scroll_frame)  # Utilisez self.clear_frame au lieu de self.clear_frame
        self.tk_manager.destroy_all_tooltips()

        nb_cols = int(cols_entry.get()) #obtenir l'image la mieux notée (id la plus faible pour note equivalente)

        cbbx_id={}
        for table_name, cbbx in all_cbbx.items():
            cbbx_id["id_"+table_name[:-1]]=cbbx.get_id()
        
        true_params=[]
        for param in params:
            true_params.append(cbbx_id[param])
        tuple(true_params)

        # Fetch images based on selected author ID (if any)
        items = self.db_manager.cursor.execute(query, true_params).fetchall()

        main_grid, extra_items, max_width = self.update_helper(items, nb_cols, scroll_frame)

        for index_col in range (nb_cols) : 
            globals()[f"frame_{index_col}"]=ctk.CTkFrame(scroll_frame, width=(max_width - nb_cols * 10)/nb_cols)
            globals()[f"frame_{index_col}"].pack(side="left", fill="y", expand=True, padx=5, pady=0)
            globals()[f"frame_{index_col}"].pack_propagate(False)  

        def display_row(authors):
            for index_col, author_data in enumerate(authors):
                row = ctk.CTkFrame(globals()[f"frame_{index_col}"], fg_color="transparent")
                row.pack(fill="x", padx=0, pady=5)
                label = ctk.CTkLabel(row, text=author_data[1], font=self.default_font)
                label.pack(side="left", padx=5)

                if kwargs.get("mouse_over", True): self.tk_manager.m_mouse_over(author_data[2], author_data[0], label, "authors", self.tk_manager.show_toolkit, self.tk_manager.hide_toolkit)

        for row in main_grid:
            display_row(row)

        if extra_items:
            display_row(extra_items)

    def update_helper(self, result_from_query, nb_cols, scroll_frame):        
        nb_rows, remainder = divmod(len(result_from_query), nb_cols)
        main_grid = [result_from_query[i:i+nb_cols] for i in range(0, nb_cols*nb_rows, nb_cols)]
        extra_items = result_from_query[nb_cols*nb_rows:]

        self.frame_main_content.update_idletasks()
        max_width = scroll_frame.winfo_width()
        return (main_grid, extra_items, max_width)
 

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

    def show_toolkit(self, event, id_author__images):
        self.destroy_all_tooltips()  # Ensure all existing tooltips are destroyed
        x, y = event.x_root, event.y_root
        tooltip = ctk.CTkToplevel(self.master) # utilisée pour des éléments d'interface utilisateur qui doivent apparaître au-dessus de la fenêtre principale
        tooltip.wm_overrideredirect(True) # Il doit apparaître sans décoration (pas de bordure ni de titre), positionné précisément là où nous le voulons
        tooltip.wm_geometry(f"+{x+10}+{y+10}")
        tooltip.configure(fg_color="#333333")  # Dark background
        tooltip.attributes("-alpha", 0.0)  # Start fully transparent
        
        if not is_path(id_author__images, self.ui_manager.valid_extensions) :
            label = ctk.CTkLabel(tooltip, text=str(id_author__images), text_color="#FFFFFF", 
                                font=self.ui_manager.default_font, corner_radius=8)
            label.pack(padx=10, pady=5)
        else : 
            image = Image.open(id_author__images)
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


class UIManager:
    def __init__(self, master, db_manager):
        self.master = master
        self.db_manager = db_manager
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")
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
            
    def clear_all(self):
        self.clear_frame(self.frame_sidebar)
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
        db_path = 'test.db' if test else 'images.db'

        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.path=db_path
        initialization = DB_initialization(self.path)
        initialization.create_tables()

        if test :   
            table = Table ('test.db', "images")
            if not table.value_exists() : initialization.create_values()
        self.field_positions, self.field_conditions, self.field_types = initialization.get_column_positions()


if __name__ == "__main__":
    root = ctk.CTk()
    app = Main(root, test=True)
    app.run()