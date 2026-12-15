import tkinter as tk
from tkinter import Menu, messagebox
from PIL import Image, ImageTk
import math
import os
from collections import deque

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

        self.original = self.load_clean_image(IMAGE_PATH)
        self.scale = 0.18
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
        self.menu.add_command(label="Очень маленький (12%)", command=lambda: self.set_scale(0.12))
        self.menu.add_command(label="Маленький (18%)", command=lambda: self.set_scale(0.18))
        self.menu.add_command(label="Средний (25%)", command=lambda: self.set_scale(0.25))
        self.menu.add_command(label="Большой (35%)", command=lambda: self.set_scale(0.35))
        self.menu.add_command(label="Увеличить на 10%", command=lambda: self.resize(1.10))
        self.menu.add_command(label="Уменьшить на 10%", command=lambda: self.resize(0.90))
        self.menu.add_separator()
        self.menu.add_command(label="Выход", command=self.quit)
        self.animate()

    @staticmethod
    def load_clean_image(path):
        """Remove green chroma-key background connected to the image edges."""
        image = Image.open(path).convert("RGBA")
        pixels = image.load()
        width, height = image.size
        queue = deque()
        seen = bytearray(width * height)

        def is_green_background(x, y):
            r, g, b, a = pixels[x, y]
            return a > 0 and g > 65 and g > r * 1.18 and g > b * 1.08

        for x in range(width):
            for y in (0, height - 1):
                if is_green_background(x, y):
                    idx = y * width + x
                    if not seen[idx]:
                        seen[idx] = 1
                        queue.append((x, y))
        for y in range(height):
            for x in (0, width - 1):
                if is_green_background(x, y):
                    idx = y * width + x
                    if not seen[idx]:
                        seen[idx] = 1
                        queue.append((x, y))

        removed = bytearray(width * height)
        while queue:
            x, y = queue.popleft()
            removed[y * width + x] = 1
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < width and 0 <= ny < height:
                    ni = ny * width + nx
                    if not seen[ni] and is_green_background(nx, ny):
                        seen[ni] = 1
                        queue.append((nx, ny))

        for y in range(height):
            for x in range(width):
                idx = y * width + x
                if removed[idx]:
                    pixels[x, y] = (0, 0, 0, 0)
                    continue
                r, g, b, a = pixels[x, y]
                near_removed = any(
                    0 <= nx < width and 0 <= ny < height and removed[ny * width + nx]
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                if near_removed and g > r * 1.08 and g > b * 1.04:
                    excess = max(0, g - max(r, b))
                    new_alpha = max(0, int(a * (1 - min(0.85, excess / 220))))
                    pixels[x, y] = (r, min(g, int((r + b) / 2 + 35)), b, new_alpha)
        return image

    def set_scale(self, value):
        self.scale = value
        self.set_image()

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
        self.scale = min(0.80, max(0.08, self.scale * factor))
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
