import customtkinter as ctk
import tkinter as tk
import uuid

ctk.set_appearance_mode("dark")

class Route:
    def __init__(self, path, display_title, params=None):
        self.path, self.display_title, self.params = path, display_title, params or {}
    
    def __str__(self): return self.display_title
    def __eq__(self, other): return isinstance(other, Route) and self.path == other.path

class PanelHistory:
    def __init__(self, initial=None):
        self.entries, self.index = [], -1
        if initial: self.push(initial)

    def push(self, entry):
        if isinstance(entry, str):
            entry = Route(f"/{entry.lower()}", entry)
        if self.index < len(self.entries) - 1:
            self.entries = self.entries[:self.index + 1]
        self.entries.append(entry)
        self.index = len(self.entries) - 1

    def current(self): return self.entries[self.index] if 0 <= self.index < len(self.entries) else None
    def can_back(self): return self.index > 0
    def can_forward(self): return self.index < len(self.entries) - 1
    
    def back(self):
        if self.can_back():
            self.index -= 1
            return self.entries[self.index]
    
    def forward(self):
        if self.can_forward():
            self.index += 1
            return self.entries[self.index]

class PanelManager:
    def __init__(self, root):
        self.root = root
        self.panels, self.active_id, self.page_cache = {}, None, {}

        self.topbar = ctk.CTkFrame(root)
        self.topbar.pack(fill="x")
        self.switcher = ctk.CTkFrame(self.topbar)
        self.switcher.pack(side="left", padx=5, pady=2)
        
        self.body_container = ctk.CTkFrame(root)
        self.body_container.pack(expand=True, fill="both")

    def create_panel(self, initial_route=None, parent_id=None):
        panel_id = str(uuid.uuid4())
        self.page_cache[panel_id] = {}

        frame = ctk.CTkFrame(self.body_container)
        frame.pack_forget()

        header = ctk.CTkFrame(frame, fg_color="purple")
        header.pack(fill="x")
        nav_left = ctk.CTkButton(header, text="←", width=40, command=lambda: self.back(panel_id))
        nav_left.pack(side="left", padx=(6,4), pady=6)
        nav_right = ctk.CTkButton(header, text="→", width=40, command=lambda: self.forward(panel_id))
        nav_right.pack(side="left", padx=(0,8), pady=6)
        title_label = ctk.CTkLabel(header, text="", anchor="w")
        title_label.pack(side="left", padx=4)

        content = ctk.CTkFrame(frame, fg_color="yellow")
        content.pack(expand=True, fill="both")

        history = PanelHistory()
        if parent_id in self.panels:
            parent_hist = self.panels[parent_id]["history"]
            history.entries, history.index = parent_hist.entries.copy(), parent_hist.index

        self.panels[panel_id] = {
            "frame": frame, "header": header, "title_label": title_label,
            "nav_left": nav_left, "nav_right": nav_right, "content": content, "history": history
        }

        self.show_page(panel_id, initial_route or Route("/home", "Home"), push=True)
        self._switch_to(panel_id)
        return panel_id

    def close_panel(self, panel_id):
        if panel_id not in self.panels:
            return
        was_active = panel_id == self.active_id
        self.panels.pop(panel_id)["frame"].destroy()
        self.page_cache.pop(panel_id, None)
        
        if was_active:
            next_id = next(iter(self.panels.keys()), None)
            if next_id: self._switch_to(next_id)
        self._update_switcher()

    def show_page(self, panel_id, route, push=False):
        if panel_id not in self.panels:
            return
        
        if isinstance(route, str):
            route = Route(f"/{route.lower()}", route)
        
        panel = self.panels[panel_id]
        if push: panel["history"].push(route)

        panel["title_label"].configure(text=f"{route.display_title}  —  Panel {panel_id[:4]}")

        for widget in panel["content"].winfo_children():
            widget.pack_forget()

        if route.path not in self.page_cache[panel_id]:
            self._create_page_content(panel_id, route, panel["content"])

        self.page_cache[panel_id][route.path].pack(expand=True, fill="both")
        self._update_nav_buttons(panel_id)
        self._update_switcher()
        print("show_page", panel["history"].entries, "\n",
              panel["history"].entries[panel["history"].index].path, panel["history"].index)

    def _create_page_content(self, panel_id, route, parent_frame):
        print("create page content", route.path, route.display_title)
        page_frame = ctk.CTkFrame(parent_frame)
        
        ctk.CTkLabel(page_frame, text=f"Page: {route.display_title}").pack(pady=16)
        ctk.CTkLabel(page_frame, text=f"Route: {route.path}", text_color="gray").pack(pady=(0, 16))

        for nav_route in self._get_available_routes(route):
            btn = ctk.CTkButton(page_frame, text=nav_route.display_title)
            btn.pack(pady=2)
            btn.bind("<Button-1>", lambda e, r=nav_route: self.show_page(panel_id, r, push=True))
            btn.bind("<Button-2>", lambda e, r=nav_route: self._open_in_new_panel_from(panel_id, r))

        if route.display_title == "Settings":
            self._add_settings_content(page_frame)
        elif route.display_title == "Albums":
            self._add_albums_content(page_frame)

        self.page_cache[panel_id][route.path] = page_frame

    def _get_available_routes(self, current_route):
        base_routes = [Route("/home", "Home"), Route("/music/albums", "Albums"), 
                      Route("/music/artists", "Artists"), Route("/settings", "Settings")]
        
        if current_route.path == "/music/artists":
            return base_routes + [Route("/music/artists/metallica", "Metallica"),
                                 Route("/music/artists/pink-floyd", "Pink Floyd"),
                                 Route("/music/artists/beatles", "The Beatles")]
        elif "/artists/" in current_route.path:
            artist_name = current_route.display_title
            return base_routes + [Route(f"{current_route.path}/albums", f"{artist_name} Albums"),
                                 Route(f"{current_route.path}/bio", f"{artist_name} Bio")]
        return base_routes

    def _add_settings_content(self, parent_frame):
        settings_frame = ctk.CTkFrame(parent_frame)
        settings_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(settings_frame, text="Settings (state preserved on navigation):").pack(pady=5)
        
        theme_var = tk.StringVar(value="Dark")
        ctk.CTkOptionMenu(settings_frame, values=["Dark", "Light"], variable=theme_var).pack(pady=2)
        
        ctk.CTkLabel(settings_frame, text="Volume:").pack(pady=(10,2))
        volume_slider = ctk.CTkSlider(settings_frame, from_=0, to=100)
        volume_slider.set(50)
        volume_slider.pack(pady=2)
        
        ctk.CTkLabel(settings_frame, text="Username:").pack(pady=(10,2))
        ctk.CTkEntry(settings_frame, placeholder_text="Enter username...").pack(pady=2)

    def _add_albums_content(self, parent_frame):
        albums_frame = ctk.CTkScrollableFrame(parent_frame, height=200)
        albums_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        for album in ["Abbey Road", "Dark Side of the Moon", "Master of Puppets", 
                     "Thriller", "Back in Black", "The Wall", "Led Zeppelin IV",
                     "OK Computer", "Nevermind", "Purple Rain"]:
            ctk.CTkButton(albums_frame, text=album, height=40).pack(fill="x", pady=2)

    def back(self, panel_id):
        if panel_id in self.panels and (route := self.panels[panel_id]["history"].back()):
            self.show_page(panel_id, route, push=False)

    def forward(self, panel_id):
        if panel_id in self.panels and (route := self.panels[panel_id]["history"].forward()):
            self.show_page(panel_id, route, push=False)

    def _open_in_new_panel_from(self, from_panel_id, target_route):
        self._switch_to(self.create_panel(initial_route=target_route, parent_id=from_panel_id))

    def _update_nav_buttons(self, panel_id):
        if panel_id not in self.panels:
            return
        panel, hist = self.panels[panel_id], self.panels[panel_id]["history"]
        panel["nav_left"].configure(state="normal" if hist.can_back() else "disabled")
        panel["nav_right"].configure(state="normal" if hist.can_forward() else "disabled")

    def _update_switcher(self):
        for widget in self.switcher.winfo_children():
            widget.destroy()

        for pid, panel in self.panels.items():
            current_route = panel["history"].current()
            title = current_route.display_title if current_route else "New"
            
            row = ctk.CTkFrame(self.switcher)
            row.pack(side="left", padx=2, pady=2)

            btn = ctk.CTkButton(row, text=title[:12], width=90, command=lambda p=pid: self._switch_to(p))
            if pid == self.active_id:
                btn.configure(fg_color="green")
            btn.pack(side="left")

            ctk.CTkButton(row, text="✕", width=30, command=lambda p=pid: self.close_panel(p)).pack(side="left", padx=(4,0))

    def _switch_to(self, panel_id):
        if panel_id not in self.panels:
            return
        if self.active_id in self.panels:
            self.panels[self.active_id]["frame"].pack_forget()
        
        self.active_id = panel_id
        self.panels[panel_id]["frame"].pack(expand=True, fill="both")
        self._update_nav_buttons(panel_id)
        self._update_switcher()

class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("800x500")
        self.title("Enhanced Panels with Routing & State Preservation")
        self.manager = PanelManager(self)
        self.manager.create_panel(Route("/home", "Home"))

if __name__ == "__main__":
    MainApp().mainloop()