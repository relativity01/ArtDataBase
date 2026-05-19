# import lzma
# import json
# import os
# import webbrowser
# import customtkinter as ctk
# from PIL import Image, ImageTk
# import cv2
# import threading

# def load_json_xz(file_path):
#     with lzma.open(file_path, mode='rt') as file:
#         data = json.load(file)
#     return data

# class VideoPlayer:
#     def __init__(self, root, video_path):
#         self.root = root
#         self.video_path = video_path
#         self.cap = cv2.VideoCapture(video_path)
#         self.playing = False
#         self.setup_ui()

#     def setup_ui(self):
#         self.canvas = ctk.CTkCanvas(self.root, width=600, height=400)
#         self.canvas.pack()

#         self.play_pause_button = ctk.CTkButton(self.root, text="Play", command=self.toggle_play_pause)
#         self.play_pause_button.pack(pady=10)

#     def toggle_play_pause(self):
#         if self.playing:
#             self.playing = False
#             self.play_pause_button.configure(text="Play")
#         else:
#             self.playing = True
#             self.play_pause_button.configure(text="Pause")
#             threading.Thread(target=self.update_frame, daemon=True).start()

#     def update_frame(self):
#         while self.playing:
#             ret, frame = self.cap.read()
#             if ret:
#                 frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#                 frame = cv2.resize(frame, (600, 400))
#                 photo = ImageTk.PhotoImage(image=Image.fromarray(frame))
#                 self.canvas.create_image(0, 0, image=photo, anchor=ctk.NW)
#                 self.canvas.image = photo
#                 self.root.update()
#             else:
#                 self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

# def display_content(json_data, media_file):
#     artist = json_data.get("artist", "Unknown Artist")
#     link = json_data.get("link", "")
#     is_video = media_file.endswith(".mp4")

#     root = ctk.CTk()
#     root.title("Media Viewer")
#     root.geometry("600x500")

#     artist_label = ctk.CTkLabel(root, text=f"Artist: {artist}", font=("Arial", 16))
#     artist_label.pack(pady=10)

#     if is_video:
#         video_player = VideoPlayer(root, media_file)
#     else:
#         image = Image.open(media_file)
#         image = image.resize((500, 500))
#         img = ImageTk.PhotoImage(image)
#         image_label = ctk.CTkLabel(root, image=img)
#         image_label.image = img
#         image_label.pack()

#     def open_link():
#         webbrowser.open(link)

#     link_button = ctk.CTkButton(root, text="Open Link in Browser", command=open_link)
#     link_button.pack(pady=10)

#     root.mainloop()

# # Define the paths of the files
# json_xz_files = [
#     "2019-10-07_15-44-46_UTC.json.xz", 
#     "2019-10-28_13-50-24_UTC.json.xz"
# ]
# media_files = [
#     "2019-10-18_03-06-51_UTC.jpg", 
#     "2019-10-28_13-50-24_UTC.mp4"
# ]

# # Loop through each file, extract and display
# for json_xz_file, media_file in zip(json_xz_files, media_files):
#     json_data = load_json_xz(json_xz_file)
#     display_content(json_data, media_file)


import lzma
import json
import os
import webbrowser
import customtkinter as ctk
from PIL import Image, ImageTk
import cv2
import threading

def load_json_xz(file_path):
    with lzma.open(file_path, mode='rt') as file:
        data = json.load(file)
    return data

class VideoPlayer:
    def __init__(self, root, video_path):
        self.root = root
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        self.playing = True
        self.setup_ui()
        threading.Thread(target=self.update_frame, daemon=True).start()

    def setup_ui(self):
        self.canvas = ctk.CTkCanvas(self.root, width=600, height=400)
        self.canvas.pack()

    def update_frame(self):
        while self.playing:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame = cv2.resize(frame, (600, 400))
                photo = ImageTk.PhotoImage(image=Image.fromarray(frame))
                self.canvas.create_image(0, 0, image=photo, anchor=ctk.NW)
                self.canvas.image = photo
                self.root.update()
            else:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Loop the video

def display_content(json_data, media_file):
    artist = json_data.get("artist", "Unknown Artist")
    link = json_data.get("link", "")
    is_video = media_file.endswith(".mp4")

    root = ctk.CTk()
    root.title("Media Viewer")
    root.geometry("600x500")

    artist_label = ctk.CTkLabel(root, text=f"Artist: {artist}", font=("Arial", 16))
    artist_label.pack(pady=10)

    if is_video:
        video_player = VideoPlayer(root, media_file)
    else:
        image = Image.open(media_file)
        image = image.resize((500, 500))
        img = ImageTk.PhotoImage(image)
        image_label = ctk.CTkLabel(root, image=img)
        image_label.image = img
        image_label.pack()

    def open_link():
        webbrowser.open(link)

    link_button = ctk.CTkButton(root, text="Open Link in Browser", command=open_link)
    link_button.pack(pady=10)

    root.mainloop()

# Define the paths of the files
json_xz_files = [
    "2019-10-07_15-44-46_UTC.json.xz", 
    "2019-10-28_13-50-24_UTC.json.xz"
]
media_files = [
    "2019-10-18_03-06-51_UTC.jpg", 
    "2019-10-28_13-50-24_UTC.mp4"
]

# Loop through each file, extract and display
for json_xz_file, media_file in zip(json_xz_files, media_files):
    json_data = load_json_xz(json_xz_file)
    display_content(json_data, media_file)