import customtkinter as CTk
from PIL import Image, ImageTk
import io
from Query import show_m
from CTkTable import CTkTable

class DatabaseViewer:
    def __init__(self, db):
        self.db = db
        self.root = None
        self.scrollable_frame = None
        self.listbox_frame = None

    def create_ui(self):
        self.root = CTk.CTk()
        self.root.title("Simple Database Viewer")

        # Main frame with CTkScrollableFrame and Scrollbar
        main_frame = CTk.CTkFrame(self.root)
        main_frame.pack(fill=CTk.BOTH, expand=True)

        self.scrollable_frame = CTk.CTkScrollableFrame(main_frame)
        self.scrollable_frame.pack(fill=CTk.BOTH, expand=True)

        # Internal frame to hold the items
        self.listbox_frame = CTk.CTkFrame(self.scrollable_frame)
        self.listbox_frame.pack(fill=CTk.BOTH, expand=True)

        # Size of the button frame
        button_frame = CTk.CTkFrame(self.root)
        button_frame.pack(padx=10, pady=5)

        # Define the buttons
        btn_with_id = CTk.CTkButton(button_frame, text="With Id", command=self.show_movies)
        btn_with_id.pack(side=CTk.LEFT, padx=5)

        # btn_without_id = CTk.CTkButton(button_frame, text="Without id", command=self.show_movies_without_id)
        # btn_without_id.pack(side=CTk.LEFT, padx=5)

        self.root.mainloop()

    def display_result_from_query(self, sql, **kwargs):
        records = self.db.fetch_query(sql)

        # Clear previous elements
        for widget in self.listbox_frame.winfo_children():
            widget.destroy()

        # Display new elements
        for record in records:
            self.display_result(record, **kwargs)

        # Update the scrollable frame view
        self.listbox_frame.update_idletasks()
        self.scrollable_frame.update_idletasks()

    def display_result(self, record, **kwargs):
        index_image = kwargs.get("index_image", None)
        image_resize = kwargs.get("image_resize", (int(31 * 1.5), int(42 * 1.5)))

        # Create a frame for each record
        record_frame = CTk.CTkFrame(self.listbox_frame)
        record_frame.pack(fill=CTk.X, pady=5)

        # Convert BLOB data to image and display it
        for i, data in enumerate(record):
            if isinstance(data, bytes):
                image_data = record[index_image]
                image = Image.open(io.BytesIO(image_data))
                image = image.resize(image_resize)  # Resize the image if necessary
                photo = ImageTk.PhotoImage(image)

                # Label for the image
                image_label = CTk.CTkLabel(record_frame, image=photo)
                image_label.image = photo  # Keep a reference to avoid garbage collection
                image_label.pack(side=CTk.LEFT, padx=5)
            else:
                text_label = CTk.CTkLabel(record_frame, text=data)
                text_label.pack(side=CTk.LEFT, padx=5)
        print(text_label)

    def display_result_in_order_from_query(self, sql_query, dict_order_to_column, **kwargs):
        self.display_result_from_query(sql_query, **kwargs)

    def show_movies(self):
        self.display_result_in_order_from_query(show_m[0], show_m[1], **show_m[2])

    # def show_movies_without_id(self):
    #     self.display_result_in_order_from_query(show_m_without_id)

if __name__ == "__main__":
    db = None  # Replace with your database connection
    viewer = DatabaseViewer(db)
    viewer.create_ui()
