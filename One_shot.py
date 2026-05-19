import customtkinter as ctk
import tkinter as tk
import uuid

ctk.set_appearance_mode("dark")

class PanelHistory:
    """Per-panel linear history with back/forward cursor."""
    def __init__(self, initial=None):
        self.entries = []           # list of page titles (or route objects)
        self.index = -1             # points at current entry
        if initial is not None:
            self.push(initial)

    def push(self, entry):
        # Truncate any forward history, then append and move cursor
        if self.index < len(self.entries) - 1:
            self.entries = self.entries[: self.index + 1]
        self.entries.append(entry)
        self.index = len(self.entries) - 1

    def current(self):
        if 0 <= self.index < len(self.entries):
            return self.entries[self.index]
        return None

    def can_back(self):
        return self.index > 0

    def can_forward(self):
        return self.index < len(self.entries) - 1

    def back(self):
        if self.can_back():
            self.index -= 1
            return self.entries[self.index]
        return None

    def forward(self):
        if self.can_forward():
            self.index += 1
            return self.entries[self.index]
        return None

class PanelManager:
    def __init__(self, root):
        self.root = root
        # panels: {panel_id: {"frame": ..., "history": PanelHistory, "header": ..., "content": ...}}
        self.panels = {}
        self.active_id = None

        # top bar for panel switching (acts like tab strip)
        self.topbar = ctk.CTkFrame(root)
        self.topbar.pack(fill="x")
        self.switcher = ctk.CTkFrame(self.topbar)
        self.switcher.pack(side="left", padx=5, pady=2)

        # body container holds one visible panel at a time
        self.body_container = ctk.CTkFrame(root)
        self.body_container.pack(expand=True, fill="both")

    # ---------------------------- Panel lifecycle ----------------------------
    def create_panel(self, initial_title="Home", parent_id=None):
        panel_id = str(uuid.uuid4())

        frame = ctk.CTkFrame(self.body_container)
        frame.pack_forget()  # hidden until activated

        # Per-panel header (Back/Forward + title)
        header = ctk.CTkFrame(frame)
        header.pack(fill="x")
        nav_left = ctk.CTkButton(header, text="←", width=40, command=lambda: self.back(panel_id))
        nav_left.pack(side="left", padx=(6,4), pady=6)
        nav_right = ctk.CTkButton(header, text="→", width=40, command=lambda: self.forward(panel_id))
        nav_right.pack(side="left", padx=(0,8), pady=6)
        title_label = ctk.CTkLabel(header, text="", anchor="w")
        title_label.pack(side="left", padx=4)

        # Content area
        content = ctk.CTkFrame(frame)
        content.pack(expand=True, fill="both")

        # History
        history = PanelHistory()
        if parent_id and parent_id in self.panels:
            parent_hist = self.panels[parent_id]["history"]
            # shallow-copy list; new independent cursor
            history.entries = parent_hist.entries.copy()
            history.index = parent_hist.index

        self.panels[panel_id] = {
            "frame": frame,
            "header": header,
            "title_label": title_label,
            "nav_left": nav_left,
            "nav_right": nav_right,
            "content": content,
            "history": history,
        }

        # Navigate to initial page (push)
        self.show_page(panel_id, initial_title, push=True)
        self._switch_to(panel_id)
        return panel_id

    def close_panel(self, panel_id):
        if panel_id not in self.panels:
            return
        was_active = (panel_id == self.active_id)
        panel = self.panels.pop(panel_id)
        panel["frame"].destroy()
        # choose another panel if needed
        if was_active:
            next_id = next(iter(self.panels.keys()), None)
            if next_id is not None:
                self._switch_to(next_id)
        self._update_switcher()

    # ------------------------------ Navigation ------------------------------
    def show_page(self, panel_id, title, push=False):
        if panel_id not in self.panels:
            return
        panel = self.panels[panel_id]

        # push into panel-specific history
        if push:
            panel["history"].push(title)

        # update header title
        panel["title_label"].configure(text=f"{title}  —  Panel {panel_id[:4]}")

        # refresh content area
        for w in panel["content"].winfo_children():
            w.destroy()

        # demo contents
        label = ctk.CTkLabel(panel["content"], text=f"Page: {title}")
        label.pack(pady=16)

        # left-click: navigate in same panel (push)
        # middle-click: open in a NEW panel, copying current panel's history first
        for page in ["Albums", "Artists", "Settings"]:
            btn = ctk.CTkButton(panel["content"], text=page)
            btn.pack(pady=2)
            btn.bind("<Button-1>", lambda e, t=page: self.show_page(panel_id, t, push=True))
            btn.bind("<Button-2>", lambda e, t=page: self._open_in_new_panel_from(panel_id, t))

        # make nav buttons reflect history state
        self._update_nav_buttons(panel_id)
        self._update_switcher()

    def back(self, panel_id):
        panel = self.panels.get(panel_id)
        if not panel:
            return
        page = panel["history"].back()
        if page is not None:
            self.show_page(panel_id, page, push=False)

    def forward(self, panel_id):
        panel = self.panels.get(panel_id)
        if not panel:
            return
        page = panel["history"].forward()
        if page is not None:
            self.show_page(panel_id, page, push=False)

    def _open_in_new_panel_from(self, from_panel_id, target_title):
        new_id = self.create_panel(initial_title=target_title, parent_id=from_panel_id)
        self._switch_to(new_id)

    # --------------------------- UI housekeeping ----------------------------
    def _update_nav_buttons(self, panel_id):
        panel = self.panels.get(panel_id)
        if not panel:
            return
        hist = panel["history"]
        panel["nav_left"].configure(state=("normal" if hist.can_back() else "disabled"))
        panel["nav_right"].configure(state=("normal" if hist.can_forward() else "disabled"))

    def _update_switcher(self):
        for widget in self.switcher.winfo_children():
            widget.destroy()

        for pid, panel in self.panels.items():
            title = panel["history"].current() or "New"
            row = ctk.CTkFrame(self.switcher)
            row.pack(side="left", padx=2, pady=2)

            btn = ctk.CTkButton(
                row,
                text=title[:12],
                width=90,
                command=lambda p=pid: self._switch_to(p)
            )
            if pid == self.active_id:
                btn.configure(fg_color="green")
            btn.pack(side="left")

            # Optional: close button
            close_btn = ctk.CTkButton(row, text="✕", width=30, command=lambda p=pid: self.close_panel(p))
            close_btn.pack(side="left", padx=(4,0))

    def _switch_to(self, panel_id):
        if panel_id not in self.panels:
            return
        # hide current
        if self.active_id and self.active_id in self.panels:
            self.panels[self.active_id]["frame"].pack_forget()
        # show new
        self.active_id = panel_id
        self.panels[panel_id]["frame"].pack(expand=True, fill="both")
        self._update_nav_buttons(panel_id)
        self._update_switcher()

class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("650x420")
        self.title("Panels with Per-Panel History")

        self.manager = PanelManager(self)
        self.manager.create_panel("Home")

if __name__ == "__main__":
    app = MainApp()
    app.mainloop()