import customtkinter as ctk
from typing import List, Callable, Optional, Union
from PIL import Image

class BaseAutocompleteCombobox(ctk.CTkFrame):
    def __init__(self, master: any, command: Optional[Callable] = None, 
                 width: int = 140, height: int = 28, dropdown_height: int = 100, font: int = None, **kwargs):
        super().__init__(master, fg_color="transparent")

        self.command = command
        self.current_value = ctk.StringVar()
        self.width = width
        self.dropdown_height = dropdown_height

        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="x", expand=True)

        self.entry = ctk.CTkEntry(self.main_frame, width=width-height, height=height, textvariable=self.current_value, font=font)
        self.entry.pack(side="left", fill="x", expand=True)

        self.button = ctk.CTkButton(self.main_frame, text="▼", width=height, height=height, 
                                    command=self.toggle_dropdown)
        self.button.pack(side="right")

        self.dropdown_frame = ctk.CTkFrame(self)
        self.dropdown_listbox = ctk.CTkScrollableFrame(self.dropdown_frame, fg_color="transparent", width=width, height=dropdown_height)
        self.dropdown_listbox._scrollbar.configure(height=0)
        self.dropdown_listbox.pack(fill="both", expand=True)

        self.dropdown_visible = False

        self.entry.bind("<KeyRelease>", self.check_input)
        self.entry.bind("<FocusIn>", self.show_all_options)
        self.entry.bind("<FocusOut>", self.on_focus_out)
        self.entry.bind("<Return>", self.on_select)

    def check_input(self, event):
        value = self.current_value.get().lower()
        if value:
            filtered_values = self.filter_values(value)
        else:
            filtered_values = self.get_all_values()

        self.update_dropdown(filtered_values)

        if filtered_values:
            self.show_dropdown()
        else:
            self.hide_dropdown()

    def filter_values(self, value: str):
        raise NotImplementedError("Subclasses should implement this method.")

    def get_all_values(self):
        raise NotImplementedError("Subclasses should implement this method.")

    def update_dropdown(self, values: Union[List[str], List[dict]]):
        for widget in self.dropdown_listbox.winfo_children():
            widget.destroy()

        for value in values:
            self.create_dropdown_item(value)

    def create_dropdown_item(self, value):
        raise NotImplementedError("Subclasses should implement this method.")

    def show_all_options(self, event=None):
        self.update_dropdown(self.get_all_values())
        self.show_dropdown()

    def show_dropdown(self):
        if not self.dropdown_visible:
            self.dropdown_frame.pack(fill="x", expand=False)
            self.dropdown_visible = True

    def hide_dropdown(self):
        if self.dropdown_visible:
            self.dropdown_frame.pack_forget()
            self.dropdown_visible = False

    def toggle_dropdown(self):
        if self.dropdown_visible:
            self.hide_dropdown()
        else:
            self.show_all_options()

    def on_focus_out(self, event):
        self.after(100, self.hide_dropdown)

    def select_value(self, value):
        self.current_value.set(value)
        self.hide_dropdown()
        self.on_select(None)

    def on_select(self, event):
        if self.command:
            self.command(self.current_value.get())

    def get(self):
        return self.current_value.get()

    def set(self, value):
        self.current_value.set(value)


class StyledAutocompleteCombobox(BaseAutocompleteCombobox):
    def __init__(self, master: any, values: List[str], command: Optional[Callable] = None, 
                 width: int = 140, height: int = 28, dropdown_height: int = 100, 
                 font=None, **kwargs):
        self.values = values
        self.font = font
        super().__init__(master, command=command, width=width, height=height, dropdown_height=dropdown_height, font=font, **kwargs)

    def filter_values(self, value: str):
        return [v for v in self.values if value in v.lower()]

    def get_all_values(self):
        return self.values

    def create_dropdown_item(self, value):
        btn = ctk.CTkButton(self.dropdown_listbox, text=value, anchor="w",
                            command=lambda v=value: self.select_value(v),
                            font=self.font)
        btn.pack(fill="x", padx=2, pady=1)


class ImageAutocompleteCombobox(BaseAutocompleteCombobox):
    def __init__(self, master: any, images: List[dict], command: Optional[Callable] = None, 
                 width: int = 140, height: int = 28, dropdown_height: int = 150, **kwargs):
        self.images = images  # List of dictionaries {image: PIL.Image, text: str}
        super().__init__(master, command=command, width=width, height=height, dropdown_height=dropdown_height, **kwargs)

    def filter_values(self, value: str):
        return [img for img in self.images if value in img['text'].lower()]

    def get_all_values(self):
        return self.images

    def create_dropdown_item(self, img_data):
        frame = ctk.CTkFrame(self.dropdown_listbox)
        frame.pack(fill="x", padx=2, pady=1)

        img = img_data['image']
        img_label = ctk.CTkLabel(frame, image=img, text="")
        img_label.pack(side="left", padx=5)

        text_label = ctk.CTkLabel(frame, text=img_data['text'])
        text_label.pack(side="left", fill="x", expand=True)

        frame.bind("<Button-1>", lambda e, v=img_data['text']: self.select_value(v))
        img_label.bind("<Button-1>", lambda e, v=img_data['text']: self.select_value(v))
        text_label.bind("<Button-1>", lambda e, v=img_data['text']: self.select_value(v))



# Example usage
class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Exemple Autocomplétion Stylisé")
        self.geometry("300x200")

        ids = ["ID001", "ID002", "ID003", "ID004", "ID005", "ID006", "ID007", "ID008", "ID009", "ID010"]
        self.combo = StyledAutocompleteCombobox(self, values=ids, command=self.show_edit_image, width=180, dropdown_height=100)
        self.combo.pack(pady=20, padx=20, anchor="n")

    def show_edit_image(self, value):
        print(f"Valeur sélectionnée : {value}")


# Example usage
class App2(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Example Image Autocomplete")
        self.geometry("300x200")

        # Example images (replace with your own images)
        sample_images = [
            {"image": ctk.CTkImage(Image.new("RGB", (30, 30), color="red")), "text": "Red Image"},
            {"image": ctk.CTkImage(Image.new("RGB", (30, 30), color="green")), "text": "Green Image"},
            {"image": ctk.CTkImage(Image.new("RGB", (30, 30), color="blue")), "text": "Blue Image"},
        ]

        self.combo = ImageAutocompleteCombobox(self, images=sample_images, command=self.show_edit_image, width=180, dropdown_height=100)
        self.combo.pack(pady=20, padx=20, anchor="n")

    def show_edit_image(self, value):
        print(f"Selected Image: {value}")

if __name__ == "__main__":
    # app = App()
    app = App2()
    app.mainloop()