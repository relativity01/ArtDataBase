import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

root = ctk.CTk()

# Group elements in frames for better organization
frame = ctk.CTkFrame(root, corner_radius=15)
frame.grid(padx=20, pady=20)

title = ctk.CTkLabel(frame, text="Image Manager", font=("Arial", 24, "bold"))
title.grid(row=0, column=0, padx=10, pady=10)

add_image_button = ctk.CTkButton(frame, text="Add Image", corner_radius=10, hover_color="#2F8F6D")
add_image_button.grid(row=1, column=0, padx=10, pady=5)

# ... Continue creating other buttons with consistent style

root.mainloop()
