# parent_color = scroll_frame.cget("fg_color") 
import customtkinter as ctk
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
        self.master = master
        self.master.title("Image Manager")
        
        # Initial window size
        initial_geometry = "1000x600"
        self.master.geometry(initial_geometry)
        
        # Configure the window to start in fullscreen
        self.master.attributes('-fullscreen', True)
        
        # Bind the escape key to exit fullscreen mode and return to initial size
        self.master.bind("<Escape>", lambda event: self.exit_fullscreen(initial_geometry))

        # Set the color theme
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("green")

        # Set up database connection
        if test == False:
            self.conn = sqlite3.connect('images.db')
        else : 
            self.conn = sqlite3.connect('test.db')
        self.cursor = self.conn.cursor()
        initialization = DB_initialization(self.conn, self.cursor)
        initialization.create_table()
        if test : initialization.create_value()
        
        
        # Initialize tooltip attribute
        self.tooltip = None
        self.tooltip_task = None
        self.active_tooltips = [] 
        
        self.font_title = ("Helvetica", 34)
        self.font_button = ("Helvetica", 20)
        
        self.fg_color = ctk.ThemeManager.theme["CTk"]["fg_color"]
        
        # Create main layout
        self.create_main_layout()

    def exit_fullscreen(self, geometry):
        # Exit fullscreen mode and return to initial geometry
        self.master.attributes("-fullscreen", False)
        self.master.geometry(geometry)

    def create_main_layout(self):
        # Création du conteneur gauche avec la même couleur que master
        self.frame_left_container = ctk.CTkFrame(self.master, width=200, corner_radius=0, fg_color="transparent")
        self.frame_left_container.pack(side="left", fill="y", padx=0, pady=0)
        
        # Création du frame home en haut à gauche avec une hauteur définie
        self.frame_home = ctk.CTkFrame(self.frame_left_container, height=60)
        self.frame_home.pack(side="top", fill="x", padx=0, pady=0)

        # Création de la sidebar sous le home
        self.frame_sidebar = ctk.CTkFrame(self.frame_left_container)
        self.frame_sidebar.pack(side="top", fill="both", expand=True, padx=0, pady=5)
        
        # Création du contenu principal à droite avec une hauteur définie
        self.frame_title = ctk.CTkFrame(self.master, height=60)
        self.frame_title.pack(side="top", fill="x", padx=5, pady=0)
        
        self.frame_title.pack_propagate(False)  
        self.frame_home.pack_propagate(False)  
        
        # Création du contenu principal à droite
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
        for row in self.cursor.execute("SELECT id, link FROM images"):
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

    def show_add_image(self):
        self.prepare_show("Add Image")
                
        form_frame = ctk.CTkFrame(self.frame_main_content)
        form_frame.pack(pady=20, padx=20, fill="x")

        fields = [("Author", "author"), ("Rating (1-5)", "rating"), ("Classification", "classification")]
        self.add_image_entries = {}

        for label, key in fields:
            row = ctk.CTkFrame(form_frame)
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=label, width=120).pack(side="left", padx=5)
            self.add_image_entries[key] = ctk.CTkEntry(row)
            self.add_image_entries[key].pack(side="left", expand=True, fill="x", padx=5)

        self.image_preview = ctk.CTkLabel(self.frame_main_content, text="No image selected", width=300, height=300)
        self.image_preview.pack(pady=10)

        button_frame = ctk.CTkFrame(self.frame_main_content)
        button_frame.pack(pady=10)

        ctk.CTkButton(button_frame, text="Select Image", command=self.select_image).pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="Add Image", command=self.add_image).pack(side="left", padx=5)
        
    def resize_image(self, img, length_goal, dimension="height"):
        if dimension == "height":
            ratio = length_goal / img.height
            new_size = (int(img.width * ratio), length_goal)
        else:  # dimension == "width"
            ratio = length_goal / img.width
            new_size = (length_goal, int(img.height * ratio))
        resized = img.resize(new_size)
        return ctk.CTkImage(light_image=resized, size=new_size)

    def show_edit_image(self, id):
        self.prepare_show("Edit Image")

        # Retrieve the existing image data based on the image_id
        image_data = self.cursor.execute(f"SELECT * FROM images WHERE id={id}").fetchone()
        
        if image_data is None:
            print("Image not found!")
            return

        image_data = list(image_data)
        
        # Create a frame for the top bar with a delete button
        top_bar_frame = ctk.CTkFrame(self.frame_main_content)
        top_bar_frame.pack(fill="x", padx=20, pady=10)

        # Delete button
        delete_button = ctk.CTkButton(top_bar_frame, text="Supprimer l'image", fg_color="red", command=lambda: self.delete_image(id))
        delete_button.pack(side="left", padx=5)

        # Main form frame
        form_frame = ctk.CTkFrame(self.frame_main_content)
        form_frame.pack(pady=20, padx=20, fill="x")

        fields = [("Author", "author"), ("Rating (1-5)", "rating"), ("Classification", "classification")]
        self.edit_image_entries = {}
        
        image_bytes = image_data.pop(2)
        image_data.pop(0)
        for ((label, key), index) in zip (fields, range(3)):
            row = ctk.CTkFrame(form_frame)
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=label, width=120).pack(side="left", padx=5)
            entry = ctk.CTkEntry(row)
            entry.pack(side="left", expand=True, fill="x", padx=5)
            
            # Pre-fill the entry with existing data
            entry.insert(0, image_data[index])
            self.edit_image_entries[key] = entry

        img = Image.open(io.BytesIO(image_bytes)) 
        ctk_image = self.resize_image (img, 200, dimension = "height")
        self.image_preview = ctk.CTkLabel(self.frame_main_content, text="No image selected")
        self.image_preview.pack(pady=10)
        self.image_preview.configure(image=ctk_image, text="")
        self.image_preview.image = ctk_image            

        button_frame = ctk.CTkFrame(self.frame_main_content)
        button_frame.pack(pady=10)

        ctk.CTkButton(button_frame, text="Select Image", command=self.select_image).pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="Update Image", command=lambda: self.update_image(id)).pack(side="left", padx=5)

    def delete_image(self, id):
        # Delete the image from the database
        self.cursor.execute("DELETE FROM images WHERE id=?", (id,))
        self.conn.commit()
        
        # Clear the frame and provide feedback
        self.clear_frame(self.frame_main_content)
        ctk.CTkLabel(self.frame_main_content, text="Image supprimée avec succès.", font=("Helvetica", 20)).pack(pady=20)

        # Optionally, you can refresh the image list or return to a different view
        self.show_display_images()

    def update_image(self,id):
        query = f"DELETE FROM images WHERE id={id}"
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

    def show_display_images(self):
        self.prepare_show("Display Image")

        # Create a frame to hold the column selection entry and button
        top_frame = ctk.CTkFrame(self.frame_main_content)
        top_frame.pack(fill="x", padx=10, pady=10)

        def update_display():
            # Clear previous images in the scroll frame
            self.clear_frame(scroll_frame)
            
            cols = int(cols_entry.get())  # Get the number of columns from the entry
            author = auth_entry.get()
            if author != "" :
                images = self.cursor.execute("SELECT * FROM images WHERE author = ?", (author,)).fetchall()
            else : 
                images = self.cursor.execute("SELECT * FROM images").fetchall()
            rows, remainder = divmod(len(images), cols)
            main_grid = [images[i:i+cols] for i in range(0, cols*rows, cols)]
            extra_images = images[cols*rows:]

            self.frame_main_content.update_idletasks()
            max_width = scroll_frame.winfo_width()

            def display_row(row_images, fixed_height=None):
                if fixed_height is None:
                    fixed_height = 1000
                    ratios = []
                    total_width = 0
                    processed_images = []

                    for img_data in row_images:
                        img = Image.open(io.BytesIO(img_data[2])) 
                        ratio = fixed_height / img.height
                        new_width = int(img.width * ratio)
                        total_width += new_width
                        ratios.append(ratio)
                        processed_images.append(img)

                    scale = (max_width - cols * padx * 2) / total_width
                    ratios = np.array(ratios) * scale
                    fixed_height *= scale

                    row = ctk.CTkFrame(scroll_frame)
                    row.pack(fill="x", padx=0, pady=5)

                    for img, ratio in zip(processed_images, ratios):
                        width = int(img.width * ratio)
                        height = int(fixed_height)
                        resized = img.resize((width, height))
                        ctk_img = ctk.CTkImage(light_image=resized, size=(width, height))
                        ctk.CTkLabel(row, image=ctk_img, text="").pack(side="left", padx=padx)

                    return int(fixed_height)
                else:
                    row = ctk.CTkFrame(scroll_frame)
                    row.pack(fill="x", padx=0, pady=5)
                    for img_data in row_images:
                        img = Image.open(io.BytesIO(img_data[2]))
                        ratio = fixed_height / img.height
                        width = int(img.width * ratio)
                        resized = img.resize((width, fixed_height))
                        ctk_img = ctk.CTkImage(light_image=resized, size=(width, fixed_height))
                        ctk.CTkLabel(row, image=ctk_img, text="").pack(side="left", padx=padx)

            padx = 5
            row_height = None
            for row in main_grid:
                row_height = display_row(row)

            if extra_images:
                display_row(extra_images, fixed_height=row_height)

        # Button to trigger the update - now on the very left
        update_button = ctk.CTkButton(top_frame, text="Update", command=update_display)
        update_button.pack(side="left", padx=(0, 5))  # Add right padding to separate from other elements

        ctk.CTkLabel(top_frame, text="Nb column:").pack(side="left", padx=5)
        cols_entry = ctk.CTkEntry(top_frame, width=50)
        cols_entry.pack(side="left", padx=5)

        ctk.CTkLabel(top_frame, text="Author").pack(side="left", padx=5)
        auth_entry = ctk.CTkEntry(top_frame, width=50)
        
        auth_entry = ctk.CTkOptionMenu(top_frame, width=50, dynamic_resizing=False, values=["", "aaaaaaaaaaaaaaaaaaaa", "b", "c"])
        auth_entry.pack(side="left", padx=5)

        # Create a scrollable frame to hold the images
        scroll_frame = ctk.CTkScrollableFrame(self.frame_main_content)
        scroll_frame.pack(fill="both", expand=True)

        # Trigger the initial display with default column value
        cols_entry.insert(0, "4")  # Set default number of columns to 4
        update_display()

    def show_display_images_mouse_over(self):
        self.prepare_show("Display Image")

        # Create a frame to hold the column selection entry and button
        top_frame = ctk.CTkFrame(self.frame_main_content)
        top_frame.pack(fill="x", padx=10, pady=10)

        def update_display():
            # Clear previous images in the scroll frame
            self.clear_frame(scroll_frame)
            
            # Ensure all existing tooltips are destroyed
            self.destroy_all_tooltips()
            
            cols = int(cols_entry.get())  # Get the number of columns from the entry
            author = auth_entry.get()
            if author != "":
                images = self.cursor.execute("SELECT * FROM images WHERE author = ?", (author,)).fetchall()
            else:
                images = self.cursor.execute("SELECT * FROM images").fetchall()
            rows, remainder = divmod(len(images), cols)
            main_grid = [images[i:i+cols] for i in range(0, cols*rows, cols)]
            extra_images = images[cols*rows:]

            self.frame_main_content.update_idletasks()
            max_width = scroll_frame.winfo_width()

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
                        processed_images.append((img, img_data[1], new_width))  # Store image, author, and width

                    scale = (max_width - cols * padx * 2) / total_width
                    fixed_height *= scale

                    row = ctk.CTkFrame(scroll_frame, fg_color=self.top_fg_color)
                    row.pack(fill="x", padx=0, pady=5)

                    for img, author, width in processed_images:
                        scaled_width = int(width * scale)
                        scaled_height = int(fixed_height)
                        resized = img.resize((scaled_width, scaled_height))
                        ctk_img = ctk.CTkImage(light_image=resized, size=(scaled_width, scaled_height))
                        label = ctk.CTkLabel(row, image=ctk_img, text="")
                        label.pack(side="left", padx=padx)
                        
                        # Add mouse over event with correct author
                        label.bind("<Enter>", lambda event, a=author: self.show_author(event, a))
                        label.bind("<Leave>", self.hide_author)

                    return int(fixed_height)
                else:
                    row = ctk.CTkFrame(scroll_frame, fg_color=self.top_fg_color)
                    row.pack(fill="x", padx=0, pady=5)
                    for img_data in row_images:
                        img = Image.open(io.BytesIO(img_data[2]))
                        ratio = fixed_height / img.height
                        width = int(img.width * ratio)
                        resized = img.resize((width, fixed_height))
                        ctk_img = ctk.CTkImage(light_image=resized, size=(width, fixed_height))
                        label = ctk.CTkLabel(row, image=ctk_img, text="")
                        label.pack(side="left", padx=padx)
                        
                        # Add mouse over event with correct author
                        label.bind("<Enter>", lambda event, a=img_data[1]: self.show_author(event, a))
                        label.bind("<Leave>", self.hide_author)

            padx = 5
            row_height = None
            for row in main_grid:
                row_height = display_row(row)

            if extra_images:
                display_row(extra_images, fixed_height=row_height)
                
        # Button to trigger the update - now on the very left
        update_button = ctk.CTkButton(top_frame, text="Update", command=update_display)
        update_button.pack(side="left", padx=(0, 5))  # Add right padding to separate from other elements

        ctk.CTkLabel(top_frame, text="Nb column:").pack(side="left", padx=5)
        cols_entry = ctk.CTkEntry(top_frame, width=50)
        cols_entry.pack(side="left", padx=5)

        ctk.CTkLabel(top_frame, text="Author").pack(side="left", padx=5)
        auth_entry = ctk.CTkOptionMenu(top_frame, width=50, dynamic_resizing=False, values=["", "aaaaaaaaaaaaaaaaaaaa", "b", "c"])
        auth_entry.pack(side="left", padx=5)

        # Create a scrollable frame to hold the images
        scroll_frame = ctk.CTkScrollableFrame(self.frame_main_content)
        scroll_frame.pack(fill="both", expand=True)

        # Trigger the initial display with default column value
        cols_entry.insert(0, "4")  # Set default number of columns to 4
        update_display()

        # Bind the destroy_all_tooltips method to clicks on the main window
        self.master.bind("<Button-1>", lambda event: self.destroy_all_tooltips())

    def show_display_images_mouse_over_and_click(self):
        self.prepare_show("Display Image")

        # Create a frame to hold the column selection entry and button
        top_frame = ctk.CTkFrame(self.frame_main_content)
        top_frame.pack(fill="x", padx=10, pady=10)

        def update_display():
            # Clear previous images in the scroll frame
            self.clear_frame(scroll_frame)
            
            # Ensure all existing tooltips are destroyed
            self.destroy_all_tooltips()
            
            cols = int(cols_entry.get())  # Get the number of columns from the entry
            author = auth_entry.get()
            if author != "":
                images = self.cursor.execute("SELECT * FROM images WHERE author = ?", (author,)).fetchall()
            else:
                images = self.cursor.execute("SELECT * FROM images").fetchall()
            rows, remainder = divmod(len(images), cols)
            main_grid = [images[i:i+cols] for i in range(0, cols*rows, cols)]
            extra_images = images[cols*rows:]

            self.frame_main_content.update_idletasks()
            max_width = scroll_frame.winfo_width()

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
                        processed_images.append((img, img_data[1], img_data[0], new_width))  # Store image, author, id, and width

                    scale = (max_width - cols * padx * 2) / total_width
                    fixed_height *= scale

                    row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
                    row.pack(fill="x", padx=0, pady=5)

                    for img, author, img_id, width in processed_images:
                        scaled_width = int(width * scale)
                        scaled_height = int(fixed_height)
                        resized = img.resize((scaled_width, scaled_height))
                        ctk_img = ctk.CTkImage(light_image=resized, size=(scaled_width, scaled_height))
                        label = ctk.CTkLabel(row, image=ctk_img, text="")
                        label.pack(side="left", padx=padx)
                        
                        # Add mouse over event with correct author
                        label.bind("<Enter>", lambda event, a=author: self.show_author(event, a))
                        label.bind("<Leave>", self.hide_author)
                        
                        # Add click event to open the edit image window
                        label.bind("<Button-1>", lambda event, id=img_id: self.show_edit_image(id))

                    return int(fixed_height)
                else:
                    row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
                    row.pack(fill="x", padx=0, pady=5)
                    for img_data in row_images:
                        img = Image.open(io.BytesIO(img_data[2]))
                        ratio = fixed_height / img.height
                        width = int(img.width * ratio)
                        resized = img.resize((width, fixed_height))
                        ctk_img = ctk.CTkImage(light_image=resized, size=(width, fixed_height))
                        label = ctk.CTkLabel(row, image=ctk_img, text="")
                        label.pack(side="left", padx=padx)
                        
                        # Add mouse over event with correct author
                        label.bind("<Enter>", lambda event, a=img_data[1]: self.show_author(event, a))
                        label.bind("<Leave>", self.hide_author)
                        
                        # Add click event to open the edit image window
                        label.bind("<Button-1>", lambda event, id=img_data[0]: self.show_edit_image(id))

            padx = 5
            row_height = None
            for row in main_grid:
                row_height = display_row(row)

            if extra_images:
                display_row(extra_images, fixed_height=row_height)
                
        # Button to trigger the update - now on the very left
        update_button = ctk.CTkButton(top_frame, text="Update", command=update_display)
        update_button.pack(side="left", padx=(0, 5))  # Add right padding to separate from other elements

        ctk.CTkLabel(top_frame, text="Nb column:").pack(side="left", padx=5)
        cols_entry = ctk.CTkEntry(top_frame, width=50)
        cols_entry.pack(side="left", padx=5)

        ctk.CTkLabel(top_frame, text="Author").pack(side="left", padx=5)
        auth_entry = ctk.CTkOptionMenu(top_frame, width=50, dynamic_resizing=False, values=["", "aaaaaaaaaaaaaaaaaaaa", "b", "c"])
        auth_entry.pack(side="left", padx=5)

        # Create a scrollable frame to hold the images
        scroll_frame = ctk.CTkScrollableFrame(self.frame_main_content)
        scroll_frame.pack(fill="both", expand=True)

        # Trigger the initial display with default column value
        cols_entry.insert(0, "4")  # Set default number of columns to 4
        update_display()

        # Bind the destroy_all_tooltips method to clicks on the main window
        self.master.bind("<Button-1>", lambda event: self.destroy_all_tooltips())

    def show_author(self, event, author):
        self.destroy_all_tooltips()  # Ensure all existing tooltips are destroyed
        x, y = event.x_root, event.y_root
        tooltip = ctk.CTkToplevel(self.master) # utilisée pour des éléments d'interface utilisateur qui doivent apparaître au-dessus de la fenêtre principale
        tooltip.wm_overrideredirect(True) # Il doit apparaître sans décoration (pas de bordure ni de titre), positionné précisément là où nous le voulons
        tooltip.wm_geometry(f"+{x+10}+{y+10}")
        tooltip.configure(fg_color="#333333")  # Dark background
        tooltip.attributes("-alpha", 0.0)  # Start fully transparent
        
        label = ctk.CTkLabel(tooltip, text=str(author), text_color="#FFFFFF", 
                             font=("Helvetica", 14, "bold"), corner_radius=8)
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
        author = self.add_image_entries['author'].get()
        rating = self.add_image_entries['rating'].get()
        classification = self.add_image_entries['classification'].get()

        if not all([author, rating, classification, getattr(self, 'selected_image_path', None)]):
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
                INSERT INTO images (author, link, rating, classification)
                VALUES (?, ?, ?, ?)
            ''', (author, image_data, rating, classification))
            self.conn.commit()
            print("Image added successfully!")
            self.show_add_image()  # Reset the form
        except Exception as e:
            print(f"Error adding image: {e}")

if __name__ == "__main__":
    root = ctk.CTk()
    app = ImageManagerApp(root, test=True)
    root.mainloop()