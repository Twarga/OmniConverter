from PIL import Image
from moviepy.video.io.VideoFileClip import VideoFileClip
from pydub import AudioSegment
import pydub.exceptions
import piexif
from mutagen.mp3 import MP3
import mutagen.id3
from mutagen.mp4 import MP4
import mutagen.mp4
from mutagen.oggvorbis import OggVorbis
import mutagen.oggvorbis
from mutagen.flac import FLAC
import mutagen.flac
from mutagen.wave import WAVE
import mutagen.wave

def convert_image(input_path, output_path, format, quality=95, width=None, height=None, optimize=False):
    """
    Converts an image to a specified format, with optional resizing and optimization.

    Args:
        input_path (str): The path to the input image file.
        output_path (str): The path to save the converted image file.
        format (str): The target format (e.g., "JPEG", "PNG").
        quality (int): The quality for JPEG/WEBP formats (1-100).
        width (int, optional): The new width of the image. Defaults to None.
        height (int, optional): The new height of the image. Defaults to None.
        optimize (bool, optional): If True, optimize the image for file size. Defaults to False.

    Returns:
        tuple: A tuple containing a boolean indicating success and an error message string if unsuccessful.
    """
    try:
        image = Image.open(input_path)
        
        if width and height:
            image = image.resize((width, height), Image.Resampling.LANCZOS)

        # Ensure the image is in a mode that can be saved to the target format
        if format.lower() in ["jpeg", "jpg"]:
            if image.mode in ("RGBA", "P"):
                image = image.convert("RGB")
            image.save(output_path, format="JPEG", quality=quality, optimize=optimize)
        elif format.lower() == "webp":
            image.save(output_path, format="WEBP", quality=quality, optimize=optimize)
        elif format.lower() == "png":
            image.save(output_path, format="PNG", optimize=optimize)
        else:
            image.save(output_path, format=format)
        return True, None
    except FileNotFoundError:
        return False, f"Error: Input file not found at {input_path}"
    except Exception as e:
        return False, f"An unexpected error occurred: {e}"

def convert_video(input_path, output_path, preset="medium", resolution=None, bitrate=None, fps=None, aspect_ratio=None, start_time=None, end_time=None):
    """
    Converts a video to a specified format, with optional resizing, compression, frame rate, aspect ratio, and trimming.

    Args:
        input_path (str): The path to the input video file.
        output_path (str): The path to save the converted video file.
        preset (str): The ffmpeg preset for encoding speed/quality.
        resolution (str, optional): The new resolution (e.g., "1280x720"). Defaults to None.
        bitrate (str, optional): The new bitrate (e.g., "5000k"). Defaults to None.
        fps (int, optional): The new frame rate. Defaults to None.
        aspect_ratio (str, optional): The new aspect ratio (e.g., "16:9"). Defaults to None.
        start_time (float, optional): Start time in seconds for trimming. Defaults to None.
        end_time (float, optional): End time in seconds for trimming. Defaults to None.

    Returns:
        tuple: A tuple containing a boolean indicating success and an error message string if unsuccessful.
    """
    try:
        video = VideoFileClip(input_path)
        
        if resolution:
            video = video.resize(newsize=tuple(map(int, resolution.split('x'))))
        
        if fps:
            video = video.set_fps(fps)

        if aspect_ratio:
            # MoviePy doesn't have a direct aspect ratio setter, often handled by resize or ffmpeg_params
            # For now, we'll rely on ffmpeg_params for aspect ratio if needed, or assume resize handles it.
            pass 

        if start_time is not None and end_time is not None:
            video = video.subclip(start_time, end_time)
        elif start_time is not None:
            video = video.subclip(start_time)
        elif end_time is not None:
            video = video.subclip(0, end_time)


        ffmpeg_params = []
        if bitrate:
            ffmpeg_params.extend(["-b:v", bitrate])
        if aspect_ratio:
            ffmpeg_params.extend(["-aspect", aspect_ratio])


        video.write_videofile(output_path, preset=preset, codec='libx264', ffmpeg_params=ffmpeg_params)
        video.close()
        return True, None
    except FileNotFoundError:
        return False, f"Error: Input file not found at {input_path}"
    except Exception as e:
        return False, f"An error occurred during video conversion: {e}"

def convert_audio(input_path, output_path, format, bitrate=None):
    """
    Converts an audio file to a specified format, with optional bitrate compression.

    Args:
        input_path (str): The path to the input audio file.
        output_path (str): The path to save the converted audio file.
        format (str): The target format (e.g., "mp3", "wav", "ogg").
        bitrate (str, optional): The new bitrate (e.g., "192k"). Defaults to None.

    Returns:
        tuple: A tuple containing a boolean indicating success and an error message string if unsuccessful.
    """
    try:
        audio = AudioSegment.from_file(input_path)
        if bitrate:
            audio.export(output_path, format=format, bitrate=bitrate)
        else:
            audio.export(output_path, format=format)
        return True, None
    except FileNotFoundError:
        return False, f"Error: Input file not found at {input_path}"
    except pydub.exceptions.CouldNotDecodeError:
        return False, f"Error: Could not decode audio file. Ensure FFmpeg is installed and the file is valid."
    except Exception as e:
        return False, f"An unexpected error occurred during audio conversion: {e}"

def read_image_metadata(image_path):
    """
    Reads EXIF metadata from an image file.

    Args:
        image_path (str): The path to the image file.

    Returns:
        tuple: A tuple containing a dictionary of metadata (or None if no EXIF data) and an error message string if unsuccessful.
    """
    try:
        exif_dict = piexif.load(image_path)
        return exif_dict, None
    except piexif.InvalidImageDataError:
        return None, "No EXIF data found or invalid image data."
    except FileNotFoundError:
        return None, f"Error: Image file not found at {image_path}"
    except Exception as e:
        return None, f"An unexpected error occurred while reading EXIF data: {e}"

def write_image_metadata(image_path, exif_dict):
    """
    Writes EXIF metadata to an image file.

    Args:
        image_path (str): The path to the image file.
        exif_dict (dict): A dictionary containing EXIF data.

    Returns:
        tuple: A tuple containing a boolean indicating success and an error message string if unsuccessful.
    """
    try:
        piexif.insert(piexif.dump(exif_dict), image_path)
        return True, None
    except FileNotFoundError:
        return False, f"Error: Image file not found at {image_path}"
    except Exception as e:
        return False, f"An unexpected error occurred while writing EXIF data: {e}"

def read_audio_video_metadata(file_path):
    """
    Reads metadata from an audio or video file.

    Args:
        file_path (str): The path to the audio or video file.

    Returns:
        tuple: A tuple containing a dictionary of metadata (or None if no metadata) and an error message string if unsuccessful.
    """
    try:
        file_extension = Path(file_path).suffix.lower()
        audio = None
        if file_extension == ".mp3":
            audio = MP3(file_path)
        elif file_extension == ".mp4":
            audio = MP4(file_path)
        elif file_extension == ".ogg":
            audio = OggVorbis(file_path)
        elif file_extension == ".flac":
            audio = FLAC(file_path)
        elif file_extension == ".wav":
            audio = WAVE(file_path)
        else:
            return None, "Unsupported file type for metadata reading."

        if audio:
            metadata = {key: str(value) for key, value in audio.items()}
            return metadata, None
        return None, "No metadata found."
    except FileNotFoundError:
        return None, f"Error: File not found at {file_path}"
    except (mutagen.id3.ID3NoHeaderError, mutagen.mp4.MP4NoHeaderError, mutagen.oggvorbis.OggVorbisError, mutagen.flac.FLACNoHeaderError, mutagen.wave.WAVENoHeaderError) as e:
        return None, f"No metadata header found or invalid file: {e}"
    except Exception as e:
        return None, f"An unexpected error occurred while reading metadata: {e}"

def write_audio_video_metadata(file_path, metadata):
    """
    Writes metadata to an audio or video file.

    Args:
        file_path (str): The path to the audio or video file.
        metadata (dict): A dictionary containing metadata to write.

    Returns:
        tuple: A tuple containing a boolean indicating success and an error message string if unsuccessful.
    """
    try:
        file_extension = Path(file_path).suffix.lower()
        audio = None
        if file_extension == ".mp3":
            audio = MP3(file_path)
        elif file_extension == ".mp4":
            audio = MP4(file_path)
        elif file_extension == ".ogg":
            audio = OggVorbis(file_path)
        elif file_extension == ".flac":
            audio = FLAC(file_path)
        elif file_extension == ".wav":
            audio = WAVE(file_path)
        else:
            return False, "Unsupported file type for metadata writing."

        if audio:
            for key, value in metadata.items():
                audio[key] = value
            audio.save()
            return True, None
        return False, "Failed to load audio file for metadata writing."
    except FileNotFoundError:
        return False, f"Error: File not found at {file_path}"
    except Exception as e:
        return False, f"An unexpected error occurred while writing metadata: {e}"
