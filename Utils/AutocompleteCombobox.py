import customtkinter as ctk
import tkinter as tk
from typing import List, Callable, Optional, Union
from PIL import Image

class BaseAutocompleteCombobox(ctk.CTkFrame):
    def __init__(self, master: any, command: Optional[Callable] = None, 
                 width: int = None, height: int = 28, dropdown_height: int = 100, font: int = None,
                 dropdown_width: int = 100, dropdown_in_frame: bool = False, **kwargs):
        super().__init__(master, fg_color="transparent")

        self.command = command
        self.current_value = ctk.StringVar()
        self.width = width
        self.dropdown_height = dropdown_height
        self.dropdown_width = dropdown_width
        self.dropdown_in_frame = dropdown_in_frame

        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="x", expand=True)

        self.entry = ctk.CTkEntry(self.main_frame, width=width-height, height=height, textvariable=self.current_value, font=font)
        self.entry.pack(side="left", fill="x", expand=True)

        self.button = ctk.CTkButton(self.main_frame, text="▼", width=height, height=height, 
                                    command=self.toggle_dropdown)
        self.button.pack(side="right", fill='y')

        if self.dropdown_in_frame:
            self.dropdown_frame = ctk.CTkFrame(self)
            self.dropdown_frame.pack(fill="x", expand=True)
            self.dropdown_frame.pack_forget()
            self.dropdown_frame.bind("<Configure>", self.update_dropdown_width)
        else:
            self.dropdown_frame = ctk.CTkToplevel(self)
            self.dropdown_frame.withdraw()
            self.dropdown_frame.overrideredirect(True)
        
        self.dropdown_listbox = ctk.CTkScrollableFrame(self.dropdown_frame, fg_color="transparent", height=dropdown_height)
        self.dropdown_listbox._scrollbar.configure(height=0)
        self.dropdown_listbox.pack(fill="both", expand=True)
        
        self.dropdown_visible = False
        self.max_width = 0 

        self.entry.bind("<KeyRelease>", self.check_input)
        self.entry.bind("<FocusIn>", self.show_all_options)
        self.entry.bind("<FocusOut>", self.on_focus_out)
        self.entry.bind("<Return>", self.on_select)

        if not self.dropdown_in_frame:
            self.bind("<Configure>", self.update_dropdown_position)

    def update_dropdown_width(self, event=None):
        if not self.dropdown_in_frame:
            total_width = self.winfo_width()
            self.dropdown_frame.geometry(f"{total_width}x{self.dropdown_height}")

    def update_dropdown_position(self, event=None):
        if not self.dropdown_in_frame:
            x = self.winfo_rootx()
            y = self.winfo_rooty() + self.winfo_height()
            # the min width is the width 
            if hasattr(self, 'max_width'):
                width = max(self.max_width, self.winfo_width())
            else:
                width = self.winfo_width()
            self.dropdown_frame.geometry(f"{width}x{self.dropdown_height}+{x}+{y}")
            
            # Mettre à jour la largeur du dropdown_listbox
            self.dropdown_listbox.configure(width=width)

    def show_dropdown(self):
        if not self.dropdown_visible:
            if self.dropdown_in_frame:
                self.dropdown_frame.pack(fill="x", expand=True)
            else:
                self.update_dropdown_position()
                self.dropdown_frame.deiconify()
            self.dropdown_visible = True

    def hide_dropdown(self):
        if self.dropdown_visible:
            if self.dropdown_in_frame:
                self.dropdown_frame.pack_forget()
            else:
                self.dropdown_frame.withdraw()
            self.dropdown_visible = False
            
    def update_dropdown(self, values: Union[List[str], List[dict]]):
        for widget in self.dropdown_listbox.winfo_children():
            widget.destroy()
        
        self.max_width = 0  # Réinitialiser la largeur maximale
        
        for value in values:
            self.create_dropdown_item(value)
        
        # Mettre à jour la géométrie du dropdown après avoir ajouté tous les éléments
        self.update_dropdown_position()

    def toggle_dropdown(self):
        if self.dropdown_visible:
            self.hide_dropdown()
        else:
            self.show_all_options()

    def on_focus_out(self, event):
        if not self.dropdown_in_frame:
            self.after(100, self.hide_dropdown)
        else:
            # For in-frame dropdown, we might want to keep it visible
            pass
        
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

    def show_all_options(self, event=None):
        self.update_dropdown(self.get_all_values())
        self.show_dropdown()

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

class idStyledAutocompleteCombobox(BaseAutocompleteCombobox):
    def __init__(self, master: any, values: List[List[str]], command: Optional[Callable] = None, 
                 width: int = 140, height: int = 28, dropdown_height: int = 300, dropdown_width: int = None, 
                 font=None, dropdown_in_frame: bool = False, **kwargs):
        self.display_values = values[0]
        self.id_values = values[1]
        self.combined_values = list(zip(self.display_values, self.id_values))
        self.font = font
        self.selected_id = None
        super().__init__(master, command=command, width=width, height=height, dropdown_height=dropdown_height, dropdown_width=dropdown_width, 
                         font=font, dropdown_in_frame=dropdown_in_frame, **kwargs)

        # Modifier la configuration de l'entry et du bouton pour qu'ils s'étendent
        self.entry.pack(side="left", fill="x", expand=True)
        self.button.pack(side="right", fill="y")

    def filter_values(self, value: str):
        return [item for item in self.combined_values if value.lower() in item[0].lower()]

    def get_all_values(self):
        return self.combined_values

    def create_dropdown_item(self, value):
        display_value, id_value = value
        # Calculer la largeur du texte en utilisant un widget temporaire Tkinter
        temp_label = tk.Label(self, text=display_value, font=self.font)
        temp_label.pack(fill="x", padx=2, pady=1)
        text_width = temp_label.winfo_reqwidth()
        temp_label.destroy()
        
        # Calculer la largeur totale nécessaire
        scrollbar_width = self.dropdown_listbox._scrollbar.winfo_reqwidth()
        padding = -int(-25 + 6*(text_width/24))  # Augmenter le padding pour plus d'espace
        button_width = text_width + scrollbar_width + padding
        
        btn = ctk.CTkButton(self.dropdown_listbox, text=display_value, anchor="w",
                            command=lambda d=display_value, i=id_value: self.select_value(d, i),
                            font=self.font)
        btn.pack(fill="x", padx=2, pady=1)
        
        # Mettre à jour la largeur maximale si nécessaire
        if hasattr(self, 'max_width'):
            self.max_width = max(self.max_width, button_width)
        else:
            self.max_width = button_width
    def select_value(self, display_value, id_value):
        self.current_value.set(display_value)
        self.selected_id = id_value
        self.hide_dropdown()
        self.on_select(None)

    def on_select(self, event):
        if self.command:
            self.command(self.selected_id)

    def get(self):
        return self.current_value.get()

    def get_id(self):
        return self.selected_id

    def set_with_id(self, value):
        for display, id_value in self.combined_values:
            if display == value or id_value == value:
                self.current_value.set(display)
                self.selected_id = id_value
                break

class StyledAutocompleteCombobox(BaseAutocompleteCombobox):
    def __init__(self, master: any, values: List[str], command: Optional[Callable] = None, 
                 width: int = 140, height: int = 28, dropdown_height: int = 100, dropdown_width: int = None, 
                 font=None, dropdown_in_frame: bool = False, **kwargs):
        self.values = values
        self.font = font
        super().__init__(master, command=command, width=width, height=height, 
                         dropdown_height=dropdown_height, dropdown_width=dropdown_width, font=font, 
                         dropdown_in_frame=dropdown_in_frame, **kwargs)

    def filter_values(self, value: str):
        return [v for v in self.values if value.lower() in v.lower()]

    def get_all_values(self):
        return self.values

    def create_dropdown_item(self, value):
        btn = ctk.CTkButton(self.dropdown_listbox, text=value, anchor="w",
                            command=lambda v=value: self.select_value(v),
                            font=self.font)
        btn.pack(fill="x", padx=2, pady=1)

class ImageAutocompleteCombobox(BaseAutocompleteCombobox):
    def __init__(self, master: any, images: List[List], command: Optional[Callable] = None, 
                 width: int = 140, height: int = 28, dropdown_height: int = 150, dropdown_in_frame: bool = False, font_list: int = None,**kwargs):
        self.images = images[0]  # List of CTkImages
        self.ids = images[1]  # List of IDs
        self.descriptions = images[2]  # List of descriptions
        self.font_list=font_list
        super().__init__(master, command=command, width=width, height=height, dropdown_height=dropdown_height, dropdown_in_frame=dropdown_in_frame, **kwargs)

    def filter_values(self, value: str):
        return [i for i, desc in enumerate(self.descriptions) if value.lower() in desc.lower()]

    def get_all_values(self):
        return list(range(len(self.descriptions)))

    def create_dropdown_item(self, index):
        frame = ctk.CTkFrame(self.dropdown_listbox)
        frame.pack(fill="x", padx=2, pady=1)

        img_label = ctk.CTkLabel(frame, image=self.images[index], text="")
        img_label.pack(side="left", padx=(5, 10))

        text_label = ctk.CTkLabel(frame, text=self.descriptions[index], anchor="w", font=self.font_list)
        text_label.pack(side="left", fill="x", expand=True)

        frame.bind("<Button-1>", lambda e, idx=index: self.select_value(idx))
        img_label.bind("<Button-1>", lambda e, idx=index: self.select_value(idx))
        text_label.bind("<Button-1>", lambda e, idx=index: self.select_value(idx))

    def select_value(self, index):
        self.current_value.set(self.descriptions[index])
        self.hide_dropdown()
        if self.command:
            self.command(self.ids[index])

    def get_all (self):
        description = self.current_value.get()
        if description in self.descriptions:
            index = self.descriptions.index(description)
            return self.ids[index]
        return None

    def set_all (self, value):
        if value in self.ids:
            index = self.ids.index(value)
            self.current_value.set(self.descriptions[index])

# Example usage
class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Exemple Autocomplétion Stylisé")
        self.geometry("300x200")

        ids = ["ID001", "ID002", "ID003", "ID004", "ID005", "ID006", "ID007", "ID008", "ID009", "ID010"]
        values = ["001", "002", "003", "004", "005", "006", "007", "008", "009", "010"]
        self.combo = idStyledAutocompleteCombobox(self, values=[values, ids], command=self.show_edit_image, width=180, dropdown_height=100)
        self.combo.pack(pady=20, padx=20, anchor="n")

    def show_edit_image(self, value):
        print(f"Valeur sélectionnée : {value}")

class App2(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Example Image Autocomplete")
        self.geometry("300x200")
        
        # Example images (replace with your own images)
        sample_images = [
            ctk.CTkImage(Image.new("RGB", (30, 30), color="red")),
            ctk.CTkImage(Image.new("RGB", (30, 30), color="green")),
            ctk.CTkImage(Image.new("RGB", (30, 30), color="blue")),
        ]
        sample_ids = [1, 2, 3]
        sample_descriptions = ["Red Image", "Greeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeen Image", "Blue Image"]
        
        self.combo = ImageAutocompleteCombobox(
            self, 
            images=[sample_images, sample_ids, sample_descriptions],
            command=self.show_edit_image, 
            width=180, 
            dropdown_height=100
        )
        self.combo.pack(pady=20, padx=20, anchor="n")
    
    def show_edit_image(self, value):
        print(f"Selected Image ID: {value}")

if __name__ == "__main__":
    app = App()
    # app = App2()
    app.mainloop()