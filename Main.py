# parent_color = scroll_frame.cget("fg_color") 
import customtkinter as ctk
import tkinter as tk
from tkinter import font as tkFont
import sqlite3
from PIL import Image
import io
from tkinter import filedialog
import numpy as np

import sys
import os
current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)
utils_directory = os.path.join(current_directory, "Utils")
sys.path.insert(1, utils_directory)
sys.path.insert(1, current_directory)

from DB_utils import Table, DB
from AutocompleteCombobox import StyledAutocompleteCombobox, ImageAutocompleteCombobox
from DB_initialization import DB_initialization

class ImageManagerApp:
    def __init__(self, master, test=False):
        print("")
        self.master = master
        self.master.title("Image Manager")
        
        initial_geometry = "1000x600"
        self.master.geometry(initial_geometry)
        
        self.master.attributes('-fullscreen', True)
        self.master.bind("<Escape>", lambda event: self.exit_fullscreen(initial_geometry))

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")
        self.font_title = ("Helvetica", 34)
        self.font_button = ("Helvetica", 20)
        self.fg_color = ctk.ThemeManager.theme["CTk"]["fg_color"]
        self.default_font = ("Helvetica", 16)   

        if test == False:
            path='images.db'
        else : 
            path='test.db'
        self.conn = sqlite3.connect(path)
        self.cursor = self.conn.cursor()
        initialization = DB_initialization(path)
        initialization.create_tables()
        if test :   
            table = Table ('test.db', "images")
            if not table.value_exists() : initialization.create_values()
        
        self.field_positions, self.field_conditions, self.field_types = initialization.get_column_positions()
        
        self.tooltip = None
        self.tooltip_task = None
        self.active_tooltips = [] 
        
        self.create_main_layout()

    def create_label(self, parent, **kwargs):
        return self.MyLabel(parent, **kwargs)

    def create_button(self, parent, **kwargs):
        return self.MyButton(parent, **kwargs)
    
    def exit_fullscreen(self, geometry):
        self.master.attributes("-fullscreen", False)
        self.master.geometry(geometry)

    def create_main_layout(self):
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

        self.show_home()

    def create_sidebar_buttons(self):
        button = ctk.CTkButton(self.frame_home, text="Home", command=self.show_home, width=180, anchor='center', font=self.font_button)
        button.pack(pady=10, padx=10, expand=True, fill='y')
    
        buttons = [
            ("Add Image", self.show_add_image),
            ("Display Images", self.show_display_images_mouse_over_and_click)
        ]

        for text, command in buttons:
            button = ctk.CTkButton(self.frame_sidebar, text=text, command=command, width=180, height=30, font=self.font_button)
            button.pack(pady=5, padx=10)   
                 
        images = []
        for row in self.cursor.execute("SELECT id_image, image FROM images"):
            img = Image.open(io.BytesIO(row[1])) 
            img = self.resize_image(img, 50, dimension="height")  
            images.append({"image": img, "text": str(row[0])})

        self.entry = ImageAutocompleteCombobox(self.frame_sidebar, images=images, command=self.show_edit_image, font=self.font_button, width=158, dropdown_height=300)
        self.entry.pack(pady=10, padx=10)     
        self.entry.set("Edit Image")   
        
        self.scaling_optionemenu = StyledAutocompleteCombobox (self.frame_sidebar, font=self.font_button, values=["80%", "100%", "120%"], command=self.change_scaling_event, width=158)
        self.scaling_optionemenu.pack(side="bottom", pady=10)
        self.scaling_optionemenu.set("Scaling")
        
        self.appearance_mode_optionemenu = StyledAutocompleteCombobox (self.frame_sidebar, values=["Light", "Dark"], font=self.font_button, command=self.change_appearance_mode_event, width=158, dropdown_height=70)
        self.appearance_mode_optionemenu.pack(side="bottom", pady=10)  
        self.appearance_mode_optionemenu.set("Appearance")  
        
    def change_scaling_event(self, new_scaling: str):
        new_scaling_float = int(new_scaling.replace("%", "")) / 100
        ctk.set_widget_scaling(new_scaling_float)
        
    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)
        
    def title(self, text):
        ctk.CTkLabel(self.frame_title, text=text, font=self.font_title).pack(pady=10)
        
    def prepare_show(self, text):
        self.clear_right()
        self.title(text)
        
    def show_home(self):
        self.clear_all()
        self.prepare_show("Home")
        
        self.create_sidebar_buttons()
        welcome_label = ctk.CTkLabel(self.frame_main_content, text="Welcome to Image Manager", font=self.font_title)
        welcome_label.pack(expand=True, fill="y")

    def resize_image(self, img, length_goal, dimension="height"):
        dim_map = {
            "height": (int(img.width * (length_goal / img.height)), length_goal),
            "width": (length_goal, int(img.height * (length_goal / img.width)))
        }
        new_size = dim_map.get(dimension, (img.width, img.height))
        resized = img.resize(new_size)
        return ctk.CTkImage(light_image=resized, size=new_size)

    def show_add_image(self):
        self.prepare_show("Add Image")
        self.property_add("images", image=True)
    
    def show_edit_image(self, id_image):
        self.prepare_show("Edit Image")
        image_data = self.cursor.execute(f"SELECT * FROM images WHERE id_image={id_image}").fetchone()
        if image_data is None:
            print("Image not found!")
            return
        image_data = list(image_data)
        
        # Create a frame for the top bar with a delete button
        top_bar_frame = ctk.CTkFrame(self.frame_main_content)
        top_bar_frame.pack(fill="x", padx=20, pady=10)
        delete_button = ctk.CTkButton(top_bar_frame, text="Supprimer l'image", fg_color="red", command=lambda: self.delete_image(id_image), font=self.font_button)
        delete_button.pack(side="left", padx=5)   

        self.property_edit("images", image_data, image=True)
        
        button_frame = ctk.CTkFrame(self.frame_main_content)
        button_frame.pack(pady=10)

        ctk.CTkButton(button_frame, text="Select Image", command=self.select_image, font=self.font_button).pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="Update Image", command=lambda: self.update_image(id_image), font=self.font_button).pack(side="left", padx=5)

    def property_edit(self, table_name, fields_data, **kwargs):
        self.field_showed(table_name, fields_data, edit=True, **kwargs)

    def property_add(self, table_name, **kwargs):
        self.field_showed(table_name, None, edit=False, **kwargs)
        button_frame = ctk.CTkFrame(self.frame_main_content)
        button_frame.pack(pady=10)
        if kwargs.get("image", None) is not None : ctk.CTkButton(button_frame, text="Select Image", command=self.select_image, font=self.font_button).pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="Add Image", command=self.add_image, font=self.font_button).pack(side="left", padx=5)

    def field_showed(self, table_name, fields_data: list, edit=True, **kwargs):
        form_frame = ctk.CTkFrame(self.frame_main_content)
        form_frame.pack(pady=20, padx=20, fill="x")
        fields = self.field_positions[table_name].keys()
        fields=list(fields)
        
        field_conditions, field_positions, field_types = self.field_conditions, self.field_positions, self.field_types
        # Suppression des conditions de champs à supprimer
        delete = kwargs.get("delete", None)
        if delete is not None : 
            for i in delete:  # delete de la forme [[],[]]
                table, field = i[0], i[1]
                del field_conditions[table][field]
                del field_positions[table][field]
                del field_types[table][field]

        for index, field in enumerate(fields):
            if "__" in field:
                id_field = field.split("__")[0]
                field2 = id_field.split("id_")[1]
                table = field2 + "s"
                condition = field_conditions[table][field2]
                label = field2.replace("_", " ")
                
                # Récupérer les données dans le cas de l'édition
                if edit:
                    data = fields_data[index]
                    data2 = self.cursor.execute(f"SELECT {field2} FROM {table} WHERE {id_field} = ?", (data,)).fetchone()[0]
            else:
                table = table_name
                condition = field_conditions[table][field]
                label = field.replace("_", " ")
                
                if edit:
                    data2 = fields_data[field_positions[table][field]]
                field2=field
            
            if field_types[table][field2]!="BLOB":
                label = label.title() + " " + condition
                # Création de la ligne dans le formulaire
                row = ctk.CTkFrame(form_frame)
                row.pack(fill="x", pady=5)
                ctk.CTkLabel(row, text=label, width=120, font=self.default_font).pack(side="left", padx=5)
                # Gestion de l'entrée selon si c'est une édition ou un ajout
                if edit:
                    if "Id" in label:
                        entry = ctk.CTkLabel(row, text="  " + str(data2), anchor="w", font=self.default_font)
                    else:
                        entry = ctk.CTkEntry(row, font=self.default_font)
                        entry.insert(0, data2)  # Pré-remplir le champ avec les données existantes
                else:
                    entry = ctk.CTkEntry(row, font=self.default_font)  # Champ vide pour ajout

                entry.pack(side="left", expand=True, fill="x", padx=5)
                
            else :
                self.image_preview = ctk.CTkLabel(self.frame_main_content, text="No image selected", width=200, height=200, font=self.font_button)
                self.image_preview.pack(pady=10)
                
                if edit :
                    image_bytes = data2
                    img = Image.open(io.BytesIO(image_bytes)) 
                    ctk_image = self.resize_image (img, 200, dimension = "height")
                    self.image_preview.configure(image=ctk_image, text="")
                    self.image_preview.image = ctk_image  


        

    def delete_image(self, id_image):
        # Delete the image from the database
        self.cursor.execute("DELETE FROM images WHERE id_image=?", (id_image,))
        self.conn.commit()
        
        # Clear the frame and provide feedback
        self.clear_frame(self.frame_main_content)
        ctk.CTkLabel(self.frame_main_content, text="Image supprimée avec succès.", font=("Helvetica", 20)).pack(pady=20)

        # Optionally, you can refresh the image list or return to a different view
        self.show_display_images()

    def update_image(self,id_image):
        query = f"DELETE FROM images WHERE id_image={id_image}"
        self.execute_query(query
                           )
        self.add_image
        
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

    def show_display_images(self, mouse_over=False, click_callback=None):
        self.prepare_show("Display Image")

        # Create a frame to hold the column selection entry and button
        top_frame = ctk.CTkFrame(self.frame_main_content)
        top_frame.pack(fill="x", padx=10, pady=10)

        def update_display():
            self.clear_frame(scroll_frame)
            
            # Ensure all existing tooltips are destroyed
            self.destroy_all_tooltips()

            cols = int(cols_entry.get())  # Get the number of columns from the entry
            id_author__images = get_selected_author_id()
            if id_author__images != 0:
                images = self.cursor.execute("SELECT id_image, id_author__images, image FROM images WHERE id_author__images = ?", (id_author__images,)).fetchall()
            else:
                images = self.cursor.execute("SELECT id_image, id_author__images, image FROM images").fetchall()
            rows, remainder = divmod(len(images), cols)
            main_grid = [images[i:i+cols] for i in range(0, cols*rows, cols)]
            extra_images = images[cols*rows:]

            self.frame_main_content.update_idletasks()
            max_width = scroll_frame.winfo_width()

            def mouse_over(id_author__images, img_id, label):
                label.bind("<Enter>", lambda event, a=id_author__images: self.show_author(event, a))
                label.bind("<Leave>", self.hide_author)

                # If a click callback is provided, bind the click event
                if click_callback:
                    label.bind("<Button-1>", lambda event, id_image=img_id: click_callback(id_image))
                    
            def display_row(row_images, fixed_height=None):
                if fixed_height is None:
                    fixed_height = 1000
                    total_width = 0
                    processed_images = []

                    for img_data in row_images:
                        img = Image.open(io.BytesIO(img_data[2]))
                        ratio = fixed_height / img.height
                        new_width = int(img.width * ratio)
                        total_width += new_width
                        processed_images.append((img, img_data[1], img_data[0], new_width))  # Store image, id_author__images, id_image, and width

                    scale = (max_width - cols * padx * 2) / total_width
                    fixed_height *= scale

                    row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
                    row.pack(fill="x", padx=0, pady=5)

                    for img, id_author__images, img_id, width in processed_images:
                        scaled_width = int(width * scale)
                        scaled_height = int(fixed_height)
                        resized = img.resize((scaled_width, scaled_height))
                        ctk_img = ctk.CTkImage(light_image=resized, size=(scaled_width, scaled_height))
                        label = ctk.CTkLabel(row, image=ctk_img, text="", font=self.default_font)
                        label.pack(side="left", padx=padx)

                        mouse_over(id_author__images, img_id, label)

                    return int(fixed_height)
                
                else:
                    row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
                    row.pack(fill="x", padx=0, pady=5)
                    for img_data in row_images:
                        img = Image.open(io.BytesIO(img_data[2]))
                        ratio = fixed_height / img.height
                        new_width = int(img.width * ratio)
                        resized = img.resize((new_width, fixed_height))
                        ctk_img = ctk.CTkImage(light_image=resized, size=(new_width, fixed_height))
                        label = ctk.CTkLabel(row, image=ctk_img, text="", font=self.default_font)
                        label.pack(side="left", padx=padx)
                        img_id, id_author__images = img_data[0], img_data[1]
                        
                        mouse_over(id_author__images, img_id, label)

            padx = 5
            row_height = None
            for row in main_grid:
                row_height = display_row(row)

            if extra_images:
                display_row(extra_images, fixed_height=row_height)

        # Button to trigger the update - now on the very left
        update_button = ctk.CTkButton(top_frame, text="Update", command=update_display, font=self.font_button)
        update_button.pack(side="left", padx=(0, 5))

        ctk.CTkLabel(top_frame, text="Nb column:", font=self.default_font).pack(side="left", padx=5)
        cols_entry = ctk.CTkEntry(top_frame, width=50, font=self.default_font)
        cols_entry.pack(side="left", padx=5)

        ctk.CTkLabel(top_frame, text="Author", font=self.default_font).pack(side="left", padx=5)
        author_data = self.cursor.execute("SELECT id_author, author FROM authors").fetchall()
        self.author_dict = {str(id): name for id, name in author_data}
        author_names = list(self.author_dict.values())
        author_names = [""]+author_names
        self.author_dict[0]=""

        self.auth_entry = ctk.CTkOptionMenu(top_frame, width=150, dynamic_resizing=False, values=author_names)
        self.auth_entry.pack(side="left", padx=5)

        # Définition d'une fonction pour obtenir l'ID de l'auteur sélectionné
        def get_selected_author_id():
            selected_name = self.auth_entry.get()
            for id, name in self.author_dict.items():
                if name == selected_name:
                    return id
            return None

        # Create a scrollable frame to hold the images
        scroll_frame = ctk.CTkScrollableFrame(self.frame_main_content)
        scroll_frame.pack(fill="both", expand=True)

        # Trigger the initial display with default column value
        cols_entry.insert(0, "4")  # Set default number of columns to 4
        update_display()

        # Bind the destroy_all_tooltips method to clicks on the main window
        self.master.bind("<Button-1>", lambda event: self.destroy_all_tooltips())

    def show_display_images_mouse_over(self):
        self.show_display_images(mouse_over=True, click_callback=None)
        
    def show_display_images_mouse_over_and_click(self):
        self.show_display_images(mouse_over=True, click_callback=self.show_edit_image)

    def show_author(self, event, id_author__images):
        self.destroy_all_tooltips()  # Ensure all existing tooltips are destroyed
        x, y = event.x_root, event.y_root
        tooltip = ctk.CTkToplevel(self.master) # utilisée pour des éléments d'interface utilisateur qui doivent apparaître au-dessus de la fenêtre principale
        tooltip.wm_overrideredirect(True) # Il doit apparaître sans décoration (pas de bordure ni de titre), positionné précisément là où nous le voulons
        tooltip.wm_geometry(f"+{x+10}+{y+10}")
        tooltip.configure(fg_color="#333333")  # Dark background
        tooltip.attributes("-alpha", 0.0)  # Start fully transparent
        
        label = ctk.CTkLabel(tooltip, text=str(id_author__images), text_color="#FFFFFF", 
                             font=self.default_font, corner_radius=8)
        label.pack(padx=10, pady=5)
        
        self.active_tooltips.append(tooltip)
        self.fade_in_tooltip(tooltip)

    def fade_in_tooltip(self, tooltip, alpha=0.0):
        if tooltip in self.active_tooltips:
            alpha += 0.1
            tooltip.attributes("-alpha", alpha)
            if alpha < 1.0:
                self.master.after(20, lambda: self.fade_in_tooltip(tooltip, alpha))

    def hide_author(self, event):
        self.destroy_all_tooltips()

    def destroy_all_tooltips(self, event=None):
        for tooltip in self.active_tooltips:
            tooltip.destroy()
        self.active_tooltips.clear()

    def clear_frame(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()
            
    def select_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp *.webp")])
        if file_path:
            self.selected_image_path = file_path
            image = Image.open(file_path)
            ctk_image = self.resize_image(image, 200, dimension = "height")
            self.image_preview.configure(image=ctk_image, text="")
            self.image_preview.image = ctk_image

    def add_image(self):
        id_author__images = self.add_image_entries['id_author__images'].get()
        rating = self.add_image_entries['rating'].get()
        classification = self.add_image_entries['classification'].get()

        if not all([id_author__images, rating, classification, getattr(self, 'selected_image_path', None)]):
            print("Please fill all fields and select an image.")
            return

        try:
            # Validate rating
            try:
                rating = int(rating)
                if not 1 <= rating <= 5:
                    raise ValueError("Rating must be between 1 and 5.")
            except ValueError as e:
                print(f"Invalid rating: {e}")
                return

            with open(self.selected_image_path, 'rb') as file:
                image_data = file.read()

            self.cursor.execute('''
                INSERT INTO images (id_author__images, image, rating, classification)
                VALUES (?, ?, ?, ?)
            ''', (id_author__images, image_data, rating, classification))
            self.conn.commit()
            print("Image added successfully!")
            self.show_add_image()  # Reset the form
        except Exception as e:
            print(f"Error adding image: {e}")

if __name__ == "__main__":
    root = ctk.CTk()
    app = ImageManagerApp(root, test=True)
    root.mainloop()