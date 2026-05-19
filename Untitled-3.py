import customtkinter as ctk
import sqlite3
from PIL import Image
import io
from tkinter import filedialog

class ImageManagerApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Image Manager")
        self.master.geometry("1000x600")
        
        # Set the color theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Set up database connection
        self.conn = sqlite3.connect('images.db')
        self.cursor = self.conn.cursor()
        self.create_table()

        # Create main layout
        self.create_main_layout()

    def create_table(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS images
            (id INTEGER PRIMARY KEY,
             author TEXT,
             link BLOB,
             rating INTEGER,
             classification TEXT)
        ''')
        self.conn.commit()

    def create_main_layout(self):
        # Create a sidebar for navigation
        self.sidebar = ctk.CTkFrame(self.master, width=200, corner_radius=0)
        self.sidebar.pack(side="left", fill="y", padx=0, pady=0)

        # Create a main content area
        self.main_content = ctk.CTkFrame(self.master)
        self.main_content.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # Add buttons to the sidebar
        self.create_sidebar_buttons()

        # Initially show the home screen
        self.show_home()

    def create_sidebar_buttons(self):
        buttons = [
            ("Home", self.show_home),
            ("Add Image", self.show_add_image),
            ("Edit Image", self.show_edit_image),
            ("Display Images", self.show_display_images)
        ]

        for text, command in buttons:
            button = ctk.CTkButton(self.sidebar, text=text, command=command, width=180)
            button.pack(pady=10, padx=10)

    def show_home(self):
        self.clear_main_content()
        welcome_label = ctk.CTkLabel(self.main_content, text="Welcome to Image Manager", font=("Helvetica", 24))
        welcome_label.pack(pady=20)

    def show_add_image(self):
        self.clear_main_content()
        
        form_frame = ctk.CTkFrame(self.main_content)
        form_frame.pack(pady=20, padx=20, fill="x")

        ctk.CTkLabel(form_frame, text="Add New Image", font=("Helvetica", 20)).pack(pady=10)

        fields = [("Author", "author"), ("Rating (1-5)", "rating"), ("Classification", "classification")]
        self.add_image_entries = {}

        for label, key in fields:
            row = ctk.CTkFrame(form_frame)
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=label, width=120).pack(side="left", padx=5)
            self.add_image_entries[key] = ctk.CTkEntry(row)
            self.add_image_entries[key].pack(side="left", expand=True, fill="x", padx=5)

        self.image_preview = ctk.CTkLabel(self.main_content, text="No image selected", width=300, height=300)
        self.image_preview.pack(pady=10)

        button_frame = ctk.CTkFrame(self.main_content)
        button_frame.pack(pady=10)

        ctk.CTkButton(button_frame, text="Select Image", command=self.select_image).pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="Add Image", command=self.add_image).pack(side="left", padx=5)

    def show_edit_image(self):
        self.clear_main_content()
        ctk.CTkLabel(self.main_content, text="Edit Image functionality to be implemented", font=("Helvetica", 16)).pack(pady=20)

    def show_display_images(self):
        self.clear_main_content()
        
        # Fetch all images from the database
        self.cursor.execute("SELECT * FROM images")
        records = self.cursor.fetchall()

        # Create a scrollable frame
        scrollable_frame = ctk.CTkScrollableFrame(self.main_content)
        scrollable_frame.pack(fill="both", expand=True)

        # Display each image with its information
        for record in records:
            record_frame = ctk.CTkFrame(scrollable_frame)
            record_frame.pack(fill="x", padx=10, pady=10)

            # Display image
            image_data = record[2]  # Assuming 'link' is at index 2
            image = Image.open(io.BytesIO(image_data))
            target_height = 100
            ratio = target_height / image.height
            target_width = int(image.width * ratio)
            image = image.resize((target_width, target_height))
            ctk_image = ctk.CTkImage(light_image=image, size=(target_width, target_height))#, size=(100, 100))
            image_label = ctk.CTkLabel(record_frame, image=ctk_image, text="")
            image_label.pack(side="left", padx=10)

            # Display information
            info_frame = ctk.CTkFrame(record_frame)
            info_frame.pack(side="left", fill="x", expand=True, padx=10)

            ctk.CTkLabel(info_frame, text=f"Author: {record[1]}", anchor="w").pack(fill="x")
            ctk.CTkLabel(info_frame, text=f"Rating: {record[3]}", anchor="w").pack(fill="x")
            ctk.CTkLabel(info_frame, text=f"Classification: {record[4]}", anchor="w").pack(fill="x")


    def clear_main_content(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()

    def select_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp")])
        if file_path:
            self.selected_image_path = file_path
            image = Image.open(file_path)
            ctk_image = ctk.CTkImage(light_image=image, size=(300, 300))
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
    app = ImageManagerApp(root)
    root.mainloop()