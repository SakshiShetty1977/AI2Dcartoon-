import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import cv2
import os
import threading
from cartoonizer import cartoonize

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    DND_AVAILABLE = True
except ImportError:
    DND_AVAILABLE = False

class CartoonApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Image Cartoonizer")
        self.root.geometry("1100x740")
        self.root.configure(bg="#f5f0e8")
        self.root.resizable(False, False)

        self.original_image = None
        self.cartoon_image = None
        self.image_path = None
        self.cartoon_array = None
        self.original_pil = None

        self._build_ui()

        if DND_AVAILABLE:
            self.root.drop_target_register(DND_FILES)
            self.root.dnd_bind('<<Drop>>', self.on_drop)

    def _build_ui(self):

        # ── Header ──
        header = tk.Frame(self.root, bg="#ede8df", height=75)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="✦  AI Image Cartoonizer  ✦",
            font=("Georgia", 20, "bold"),
            bg="#ede8df",
            fg="#5c4a3a"
        ).pack(side="left", padx=35, pady=10)

        tk.Label(
            header,
            text="transform your world into art",
            font=("Georgia", 10, "italic"),
            bg="#ede8df",
            fg="#a08c7a"
        ).pack(side="left", padx=5, pady=28)

        # About button top right
        tk.Button(
            header,
            text="ℹ  About",
            font=("Georgia", 10),
            bg="#ede8df",
            fg="#a08c7a",
            activebackground="#d9cfc4",
            activeforeground="#5c4a3a",
            relief="flat",
            cursor="hand2",
            bd=0,
            command=self.show_about
        ).pack(side="right", padx=25)

        tk.Frame(self.root, bg="#d9d0c3", height=2).pack(fill="x")

        # ── Button Bar ──
        btn_bar = tk.Frame(self.root, bg="#f5f0e8", height=65)
        btn_bar.pack(fill="x")
        btn_bar.pack_propagate(False)

        btn_center = tk.Frame(btn_bar, bg="#f5f0e8")
        btn_center.place(relx=0.5, rely=0.5, anchor="center")

        for col, (label, cmd) in enumerate([
            ("⬆   Upload Photo", self.upload_image),
            ("✦   Cartoonize",   self.apply_cartoon),
            ("⬇   Save Cartoon", self.save_image),
            ("↺   Clear",        self.clear_all),
        ]):
            tk.Button(
                btn_center,
                text=label,
                font=("Georgia", 11),
                bg="#e8dfd4",
                fg="#5c4a3a",
                activebackground="#d9cfc4",
                activeforeground="#5c4a3a",
                padx=18,
                pady=9,
                relief="flat",
                cursor="hand2",
                bd=0,
                command=cmd
            ).grid(row=0, column=col, padx=10)

        tk.Frame(self.root, bg="#d9d0c3", height=2).pack(fill="x")

        # ── Progress Bar ──
        progress_frame = tk.Frame(self.root, bg="#f5f0e8", height=28)
        progress_frame.pack(fill="x", padx=35)
        progress_frame.pack_propagate(False)

        self.progress = ttk.Progressbar(
            progress_frame,
            orient="horizontal",
            mode="determinate",
            length=1030
        )
        self.progress.pack(pady=6)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TProgressbar",
            troughcolor="#ede8df",
            background="#c4a882",
            thickness=8
        )

        # ── Image Area ──
        img_area = tk.Frame(self.root, bg="#f5f0e8")
        img_area.pack(fill="both", expand=True, padx=35, pady=10)

        for col, (title, attr_box, attr_lbl) in enumerate([
            ("— original —", "original_box", "original_label"),
            ("— cartoon —",  "cartoon_box",  "cartoon_label"),
        ]):
            panel = tk.Frame(img_area, bg="#f5f0e8")
            panel.grid(row=0, column=col, padx=15, sticky="nsew")

            tk.Label(
                panel,
                text=title,
                font=("Georgia", 10, "italic"),
                bg="#f5f0e8",
                fg="#a08c7a"
            ).pack(pady=(0, 6))

            box = tk.Frame(
                panel,
                bg="#ede8df",
                width=480,
                height=390,
                highlightbackground="#d9d0c3",
                highlightthickness=2
            )
            box.pack()
            box.pack_propagate(False)
            setattr(self, attr_box, box)

            placeholder = "No image uploaded\n\nUpload or drag & drop a photo" if col == 0 else "No cartoon yet\n\nClick Cartoonize"
            lbl = tk.Label(
                box,
                bg="#ede8df",
                text=placeholder,
                fg="#c4b8aa",
                font=("Georgia", 11, "italic"),
                justify="center"
            )
            lbl.place(relx=0.5, rely=0.5, anchor="center")
            setattr(self, attr_lbl, lbl)

        img_area.columnconfigure(0, weight=1)
        img_area.columnconfigure(1, weight=1)

        # ── Image Info Bar ──
        self.info_label = tk.Label(
            self.root,
            text="",
            font=("Georgia", 9, "italic"),
            bg="#f5f0e8",
            fg="#b0a090"
        )
        self.info_label.pack(pady=(0, 4))

        # ── Status Bar ──
        status_bar = tk.Frame(self.root, bg="#ede8df", height=36)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)

        self.status = tk.Label(
            status_bar,
            text="✦  Ready — upload a photo or drag and drop to begin",
            font=("Georgia", 10, "italic"),
            bg="#ede8df",
            fg="#a08c7a"
        )
        self.status.pack(side="left", padx=20, pady=8)

    # ── About Popup ──
    def show_about(self):
        win = tk.Toplevel(self.root)
        win.title("About")
        win.geometry("420x280")
        win.configure(bg="#f5f0e8")
        win.resizable(False, False)

        tk.Label(
            win,
            text="✦  AI Image Cartoonizer  ✦",
            font=("Georgia", 15, "bold"),
            bg="#f5f0e8",
            fg="#5c4a3a"
        ).pack(pady=(30, 10))

        tk.Label(
            win,
            text="A desktop app that transforms any photo\ninto a cartoon using computer vision.",
            font=("Georgia", 11, "italic"),
            bg="#f5f0e8",
            fg="#a08c7a",
            justify="center"
        ).pack(pady=5)

        tk.Frame(win, bg="#d9d0c3", height=1).pack(fill="x", padx=40, pady=15)

        tk.Label(
            win,
            text="Built with:  Python  ·  OpenCV  ·  Tkinter  ·  Pillow",
            font=("Georgia", 10),
            bg="#f5f0e8",
            fg="#a08c7a"
        ).pack(pady=5)

        tk.Label(
            win,
            text="Supports:  JPG  ·  JPEG  ·  PNG  ·  BMP  ·  WEBP ",
    
            font=("Georgia", 10),
            bg="#f5f0e8",
            fg="#a08c7a"
        ).pack(pady=5)

        tk.Button(
            win,
            text="Close",
            font=("Georgia", 10),
            bg="#e8dfd4",
            fg="#5c4a3a",
            padx=20,
            pady=6,
            relief="flat",
            cursor="hand2",
            command=win.destroy
        ).pack(pady=20)

    # ── Clear All ──
    def clear_all(self):
        self.image_path = None
        self.cartoon_array = None
        self.original_image = None
        self.cartoon_image = None
        self.original_pil = None

        self.original_label.configure(image="", text="No image uploaded\n\nUpload or drag & drop a photo")
        self.original_label.place(relx=0.5, rely=0.5, anchor="center")

        self.cartoon_label.configure(image="", text="No cartoon yet\n\nClick Cartoonize")
        self.cartoon_label.place(relx=0.5, rely=0.5, anchor="center")

        self.progress["value"] = 0
        self.info_label.configure(text="")
        self.status.configure(text="✦  Cleared — upload a new photo to begin")

    # ── Drag and Drop ──
    def on_drop(self, event):
        path = event.data.strip().strip("{}")
        if self._is_valid_image(path):
            self._load_image(path)
        else:
            messagebox.showerror(
                "Unsupported File",
                "Please drop a valid image file.\nSupported: JPG, JPEG, PNG, BMP, WEBP"
            )

    # ── Validate ──
    def _is_valid_image(self, path):
        valid = (".jpg", ".jpeg", ".png", ".bmp", ".webp")
        return os.path.isfile(path) and path.lower().endswith(valid)

    # ── Load Image ──
    def _load_image(self, file_path):
        self.image_path = file_path
        self.cartoon_image = None
        self.cartoon_array = None

        try:
            img = Image.open(file_path)

            if img.mode in ("RGBA", "P", "CMYK"):
                img = img.convert("RGB")

            self.original_pil = img.copy()

            # Show image info
            w, h = img.size
            size_kb = round(os.path.getsize(file_path) / 1024)
            self.info_label.configure(
                text=f"{os.path.basename(file_path)}   ·   {w} × {h} px   ·   {size_kb} KB"
            )

            img.thumbnail((475, 385), Image.LANCZOS)
            self.original_image = ImageTk.PhotoImage(img)

            self.original_label.configure(image=self.original_image, text="")
            self.original_label.place(relx=0.5, rely=0.5, anchor="center")
            self.cartoon_label.configure(image="", text="No cartoon yet\n\nClick Cartoonize")
            self.cartoon_label.place(relx=0.5, rely=0.5, anchor="center")
            self.progress["value"] = 0
            self.status.configure(text=f"✦  Loaded: {os.path.basename(file_path)} — click Cartoonize")

        except Exception as e:
            messagebox.showerror("Error Loading Image", f"Could not open the image:\n{e}")
            self.status.configure(text="✘  Failed to load image")

    # ── Upload Button ──
    def upload_image(self):
        file_path = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=[
                ("All Supported Images", "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("JPEG Images", "*.jpg *.jpeg"),
                ("PNG Images", "*.png"),
                ("BMP Images", "*.bmp"),
                ("WEBP Images", "*.webp"),
            ]
        )
        if not file_path:
            return
        self._load_image(file_path)

    # ── Cartoonize ──
    def apply_cartoon(self):
        if not self.image_path:
            messagebox.showwarning("No Image", "Please upload a photo first.")
            return

        self.status.configure(text="◌  Cartoonizing... please wait")
        self.progress["value"] = 0
        self.root.update()

        thread = threading.Thread(target=self._cartoon_thread)
        thread.daemon = True
        thread.start()

    def _cartoon_thread(self):
        try:
            self._set_progress(20)
            result = cartoonize(self.image_path)
            self._set_progress(80)

            result_pil = Image.fromarray(result)
            result_pil.thumbnail((475, 385), Image.LANCZOS)
            self.cartoon_array = result

            self._set_progress(100)
            self.root.after(0, lambda: self._show_cartoon(result_pil))

        except FileNotFoundError:
            self.root.after(0, lambda: self._cartoon_error("Image file not found. Please upload again."))
        except cv2.error as e:
            self.root.after(0, lambda: self._cartoon_error(f"Image processing error:\n{e}"))
        except Exception as e:
            self.root.after(0, lambda: self._cartoon_error(f"Unexpected error:\n{e}"))

    def _show_cartoon(self, result_pil):
        self.cartoon_image = ImageTk.PhotoImage(result_pil)
        self.cartoon_label.configure(image=self.cartoon_image, text="")
        self.cartoon_label.place(relx=0.5, rely=0.5, anchor="center")
        self.status.configure(text="✦  Cartoon ready — click Save Cartoon to download")

    def _cartoon_error(self, message):
        messagebox.showerror("Cartoonize Error", message)
        self.status.configure(text="✘  Error occurred — please try again")
        self.progress["value"] = 0

    def _set_progress(self, value):
        self.root.after(0, lambda: self.progress.configure(value=value))

    # ── Save ──
    def save_image(self):
        if self.cartoon_array is None:
            messagebox.showwarning("No Cartoon", "Please cartoonize an image first.")
            return

        save_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[
                ("JPEG", "*.jpg"),
                ("JPEG", "*.jpeg"),
                ("PNG",  "*.png"),
            ],
            title="Save Cartoon Image"
        )
        if not save_path:
            return

        try:
            result_bgr = cv2.cvtColor(self.cartoon_array, cv2.COLOR_RGB2BGR)
            cv2.imwrite(save_path, result_bgr)
            self.status.configure(text=f"✦  Saved — {os.path.basename(save_path)}")
            messagebox.showinfo("Saved", "Cartoon saved successfully!")
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save the image:\n{e}")
            self.status.configure(text="✘  Save failed")


if __name__ == "__main__":
    if DND_AVAILABLE:
        root = TkinterDnD.Tk()
    else:
        root = tk.Tk()
    app = CartoonApp(root)
    root.mainloop()