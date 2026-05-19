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


def resize_img_length_goal(img, length_goal, dimension="height"): 
    dim_map = {
        "height": (int(img.width * (length_goal / img.height)), length_goal),
        "width": (length_goal, int(img.height * (length_goal / img.width)))
    }
    new_size = dim_map.get(dimension, (img.width, img.height))
    resized = img.resize(new_size)
    return ctk.CTkImage(light_image=resized, size=new_size)
    
def resize_to_fit(img, target_width, target_height): # can't use img.thumbnail because if the image is smaller than the width and height, it doesn't make it bigger.
    original_width, original_height = img.size
    
    # Calculate scaling factors
    scale_w = target_width / original_width
    scale_h = target_height / original_height
    
    # Use the smaller scale to maintain aspect ratio
    scale = min(scale_w, scale_h)
    
    # Calculate new dimensions
    new_width = int(original_width * scale)
    new_height = int(original_height * scale)
    
    return img.resize((new_width, new_height))
    

def get_text_width (text, font):
    font = tkFont.Font(family=font[0], size=font[1])
    text_width = font.measure(text)
    return(text_width)

def is_pic_format(filename):
    """
        filename (_type_): or filepath
    """
    return filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.webp', '.heic'))
    
def is_video_format(filename):
    """
        filename (_type_): or filepath
    """
    return filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv', '.gif'))
    
def has_valid_extentions(filename):
    return filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.webp', '.heic', '.mp4', '.avi', '.mov', '.mkv', '.gif'))
    
def valid_extentions():
    return ['.png', '.jpg', '.jpeg', '.bmp', '.webp', '.heic', '.mp4', '.avi', '.mov', '.mkv', '.gif']

