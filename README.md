# AI Video Editor

A small, Windows-friendly desktop application that trims an MP4 to a chosen
duration. The first version deliberately does **not** use AI: it invokes FFmpeg
locally and writes `output.mp4` beside the source video.

## Features

- Modern, uncluttered Tkinter interface
- Drag-and-drop MP4 selection (plus a conventional file picker)
- Configurable target duration, defaulting to 40 seconds
- Responsive background processing and clear success/error messages
- A separated FFmpeg service that is easy to replace or extend later

## Installation (Windows)

1. Install [Python 3.11 or newer](https://www.python.org/downloads/windows/).
   During setup, enable **Add Python to PATH**.
2. Install [FFmpeg](https://www.ffmpeg.org/download.html) and add its `bin`
   directory to the Windows `PATH`. Open a new PowerShell window and verify:

   ```powershell
   ffmpeg -version
   ```

3. Download or clone this repository, then open PowerShell in its directory.
4. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

5. Install the Python dependency and run the app:

   ```powershell
   py -m pip install -r requirements.txt
   py main.py
   ```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process
Bypass` in that window first.

## Usage

1. Drop an `.mp4` onto the drop area, or click **Browse video**.
2. Enter a positive target duration in seconds (the default is `40`).
3. Click **Start**. Existing `output.mp4` files are replaced after a successful
   conversion; the original input remains unchanged.

FFmpeg re-encodes video to H.264 and audio to AAC for accurate, broadly
compatible output. Processing can therefore take a little while for large
files.

## Development

Run the unit tests without opening the GUI:

```powershell
py -m unittest discover -s tests
```

The UI lives in `ai_video_editor/app.py`, while all media work is isolated in
`ai_video_editor/ffmpeg_service.py` for straightforward future expansion.
