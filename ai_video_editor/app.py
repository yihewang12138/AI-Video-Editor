"""Tkinter user interface for AI Video Editor."""

from __future__ import annotations

from pathlib import Path
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from tkinterdnd2 import DND_FILES, TkinterDnD

from .ffmpeg_service import trim_video, validate_input


class VideoEditorApp:
    """Main application window."""

    def __init__(self, root: TkinterDnD.Tk) -> None:
        self.root = root
        self.video_path: Path | None = None
        self.duration = tk.StringVar(value="40")
        self.file_label = tk.StringVar(value="Drop an MP4 video here")
        self.status = tk.StringVar(value="Ready")

        self._configure_window()
        self._build_interface()

    def _configure_window(self) -> None:
        self.root.title("AI Video Editor")
        self.root.geometry("720x520")
        self.root.minsize(620, 480)
        self.root.configure(bg="#0f172a")

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("App.TFrame", background="#0f172a")
        style.configure("Card.TFrame", background="#1e293b")
        style.configure(
            "Title.TLabel", background="#0f172a", foreground="#f8fafc",
            font=("Segoe UI Semibold", 25)
        )
        style.configure(
            "Subtitle.TLabel", background="#0f172a", foreground="#94a3b8",
            font=("Segoe UI", 11)
        )
        style.configure(
            "Card.TLabel", background="#1e293b", foreground="#e2e8f0",
            font=("Segoe UI", 11)
        )
        style.configure(
            "Accent.TButton", background="#6366f1", foreground="white",
            borderwidth=0, padding=(22, 11), font=("Segoe UI Semibold", 11)
        )
        style.map("Accent.TButton", background=[("active", "#818cf8"), ("disabled", "#475569")])
        style.configure("Secondary.TButton", padding=(14, 8), font=("Segoe UI", 10))

    def _build_interface(self) -> None:
        container = ttk.Frame(self.root, style="App.TFrame", padding=36)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="AI Video Editor", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            container,
            text="Quickly trim the beginning of a video with FFmpeg.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 24))

        card = ttk.Frame(container, style="Card.TFrame", padding=24)
        card.pack(fill="both", expand=True)

        self.drop_zone = tk.Label(
            card,
            textvariable=self.file_label,
            bg="#162033",
            fg="#cbd5e1",
            activebackground="#253451",
            font=("Segoe UI Semibold", 12),
            relief="flat",
            bd=0,
            height=7,
            cursor="hand2",
            wraplength=520,
        )
        self.drop_zone.pack(fill="x")
        self.drop_zone.drop_target_register(DND_FILES)
        self.drop_zone.dnd_bind("<<Drop>>", self._on_drop)
        self.drop_zone.bind("<Button-1>", lambda _event: self._browse())

        ttk.Button(card, text="Browse video", style="Secondary.TButton", command=self._browse).pack(pady=(14, 20))

        duration_row = ttk.Frame(card, style="Card.TFrame")
        duration_row.pack(fill="x")
        ttk.Label(duration_row, text="Target duration (seconds)", style="Card.TLabel").pack(side="left")
        self.duration_entry = ttk.Entry(duration_row, textvariable=self.duration, width=12, justify="center")
        self.duration_entry.pack(side="right")

        self.start_button = ttk.Button(card, text="Start", style="Accent.TButton", command=self._start)
        self.start_button.pack(fill="x", pady=(25, 12))
        ttk.Label(card, textvariable=self.status, style="Card.TLabel", anchor="center").pack(fill="x")

    def _browse(self) -> None:
        selected = filedialog.askopenfilename(
            title="Choose an MP4 video", filetypes=[("MP4 videos", "*.mp4")]
        )
        if selected:
            self._select_video(Path(selected))

    def _on_drop(self, event: tk.Event) -> None:
        paths = self.root.tk.splitlist(event.data)
        if paths:
            self._select_video(Path(paths[0]))

    def _select_video(self, path: Path) -> None:
        if path.suffix.lower() != ".mp4":
            messagebox.showerror("Unsupported file", "Please choose an MP4 video.")
            return
        self.video_path = path
        self.file_label.set(f"Selected\n{path.name}")
        self.status.set("Ready to trim")

    def _start(self) -> None:
        if self.video_path is None:
            messagebox.showwarning("No video selected", "Drop or browse for an MP4 video first.")
            return
        try:
            duration = float(self.duration.get())
            validate_input(self.video_path, duration)
        except ValueError as error:
            messagebox.showerror("Check your settings", str(error))
            return

        self.start_button.configure(state="disabled")
        self.duration_entry.configure(state="disabled")
        self.status.set("Processing…")
        threading.Thread(target=self._process, args=(self.video_path, duration), daemon=True).start()

    def _process(self, video_path: Path, duration: float) -> None:
        try:
            output = trim_video(video_path, duration)
        except (ValueError, RuntimeError) as error:
            self.root.after(0, self._finish_error, str(error))
        else:
            self.root.after(0, self._finish_success, output)

    def _reset_controls(self) -> None:
        self.start_button.configure(state="normal")
        self.duration_entry.configure(state="normal")

    def _finish_success(self, output: Path) -> None:
        self._reset_controls()
        self.status.set("Complete")
        messagebox.showinfo("Video saved", f"Your trimmed video was saved to:\n{output}")

    def _finish_error(self, details: str) -> None:
        self._reset_controls()
        self.status.set("Something went wrong")
        messagebox.showerror("Unable to process video", details)


def run() -> None:
    """Create and run the application."""
    root = TkinterDnD.Tk()
    VideoEditorApp(root)
    root.mainloop()
