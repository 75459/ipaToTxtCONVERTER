import ctypes
import os
import threading
import traceback
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog

# Color Palette - Futuristic HUD / Dark Cyberpunk
BG_MAIN = "#080B10"
BG_PANEL = "#0F141D"
BG_INPUT = "#141B26"
BG_TITLEBAR = "#05070A"
BORDER_COLOR = "#1E293B"
ACCENT_CYAN = "#00F0FF"
ACCENT_CYAN_HOVER = "#5CE1E6"
ACCENT_SUCCESS = "#10B981"
ACCENT_WARN = "#F59E0B"
ACCENT_DANGER = "#FF2A55"
TEXT_PRIMARY = "#E2E8F0"
TEXT_SECONDARY = "#64748B"


def enable_dpi_awareness() -> None:
    """Enables sharp High-DPI rendering on Windows before Tk initialization."""
    if os.name == "nt":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass


class CyberCheckbox(tk.Canvas):
    """Custom futuristic toggle checkbox widget."""

    def __init__(self, parent: tk.Widget, text: str, variable: tk.BooleanVar, **kwargs):
        super().__init__(
            parent,
            height=26,
            bg=BG_PANEL,
            highlightthickness=0,
            cursor="hand2",
            **kwargs,
        )
        self.variable = variable
        self.text = text
        self._hovered = False

        self.bind("<Button-1>", self._toggle)
        self.bind("<Enter>", self._on_hover)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Configure>", lambda e: self._draw())
        self._draw()

    def _toggle(self, event=None) -> None:
        self.variable.set(not self.variable.get())
        self._draw()

    def _on_hover(self, event=None) -> None:
        self._hovered = True
        self._draw()

    def _on_leave(self, event=None) -> None:
        self._hovered = False
        self._draw()

    def _draw(self) -> None:
        self.delete("all")
        checked = self.variable.get()
        border_col = ACCENT_CYAN if (checked or self._hovered) else TEXT_SECONDARY

        self.create_rectangle(2, 5, 18, 21, outline=border_col, width=1, fill=BG_INPUT)

        if checked:
            self.create_rectangle(6, 9, 14, 17, fill=ACCENT_CYAN, outline="")

        text_col = TEXT_PRIMARY if checked else TEXT_SECONDARY
        self.create_text(
            28,
            13,
            text=self.text,
            anchor="w",
            fill=text_col,
            font=("Consolas", 9),
        )


class CyberDialog(tk.Toplevel):
    """Custom dark HUD modal dialog safe for borderless Windows apps."""

    def __init__(
        self,
        parent: tk.Tk,
        title: str,
        message: str,
        kind: str = "info",
    ):
        super().__init__(parent)
        self.parent = parent
        self.withdraw()
        self.overrideredirect(True)
        self.configure(bg=BG_MAIN)
        self.attributes("-topmost", True)

        self._drag_x = 0
        self._drag_y = 0

        accent = {
            "info": ACCENT_CYAN,
            "warning": ACCENT_WARN,
            "error": ACCENT_DANGER,
        }.get(kind, ACCENT_CYAN)

        outer = tk.Frame(
            self,
            bg=BG_MAIN,
            highlightbackground=accent,
            highlightthickness=1,
        )
        outer.pack(fill="both", expand=True)

        # Title bar
        title_bar = tk.Frame(outer, bg=BG_TITLEBAR, height=32)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)
        title_bar.bind("<Button-1>", self._start_drag)
        title_bar.bind("<B1-Motion>", self._do_drag)

        tk.Frame(title_bar, bg=accent, width=4, height=32).pack(side="left")

        lbl_title = tk.Label(
            title_bar,
            text=f"  {title.upper()}",
            bg=BG_TITLEBAR,
            fg=accent,
            font=("Consolas", 9, "bold"),
        )
        lbl_title.pack(side="left", padx=4)
        lbl_title.bind("<Button-1>", self._start_drag)
        lbl_title.bind("<B1-Motion>", self._do_drag)

        btn_close = tk.Button(
            title_bar,
            text="✕",
            command=self._close,
            bg=BG_TITLEBAR,
            fg=TEXT_SECONDARY,
            activebackground=ACCENT_DANGER,
            activeforeground="white",
            font=("Consolas", 10, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            width=4,
            cursor="hand2",
        )
        btn_close.pack(side="right", fill="y")
        btn_close.bind("<Enter>", lambda e: btn_close.config(bg=ACCENT_DANGER, fg="white"))
        btn_close.bind(
            "<Leave>", lambda e: btn_close.config(bg=BG_TITLEBAR, fg=TEXT_SECONDARY)
        )

        tk.Frame(outer, bg=BORDER_COLOR, height=1).pack(fill="x")

        # Body
        body = tk.Frame(outer, bg=BG_PANEL, padx=20, pady=18)
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text=message,
            bg=BG_PANEL,
            fg=TEXT_PRIMARY,
            font=("Consolas", 9),
            justify="left",
            wraplength=380,
        ).pack(anchor="w", pady=(0, 18))

        btn_ok = tk.Button(
            body,
            text="ACKNOWLEDGE",
            width=16,
            command=self._close,
            bg=BG_INPUT,
            fg=accent,
            activebackground=accent,
            activeforeground=BG_TITLEBAR,
            font=("Consolas", 8, "bold"),
            relief="flat",
            highlightbackground=accent,
            highlightthickness=1,
            cursor="hand2",
            pady=4,
        )
        btn_ok.pack(anchor="e")
        btn_ok.bind("<Enter>", lambda e: btn_ok.config(bg=accent, fg=BG_TITLEBAR))
        btn_ok.bind("<Leave>", lambda e: btn_ok.config(bg=BG_INPUT, fg=accent))

        for key in ("<Return>", "<Escape>", "<space>"):
            self.bind(key, lambda e: self._close())
            btn_ok.bind(key, lambda e: self._close())

        self._center_over_parent()
        self.deiconify()
        self.lift()
        self.focus_force()
        btn_ok.focus_set()

        try:
            self.grab_set()
        except tk.TclError:
            pass

    def _close(self) -> None:
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()
        try:
            self.parent.lift()
            self.parent.focus_force()
        except tk.TclError:
            pass

    def _start_drag(self, event: tk.Event) -> None:
        self._drag_x = event.x
        self._drag_y = event.y

    def _do_drag(self, event: tk.Event) -> None:
        x = self.winfo_x() + (event.x - self._drag_x)
        y = self.winfo_y() + (event.y - self._drag_y)
        self.geometry(f"+{x}+{y}")

    def _center_over_parent(self) -> None:
        self.update_idletasks()
        w = max(self.winfo_reqwidth(), 410)
        h = self.winfo_reqheight()

        px = self.parent.winfo_rootx()
        py = self.parent.winfo_rooty()
        pw = self.parent.winfo_width()
        ph = self.parent.winfo_height()

        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()

        x = max(10, min(px + (pw // 2) - (w // 2), screen_w - w - 10))
        y = max(10, min(py + (ph // 2) - (h // 2), screen_h - h - 10))
        self.geometry(f"{w}x{h}+{x}+{y}")


class IPSConverterApp:
    """Main application controller for converting Apple .ips diagnostic logs to .txt."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("SYS.DIAG // IPS TO TXT CONVERTER")
        self.root.configure(bg=BG_MAIN)
        self.root.report_callback_exception = self._handle_tk_exception

        self.dpi_scale = max(1.0, self.root.winfo_fpixels("1i") / 96.0)
        win_w = int(680 * self.dpi_scale)
        win_h = int(530 * self.dpi_scale)

        self.root.overrideredirect(True)
        self._center_window(win_w, win_h)

        self.root.bind("Map", self._on_window_restore)
        self.root.after(10, self._configure_windows_taskbar)

        self._drag_x = 0
        self._drag_y = 0

        self.input_dir = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.search_subfolders = tk.BooleanVar(value=True)
        self.extract_one_txt = tk.BooleanVar(value=False)
        self.is_running = False

        self._build_ui()

    def _handle_tk_exception(self, exc_type, exc_value, exc_tb) -> None:
        """Catches unhandled UI callback exceptions instead of freezing silently."""
        err_msg = "".join(traceback.format_exception_only(exc_type, exc_value)).strip()
        self._log(f"UI EXCEPTION: {err_msg}", level="error")

    def _center_window(self, width: int, height: int) -> None:
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w // 2) - (width // 2)
        y = (screen_h // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _configure_windows_taskbar(self) -> None:
        """Registers borderless window in Windows Taskbar with minimize support."""
        if os.name != "nt":
            return
        try:
            GWL_STYLE = -16
            GWL_EXSTYLE = -20
            WS_MINIMIZEBOX = 0x00020000
            WS_EX_APPWINDOW = 0x00040000
            WS_EX_TOOLWINDOW = 0x00000080

            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())

            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_STYLE)
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_STYLE, style | WS_MINIMIZEBOX)

            ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            ex_style = (ex_style & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)

            self.root.wm_withdraw()
            self.root.after(10, self.root.wm_deiconify)
        except Exception:
            pass

    def _minimize_window(self) -> None:
        """Safely minimizes a borderless Tk window without triggering TclError."""
        self.root.update_idletasks()
        self.root.overrideredirect(False)
        self.root.iconify()

    def _on_window_restore(self, event: tk.Event) -> None:
        """Re-applies custom borderless chrome when restored from taskbar."""
        if event.widget is self.root and not self.root.overrideredirect():
            self.root.overrideredirect(True)
            self.root.after(10, self._configure_windows_taskbar)

    def _start_drag(self, event: tk.Event) -> None:
        self._drag_x = event.x
        self._drag_y = event.y

    def _do_drag(self, event: tk.Event) -> None:
        x = self.root.winfo_x() + (event.x - self._drag_x)
        y = self.root.winfo_y() + (event.y - self._drag_y)
        self.root.geometry(f"+{x}+{y}")

    def _show_dialog(self, title: str, message: str, kind: str = "info") -> None:
        dialog = CyberDialog(self.root, title=title, message=message, kind=kind)
        self.root.wait_window(dialog)

    def _build_ui(self) -> None:
        main_border = tk.Frame(
            self.root,
            bg=BG_MAIN,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        main_border.pack(fill="both", expand=True)

        # ================= CUSTOM TITLE BAR =================
        bar_h = int(36 * self.dpi_scale)
        title_bar = tk.Frame(main_border, bg=BG_TITLEBAR, height=bar_h)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)

        title_bar.bind("<Button-1>", self._start_drag)
        title_bar.bind("<B1-Motion>", self._do_drag)

        tk.Frame(title_bar, bg=ACCENT_CYAN, width=4, height=bar_h).pack(side="left")

        lbl_title = tk.Label(
            title_bar,
            text="  SYS.DIAG // IPS TO TXT CONVERTER",
            bg=BG_TITLEBAR,
            fg=ACCENT_CYAN,
            font=("Consolas", 10, "bold"),
        )
        lbl_title.pack(side="left", padx=4)
        lbl_title.bind("<Button-1>", self._start_drag)
        lbl_title.bind("<B1-Motion>", self._do_drag)

        lbl_ver = tk.Label(
            title_bar,
            text="[v2.7]",
            bg=BG_TITLEBAR,
            fg=TEXT_SECONDARY,
            font=("Consolas", 8),
        )
        lbl_ver.pack(side="left", padx=4)
        lbl_ver.bind("<Button-1>", self._start_drag)
        lbl_ver.bind("<B1-Motion>", self._do_drag)

        btn_close = tk.Button(
            title_bar,
            text="✕",
            command=self.root.destroy,
            bg=BG_TITLEBAR,
            fg=TEXT_SECONDARY,
            activebackground=ACCENT_DANGER,
            activeforeground="white",
            font=("Consolas", 11, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            width=4,
            cursor="hand2",
        )
        btn_close.pack(side="right", fill="y")
        btn_close.bind(
            "<Enter>", lambda e: btn_close.config(bg=ACCENT_DANGER, fg="white")
        )
        btn_close.bind(
            "<Leave>",
            lambda e: btn_close.config(bg=BG_TITLEBAR, fg=TEXT_SECONDARY),
        )

        btn_min = tk.Button(
            title_bar,
            text="—",
            command=self._minimize_window,
            bg=BG_TITLEBAR,
            fg=TEXT_SECONDARY,
            activebackground=BG_INPUT,
            activeforeground=ACCENT_CYAN,
            font=("Consolas", 10, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            width=4,
            cursor="hand2",
        )
        btn_min.pack(side="right", fill="y")
        btn_min.bind(
            "<Enter>", lambda e: btn_min.config(bg=BG_INPUT, fg=ACCENT_CYAN)
        )
        btn_min.bind(
            "<Leave>",
            lambda e: btn_min.config(bg=BG_TITLEBAR, fg=TEXT_SECONDARY),
        )

        tk.Frame(main_border, bg=BORDER_COLOR, height=1).pack(fill="x")

        # ================= MAIN CONTAINER =================
        container = tk.Frame(main_border, bg=BG_MAIN, padx=18, pady=14)
        container.pack(fill="both", expand=True)

        # --- SECTION 01: DIRECTORIES ---
        self._create_section_header(container, "01 // DIRECTORY CONFIGURATION")
        panel_paths = tk.Frame(
            container,
            bg=BG_PANEL,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=12,
            pady=12,
        )
        panel_paths.pack(fill="x", pady=(4, 12))
        panel_paths.columnconfigure(0, weight=1)

        tk.Label(
            panel_paths,
            text="SOURCE DIRECTORY (.IPS)",
            bg=BG_PANEL,
            fg=TEXT_SECONDARY,
            font=("Consolas", 8, "bold"),
        ).grid(row=0, column=0, sticky="w")

        self.entry_in = tk.Entry(
            panel_paths,
            textvariable=self.input_dir,
            state="readonly",
            readonlybackground=BG_INPUT,
            fg=TEXT_PRIMARY,
            font=("Consolas", 9),
            relief="flat",
            highlightbackground=BORDER_COLOR,
            highlightcolor=BORDER_COLOR,
            highlightthickness=1,
        )
        self.entry_in.grid(
            row=1, column=0, sticky="ew", padx=(0, 10), pady=(3, 10), ipady=5
        )

        self._create_cyber_button(
            panel_paths, "BROWSE", self._select_input, width=12
        ).grid(row=1, column=1, pady=(3, 10))

        tk.Label(
            panel_paths,
            text="TARGET DIRECTORY (.TXT)",
            bg=BG_PANEL,
            fg=TEXT_SECONDARY,
            font=("Consolas", 8, "bold"),
        ).grid(row=2, column=0, sticky="w")

        self.entry_out = tk.Entry(
            panel_paths,
            textvariable=self.output_dir,
            state="readonly",
            readonlybackground=BG_INPUT,
            fg=TEXT_PRIMARY,
            font=("Consolas", 9),
            relief="flat",
            highlightbackground=BORDER_COLOR,
            highlightcolor=BORDER_COLOR,
            highlightthickness=1,
        )
        self.entry_out.grid(
            row=3, column=0, sticky="ew", padx=(0, 10), pady=(3, 0), ipady=5
        )

        self._create_cyber_button(
            panel_paths, "BROWSE", self._select_output, width=12
        ).grid(row=3, column=1, pady=(3, 0))

        # --- SECTION 02: PARAMETERS ---
        self._create_section_header(container, "02 // EXECUTION PARAMETERS")
        panel_opts = tk.Frame(
            container,
            bg=BG_PANEL,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        panel_opts.pack(fill="x", pady=(4, 14))

        CyberCheckbox(
            panel_opts,
            text="RECURSIVE SCAN (Include all subdirectories)",
            variable=self.search_subfolders,
        ).pack(fill="x")

        CyberCheckbox(
            panel_opts,
            text="CONSOLIDATE OUTPUT (Merge all logs into single timestamped file)",
            variable=self.extract_one_txt,
        ).pack(fill="x", pady=(4, 0))

        # --- ACTION TRIGGER ---
        self.btn_convert = tk.Button(
            container,
            text="► INITIATE CONVERSION",
            font=("Consolas", 10, "bold"),
            bg=ACCENT_CYAN,
            fg="#05070A",
            activebackground=ACCENT_CYAN_HOVER,
            activeforeground="#05070A",
            relief="flat",
            cursor="hand2",
            height=2,
            command=self._start_conversion,
        )
        self.btn_convert.pack(fill="x", pady=(0, 14))
        self.btn_convert.bind(
            "<Enter>",
            lambda e: self.btn_convert.config(bg=ACCENT_CYAN_HOVER)
            if not self.is_running
            else None,
        )
        self.btn_convert.bind(
            "<Leave>",
            lambda e: self.btn_convert.config(bg=ACCENT_CYAN)
            if not self.is_running
            else None,
        )

        # --- SECTION 03: TELEMETRY LOG ---
        header_log = self._create_section_header(container, "03 // SYSTEM TELEMETRY")
        btn_clear = tk.Label(
            header_log,
            text="[CLEAR LOG]",
            bg=BG_MAIN,
            fg=TEXT_SECONDARY,
            font=("Consolas", 8),
            cursor="hand2",
        )
        btn_clear.pack(side="right")
        btn_clear.bind("<Button-1>", lambda e: self._clear_log())
        btn_clear.bind("<Enter>", lambda e: btn_clear.config(fg=ACCENT_CYAN))
        btn_clear.bind("<Leave>", lambda e: btn_clear.config(fg=TEXT_SECONDARY))

        panel_log = tk.Frame(
            container,
            bg=BG_PANEL,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=6,
            pady=6,
        )
        panel_log.pack(fill="both", expand=True, pady=(4, 0))

        self.log_area = tk.Text(
            panel_log,
            height=7,
            state="disabled",
            bg=BG_TITLEBAR,
            fg=ACCENT_CYAN,
            font=("Consolas", 9),
            relief="flat",
            insertbackground=ACCENT_CYAN,
            padx=8,
            pady=6,
        )
        self.log_area.tag_config("info", foreground=ACCENT_CYAN)
        self.log_area.tag_config("warn", foreground=ACCENT_WARN)
        self.log_area.tag_config("error", foreground=ACCENT_DANGER)
        self.log_area.tag_config("success", foreground=ACCENT_SUCCESS)

        scrollbar = tk.Scrollbar(
            panel_log,
            command=self.log_area.yview,
            bg=BG_PANEL,
            troughcolor=BG_TITLEBAR,
            relief="flat",
        )
        self.log_area.config(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.log_area.pack(side="left", fill="both", expand=True)

        self._log("SYSTEM READY. Awaiting directory selection...")

    def _create_section_header(self, parent: tk.Widget, title_text: str) -> tk.Frame:
        frame = tk.Frame(parent, bg=BG_MAIN)
        frame.pack(fill="x")
        tk.Label(
            frame,
            text=title_text,
            bg=BG_MAIN,
            fg=ACCENT_CYAN,
            font=("Consolas", 8, "bold"),
        ).pack(side="left")
        return frame

    def _create_cyber_button(
        self, parent: tk.Widget, text: str, command, width: int = 10
    ) -> tk.Button:
        btn = tk.Button(
            parent,
            text=text,
            width=width,
            command=command,
            bg=BG_INPUT,
            fg=ACCENT_CYAN,
            activebackground=ACCENT_CYAN,
            activeforeground=BG_TITLEBAR,
            font=("Consolas", 8, "bold"),
            relief="flat",
            highlightbackground=ACCENT_CYAN,
            highlightthickness=1,
            cursor="hand2",
            pady=3,
        )
        btn.bind("<Enter>", lambda e: btn.config(bg=ACCENT_CYAN, fg=BG_TITLEBAR))
        btn.bind("<Leave>", lambda e: btn.config(bg=BG_INPUT, fg=ACCENT_CYAN))
        return btn

    def _select_input(self) -> None:
        folder = filedialog.askdirectory(title="Select Source Directory (.ips)")
        if folder:
            self.input_dir.set(folder)
            self.entry_in.config(
                highlightbackground=BORDER_COLOR, highlightcolor=BORDER_COLOR
            )
            self.entry_in.xview_moveto(1.0)
            self._log(f"SOURCE SET: {folder}")

    def _select_output(self) -> None:
        folder = filedialog.askdirectory(title="Select Target Directory (.txt)")
        if folder:
            self.output_dir.set(folder)
            self.entry_out.config(
                highlightbackground=BORDER_COLOR, highlightcolor=BORDER_COLOR
            )
            self.entry_out.xview_moveto(1.0)
            self._log(f"TARGET SET: {folder}")

    def _clear_log(self) -> None:
        if self.is_running:
            return
        self.log_area.config(state="normal")
        self.log_area.delete("1.0", tk.END)
        self.log_area.config(state="disabled")

    def _log(self, message: str, level: str = "info") -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] > {message}\n"

        def _append() -> None:
            self.log_area.config(state="normal")
            self.log_area.insert(tk.END, formatted, level)
            self.log_area.see(tk.END)
            self.log_area.config(state="disabled")

        self.root.after(0, _append)

    @staticmethod
    def _read_file_safe(filepath: Path) -> str:
        """Reads text content safely using UTF-8 with replacement fallback."""
        for enc in ("utf-8", "utf-8-sig"):
            try:
                return filepath.read_text(encoding=enc)
            except UnicodeDecodeError:
                continue
        return filepath.read_text(encoding="utf-8", errors="replace")

    @staticmethod
    def _get_exact_date(filepath: Path) -> str:
        """Returns file modification timestamp formatted as YYYY-MM-DD HH:MM:SS."""
        timestamp = filepath.stat().st_mtime
        return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")

    def _start_conversion(self) -> None:
        if self.is_running:
            return

        in_path = self.input_dir.get().strip()
        out_path = self.output_dir.get().strip()

        missing = []
        if not in_path:
            self.entry_in.config(
                highlightbackground=ACCENT_DANGER, highlightcolor=ACCENT_DANGER
            )
            missing.append("Source Directory (.IPS)")
        if not out_path:
            self.entry_out.config(
                highlightbackground=ACCENT_DANGER, highlightcolor=ACCENT_DANGER
            )
            missing.append("Target Directory (.TXT)")

        if missing:
            missing_str = " & ".join(missing)
            self._log(f"VALIDATION ERROR: Missing {missing_str}.", level="error")
            self._show_dialog(
                "MISSING PARAMETERS",
                f"Please specify: {missing_str} before initiating conversion.",
                kind="warning",
            )
            return

        self.is_running = True
        self.btn_convert.config(
            state="disabled",
            text="◈ PROCESSING DATA...",
            bg=BORDER_COLOR,
            fg=TEXT_SECONDARY,
        )

        self.log_area.config(state="normal")
        self.log_area.delete("1.0", tk.END)
        self.log_area.config(state="disabled")

        threading.Thread(
            target=self._process_files, args=(in_path, out_path), daemon=True
        ).start()

    def _process_files(self, in_path: str, out_path: str) -> None:
        try:
            in_root = Path(in_path)
            out_root = Path(out_path)

            if not in_root.is_dir():
                self._log(
                    "ERROR: Source directory does not exist or is inaccessible.",
                    level="error",
                )
                self.root.after(
                    0,
                    lambda: self._show_dialog(
                        "SOURCE ERROR",
                        "The selected source directory no longer exists or cannot be accessed.",
                        kind="error",
                    ),
                )
                return

            use_subfolders = self.search_subfolders.get()
            merge_to_one = self.extract_one_txt.get()

            self._log(f"SCANNING DIRECTORY: {in_root}")

            iterator = in_root.rglob("*") if use_subfolders else in_root.glob("*")
            ips_files = sorted(
                p for p in iterator if p.is_file() and p.suffix.lower() == ".ips"
            )

            total = len(ips_files)
            if total == 0:
                self._log("ABORTED: Zero .ips files detected.", level="warn")
                self.root.after(
                    0,
                    lambda: self._show_dialog(
                        "SCAN COMPLETE",
                        "No .ips files were found in the selected directory.",
                        kind="info",
                    ),
                )
                return

            self._log(f"DETECTED {total} FILE(S). Initiating extraction...")
            out_root.mkdir(parents=True, exist_ok=True)

            processed = 0
            skipped = 0

            if merge_to_one:
                timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                merged_file_path = out_root / f"merged_ips_{timestamp_str}.txt"

                with open(merged_file_path, "w", encoding="utf-8") as out_f:
                    for idx, file_path in enumerate(ips_files, 1):
                        try:
                            content = self._read_file_safe(file_path)
                            exact_date = self._get_exact_date(file_path)

                            header = f"============ {file_path.name} === {exact_date} ====\n\n"
                            out_f.write(header)
                            out_f.write(content.strip() + "\n\n\n")
                            processed += 1
                        except OSError as file_err:
                            skipped += 1
                            self._log(
                                f"WARN: Skipped {file_path.name} ({file_err})",
                                level="warn",
                            )

                        if idx % 250 == 0 or idx == total:
                            self._log(f"PROGRESS: {idx}/{total} files scanned...")

                self._log(f"SAVED: {merged_file_path.name}", level="success")

            else:
                for idx, file_path in enumerate(ips_files, 1):
                    try:
                        content = self._read_file_safe(file_path)
                        rel_path = file_path.relative_to(in_root)
                        target_path = (out_root / rel_path).with_suffix(".txt")
                        target_path.parent.mkdir(parents=True, exist_ok=True)

                        target_path.write_text(content, encoding="utf-8")
                        processed += 1
                    except OSError as file_err:
                        skipped += 1
                        self._log(
                            f"WARN: Skipped {file_path.name} ({file_err})",
                            level="warn",
                        )

                    if idx % 250 == 0 or idx == total:
                        self._log(f"PROGRESS: {idx}/{total} files scanned...")

            summary = f"Processed: {processed} | Skipped: {skipped}"
            self._log(f"OPERATION COMPLETE. {summary}", level="success")

            self.root.after(
                0,
                lambda: self._show_dialog(
                    "OPERATION COMPLETE",
                    f"Conversion finished.\n\nProcessed files: {processed}\nSkipped files: {skipped}",
                    kind="info",
                ),
            )

        except Exception as e:
            self._log(f"CRITICAL ERROR: {e}", level="error")
            self.root.after(
                0,
                lambda err=e: self._show_dialog(
                    "EXECUTION FAILURE",
                    f"An unexpected error occurred:\n{err}",
                    kind="error",
                ),
            )

        finally:
            self.root.after(0, self._reset_ui)

    def _reset_ui(self) -> None:
        self.is_running = False
        self.btn_convert.config(
            state="normal",
            text="► INITIATE CONVERSION",
            bg=ACCENT_CYAN,
            fg="#05070A",
        )


def main() -> None:
    enable_dpi_awareness()
    root = tk.Tk()
    IPSConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()