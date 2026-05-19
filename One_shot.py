import os

current_file_path = os.path.abspath(__file__)
current_directory = os.path.dirname(current_file_path)

def rename_files(directory):
    valid_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.heic', '.mp4', '.avi', '.mov', '.mkv', '.txt'}
    
    for filename in os.listdir(directory):
        file_path = os.path.join(directory, filename)
        
        if os.path.isdir(file_path):
            continue
        
        base, ext = os.path.splitext(filename)
        
        if ext in valid_extensions and not base.endswith(f"---instagram"):
            new_name = f"{base}---instagram{ext}"
            new_path = os.path.join(directory, new_name)
            
            os.rename(file_path, new_path)
            print(f"Renamed: {filename} -> {new_name}")
        else:
            print(f"Problem with file: {filename} (invalid extension)")

target_directory = os.path.join(current_directory,"Image", 'Instagram', "Mysteriousgentlemann")
             
rename_files(target_directory)
