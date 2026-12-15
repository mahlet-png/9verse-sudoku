from tkinter import *
from PIL import Image, ImageTk

def draw_space_background(canvas):
    orig_img = Image.open("Theme/Background/Home_Screen_1.png")
    
    w = max(canvas.winfo_width(), canvas.winfo_reqwidth())
    h = max(canvas.winfo_height(), canvas.winfo_reqheight())
    resized = orig_img.resize((w, h), Image.Resampling.LANCZOS)
    canvas._bg_image = ImageTk.PhotoImage(resized)
    hsbg = canvas.create_image(0, 0, image=canvas._bg_image, anchor="nw")

    def resize_bg(event):
        if event.width > 1 and event.height > 1:
            new_img = orig_img.resize((event.width, event.height), Image.Resampling.LANCZOS)
            canvas._bg_image = ImageTk.PhotoImage(new_img)
            canvas.itemconfig(hsbg, image=canvas._bg_image)

    canvas.bind("<Configure>", resize_bg)
    return hsbg