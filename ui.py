import tkinter as tk
from tkinter import ttk, filedialog, messagebox, Toplevel
import ttkbootstrap as ttk
import os
from pathlib import Path
import threading
from converter import convert_image, convert_video, convert_audio, read_image_metadata, write_image_metadata, read_audio_video_metadata, write_audio_video_metadata

class ConverterUI:
    """The main graphical user interface for the OmniConverter application."""

    def __init__(self, master):
        """
        Initializes the main window and sets up the UI components.

        Args:
            master (tk.Tk): The root window for the application.
        """
        self.master = master
        master.title("OmniConverter")
        master.geometry("850x850") # Increased height to accommodate new widgets
        self.style = ttk.Style("litera")

        self.notebook = ttk.Notebook(master, padding=10)
        self.notebook.pack(fill="both", expand=True)

        self.image_tab = ttk.Frame(self.notebook)
        self.video_tab = ttk.Frame(self.notebook)
        self.audio_tab = ttk.Frame(self.notebook) # New audio tab

        self.notebook.add(self.image_tab, text="Image Converter")
        self.notebook.add(self.video_tab, text="Video Converter")
        self.notebook.add(self.audio_tab, text="Audio Converter") # Add audio tab

        self.create_image_widgets()
        self.create_video_widgets()
        self.create_audio_widgets() # Create audio widgets

    def create_image_widgets(self):
        """Creates and arranges the widgets for the image conversion tab."""
        # --- Layout ---
        file_frame = ttk.Frame(self.image_tab, padding=10)
        file_frame.pack(fill="both", expand=True)
        file_frame.columnconfigure(0, weight=1)
        file_frame.rowconfigure(0, weight=1)

        options_frame = ttk.LabelFrame(self.image_tab, text="Settings", padding=10)
        options_frame.pack(fill="x", padx=10, pady=5)
        
        action_frame = ttk.Frame(self.image_tab, padding=10)
        action_frame.pack(fill="x")

        # --- File List ---
        list_frame = ttk.Frame(file_frame)
        list_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        self.image_list = tk.Listbox(list_frame, selectmode="extended", height=10)
        self.image_list.grid(row=0, column=0, sticky="nsew")
        
        # --- Buttons ---
        button_frame = ttk.Frame(file_frame)
        button_frame.grid(row=1, column=0, sticky="ew")
        
        self.add_img_btn = ttk.Button(button_frame, text="Add Images", command=self.add_images)
        self.add_img_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
        
        self.add_img_folder_btn = ttk.Button(button_frame, text="Add Folder", command=self.add_image_folder)
        self.add_img_folder_btn.pack(side="left", expand=True, fill="x", padx=5)
        
        self.remove_img_btn = ttk.Button(button_frame, text="Remove Selected", command=self.remove_selected_images)
        self.remove_img_btn.pack(side="left", expand=True, fill="x", padx=5)
        
        self.clear_img_btn = ttk.Button(button_frame, text="Clear All", command=self.clear_image_list, style="danger.TButton")
        self.clear_img_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))

        # --- Options ---
        # Output
        out_path_frame = ttk.Frame(options_frame)
        out_path_frame.pack(fill="x", pady=5)
        ttk.Label(out_path_frame, text="Output Folder:").pack(side="left")
        self.image_output_path = tk.StringVar()
        ttk.Entry(out_path_frame, textvariable=self.image_output_path).pack(side="left", expand=True, fill="x", padx=10)
        self.browse_img_btn = ttk.Button(out_path_frame, text="Browse...", command=self.browse_image_output)
        self.browse_img_btn.pack(side="left")

        # Format & Quality
        format_frame = ttk.Frame(options_frame)
        format_frame.pack(fill="x", pady=5)
        ttk.Label(format_frame, text="Format:").pack(side="left")
        self.image_format = ttk.Combobox(format_frame, values=["JPEG", "PNG", "WEBP", "GIF", "BMP", "TIFF"], state="readonly")
        self.image_format.set("JPEG")
        self.image_format.pack(side="left", padx=10)
        
        self.quality_label = ttk.Label(format_frame, text="Quality (JPEG/WEBP):")
        self.quality_label.pack(side="left")
        self.quality_scale = ttk.Scale(format_frame, from_=1, to=100, orient="horizontal")
        self.quality_scale.set(95)
        self.quality_scale.pack(side="left", expand=True, fill="x", padx=10)

        # Image Resizing
        resize_frame = ttk.Frame(options_frame)
        resize_frame.pack(fill="x", pady=5)
        ttk.Label(resize_frame, text="Resize (Width x Height):").pack(side="left")
        self.image_width = tk.StringVar()
        self.image_height = tk.StringVar()
        self.image_width_entry = ttk.Entry(resize_frame, textvariable=self.image_width, width=8)
        self.image_width_entry.pack(side="left", padx=(10, 0))
        ttk.Label(resize_frame, text="x").pack(side="left")
        self.image_height_entry = ttk.Entry(resize_frame, textvariable=self.image_height, width=8)
        self.image_height_entry.pack(side="left", padx=(0, 10))
        ttk.Label(resize_frame, text="(Leave blank for no resize)").pack(side="left")

        # Image Optimization
        optimize_frame = ttk.Frame(options_frame)
        optimize_frame.pack(fill="x", pady=5)
        self.image_optimize = tk.BooleanVar(value=False)
        self.image_optimize_checkbox = ttk.Checkbutton(optimize_frame, text="Optimize Image (PNG, JPEG, WEBP)", variable=self.image_optimize)
        self.image_optimize_checkbox.pack(side="left")
        
        ttk.Label(options_frame, text="*Settings apply to all selected images.").pack(fill="x", pady=5, anchor="w")

        # Metadata Button
        metadata_img_frame = ttk.Frame(options_frame)
        metadata_img_frame.pack(fill="x", pady=5)
        self.edit_img_metadata_btn = ttk.Button(metadata_img_frame, text="Edit Image Metadata", command=self.edit_image_metadata)
        self.edit_img_metadata_btn.pack(side="left", expand=True, fill="x")
        
        # Removed foreground="gray" as it's not a valid option for ttk.Label
        ttk.Label(options_frame, text="*All settings above apply to all selected files for batch processing.").pack(fill="x", pady=5, anchor="w")


        # --- Action ---
        self.convert_img_btn = ttk.Button(action_frame, text="Convert Images", command=self.start_image_conversion, style="success.TButton")
        self.convert_img_btn.pack(fill="x", ipady=5)
        
        self.image_progress = ttk.Progressbar(action_frame, orient="horizontal", mode="determinate")
        self.image_progress.pack(fill="x", pady=5)
        
        self.image_status = ttk.Label(action_frame, text="Ready")
        self.image_status.pack(side="left")

    def create_video_widgets(self):
        """Creates and arranges the widgets for the video conversion tab."""
        # --- Layout ---
        file_frame = ttk.Frame(self.video_tab, padding=10)
        file_frame.pack(fill="both", expand=True)
        file_frame.columnconfigure(0, weight=1)
        file_frame.rowconfigure(0, weight=1)

        options_frame = ttk.LabelFrame(self.video_tab, text="Settings", padding=10)
        options_frame.pack(fill="x", padx=10, pady=5)
        
        action_frame = ttk.Frame(self.video_tab, padding=10)
        action_frame.pack(fill="x")

        # --- File List ---
        list_frame = ttk.Frame(file_frame)
        list_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        self.video_list = tk.Listbox(list_frame, selectmode="extended", height=10)
        self.video_list.grid(row=0, column=0, sticky="nsew")
        
        # --- Buttons ---
        button_frame = ttk.Frame(file_frame)
        button_frame.grid(row=1, column=0, sticky="ew")
        
        self.add_vid_btn = ttk.Button(button_frame, text="Add Videos", command=self.add_videos)
        self.add_vid_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
        
        self.add_vid_folder_btn = ttk.Button(button_frame, text="Add Folder", command=self.add_video_folder)
        self.add_vid_folder_btn.pack(side="left", expand=True, fill="x", padx=5)
        
        self.remove_vid_btn = ttk.Button(button_frame, text="Remove Selected", command=self.remove_selected_videos)
        self.remove_vid_btn.pack(side="left", expand=True, fill="x", padx=5)
        
        self.clear_vid_btn = ttk.Button(button_frame, text="Clear All", command=self.clear_video_list, style="danger.TButton")
        self.clear_vid_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))

        # --- Options ---
        # Output
        out_path_frame = ttk.Frame(options_frame)
        out_path_frame.pack(fill="x", pady=5)
        ttk.Label(out_path_frame, text="Output Folder:").pack(side="left")
        self.video_output_path = tk.StringVar()
        ttk.Entry(out_path_frame, textvariable=self.video_output_path).pack(side="left", expand=True, fill="x", padx=10)
        self.browse_vid_btn = ttk.Button(out_path_frame, text="Browse...", command=self.browse_video_output)
        self.browse_vid_btn.pack(side="left")

        format_frame = ttk.Frame(options_frame)
        format_frame.pack(fill="x", pady=5)
        ttk.Label(format_frame, text="Format:").pack(side="left")
        self.video_format = ttk.Combobox(format_frame, values=["MP4", "AVI", "MOV", "MKV", "OGV"], state="readonly")
        self.video_format.set("MP4")
        self.video_format.pack(side="left", padx=10)

        # Video Resizing
        resize_frame = ttk.Frame(options_frame)
        resize_frame.pack(fill="x", pady=5)
        ttk.Label(resize_frame, text="Resize (Width x Height):").pack(side="left")
        self.video_width = tk.StringVar()
        self.video_height = tk.StringVar()
        self.video_width_entry = ttk.Entry(resize_frame, textvariable=self.video_width, width=8)
        self.video_width_entry.pack(side="left", padx=(10, 0))
        ttk.Label(resize_frame, text="x").pack(side="left")
        self.video_height_entry = ttk.Entry(resize_frame, textvariable=self.video_height, width=8)
        self.video_height_entry.pack(side="left", padx=(0, 10))
        ttk.Label(resize_frame, text="(Leave blank for no resize)").pack(side="left")

        # Video Bitrate/Compression
        bitrate_frame = ttk.Frame(options_frame)
        bitrate_frame.pack(fill="x", pady=5)
        ttk.Label(bitrate_frame, text="Bitrate (kbps):").pack(side="left")
        self.video_bitrate = tk.StringVar(value="2000") # Default bitrate
        ttk.Entry(bitrate_frame, textvariable=self.video_bitrate, width=10).pack(side="left", padx=10)
        ttk.Label(bitrate_frame, text="(e.g., 2000 for 2Mbps)").pack(side="left")

        # New: Frame Rate
        fps_frame = ttk.Frame(options_frame)
        fps_frame.pack(fill="x", pady=5)
        ttk.Label(fps_frame, text="Frame Rate (FPS):").pack(side="left")
        self.video_fps = tk.StringVar()
        self.video_fps_entry = ttk.Entry(fps_frame, textvariable=self.video_fps, width=8)
        self.video_fps_entry.pack(side="left", padx=10)
        ttk.Label(fps_frame, text="(Leave blank for original)").pack(side="left")

        # New: Aspect Ratio
        ar_frame = ttk.Frame(options_frame)
        ar_frame.pack(fill="x", pady=5)
        ttk.Label(ar_frame, text="Aspect Ratio:").pack(side="left")
        self.video_aspect_ratio = ttk.Combobox(ar_frame, values=["", "16:9", "4:3", "1:1"], state="readonly")
        self.video_aspect_ratio.set("")
        self.video_aspect_ratio.pack(side="left", padx=10)
        ttk.Label(ar_frame, text="(Leave blank for original)").pack(side="left")

        # New: Trimming
        trim_frame = ttk.Frame(options_frame)
        trim_frame.pack(fill="x", pady=5)
        ttk.Label(trim_frame, text="Trim (Start - End seconds):").pack(side="left")
        self.video_start_time = tk.StringVar()
        self.video_end_time = tk.StringVar()
        self.video_start_time_entry = ttk.Entry(trim_frame, textvariable=self.video_start_time, width=8)
        self.video_start_time_entry.pack(side="left", padx=(10, 0))
        ttk.Label(trim_frame, text="-").pack(side="left")
        self.video_end_time_entry = ttk.Entry(trim_frame, textvariable=self.video_end_time, width=8)
        self.video_end_time_entry.pack(side="left", padx=(0, 10))
        ttk.Label(trim_frame, text="(Leave blank for no trim)").pack(side="left")

        # Metadata Button
        metadata_vid_frame = ttk.Frame(options_frame)
        metadata_vid_frame.pack(fill="x", pady=5)
        self.edit_vid_metadata_btn = ttk.Button(metadata_vid_frame, text="Edit Video Metadata", command=self.edit_video_metadata)
        self.edit_vid_metadata_btn.pack(side="left", expand=True, fill="x")
        
        # Removed foreground="gray" as it's not a valid option for ttk.Label
        ttk.Label(options_frame, text="*All settings above apply to all selected files for batch processing.").pack(fill="x", pady=5, anchor="w")


        # --- Action ---
        self.convert_vid_btn = ttk.Button(action_frame, text="Convert Videos", command=self.start_video_conversion, style="success.TButton")
        self.convert_vid_btn.pack(fill="x", ipady=5)
        
        self.video_progress = ttk.Progressbar(action_frame, orient="horizontal", mode="determinate")
        self.video_progress.pack(fill="x", pady=5)
        
        self.video_status = ttk.Label(action_frame, text="Ready")
        self.video_status.pack(side="left")

    def create_audio_widgets(self):
        """Creates and arranges the widgets for the audio conversion tab."""
        # --- Layout ---
        file_frame = ttk.Frame(self.audio_tab, padding=10)
        file_frame.pack(fill="both", expand=True)
        file_frame.columnconfigure(0, weight=1)
        file_frame.rowconfigure(0, weight=1)

        options_frame = ttk.LabelFrame(self.audio_tab, text="Settings", padding=10)
        options_frame.pack(fill="x", padx=10, pady=5)
        
        action_frame = ttk.Frame(self.audio_tab, padding=10)
        action_frame.pack(fill="x")

        # --- File List ---
        list_frame = ttk.Frame(file_frame)
        list_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        self.audio_list = tk.Listbox(list_frame, selectmode="extended", height=10)
        self.audio_list.grid(row=0, column=0, sticky="nsew")
        
        # --- Buttons ---
        button_frame = ttk.Frame(file_frame)
        button_frame.grid(row=1, column=0, sticky="ew")
        
        self.add_aud_btn = ttk.Button(button_frame, text="Add Audios", command=self.add_audios)
        self.add_aud_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
        
        self.add_aud_folder_btn = ttk.Button(button_frame, text="Add Folder", command=self.add_audio_folder)
        self.add_aud_folder_btn.pack(side="left", expand=True, fill="x", padx=5)
        
        self.remove_aud_btn = ttk.Button(button_frame, text="Remove Selected", command=self.remove_selected_audios)
        self.remove_aud_btn.pack(side="left", expand=True, fill="x", padx=5)
        
        self.clear_aud_btn = ttk.Button(button_frame, text="Clear All", command=self.clear_audio_list, style="danger.TButton")
        self.clear_aud_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))

        # --- Options ---
        out_path_frame = ttk.Frame(options_frame)
        out_path_frame.pack(fill="x", pady=5)
        ttk.Label(out_path_frame, text="Output Folder:").pack(side="left")
        self.audio_output_path = tk.StringVar()
        ttk.Entry(out_path_frame, textvariable=self.audio_output_path).pack(side="left", expand=True, fill="x", padx=10)
        self.browse_aud_btn = ttk.Button(out_path_frame, text="Browse...", command=self.browse_audio_output)
        self.browse_aud_btn.pack(side="left")

        format_frame = ttk.Frame(options_frame)
        format_frame.pack(fill="x", pady=5)
        ttk.Label(format_frame, text="Format:").pack(side="left")
        self.audio_format = ttk.Combobox(format_frame, values=["MP3", "WAV", "FLAC", "OGG"], state="readonly")
        self.audio_format.set("MP3")
        self.audio_format.pack(side="left", padx=10)

        # Audio Bitrate/Compression
        bitrate_frame = ttk.Frame(options_frame)
        bitrate_frame.pack(fill="x", pady=5)
        ttk.Label(bitrate_frame, text="Bitrate (kbps):").pack(side="left")
        self.audio_bitrate = tk.StringVar(value="192") # Default bitrate
        ttk.Entry(bitrate_frame, textvariable=self.audio_bitrate, width=10).pack(side="left", padx=10)
        ttk.Label(bitrate_frame, text="(e.g., 192 for 192kbps)").pack(side="left")

        # Metadata Button
        metadata_aud_frame = ttk.Frame(options_frame)
        metadata_aud_frame.pack(fill="x", pady=5)
        self.edit_aud_metadata_btn = ttk.Button(metadata_aud_frame, text="Edit Audio Metadata", command=self.edit_audio_metadata)
        self.edit_aud_metadata_btn.pack(side="left", expand=True, fill="x")
        
        # Removed foreground="gray" as it's not a valid option for ttk.Label
        ttk.Label(options_frame, text="*All settings above apply to all selected files for batch processing.").pack(fill="x", pady=5, anchor="w")


        # --- Action ---
        self.convert_aud_btn = ttk.Button(action_frame, text="Convert Audios", command=self.start_audio_conversion, style="success.TButton")
        self.convert_aud_btn.pack(fill="x", ipady=5)
        
        self.audio_progress = ttk.Progressbar(action_frame, orient="horizontal", mode="determinate")
        self.audio_progress.pack(fill="x", pady=5)
        
        self.audio_status = ttk.Label(action_frame, text="Ready")
        self.audio_status.pack(side="left")

    def start_image_conversion(self):
        """Starts the image conversion process in a separate thread."""
        threading.Thread(target=self._convert_images, daemon=True).start()

    def _convert_images(self):
        """Handles the core logic for image conversion, including resizing and format conversion."""
        files = self.image_list.get(0, tk.END)
        output_folder = self.image_output_path.get()
        if not files or not output_folder:
            messagebox.showerror("Error", "Please select files and an output folder.")
            return

        self.toggle_image_controls("disabled")
        self.image_status.config(text="Starting...")
        self.image_progress["maximum"] = len(files)
        
        # Get resize dimensions
        try:
            width = int(self.image_width.get()) if self.image_width.get() else None
            height = int(self.image_height.get()) if self.image_height.get() else None
        except ValueError:
            messagebox.showerror("Input Error", "Image width and height must be integers.")
            self.toggle_image_controls("normal")
            return

        for i, file_path in enumerate(files):
            p = Path(file_path)
            filename = p.name
            name = p.stem
            output_format = self.image_format.get().lower()
            output_path = Path(output_folder) / f"{name}.{output_format}"
            
            # Overwrite prevention
            count = 1
            while output_path.exists():
                output_path = Path(output_folder) / f"{name}_{count}.{output_format}"
                count += 1

            quality = int(self.quality_scale.get())
            optimize = self.image_optimize.get() # Get optimize setting

            self.image_status.config(text=f"Converting {filename}...")
            self.image_progress["value"] = i + 1
            
            success, error_msg = convert_image(file_path, str(output_path), output_format, quality, width, height, optimize)
            if not success:
                self.image_status.config(text=f"Error converting {filename}: {error_msg}")
                messagebox.showerror("Conversion Error", f"Failed to convert {filename}:\n{error_msg}")
                break
            
        else: # Only runs if the loop completes without break
            self.image_status.config(text=f"Conversion complete! {len(files)} files converted.")
            messagebox.showinfo("Success", f"Successfully converted {len(files)} images.")
            
        self.toggle_image_controls("normal")

    def start_video_conversion(self):
        """Starts the video conversion process in a separate thread."""
        threading.Thread(target=self._convert_videos, daemon=True).start()

    def _convert_videos(self):
        """Handles the core logic for video conversion, including resizing, compression, and format conversion."""
        files = self.video_list.get(0, tk.END)
        output_folder = self.video_output_path.get()
        if not files or not output_folder:
            messagebox.showerror("Error", "Please select files and an output folder.")
            return

        self.toggle_video_controls("disabled")
        self.video_status.config(text="Starting...")
        self.video_progress["maximum"] = len(files)

        # Get resize dimensions and bitrate
        resolution = None
        if self.video_width.get() and self.video_height.get():
            try:
                width = int(self.video_width.get())
                height = int(self.video_height.get())
                resolution = f"{width}x{height}"
            except ValueError:
                messagebox.showerror("Input Error", "Video width and height must be integers.")
                self.toggle_video_controls("normal")
                return
        
        bitrate = None
        if self.video_bitrate.get():
            try:
                bitrate = f"{int(self.video_bitrate.get())}k"
            except ValueError:
                messagebox.showerror("Input Error", "Video bitrate must be an integer.")
                self.toggle_video_controls("normal")
                return

        fps = None
        if self.video_fps.get():
            try:
                fps = int(self.video_fps.get())
            except ValueError:
                messagebox.showerror("Input Error", "Video frame rate must be an integer.")
                self.toggle_video_controls("normal")
                return
        
        aspect_ratio = self.video_aspect_ratio.get() if self.video_aspect_ratio.get() else None

        start_time = None
        if self.video_start_time.get():
            try:
                start_time = float(self.video_start_time.get())
            except ValueError:
                messagebox.showerror("Input Error", "Video start time must be a number.")
                self.toggle_video_controls("normal")
                return
        
        end_time = None
        if self.video_end_time.get():
            try:
                end_time = float(self.video_end_time.get())
            except ValueError:
                messagebox.showerror("Input Error", "Video end time must be a number.")
                self.toggle_video_controls("normal")
                return


        for i, file_path in enumerate(files):
            p = Path(file_path)
            filename = p.name
            name = p.stem
            output_format = self.video_format.get().lower()
            output_path = Path(output_folder) / f"{name}.{output_format}"

            # Overwrite prevention
            count = 1
            while output_path.exists():
                output_path = Path(output_folder) / f"{name}_{count}.{output_format}"
                count += 1

            self.video_status.config(text=f"Converting {filename}...")
            self.video_progress["value"] = i + 1
            
            success, error_msg = convert_video(file_path, str(output_path), resolution=resolution, bitrate=bitrate, fps=fps, aspect_ratio=aspect_ratio, start_time=start_time, end_time=end_time)
            if not success:
                self.video_status.config(text=f"Error converting {filename}: {error_msg}")
                messagebox.showerror("Conversion Error", f"Failed to convert {filename}:\n{error_msg}")
                break
        else:
            self.video_status.config(text=f"Conversion complete! {len(files)} files converted.")
            messagebox.showinfo("Success", f"Successfully converted {len(files)} videos.")
            
        self.toggle_video_controls("normal")

    def start_audio_conversion(self):
        """Starts the audio conversion process in a separate thread."""
        threading.Thread(target=self._convert_audios, daemon=True).start()

    def _convert_audios(self):
        """Handles the core logic for audio conversion, including bitrate compression and format conversion."""
        files = self.audio_list.get(0, tk.END)
        output_folder = self.audio_output_path.get()
        if not files or not output_folder:
            messagebox.showerror("Error", "Please select files and an output folder.")
            return

        self.toggle_audio_controls("disabled")
        self.audio_status.config(text="Starting...")
        self.audio_progress["maximum"] = len(files)

        bitrate = None
        if self.audio_bitrate.get():
            try:
                bitrate = f"{int(self.audio_bitrate.get())}k"
            except ValueError:
                messagebox.showerror("Input Error", "Audio bitrate must be an integer.")
                self.toggle_audio_controls("normal")
                return

        for i, file_path in enumerate(files):
            p = Path(file_path)
            filename = p.name
            name = p.stem
            output_format = self.audio_format.get().lower()
            output_path = Path(output_folder) / f"{name}.{output_format}"

            # Overwrite prevention
            count = 1
            while output_path.exists():
                output_path = Path(output_folder) / f"{name}_{count}.{output_format}"
                count += 1

            self.audio_status.config(text=f"Converting {filename}...")
            self.audio_progress["value"] = i + 1
            
            success, error_msg = convert_audio(file_path, str(output_path), output_format, bitrate=bitrate)
            if not success:
                self.audio_status.config(text=f"Error converting {filename}: {error_msg}")
                messagebox.showerror("Conversion Error", f"Failed to convert {filename}:\n{error_msg}")
                break
        else:
            self.audio_status.config(text=f"Conversion complete! {len(files)} files converted.")
            messagebox.showinfo("Success", f"Successfully converted {len(files)} audios.")
            
        self.toggle_audio_controls("normal")

    def toggle_image_controls(self, state):
        """
        Toggles the state (enabled/disabled) of image conversion controls.

        Args:
            state (str): "normal" to enable, "disabled" to disable.
        """
        self.convert_img_btn.config(state=state)
        self.add_img_btn.config(state=state)
        self.add_img_folder_btn.config(state=state)
        self.remove_img_btn.config(state=state)
        self.clear_img_btn.config(state=state)
        self.browse_img_btn.config(state=state)
        self.image_format.config(state=state if state == "normal" else "disabled")
        self.quality_scale.config(state=state)
        self.image_width_entry.config(state=state)
        self.image_height_entry.config(state=state)
        self.image_optimize_checkbox.config(state=state)


    def toggle_video_controls(self, state):
        """
        Toggles the state (enabled/disabled) of video conversion controls.

        Args:
            state (str): "normal" to enable, "disabled" to disable.
        """
        self.convert_vid_btn.config(state=state)
        self.add_vid_btn.config(state=state)
        self.add_vid_folder_btn.config(state=state)
        self.remove_vid_btn.config(state=state)
        self.clear_vid_btn.config(state=state)
        self.browse_vid_btn.config(state=state)
        self.video_format.config(state=state if state == "normal" else "disabled")
        self.video_width_entry.config(state=state)
        self.video_height_entry.config(state=state)
        self.video_bitrate_entry.config(state=state)
        self.video_fps_entry.config(state=state)
        self.video_aspect_ratio.config(state=state if state == "normal" else "disabled")
        self.video_start_time_entry.config(state=state)
        self.video_end_time_entry.config(state=state)


    def toggle_audio_controls(self, state):
        """
        Toggles the state (enabled/disabled) of audio conversion controls.

        Args:
            state (str): "normal" to enable, "disabled" to disable.
        """
        self.convert_aud_btn.config(state=state)
        self.add_aud_btn.config(state=state)
        self.add_aud_folder_btn.config(state=state)
        self.remove_aud_btn.config(state=state)
        self.clear_aud_btn.config(state=state)
        self.browse_aud_btn.config(state=state)
        self.audio_format.config(state=state if state == "normal" else "disabled")
        self.audio_bitrate.config(state=state)


    def add_images(self):
        """Opens a file dialog to select image files and adds them to the list."""
        files = filedialog.askopenfilenames(title="Select Images")
        for file in files: self.image_list.insert(tk.END, file)
        if files and not self.image_output_path.get(): self.image_output_path.set(os.path.dirname(files[0]))

    def add_image_folder(self):
        """Opens a directory dialog to select an image folder and adds supported images to the list."""
        folder = filedialog.askdirectory(title="Select Image Folder")
        if folder:
            self.image_output_path.set(folder)
            for file in os.listdir(folder):
                if file.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff")):
                    self.image_list.insert(tk.END, os.path.join(folder, file))

    def remove_selected_images(self):
        """Removes selected image files from the list."""
        for i in reversed(self.image_list.curselection()): self.image_list.delete(i)

    def clear_image_list(self):
        """Clears all image files from the list."""
        self.image_list.delete(0, tk.END)

    def browse_image_output(self):
        """Opens a directory dialog to select the output folder for images."""
        directory = filedialog.askdirectory(title="Select Output Folder")
        if directory: self.image_output_path.set(directory)

    def add_videos(self):
        """Opens a file dialog to select video files and adds them to the list."""
        files = filedialog.askopenfilenames(title="Select Videos")
        for file in files: self.video_list.insert(tk.END, file)
        if files and not self.video_output_path.get(): self.video_output_path.set(os.path.dirname(files[0]))

    def add_video_folder(self):
        """Opens a directory dialog to select a video folder and adds supported videos to the list."""
        folder = filedialog.askdirectory(title="Select Video Folder")
        if folder:
            self.video_output_path.set(folder)
            for file in os.listdir(folder):
                if file.lower().endswith((".mp4", ".avi", ".mov", ".mkv", ".ogv")):
                    self.video_list.insert(tk.END, os.path.join(folder, file))

    def remove_selected_videos(self):
        """Removes selected video files from the list."""
        for i in reversed(self.video_list.curselection()): self.video_list.delete(i)

    def clear_video_list(self):
        """Clears all video files from the list."""
        self.video_list.delete(0, tk.END)

    def browse_video_output(self):
        """Opens a directory dialog to select the output folder for videos."""
        directory = filedialog.askdirectory(title="Select Output Folder")
        if directory: self.video_output_path.set(directory)

    def add_audios(self):
        """Opens a file dialog to select audio files and adds them to the list."""
        files = filedialog.askopenfilenames(title="Select Audios")
        for file in files: self.audio_list.insert(tk.END, file)
        if files and not self.audio_output_path.get(): self.audio_output_path.set(os.path.dirname(files[0]))

    def add_audio_folder(self):
        """Opens a directory dialog to select an audio folder and adds supported audios to the list."""
        folder = filedialog.askdirectory(title="Select Audio Folder")
        if folder:
            self.audio_output_path.set(folder)
            for file in os.listdir(folder):
                if file.lower().endswith((".mp3", ".wav", ".flac", ".ogg")):
                    self.audio_list.insert(tk.END, os.path.join(folder, file))

    def remove_selected_audios(self):
        """Removes selected audio files from the list."""
        for i in reversed(self.audio_list.curselection()): self.audio_list.delete(i)

    def clear_audio_list(self):
        """Clears all audio files from the list."""
        self.audio_list.delete(0, tk.END)

    def browse_audio_output(self):
        """Opens a directory dialog to select the output folder for audios."""
        directory = filedialog.askdirectory(title="Select Output Folder")
        if directory: self.audio_output_path.set(directory)

    def edit_image_metadata(self):
        """Opens a new window to edit metadata for selected image files."""
        selected_indices = self.image_list.curselection()
        if not selected_indices:
            messagebox.showinfo("Info", "Please select at least one image to edit metadata.")
            return
        
        # For simplicity, we'll edit metadata for the first selected image
        file_path = self.image_list.get(selected_indices[0])
        metadata, error = read_image_metadata(file_path)
        if error:
            messagebox.showerror("Metadata Error", f"Could not read metadata: {error}")
            return

        self._open_metadata_editor(file_path, metadata, "image")

    def edit_video_metadata(self):
        """Opens a new window to edit metadata for selected video files."""
        selected_indices = self.video_list.curselection()
        if not selected_indices:
            messagebox.showinfo("Info", "Please select at least one video to edit metadata.")
            return
        
        file_path = self.video_list.get(selected_indices[0])
        metadata, error = read_audio_video_metadata(file_path)
        if error:
            messagebox.showerror("Metadata Error", f"Could not read metadata: {error}")
            return
        
        self._open_metadata_editor(file_path, metadata, "video")

    def edit_audio_metadata(self):
        """Opens a new window to edit metadata for selected audio files."""
        selected_indices = self.audio_list.curselection()
        if not selected_indices:
            messagebox.showinfo("Info", "Please select at least one audio file to edit metadata.")
            return
        
        file_path = self.audio_list.get(selected_indices[0])
        metadata, error = read_audio_video_metadata(file_path)
        if error:
            messagebox.showerror("Metadata Error", f"Could not read metadata: {error}")
            return
        
        self._open_metadata_editor(file_path, metadata, "audio")

    def _open_metadata_editor(self, file_path, current_metadata, file_type):
        """
        Opens a Toplevel window for editing metadata.

        Args:
            file_path (str): The path to the file whose metadata is being edited.
            current_metadata (dict): The current metadata of the file.
            file_type (str): "image", "video", or "audio" to determine metadata fields.
        """
        editor_window = Toplevel(self.master)
        editor_window.title(f"Edit {file_type.capitalize()} Metadata: {Path(file_path).name}")
        editor_window.transient(self.master) # Set to be on top of the main window
        editor_window.grab_set() # Disable interaction with the main window

        metadata_vars = {}
        fields = []

        if file_type == "image":
            # EXIF data is complex, simplify for common tags or show raw
            # For simplicity, we'll just show a few common EXIF tags if available
            # In a real app, you'd parse exif_dict more thoroughly
            fields = ["Make", "Model", "DateTimeOriginal"] # Example EXIF tags
            if current_metadata and "0th" in current_metadata:
                for tag, value in current_metadata["0th"].items():
                    tag_name = piexif.TAGS["0th"].get(tag, tag)
                    if tag_name in fields:
                        metadata_vars[tag_name] = tk.StringVar(value=str(value.decode('utf-8') if isinstance(value, bytes) else value))
        else: # Audio/Video
            fields = ["title", "artist", "album", "genre", "date"] # Common audio/video tags
            for field in fields:
                metadata_vars[field] = tk.StringVar(value=current_metadata.get(field, ""))

        row = 0
        for field_name in fields:
            ttk.Label(editor_window, text=f"{field_name}:").grid(row=row, column=0, padx=5, pady=2, sticky="w")
            entry = ttk.Entry(editor_window, textvariable=metadata_vars[field_name], width=50)
            entry.grid(row=row, column=1, padx=5, pady=2, sticky="ew")
            row += 1

        def save_metadata():
            new_metadata = {}
            for field_name, var in metadata_vars.items():
                new_metadata[field_name] = var.get()
            
            success = False
            error_msg = ""
            if file_type == "image":
                # Reconstruct exif_dict from new_metadata for image
                # This is a simplified approach; a full implementation would map back to EXIF tags
                updated_exif_dict = current_metadata if current_metadata else {"0th": {}, "Exif": {}, "GPS": {}, "Interop": {}, "1st": {}, "thumbnail": None}
                if "0th" not in updated_exif_dict: updated_exif_dict["0th"] = {}
                for field_name, value in new_metadata.items():
                    # Find the EXIF tag code from its name
                    for tag_code, tag_name_in_lib in piexif.TAGS["0th"].items():
                        if tag_name_in_lib == field_name:
                            updated_exif_dict["0th"][tag_code] = value.encode('utf-8') # EXIF values are often bytes
                            break
                success, error_msg = write_image_metadata(file_path, updated_exif_dict)
            else: # Audio/Video
                success, error_msg = write_audio_video_metadata(file_path, new_metadata)

            if success:
                messagebox.showinfo("Success", "Metadata saved successfully!")
                editor_window.destroy()
            else:
                messagebox.showerror("Error", f"Failed to save metadata: {error_msg}")

        save_button = ttk.Button(editor_window, text="Save Metadata", command=save_metadata, style="success.TButton")
        save_button.grid(row=row, column=0, columnspan=2, pady=10)

        editor_window.columnconfigure(1, weight=1)
        editor_window.protocol("WM_DELETE_WINDOW", editor_window.destroy) # Handle window close
