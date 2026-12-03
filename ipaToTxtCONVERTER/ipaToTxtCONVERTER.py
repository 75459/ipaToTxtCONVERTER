import os
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext


class IPSConverterApp:

    def __init__(self, root):
        self.root = root
        self.root.title("IPS to TXT Converter")
        self.root.geometry("620x460")
        self.root.resizable(False, False)

        # Zmienne stanu
        self.input_dir = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.search_subfolders = tk.BooleanVar(value=True)
        self.extract_one_txt = tk.BooleanVar(value=False)
        self.is_running = False

        self._build_ui()

    def _build_ui(self):
        pad_opts = {"padx": 12, "pady": 6}

        # --- Sekcja wyboru folderów ---
        frame_paths = tk.LabelFrame(
            self.root, text="Foldery", padx=10, pady=10
        )
        frame_paths.pack(fill="x", **pad_opts)

        # Folder wejściowy
        tk.Label(frame_paths, text="Folder wejściowy (.ips):").grid(
            row=0, column=0, sticky="w"
        )
        tk.Entry(
            frame_paths, textvariable=self.input_dir, width=52, state="readonly"
        ).grid(row=1, column=0, padx=(0, 8), pady=(2, 8))
        tk.Button(
            frame_paths,
            text="Wybierz...",
            width=12,
            command=self._select_input,
        ).grid(row=1, column=1, pady=(2, 8))

        # Folder wyjściowy
        tk.Label(frame_paths, text="Folder wyjściowy (.txt):").grid(
            row=2, column=0, sticky="w"
        )
        tk.Entry(
            frame_paths,
            textvariable=self.output_dir,
            width=52,
            state="readonly",
        ).grid(row=3, column=0, padx=(0, 8), pady=(2, 2))
        tk.Button(
            frame_paths,
            text="Wybierz...",
            width=12,
            command=self._select_output,
        ).grid(row=3, column=1, pady=(2, 2))

        # --- Sekcja opcji ---
        frame_opts = tk.LabelFrame(self.root, text="Opcje", padx=10, pady=8)
        frame_opts.pack(fill="x", **pad_opts)

        tk.Checkbutton(
            frame_opts,
            text="Search subfolders (przeszukuj podfoldery)",
            variable=self.search_subfolders,
        ).pack(anchor="w")

        tk.Checkbutton(
            frame_opts,
            text="Extract in to one txt (połącz wszystko w jeden plik wynikowy)",
            variable=self.extract_one_txt,
        ).pack(anchor="w", pady=(4, 0))

        # --- Przycisk startu ---
        self.btn_convert = tk.Button(
            self.root,
            text="KONWERTUJ",
            font=("Segoe UI", 10, "bold"),
            bg="#2b7de9",
            fg="white",
            height=2,
            command=self._start_conversion,
        )
        self.btn_convert.pack(fill="x", padx=12, pady=8)

        # --- Okno logów ---
        frame_log = tk.LabelFrame(self.root, text="Status", padx=8, pady=6)
        frame_log.pack(fill="both", expand=True, **pad_opts)

        self.log_area = scrolledtext.ScrolledText(
            frame_log, height=8, state="disabled", font=("Consolas", 9)
        )
        self.log_area.pack(fill="both", expand=True)

    def _select_input(self):
        folder = filedialog.askdirectory(title="Wybierz folder z plikami .ips")
        if folder:
            self.input_dir.set(folder)

    def _select_output(self):
        folder = filedialog.askdirectory(title="Wybierz folder docelowy")
        if folder:
            self.output_dir.set(folder)

    def _log(self, message):
        self.log_area.config(state="normal")
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state="disabled")

    def _read_file_safe(self, filepath):
        """Próbuje odczytać plik w kilku popularnych kodowaniach."""
        encodings = ["utf-8", "cp1250", "latin-1"]
        for enc in encodings:
            try:
                with open(filepath, "r", encoding=enc) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        # Ostateczność: odczyt binarny z ignorowaniem błędów
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    def _get_exact_date(self, filepath):
        """Zwraca dokładną datę modyfikacji pliku w formacie RRRR-MM-DD GG:MM:SS."""
        timestamp = os.path.getmtime(filepath)
        return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")

    def _start_conversion(self):
        if self.is_running:
            return

        in_path = self.input_dir.get()
        out_path = self.output_dir.get()

        if not in_path or not out_path:
            messagebox.showwarning(
                "Brak ścieżek", "Wskaż zarówno folder wejściowy, jak i wyjściowy."
            )
            return

        self.is_running = True
        self.btn_convert.config(state="disabled", text="PRZETWARZANIE...")
        self.log_area.config(state="normal")
        self.log_area.delete(1.0, tk.END)
        self.log_area.config(state="disabled")

        # Uruchomienie w osobnym wątku, aby nie zamrozić GUI
        threading.Thread(
            target=self._process_files, args=(in_path, out_path), daemon=True
        ).start()

    def _process_files(self, in_path, out_path):
        try:
            in_root = Path(in_path)
            out_root = Path(out_path)
            use_subfolders = self.search_subfolders.get()
            merge_to_one = self.extract_one_txt.get()

            self._log(f"Skanowanie folderu: {in_root}...")

            if use_subfolders:
                ips_files = [
                    p
                    for p in in_root.rglob("*")
                    if p.is_file() and p.suffix.lower() == ".ips"
                ]
            else:
                ips_files = [
                    p
                    for p in in_root.glob("*")
                    if p.is_file() and p.suffix.lower() == ".ips"
                ]

            # Sortowanie alfabetyczne ścieżek
            ips_files.sort()

            total = len(ips_files)
            if total == 0:
                self._log("Nie znaleziono żadnych plików .ips.")
                messagebox.showinfo(
                    "Informacja", "Nie znaleziono plików .ips w wybranej lokalizacji."
                )
                return

            self._log(f"Znaleziono plików: {total}. Rozpoczynam konwersję...")

            if merge_to_one:
                timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                merged_file_path = out_root / f"merged_ips_{timestamp_str}.txt"

                with open(merged_file_path, "w", encoding="utf-8") as out_f:
                    for idx, file_path in enumerate(ips_files, 1):
                        content = self._read_file_safe(file_path)
                        exact_date = self._get_exact_date(file_path)

                        header = f"============ {file_path.name} === {exact_date} ====\n\n"
                        out_f.write(header)
                        out_f.write(content.strip() + "\n\n\n")

                        if idx % 250 == 0 or idx == total:
                            self._log(f"Przetworzono {idx}/{total}...")

                self._log(f"Zakończono! Zapisano do: {merged_file_path.name}")

            else:
                for idx, file_path in enumerate(ips_files, 1):
                    content = self._read_file_safe(file_path)

                    # Zachowanie struktury podfolderów w folderze wyjściowym
                    rel_path = file_path.relative_to(in_root)
                    target_path = (out_root / rel_path).with_suffix(".txt")
                    target_path.parent.mkdir(parents=True, exist_ok=True)

                    with open(target_path, "w", encoding="utf-8") as out_f:
                        out_f.write(content)

                    if idx % 250 == 0 or idx == total:
                        self._log(f"Przetworzono {idx}/{total}...")

                self._log("Zakończono konwersję wszystkich plików!")

            messagebox.showinfo(
                "Sukces", f"Konwersja zakończona pomyślnie.\nPrzetworzono plików: {total}"
            )

        except Exception as e:
            self._log(f"BŁĄD: {str(e)}")
            messagebox.showerror("Błąd krytyczny", f"Wystąpił błąd:\n{str(e)}")

        finally:
            self.root.after(0, self._reset_ui)

    def _reset_ui(self):
        self.is_running = False
        self.btn_convert.config(state="normal", text="KONWERTUJ")


if __name__ == "__main__":
    root = tk.Tk()
    app = IPSConverterApp(root)
    root.mainloop()