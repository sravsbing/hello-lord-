"""
Hough Line Detection Application
Blue & Gray/White Theme
Tabs: Original Image | Hough Line Detection | Batch Processing (with JSON support)
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import numpy as np
from PIL import Image, ImageTk
import os
import threading
import json

# ──────────────────────────────────────────────
#  Main Application Window
# ──────────────────────────────────────────────
class HoughLineApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hough Line Detection")
        self.geometry("950x700")
        self.resizable(True, True)
        self.configure(bg="#e8f0fe")

        # Shared state
        self.original_image  = None
        self.original_photo  = None
        self.processed_photo = None

        self._build_styles()
        self._build_notebook()

    # ──────────────────────────────────────────
    #  Styles  –  Blue / Gray / White palette
    # ──────────────────────────────────────────
    def _build_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        BG     = "#e8f0fe"
        PANEL  = "#ffffff"
        ACCENT = "#1a73e8"
        FG     = "#202124"
        ENTRY  = "#dce3f0"
        SEL    = "#c5d5f5"
        TAB_BG = "#d0ddf7"
        TAB_FG = "#444c5c"
        MUTED  = "#5f6368"

        style.configure("TNotebook",
                        background=BG, borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=TAB_BG, foreground=TAB_FG,
                        padding=[14, 6], font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "#ffffff")])

        style.configure("TFrame",      background=BG)
        style.configure("Dark.TFrame", background=PANEL)

        style.configure("TLabel",
                        background=BG, foreground=FG,
                        font=("Segoe UI", 10))
        style.configure("Header.TLabel",
                        background=BG, foreground=ACCENT,
                        font=("Segoe UI", 12, "bold"))
        style.configure("Status.TLabel",
                        background=PANEL, foreground=MUTED,
                        font=("Segoe UI", 9))

        style.configure("Accent.TButton",
                        background=ACCENT, foreground="#ffffff",
                        font=("Segoe UI", 10, "bold"),
                        padding=[10, 6], borderwidth=0, relief="flat")
        style.map("Accent.TButton",
                  background=[("active", "#1558b0"), ("disabled", ENTRY)])

        style.configure("TScale",
                        background=PANEL, troughcolor=ENTRY,
                        slidercolor=ACCENT)
        style.configure("TCombobox",
                        fieldbackground=ENTRY, background=ENTRY,
                        foreground=FG, selectbackground=SEL,
                        font=("Segoe UI", 10))
        style.map("TCombobox", fieldbackground=[("readonly", ENTRY)])

        # ===== Batch Processing Added =====
        style.configure("Batch.Horizontal.TProgressbar",
                        troughcolor=ENTRY, background=ACCENT,
                        thickness=14)
        # ===== End Batch Processing Added =====

        self._colors = dict(BG=BG, PANEL=PANEL, ACCENT=ACCENT,
                            FG=FG, ENTRY=ENTRY, SEL=SEL, MUTED=MUTED)

    # ──────────────────────────────────────────
    #  Notebook / Tabs
    # ──────────────────────────────────────────
    def _build_notebook(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab1 = ttk.Frame(nb)
        self.tab2 = ttk.Frame(nb)
        self.tab3 = ttk.Frame(nb)

        nb.add(self.tab1, text="  Original Image  ")
        nb.add(self.tab2, text="  Hough Line Detection  ")
        nb.add(self.tab3, text="  Batch Processing  ")

        self._build_tab1()
        self._build_tab2()
        self._build_tab3()

    # ══════════════════════════════════════════
    #  TAB 1 – Original Image
    # ══════════════════════════════════════════
    def _build_tab1(self):
        c = self._colors
        f = self.tab1
        f.configure(style="TFrame")

        ttk.Label(f, text="Original Image",
                  style="Header.TLabel").pack(pady=(18, 6))

        ttk.Button(f, text="Load Image",
                   style="Accent.TButton",
                   command=self._load_image).pack(pady=8)

        canvas_frame = ttk.Frame(f, style="Dark.TFrame")
        canvas_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.canvas_orig = tk.Canvas(canvas_frame,
                                     bg=c["PANEL"], highlightthickness=1,
                                     highlightbackground=c["ENTRY"])
        self.canvas_orig.pack(fill="both", expand=True)
        self._show_placeholder(self.canvas_orig)

    def _show_placeholder(self, canvas):
        canvas.update_idletasks()
        w = canvas.winfo_width()  or 600
        h = canvas.winfo_height() or 420
        canvas.delete("placeholder")
        canvas.create_text(w // 2, h // 2,
                           text="No image loaded.\nClick 'Load Image' to begin.",
                           fill="#9aa5c4",
                           font=("Segoe UI", 13),
                           justify="center",
                           tags="placeholder")

    def _load_image(self):
        path = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff"),
                       ("All Files", "*.*")])
        if not path:
            return
        img = cv2.imread(path)
        if img is None:
            messagebox.showerror("Error", "Could not read the selected file.")
            return
        self.original_image = img
        self._display_image(img, self.canvas_orig, attr="original_photo")

    def _display_image(self, bgr_img, canvas, attr="original_photo"):
        canvas.update_idletasks()
        cw = canvas.winfo_width()  or 600
        ch = canvas.winfo_height() or 420
        rgb  = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2RGB)
        pil  = Image.fromarray(rgb)
        pil.thumbnail((cw, ch), Image.LANCZOS)
        photo = ImageTk.PhotoImage(pil)
        setattr(self, attr, photo)
        canvas.delete("all")
        canvas.create_image(cw // 2, ch // 2, anchor="center", image=photo)

    # ══════════════════════════════════════════
    #  TAB 2 – Hough Line Detection
    # ══════════════════════════════════════════
    def _build_tab2(self):
        c = self._colors
        f = self.tab2
        f.configure(style="TFrame")

        # ── left panel: controls ──────────────
        left = ttk.Frame(f, style="Dark.TFrame", width=290)
        left.pack(side="left", fill="y", padx=(14, 6), pady=14)
        left.pack_propagate(False)

        ttk.Label(left, text="Parameters",
                  style="Header.TLabel",
                  background=c["PANEL"]).pack(pady=(14, 10))

        params = [
            ("Canny Lower Threshold", "canny_low",    0,  500,  50),
            ("Canny Upper Threshold", "canny_high",   0,  500, 150),
            ("Rho",                   "rho",           1,   10,   1),
            ("Theta (×π/180)",        "theta",         1,   10,   1),
            ("Hough Threshold",       "hough_thresh",  1,  300,  50),
            ("Min Line Length",       "min_length",    0,  500,  50),
            ("Max Line Gap",          "max_gap",       0,  300,  10),
            ("Line Thickness",        "line_thick",    1,   10,   2),
        ]

        self._sliders = {}
        for label, var, lo, hi, default in params:
            self._add_slider(left, label, var, lo, hi, default, c)

        # Display Mode
        ttk.Label(left, text="Display Mode",
                  background=c["PANEL"], foreground=c["FG"],
                  font=("Segoe UI", 9)).pack(anchor="w", padx=14, pady=(10, 2))
        self.display_mode = tk.StringVar(value="Lines on Original")
        cb = ttk.Combobox(left, textvariable=self.display_mode,
                          values=["Lines on Original", "Lines on Black", "Edges Only"],
                          state="readonly", width=24)
        cb.pack(padx=14, pady=(0, 12))

        ttk.Button(left, text="Generate / Test Image",
                   style="Accent.TButton",
                   command=self._run_hough).pack(padx=14, pady=6, fill="x")

        ttk.Button(left, text="Save Processed Image",
                   style="Accent.TButton",
                   command=self._save_processed).pack(padx=14, pady=(0, 14), fill="x")

        # ── right panel: canvas ───────────────
        right = ttk.Frame(f, style="Dark.TFrame")
        right.pack(side="left", fill="both", expand=True,
                   padx=(0, 14), pady=14)

        ttk.Label(right, text="Processed Output",
                  style="Header.TLabel",
                  background=c["PANEL"]).pack(pady=(14, 6))

        self.canvas_proc = tk.Canvas(right, bg=c["PANEL"],
                                     highlightthickness=1,
                                     highlightbackground=c["ENTRY"])
        self.canvas_proc.pack(fill="both", expand=True, padx=8, pady=(0, 12))
        self._show_placeholder(self.canvas_proc)

        self.processed_image = None

    def _add_slider(self, parent, label, var_name, lo, hi, default, c):
        frame = ttk.Frame(parent, style="Dark.TFrame")
        frame.pack(fill="x", padx=14, pady=3)

        var = tk.IntVar(value=default)
        self._sliders[var_name] = var

        ttk.Label(frame, text=label,
                  background=c["PANEL"], foreground=c["FG"],
                  font=("Segoe UI", 9)).pack(anchor="w")

        row = ttk.Frame(frame, style="Dark.TFrame")
        row.pack(fill="x")

        ttk.Scale(row, from_=lo, to=hi, variable=var,
                  orient="horizontal", length=170).pack(side="left")

        ttk.Label(row, textvariable=var, width=4,
                  background=c["PANEL"], foreground=c["ACCENT"],
                  font=("Segoe UI", 9, "bold")).pack(side="left", padx=4)

    def _get_params(self):
        return {k: v.get() for k, v in self._sliders.items()}

    def _apply_hough(self, img, params=None, mode=None):
        if params is None:
            params = self._get_params()
        if mode is None:
            mode = self.display_mode.get()

        gray  = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, params["canny_low"], params["canny_high"])

        lines = cv2.HoughLinesP(
            edges,
            rho=max(1, params["rho"]),
            theta=np.pi / 180 * max(1, params["theta"]),
            threshold=max(1, params["hough_thresh"]),
            minLineLength=params["min_length"],
            maxLineGap=params["max_gap"])

        thick = max(1, params["line_thick"])

        if mode == "Edges Only":
            output = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        elif mode == "Lines on Black":
            output = np.zeros_like(img)
        else:
            output = img.copy()

        # Red lines: BGR (0, 0, 255)
        if lines is not None and mode != "Edges Only":
            for line in lines:
                x1, y1, x2, y2 = line[0]
                cv2.line(output, (x1, y1), (x2, y2), (0, 0, 255), thick)

        return output

    def _run_hough(self):
        if self.original_image is None:
            messagebox.showwarning("No Image",
                                   "Please load an image in Tab 1 first.")
            return
        self.processed_image = self._apply_hough(self.original_image)
        self._display_image(self.processed_image, self.canvas_proc,
                            attr="processed_photo")

    def _save_processed(self):
        if self.processed_image is None:
            messagebox.showwarning("Nothing to Save",
                                   "Generate a processed image first.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("All", "*.*")])
        if path:
            cv2.imwrite(path, self.processed_image)
            messagebox.showinfo("Saved", f"Image saved to:\n{path}")

    # ══════════════════════════════════════════
    #  TAB 3 – Batch Processing
    #  ===== Batch Processing Added =====
    # ══════════════════════════════════════════
    def _build_tab3(self):
        c = self._colors
        f = self.tab3
        f.configure(style="TFrame")

        ttk.Label(f, text="Batch Processing",
                  style="Header.TLabel").pack(pady=(18, 4))
        ttk.Label(f,
                  text="Uses Tab 2 parameters for all images — or load a JSON for per-image parameters.",
                  background=c["BG"], foreground=c["MUTED"],
                  font=("Segoe UI", 9)).pack(pady=(0, 10))

        # ── Folder selection card ─────────────
        card = ttk.Frame(f, style="Dark.TFrame")
        card.pack(fill="x", padx=30, pady=4)

        # Input folder row
        in_row = ttk.Frame(card, style="Dark.TFrame")
        in_row.pack(fill="x", padx=14, pady=8)

        ttk.Label(in_row, text="Input Folder:",
                  background=c["PANEL"], foreground=c["FG"],
                  font=("Segoe UI", 10, "bold"), width=14).pack(side="left")

        self.batch_input_var = tk.StringVar(value="No folder selected")
        ttk.Label(in_row, textvariable=self.batch_input_var,
                  background=c["PANEL"], foreground=c["ACCENT"],
                  font=("Segoe UI", 9), wraplength=440,
                  anchor="w").pack(side="left", fill="x", expand=True, padx=8)

        ttk.Button(in_row, text="Select Input Folder",
                   style="Accent.TButton",
                   command=self._select_input_folder).pack(side="right")

        ttk.Separator(card, orient="horizontal").pack(fill="x", padx=14)

        # Output folder row
        out_row = ttk.Frame(card, style="Dark.TFrame")
        out_row.pack(fill="x", padx=14, pady=8)

        ttk.Label(out_row, text="Output Folder:",
                  background=c["PANEL"], foreground=c["FG"],
                  font=("Segoe UI", 10, "bold"), width=14).pack(side="left")

        self.batch_output_var = tk.StringVar(value="No folder selected")
        ttk.Label(out_row, textvariable=self.batch_output_var,
                  background=c["PANEL"], foreground=c["ACCENT"],
                  font=("Segoe UI", 9), wraplength=440,
                  anchor="w").pack(side="left", fill="x", expand=True, padx=8)

        ttk.Button(out_row, text="Select Output Folder",
                   style="Accent.TButton",
                   command=self._select_output_folder).pack(side="right")

        ttk.Separator(card, orient="horizontal").pack(fill="x", padx=14)

        # ===== JSON Support Added =====
        # JSON file row
        json_row = ttk.Frame(card, style="Dark.TFrame")
        json_row.pack(fill="x", padx=14, pady=8)

        ttk.Label(json_row, text="JSON Params:",
                  background=c["PANEL"], foreground=c["FG"],
                  font=("Segoe UI", 10, "bold"), width=14).pack(side="left")

        self.batch_json_var = tk.StringVar(value="Not loaded  (using Tab 2 parameters)")
        ttk.Label(json_row, textvariable=self.batch_json_var,
                  background=c["PANEL"], foreground=c["MUTED"],
                  font=("Segoe UI", 9), wraplength=440,
                  anchor="w").pack(side="left", fill="x", expand=True, padx=8)

        btn_json_frame = ttk.Frame(json_row, style="Dark.TFrame")
        btn_json_frame.pack(side="right")

        ttk.Button(btn_json_frame, text="Load JSON",
                   style="Accent.TButton",
                   command=self._load_json).pack(side="left", padx=(0, 4))

        ttk.Button(btn_json_frame, text="Clear JSON",
                   style="Accent.TButton",
                   command=self._clear_json).pack(side="left")

        # Info label about JSON
        ttk.Label(card,
                  text="  ℹ  If an image is not found in JSON, Tab 2 parameters are used as fallback.",
                  background=c["PANEL"], foreground=c["MUTED"],
                  font=("Segoe UI", 8, "italic")).pack(anchor="w", padx=14, pady=(0, 8))
        # ===== End JSON Support Added =====

        # ── Start button ──────────────────────
        ttk.Button(f, text="▶  Start Batch Processing",
                   style="Accent.TButton",
                   command=self._start_batch).pack(pady=12)

        # ── Progress bar ──────────────────────
        prog_frame = ttk.Frame(f, style="TFrame")
        prog_frame.pack(fill="x", padx=30, pady=(0, 4))

        self.batch_progress = ttk.Progressbar(
            prog_frame,
            style="Batch.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate")
        self.batch_progress.pack(fill="x")

        # ── Status label ──────────────────────
        self.batch_status_var = tk.StringVar(value="Ready.")
        ttk.Label(f,
                  textvariable=self.batch_status_var,
                  background=c["BG"], foreground=c["ACCENT"],
                  font=("Segoe UI", 10, "bold")).pack(pady=4)

        # ── Log box ───────────────────────────
        log_card = ttk.Frame(f, style="Dark.TFrame")
        log_card.pack(fill="both", expand=True, padx=30, pady=(4, 16))

        ttk.Label(log_card, text="Processing Log",
                  background=c["PANEL"], foreground=c["FG"],
                  font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=10, pady=(8, 2))

        sb = ttk.Scrollbar(log_card)
        sb.pack(side="right", fill="y")

        self.batch_log = tk.Text(
            log_card,
            bg=c["ENTRY"], fg=c["FG"],
            font=("Consolas", 9),
            relief="flat", bd=0,
            state="disabled",
            yscrollcommand=sb.set,
            height=8,
            selectbackground=c["SEL"])
        self.batch_log.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        sb.config(command=self.batch_log.yview)

        # Log tag colours
        self.batch_log.tag_configure("ok",      foreground="#1a73e8")
        self.batch_log.tag_configure("err",     foreground="#5f6368")
        self.batch_log.tag_configure("sep",     foreground="#9aa5c4")
        self.batch_log.tag_configure("fallback",foreground="#9aa5c4")

        # Internal state
        self._batch_input_folder  = ""
        self._batch_output_folder = ""
        self._json_params         = {}   # ===== JSON Support Added =====

    # ── Folder pickers ────────────────────────
    def _select_input_folder(self):
        folder = filedialog.askdirectory(title="Select Input Folder")
        if folder:
            self._batch_input_folder = folder
            self.batch_input_var.set(folder)

    def _select_output_folder(self):
        folder = filedialog.askdirectory(title="Select Output Folder")
        if folder:
            self._batch_output_folder = folder
            self.batch_output_var.set(folder)

    # ===== JSON Support Added =====
    def _load_json(self):
        path = filedialog.askopenfilename(
            title="Select JSON Parameter File",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")])
        if not path:
            return
        try:
            with open(path, "r") as f:
                data = json.load(f)

            # Validate structure
            required_keys = {"canny_low", "canny_high", "rho", "theta",
                             "hough_thresh", "min_length", "max_gap", "line_thick"}
            for img_name, p in data.items():
                missing = required_keys - set(p.keys())
                if missing:
                    raise ValueError(
                        f"'{img_name}' is missing keys: {missing}")

            self._json_params = data
            self.batch_json_var.set(
                f"✓  {os.path.basename(path)}  ({len(data)} image(s) defined)")
            messagebox.showinfo(
                "JSON Loaded",
                f"Loaded parameters for {len(data)} image(s).\n"
                f"Images not in JSON will use Tab 2 parameters as fallback.")

        except json.JSONDecodeError as e:
            messagebox.showerror("JSON Error", f"Invalid JSON file:\n{e}")
        except ValueError as e:
            messagebox.showerror("JSON Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Could not load JSON:\n{e}")

    def _clear_json(self):
        self._json_params = {}
        self.batch_json_var.set("Not loaded  (using Tab 2 parameters)")

    def _get_params_for_image(self, filename, tab2_params):
        """
        Return parameters for a specific image.
        Priority: JSON entry → Tab 2 slider values (fallback)
        """
        if filename in self._json_params:
            return self._json_params[filename], False   # False = not fallback
        return tab2_params, True                        # True  = fallback used
    # ===== End JSON Support Added =====

    # ── Log helper (thread-safe) ──────────────
    def _log(self, message, tag=""):
        def _append():
            self.batch_log.config(state="normal")
            self.batch_log.insert("end", message + "\n", tag)
            self.batch_log.see("end")
            self.batch_log.config(state="disabled")
        self.after(0, _append)

    # ── Validation & launch ───────────────────
    def _start_batch(self):
        if not self._batch_input_folder or \
                not os.path.isdir(self._batch_input_folder):
            messagebox.showerror("Invalid Folder",
                                 "Please select a valid input folder.")
            return
        if not self._batch_output_folder:
            messagebox.showerror("Invalid Folder",
                                 "Please select an output folder.")
            return
        try:
            os.makedirs(self._batch_output_folder, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Folder Error",
                                 f"Cannot create output folder:\n{e}")
            return

        SUPPORTED = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
        try:
            all_files = [
                fn for fn in os.listdir(self._batch_input_folder)
                if os.path.splitext(fn)[1].lower() in SUPPORTED
            ]
        except Exception as e:
            messagebox.showerror("Folder Error",
                                 f"Cannot read input folder:\n{e}")
            return

        if not all_files:
            messagebox.showwarning(
                "No Images",
                "No supported image files found in the input folder.\n"
                "Supported: .jpg .jpeg .png .bmp .tif .tiff")
            return

        # Snapshot Tab 2 params from UI thread before spawning worker
        tab2_params = self._get_params()
        mode        = self.display_mode.get()
        json_snap   = dict(self._json_params)   # ===== JSON Support Added =====

        # Reset UI
        self.batch_progress["value"]   = 0
        self.batch_progress["maximum"] = len(all_files)
        self.batch_status_var.set(
            f"Starting — {len(all_files)} image(s) found…")
        self.batch_log.config(state="normal")
        self.batch_log.delete("1.0", "end")
        self.batch_log.config(state="disabled")

        threading.Thread(
            target=self._batch_worker,
            args=(all_files, tab2_params, mode, json_snap),
            daemon=True).start()

    # ── Worker (background thread) ────────────
    def _batch_worker(self, files, tab2_params, mode, json_snap):
        total   = len(files)
        success = 0
        errors  = 0

        # ===== JSON Support Added =====
        using_json = bool(json_snap)
        mode_str   = f"JSON ({len(json_snap)} entries) + Tab2 fallback" \
                     if using_json else "Tab 2 parameters (all images)"
        # ===== End JSON Support Added =====

        self._log(f"Batch started — {total} file(s) to process.", "sep")
        self._log(f"Input   : {self._batch_input_folder}", "sep")
        self._log(f"Output  : {self._batch_output_folder}", "sep")
        self._log(f"Params  : {mode_str}", "sep")           # ===== JSON Support Added =====
        self._log("─" * 55, "sep")

        for idx, filename in enumerate(files, start=1):
            self.after(0, self.batch_status_var.set,
                       f"Processing image {idx} of {total}:  {filename}")

            src_path = os.path.join(self._batch_input_folder, filename)
            try:
                img = cv2.imread(src_path)
                if img is None:
                    raise ValueError(
                        "cv2.imread returned None — corrupt or unsupported.")

                # ===== JSON Support Added =====
                # Pick parameters: JSON entry or Tab2 fallback
                if filename in json_snap:
                    params   = json_snap[filename]
                    src_info = "JSON"
                    tag      = "ok"
                else:
                    params   = tab2_params
                    src_info = "Tab2 fallback"
                    tag      = "fallback" if using_json else "ok"
                # ===== End JSON Support Added =====

                result = self._apply_hough(img, params=params, mode=mode)

                name, ext = os.path.splitext(filename)
                out_name  = f"{name}_processed{ext}"
                out_path  = os.path.join(self._batch_output_folder, out_name)

                if not cv2.imwrite(out_path, result):
                    raise IOError(f"cv2.imwrite failed → '{out_path}'")

                self._log(
                    f"[OK]  {filename}  →  {out_name}  [{src_info}]", tag)
                success += 1

            except Exception as e:
                self._log(f"[ERR] {filename}: {e}", "err")
                errors += 1

            self.after(0, self._advance_progress)

        self._log("─" * 55, "sep")
        self._log(
            f"Done.  ✓ {success} saved    ✗ {errors} error(s)", "sep")
        self.after(0, self.batch_status_var.set,
                   f"Batch Processing Complete!  ✓ {success} saved"
                   f"{'   ✗ ' + str(errors) + ' error(s)' if errors else ''}")

    def _advance_progress(self):
        self.batch_progress["value"] += 1
    # ===== End Batch Processing Added =====


# ──────────────────────────────────────────────
#  Entry Point
# ──────────────────────────────────────────────
if __name__ == "__main__":
    app = HoughLineApp()
    app.mainloop()
