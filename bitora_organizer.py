"""Bitora File Organizer
A safe, preview-first file organizer built with Python's standard library.

Run: python bitora_organizer.py
"""
from __future__ import annotations

import shutil
import tkinter as tk
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

APP_TITLE = "Bitora File Organizer"
APP_VERSION = "0.2"

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tif", ".tiff", ".svg", ".heic"},
    "Videos": {".mp4", ".mov", ".mkv", ".avi", ".webm", ".wmv", ".m4v"},
    "Audio": {".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a", ".wma"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx", ".csv", ".ppt", ".pptx", ".md"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".yaml", ".yml", ".java", ".c", ".cpp", ".cs", ".php", ".go", ".rs", ".sh"},
    "Installers": {".exe", ".msi", ".dmg", ".pkg", ".deb", ".rpm", ".apk"},
}


@dataclass(frozen=True)
class MovePlan:
    source: Path
    destination: Path
    status: str


def category_for(path: Path) -> str:
    suffix = path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if suffix in extensions:
            return category
    return "Others"


def unique_destination(destination: Path) -> Path:
    """Return a non-existing destination without overwriting existing files."""
    if not destination.exists():
        return destination
    parent, stem, suffix = destination.parent, destination.stem, destination.suffix
    counter = 1
    while True:
        candidate = parent / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def build_plan(folder: Path) -> list[MovePlan]:
    """Plan moves for immediate files only; never recurse into subfolders."""
    plan: list[MovePlan] = []
    for item in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        if not item.is_file() or item.name.startswith("."):
            continue
        target_dir = folder / category_for(item)
        destination = unique_destination(target_dir / item.name)
        status = "Ready" if not (target_dir / item.name).exists() else "Rename to avoid overwrite"
        plan.append(MovePlan(item, destination, status))
    return plan


class OrganizerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("900x590")
        self.minsize(720, 470)
        self.configure(bg="#f5f7fb")
        self.selected_folder: Path | None = None
        self.current_plan: list[MovePlan] = []
        self._build_ui()

    def _build_ui(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=8)

        header = tk.Frame(self, bg="#ffffff", padx=22, pady=18)
        header.pack(fill="x", padx=18, pady=(18, 10))
        tk.Label(header, text="BITORA", bg="#ffffff", fg="#159c9b", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Label(header, text="File Organizer", bg="#ffffff", fg="#252a40", font=("Segoe UI", 23, "bold")).pack(anchor="w", pady=(2, 0))
        tk.Label(header, text="مرتب‌سازی فایل‌ها، با پیش‌نمایش و کنترل کامل شما", bg="#ffffff", fg="#626b7d", font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 0))

        controls = tk.Frame(self, bg="#f5f7fb")
        controls.pack(fill="x", padx=18, pady=5)
        self.folder_var = tk.StringVar(value="هنوز پوشه‌ای انتخاب نشده است")
        tk.Label(controls, textvariable=self.folder_var, bg="#f5f7fb", fg="#454d60", anchor="w", font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, padx=(4, 10))
        ttk.Button(controls, text="انتخاب پوشه", command=self.choose_folder).pack(side="right")

        panel = tk.Frame(self, bg="#ffffff", padx=14, pady=12)
        panel.pack(fill="both", expand=True, padx=18, pady=10)
        tk.Label(panel, text="پیش‌نمایش عملیات", bg="#ffffff", fg="#252a40", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 9))
        columns = ("filename", "category", "status")
        self.tree = ttk.Treeview(panel, columns=columns, show="headings")
        self.tree.heading("filename", text="نام فایل")
        self.tree.heading("category", text="دسته‌بندی")
        self.tree.heading("status", text="وضعیت")
        self.tree.column("filename", width=430, anchor="w")
        self.tree.column("category", width=150, anchor="center")
        self.tree.column("status", width=190, anchor="center")
        scrollbar = ttk.Scrollbar(panel, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        footer = tk.Frame(self, bg="#f5f7fb")
        footer.pack(fill="x", padx=18, pady=(0, 18))
        self.summary_var = tk.StringVar(value="برای شروع یک پوشه انتخاب کنید.")
        tk.Label(footer, textvariable=self.summary_var, bg="#f5f7fb", fg="#626b7d", font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True)
        self.organize_button = ttk.Button(footer, text="اجرای مرتب‌سازی", style="Accent.TButton", command=self.organize, state="disabled")
        self.organize_button.pack(side="right")

    def choose_folder(self) -> None:
        chosen = filedialog.askdirectory(title="پوشه موردنظر را انتخاب کنید")
        if not chosen:
            return
        self.selected_folder = Path(chosen).resolve()
        self.folder_var.set(str(self.selected_folder))
        self.refresh_preview()

    def refresh_preview(self) -> None:
        if self.selected_folder is None:
            return
        self.current_plan = build_plan(self.selected_folder)
        for row in self.tree.get_children():
            self.tree.delete(row)
        for item in self.current_plan:
            self.tree.insert("", "end", values=(item.source.name, item.destination.parent.name, item.status))
        self.summary_var.set(f"{len(self.current_plan)} فایل برای بررسی پیدا شد. پوشه‌های داخلی دست‌نخورده می‌مانند.")
        self.organize_button.configure(state="normal" if self.current_plan else "disabled")

    def organize(self) -> None:
        if self.selected_folder is None:
            return

        # Refresh the plan immediately before asking for confirmation. This keeps
        # the confirmed file count aligned with the files that will be processed.
        execution_plan = build_plan(self.selected_folder)
        if not execution_plan:
            self.refresh_preview()
            return

        count = len(execution_plan)
        confirmed = messagebox.askyesno(
            "تأیید نهایی",
            f"قرار است {count} فایل در پوشه‌های دسته‌بندی‌شده داخل همین مسیر جابه‌جا شوند.\n\n"
            "هیچ فایلی بازنویسی نمی‌شود و پوشه‌های داخلی بررسی نمی‌شوند.\n\nآیا ادامه می‌دهید؟",
        )
        if not confirmed:
            self.refresh_preview()
            return

        moved = 0
        errors: list[str] = []
        for item in execution_plan:
            try:
                # A file may have been removed or changed after the preview.
                if not item.source.is_file():
                    errors.append(f"{item.source.name}: فایل دیگر در مسیر مبدأ وجود ندارد.")
                    continue
                item.destination.parent.mkdir(parents=True, exist_ok=True)
                destination = unique_destination(item.destination)
                shutil.move(str(item.source), str(destination))
                moved += 1
            except OSError as exc:
                errors.append(f"{item.source.name}: {exc}")

        self.refresh_preview()
        message = f"مرتب‌سازی تمام شد.\n{moved} فایل جابه‌جا شد."
        if errors:
            message += f"\n{len(errors)} خطا رخ داد؛ جزئیات در پنجره برنامه نمایش داده می‌شود."
            self.summary_var.set("خطاها: " + " | ".join(errors[:3]))
        else:
            self.summary_var.set(f"عملیات موفق: {moved} فایل جابه‌جا شد.")
        messagebox.showinfo("گزارش عملیات", message)


if __name__ == "__main__":
    OrganizerApp().mainloop()
