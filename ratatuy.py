import tkinter as tk
from tkinter import Menu, messagebox
from PIL import Image, ImageTk
import math
import os

APP_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_PATH = os.path.join(APP_DIR, "lv_0_20261215142343.png")

class RatatuyPet:
    def __init__(self, root):
        self.root = root
        self.root.title("Рататуй")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.key = "#01FEA9"
        self.root.configure(bg=self.key)
        try:
            self.root.wm_attributes("-transparentcolor", self.key)
        except tk.TclError:
            messagebox.showwarning("Прозрачность", "Прозрачный фон недоступен.")

        self.original = Image.open(IMAGE_PATH).convert("RGBA")
        self.scale = 0.35
        self.photo = None
        self.label = tk.Label(root, bd=0, bg=self.key, highlightthickness=0, cursor="hand2")
        self.label.pack()
        self.drag_start = None
        self.moved = False
        self.phase = 0.0
        self.base_y = 120
        self.set_image()
        x = max(0, self.root.winfo_screenwidth() - int(self.original.width * self.scale) - 35)
        self.root.geometry(f"+{x}+{self.base_y}")

        self.label.bind("<ButtonPress-1>", self.start_drag)
        self.label.bind("<B1-Motion>", self.drag)
        self.label.bind("<ButtonRelease-1>", self.release_mouse)
        self.label.bind("<Button-3>", self.popup_menu)
        self.label.bind("<Double-Button-1>", self.double_click)
        self.root.bind("<Escape>", lambda e: self.quit())

        self.menu = Menu(root, tearoff=0)
        self.menu.add_command(label="Погладить", command=self.pet)
        self.menu.add_command(label="Разбудить", command=self.wake)
        self.menu.add_separator()
        self.menu.add_command(label="Увеличить", command=lambda: self.resize(1.15))
        self.menu.add_command(label="Уменьшить", command=lambda: self.resize(0.87))
        self.menu.add_separator()
        self.menu.add_command(label="Выход", command=self.quit)
        self.animate()

    def set_image(self):
        w = max(80, int(self.original.width * self.scale))
        h = max(80, int(self.original.height * self.scale))
        self.photo = ImageTk.PhotoImage(self.original.resize((w, h), Image.Resampling.LANCZOS))
        self.label.configure(image=self.photo)
        self.root.geometry(f"{w}x{h}+{self.root.winfo_x()}+{self.root.winfo_y()}")

    def start_drag(self, event):
        self.drag_start = (event.x_root, event.y_root, self.root.winfo_x(), self.root.winfo_y())
        self.moved = False

    def drag(self, event):
        if self.drag_start is None:
            return
        sx, sy, wx, wy = self.drag_start
        dx, dy = event.x_root - sx, event.y_root - sy
        if abs(dx) + abs(dy) > 5:
            self.moved = True
        self.root.geometry(f"+{wx + dx}+{wy + dy}")

    def release_mouse(self, event):
        if self.moved:
            self.base_y = self.root.winfo_y()
        else:
            self.pet()
        self.drag_start = None

    def popup_menu(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    def pet(self):
        self.phase += 1.2

    def wake(self):
        self.phase += 2.0

    def double_click(self, event=None):
        self.phase += 2.5
        self.resize(1.08)
        self.root.after(300, lambda: self.resize(1 / 1.08))

    def resize(self, factor):
        self.scale = min(1.8, max(0.20, self.scale * factor))
        self.set_image()

    def animate(self):
        self.phase += 0.10
        if self.drag_start is None:
            y = self.base_y + int(math.sin(self.phase) * 3)
            self.root.geometry(f"+{self.root.winfo_x()}+{y}")
        self.root.after(45, self.animate)

    def quit(self):
        self.root.destroy()

if __name__ == "__main__":
    if not os.path.exists(IMAGE_PATH):
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Рататуй", "Рядом с программой не найден lv_0_20261215142343.png")
    else:
        root = tk.Tk()
        RatatuyPet(root)
        root.mainloop()
