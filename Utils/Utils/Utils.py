import customtkinter as ctk
import tkinter as tk
from tkinter import font as tkFont

def is_path (whatever, valid_extensions):
    if isinstance(whatever,str):
        if "." in whatever:
            _type="."+whatever.split(".")[1]
            return(_type in valid_extensions)
        return(False)
    return(False)


def resize_image(img, length_goal, dimension="height"):
    dim_map = {
        "height": (int(img.width * (length_goal / img.height)), length_goal),
        "width": (length_goal, int(img.height * (length_goal / img.width)))
    }
    new_size = dim_map.get(dimension, (img.width, img.height))
    resized = img.resize(new_size)
    return ctk.CTkImage(light_image=resized, size=new_size)

def get_text_width (text, font):
    font = tkFont.Font(family=font[0], size=font[1])
    text_width = font.measure(text)
    return(text_width)

