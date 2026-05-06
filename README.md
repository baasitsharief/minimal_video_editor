# Minimal Video Editor

A beautifully minimal, lightning-fast video editor built with Python, PySide6, and FFmpeg. This tool is designed to do exactly one thing perfectly: **frame-accurate video trimming**.

It provides a sleek dark-mode UI where you can playback your video (with audio), visually select your start and end times, and seamlessly export a trimmed copy.

## Features
- **Native Video & Audio Playback**: Smooth, hardware-accelerated playback with play/pause and mute/unmute controls.
- **Visual Scrubber**: A timeline scrubber that lets you accurately seek to specific frames.
- **Frame-Accurate Trimming**: Re-encodes the specific clip for perfect alignment with your timestamps (no keyframe jumping!).
- **Fast Seeking**: Utilizes FFmpeg's input-seeking mechanisms for fast and efficient cuts.
- **Modern Minimal UI**: A clean, distraction-free interface utilizing Qt Style Sheets.

## Prerequisites

To run this application, you need to have **FFmpeg** installed on your system.

### Installing FFmpeg (Windows)
The easiest way is using a package manager like [winget](https://learn.microsoft.com/en-us/windows/package-manager/winget/) or [Scoop](https://scoop.sh/).

**Using winget:**
```bash
winget install -e --id Gyan.FFmpeg
```
*(Make sure to restart your terminal after installing so the `ffmpeg` command is available in your PATH).*

## Setup Instructions

This project uses [uv](https://github.com/astral-sh/uv) for fast and reliable dependency management.

1. **Install `uv`** (if you don't have it already):
   ```bash
   # On Windows (PowerShell)
   irm https://astral.sh/uv/install.ps1 | iex
   ```

2. **Clone the repository and enter the directory**:
   ```bash
   git clone <your-repo-url>
   cd minimal_video_editor
   ```

3. **Install dependencies**:
   ```bash
   uv sync
   ```
   *(This will automatically install PySide6 into a virtual environment).*

## Usage

Start the application using `uv`:

```bash
uv run main.py
```

### How to Trim a Video
1. Click **Select Video** and load an `.mp4`, `.mkv`, `.avi`, `.mov`, or `.webm` file.
2. The video will appear paused. You can use the Play/Pause and Mute buttons below it.
3. Drag the timeline slider to find the point where you want your video to begin.
4. Click **Set Start Time**.
5. Drag the timeline slider to the point where you want the video to end.
6. Click **Set End Time**.
7. Click **Trim and Save**.

The application will process the cut and automatically save a new file named `your_video_trimmed.mp4` in the exact same directory as your original file.
