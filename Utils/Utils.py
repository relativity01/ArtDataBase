import customtkinter as ctk

def is_path (whatever, valid_extensions):
    if isinstance(whatever,str):
        if "." in whatever:
            _type="."+whatever.split(".")[1]
            return(_type in valid_extensions)
        return(False)
    return(False)

def table_name_to_name(table_name, title=True):
        name = table_name.replace("_"," ")[:len(table_name)-1]
        if title : return (name.title())
        else : return (name)

def resize_image(img, length_goal, dimension="height"):
    dim_map = {
        "height": (int(img.width * (length_goal / img.height)), length_goal),
        "width": (length_goal, int(img.height * (length_goal / img.width)))
    }
    new_size = dim_map.get(dimension, (img.width, img.height))
    resized = img.resize(new_size)
    return ctk.CTkImage(light_image=resized, size=new_size)
       
