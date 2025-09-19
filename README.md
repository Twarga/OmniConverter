# OmniConverter ✨

## Universal Media Converter 🚀

OmniConverter is a versatile desktop application built with Python's Tkinter and ttkbootstrap, designed to simplify your media conversion tasks. It provides a user-friendly graphical interface to convert images, videos, and audio files between various formats, with advanced options for resizing, compression, and metadata editing.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-lightgrey?style=for-the-badge)
![ttkbootstrap](https://img.shields.io/badge/Theme-ttkbootstrap-purple?style=for-the-badge)
![FFmpeg](https://img.shields.io/badge/Media%20Engine-FFmpeg-green?style=for-the-badge)

## Features 🌟

*   **Image Conversion:** 🖼️
    *   Convert images between JPEG, PNG, WEBP, GIF, BMP, and TIFF formats.
    *   Adjust image quality for JPEG/WEBP formats.
    *   Resize images to custom width and height without cropping.
    *   Optimize image file size (for PNG, JPEG, WEBP).
    *   Edit EXIF metadata (Make, Model, DateTimeOriginal).

*   **Video Conversion:** 🎬
    *   Convert videos between MP4, AVI, MOV, MKV, and OGV formats.
    *   Resize videos to custom width and height.
    *   Adjust video bitrate for compression.
    *   Set custom frame rates (FPS).
    *   Change aspect ratio.
    *   Trim videos by specifying start and end times.

*   **Audio Conversion:** 🎧
    *   Convert audio files between MP3, WAV, FLAC, and OGG formats.
    *   Adjust audio bitrate for compression.
    *   Edit common audio metadata (title, artist, album, genre, date).

*   **Batch Processing:** 📦
    *   All settings apply to all selected files, enabling efficient batch conversions.
    *   Automatic output file renaming to prevent overwrites (e.g., `filename_1.ext`).

*   **User-Friendly Interface:** ✨
    *   Modern and intuitive interface powered by `ttkbootstrap`.
    *   Separate tabs for Image, Video, and Audio conversions.

## Installation 💻

To set up and run OmniConverter on your local machine, follow these steps:

### Prerequisites

*   Python 3.8+
*   FFmpeg (required for video and audio conversions). You can download it from [ffmpeg.org](https://ffmpeg.org/download.html) and ensure it's added to your system's PATH.

### Steps

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/Twarga/OmniConverter.git
    cd OmniConverter
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python3 -m venv venv
    # On Linux/macOS:
    source venv/bin/activate
    # On Windows (Command Prompt):
    # venv\Scripts\activate.bat
    # On Windows (PowerShell):
    # venv\Scripts\Activate.ps1
    # For Fish shell (as detected in your environment):
    # source venv/bin/activate.fish
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Usage ▶️

To run the OmniConverter application, activate your virtual environment and execute the `main.py` script:

```bash
# Activate your virtual environment (if not already active)
source venv/bin/activate.fish # Or your shell's activation command
python3 main.py
```

### How to Use:

1.  **Select a Converter Tab:** Choose between "Image Converter", "Video Converter", or "Audio Converter".
2.  **Add Files:** Use the "Add Images/Videos/Audios" button to select individual files, or "Add Folder" to add all supported media from a directory.
3.  **Set Output Folder:** Specify where you want the converted files to be saved.
4.  **Choose Format and Settings:** Select your desired output format and adjust any available settings (quality, resize, bitrate, FPS, aspect ratio, trim).
5.  **Edit Metadata (Optional):** Click "Edit [Media Type] Metadata" to open a separate window and modify file metadata.
6.  **Convert:** Click "Convert Images/Videos/Audios" to start the conversion process. Progress will be shown in the progress bar.

## Packaging for Distribution 📦

You can package OmniConverter into standalone executables for easier distribution using `PyInstaller`.

### Prerequisites for Packaging

*   Ensure you have followed the [Installation](#installation) steps and all dependencies are installed in your virtual environment.

### Packaging for Linux (.sh script)

To create a simple shell script that runs the application from the installed Python environment:

1.  Create a file named `run_converter.sh` in the project root with the following content:
    ```bash
    #!/bin/bash
    # Activate the virtual environment
    source venv/bin/activate
    # Run the Python application
    python3 main.py
    ```
2.  Make the script executable:
    ```bash
    chmod +x run_converter.sh
    ```
3.  You can then run the application using `./run_converter.sh`.

To create a standalone executable for Linux using PyInstaller:

```bash
source venv/bin/activate.fish # Activate your virtual environment
pyinstaller --noconfirm --onefile --windowed --add-data "venv/lib/python3.11/site-packages/ttkbootstrap;ttkbootstrap" main.py
```
*   `--noconfirm`: Overwrite previous builds without asking.
*   `--onefile`: Creates a single executable file.
*   `--windowed`: Prevents a console window from appearing (for GUI applications).
*   `--add-data "venv/lib/python3.11/site-packages/ttkbootstrap;ttkbootstrap"`: This is crucial for `ttkbootstrap` to find its assets. Adjust the path if your virtual environment is located elsewhere or if you're on a different Python version.

After running this command, you will find the executable in the `dist/` directory.

### Packaging for Windows (.exe)

To create a standalone executable for Windows using PyInstaller (run this command from a Windows environment with Python and PyInstaller installed):

```bash
.\venv\Scripts\activate # Activate your virtual environment
pyinstaller --noconfirm --onefile --windowed --add-data "venv\Lib\site-packages\ttkbootstrap;ttkbootstrap" main.py
```
*   Note the use of backslashes `\` for paths in Windows.
*   The executable will be in the `dist\` directory.

## Screenshots 📸

*(Please add screenshots of the application here to showcase its interface and functionality.)*

## License 📄

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing 🤝

Contributions are welcome! Please feel free to submit pull requests or open issues.
