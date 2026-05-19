import customtkinter as ctk
import tkinter as tk
from typing import List, Callable, Optional, Union
from PIL import Image

class BaseAutocompleteCombobox(ctk.CTkFrame):
    def __init__(self, master, command: Optional[Callable] = None, 
                 width: int = None, height: int = 28, dropdown_height: int = 100, 
                 font=None, dropdown_in_frame: bool = False, **kwargs):
        super().__init__(master, fg_color="transparent")

        self.command = command
        self.current_value = ctk.StringVar()
        self.dropdown_height = dropdown_height
        self.dropdown_in_frame = dropdown_in_frame
        self.dropdown_visible = False
        self.max_width = 0

        # Main frame setup
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="x", expand=True)

        # Entry and button
        entry_width = width - height if width else None
        self.entry = ctk.CTkEntry(self.main_frame, width=entry_width, height=height, 
                                 textvariable=self.current_value, font=font)
        self.entry.pack(side="left", fill="x", expand=True)

        self.button = ctk.CTkButton(self.main_frame, text="▼", width=height, height=height, 
                                   command=self.toggle_dropdown)
        self.button.pack(side="right", fill='y')

        # Dropdown setup
        self._setup_dropdown()
        self._bind_events()

    def _setup_dropdown(self):
        """Setup dropdown frame and listbox"""
        if self.dropdown_in_frame:
            self.dropdown_frame = ctk.CTkFrame(self)
            self.dropdown_frame.pack(fill="x", expand=True)
            self.dropdown_frame.pack_forget()
        else:
            self.dropdown_frame = ctk.CTkToplevel(self)
            self.dropdown_frame.withdraw()
            self.dropdown_frame.overrideredirect(True)
        
        self.dropdown_listbox = ctk.CTkScrollableFrame(self.dropdown_frame, fg_color="transparent", 
                                                      height=self.dropdown_height)
        self.dropdown_listbox._scrollbar.configure(height=0)
        self.dropdown_listbox.pack(fill="both", expand=True)

    def _bind_events(self):
        """Bind all events"""
        self.entry.bind("<KeyRelease>", self.check_input)
        self.entry.bind("<FocusIn>", self.show_all_options)
        self.entry.bind("<FocusOut>", self.on_focus_out)
        self.entry.bind("<Return>", self.on_select)
        
        if not self.dropdown_in_frame:
            self.bind("<Configure>", self.update_dropdown_position)

    def update_dropdown_position(self, event=None):
        """Update dropdown position and size"""
        if self.dropdown_in_frame:
            return
            
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height()
        width = max(self.max_width, self.winfo_width())
        
        self.dropdown_frame.geometry(f"{width}x{self.dropdown_height}+{x}+{y}")
        self.dropdown_listbox.configure(width=width)

    def show_dropdown(self):
        """Show dropdown"""
        if self.dropdown_visible:
            return
            
        if self.dropdown_in_frame:
            self.dropdown_frame.pack(fill="x", expand=True)
        else:
            self.update_dropdown_position()
            self.dropdown_frame.deiconify()
        self.dropdown_visible = True

    def hide_dropdown(self):
        """Hide dropdown"""
        if not self.dropdown_visible:
            return
            
        if self.dropdown_in_frame:
            self.dropdown_frame.pack_forget()
        else:
            self.dropdown_frame.withdraw()
        self.dropdown_visible = False
            
    def update_dropdown(self, values: Union[List[str], List[dict], List[int]]):
        """Update dropdown with new values"""
        # Clear existing widgets
        for widget in self.dropdown_listbox.winfo_children():
            widget.destroy()
        
        self.max_width = 0
        
        # Limit to first 30 results
        for value in values[:30]:
            self.create_dropdown_item(value)
        
        if not self.dropdown_in_frame:
            self.update_dropdown_position()

    def toggle_dropdown(self):
        """Toggle dropdown visibility"""
        if self.dropdown_visible:
            self.hide_dropdown()
        else:
            self.show_all_options()

    def on_focus_out(self, event):
        """Handle focus out event"""
        if not self.dropdown_in_frame:
            self.after(100, self.hide_dropdown)
        
    def check_input(self, event):
        """Filter dropdown based on input"""
        value = self.current_value.get().lower()
        filtered_values = self.filter_values(value) if value else self.get_all_values()
        
        self.update_dropdown(filtered_values)
        
        if filtered_values:
            self.show_dropdown()
        else:
            self.hide_dropdown()

    def show_all_options(self, event=None):
        """Show all available options"""
        self.update_dropdown(self.get_all_values())
        self.show_dropdown()

    def select_value(self, value):
        """Select a value (to be overridden by subclasses)"""
        self.current_value.set(str(value))
        self.hide_dropdown()
        self.on_select(None)

    def on_select(self, event):
        """Handle selection event"""
        if self.command:
            self.command(self.current_value.get())

    def get(self):
        """Get current value"""
        return self.current_value.get()

    def set(self, value):
        """Set current value"""
        self.current_value.set(str(value))

    # Abstract methods to be implemented by subclasses
    def filter_values(self, value: str):
        raise NotImplementedError
    
    def get_all_values(self):
        raise NotImplementedError
    
    def create_dropdown_item(self, value):
        raise NotImplementedError


class idStyledAutocompleteCombobox(BaseAutocompleteCombobox):
    def __init__(self, master, values: List[List[str]], command: Optional[Callable] = None, 
                 width: int = 140, height: int = 28, dropdown_height: int = 300, 
                 font=None, dropdown_in_frame: bool = False, **kwargs):
        
        self.display_values, self.id_values = values[0], values[1]
        self.combined_values = list(zip(self.display_values, self.id_values))
        self.font = font
        self.selected_id = None
        
        super().__init__(master, command=command, width=width, height=height, 
                        dropdown_height=dropdown_height, font=font, 
                        dropdown_in_frame=dropdown_in_frame, **kwargs)

    def filter_values(self, value: str):
        return [item for item in self.combined_values 
                if item[0] and value in str(item[0]).lower()]

    def get_all_values(self):
        return self.combined_values

    def create_dropdown_item(self, value):
        display_value, id_value = value
        
        # Calculate button width more efficiently
        temp_label = tk.Label(self, text=display_value, font=self.font)
        temp_label.pack()
        text_width = temp_label.winfo_reqwidth()
        temp_label.destroy()
        
        # Update max width
        scrollbar_width = self.dropdown_listbox._scrollbar.winfo_reqwidth()
        button_width = text_width + scrollbar_width + max(25, 6 * (text_width // 24))
        self.max_width = max(self.max_width, button_width)
        
        btn = ctk.CTkButton(self.dropdown_listbox, text=display_value, anchor="w",
                           command=lambda: self.select_value(display_value, id_value),
                           font=self.font)
        btn.pack(fill="x", padx=2, pady=1)
            
    def select_value(self, display_value, id_value):
        self.current_value.set(display_value)
        self.selected_id = id_value
        self.hide_dropdown()
        self.on_select(None)

    def on_select(self, event):
        if self.command:
            self.command(self.selected_id)

    def get_id(self):
        return self.selected_id

    def set_with_id(self, value):
        for display, id_value in self.combined_values:
            if display == value or id_value == value:
                self.current_value.set(display)
                self.selected_id = id_value
                break


class StyledAutocompleteCombobox(BaseAutocompleteCombobox):
    def __init__(self, master, values: List[str], command: Optional[Callable] = None, 
                 width: int = 140, height: int = 28, dropdown_height: int = 100, 
                 font=None, dropdown_in_frame: bool = False, **kwargs):
        
        self.values = values
        self.font = font
        
        super().__init__(master, command=command, width=width, height=height, 
                        dropdown_height=dropdown_height, font=font, 
                        dropdown_in_frame=dropdown_in_frame, **kwargs)

    def filter_values(self, value: str):
        return [v for v in self.values if value in v.lower()]

    def get_all_values(self):
        return self.values

    def create_dropdown_item(self, value):
        btn = ctk.CTkButton(self.dropdown_listbox, text=value, anchor="w",
                           command=lambda: self.select_value(value),
                           font=self.font)
        btn.pack(fill="x", padx=2, pady=1)


class ImageAutocompleteCombobox(BaseAutocompleteCombobox):
    def __init__(self, master, images: List[List], command: Optional[Callable] = None, 
                 width: int = 140, height: int = 28, dropdown_height: int = 150, 
                 dropdown_in_frame: bool = False, font_list=None, **kwargs):
        
        self.images, self.ids, self.descriptions = images[0], images[1], images[2]
        self.font_list = font_list
        
        super().__init__(master, command=command, width=width, height=height, 
                        dropdown_height=dropdown_height, dropdown_in_frame=dropdown_in_frame, **kwargs)

    def filter_values(self, value: str):
        return [i for i, desc in enumerate(self.descriptions) if value in desc.lower()]

    def get_all_values(self):
        return list(range(len(self.descriptions)))

    def create_dropdown_item(self, index):
        frame = ctk.CTkFrame(self.dropdown_listbox)
        frame.pack(fill="x", padx=2, pady=1)

        img_label = ctk.CTkLabel(frame, image=self.images[index], text="")
        img_label.pack(side="left", padx=(5, 10))

        text_label = ctk.CTkLabel(frame, text=self.descriptions[index], anchor="w", 
                                 font=self.font_list)
        text_label.pack(side="left", fill="x", expand=True)

        # Bind click events to all components
        for widget in [frame, img_label, text_label]:
            widget.bind("<Button-1>", lambda e, idx=index: self.select_value(idx))

    def select_value(self, index):
        self.current_value.set(self.descriptions[index])
        self.hide_dropdown()
        if self.command:
            self.command(self.ids[index])

    def get_all(self):
        """Get ID of currently selected item"""
        description = self.current_value.get()
        try:
            index = self.descriptions.index(description)
            return self.ids[index]
        except ValueError:
            return None

    def set_all(self, value):
        """Set selection by ID"""
        try:
            index = self.ids.index(value)
            self.current_value.set(self.descriptions[index])
        except ValueError:
            pass

# Example usage
class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Exemple Autocomplétion Stylisé")
        self.geometry("300x200")
        
        ids = []
        values = []
        for i in range(1000):
            ids += [f"ID{i}"]
            values += [f"{i}"]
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