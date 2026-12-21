import os
import subprocess
import glob


class Convert:
    def __init__(self, download_type, bit):
        self.download_type = download_type  # "audio", "video", or "both"
        self.bit = bit
        self.err = False

    def clear_files(self):
        # Remove all files from download folder prior to new convert
        for root, directories, files in os.walk(self.dl_path):
            for filename in files:
                fp = os.path.join(root, filename)
                os.remove(fp)

    def dl_convert(self, yturl):
        # Grab video(s) from youtube
        try:
            print("Now downloading")
            # Use os.path.join for the output template for robustness.
            # yt-dlp handles playlist URLs automatically.
            # --ignore-errors allows yt-dlp to continue if one video in a playlist fails.
            # Added other flags to minimize extra files and speed up.
            download_output_template = os.path.join(self.dl_path, '%(title)s.%(ext)s')
            
            # Determine format based on download type
            if self.download_type == "audio":
                # Download audio directly as mp3
                download_command = (
                    f'yt-dlp --ignore-errors -o "{download_output_template}" '
                    f'-f "bestaudio/best" --extract-audio --audio-format mp3 --audio-quality {self.bit} '
                    f'--no-simulate --no-write-description --no-write-info-json '
                    f'{yturl}'
                )
            else:
                # Download video (mp4) for video-only or both
                download_command = (
                    f'yt-dlp --ignore-errors -o "{download_output_template}" '
                    f'-t mp4 --no-simulate --no-write-description --no-write-info-json '
                    f'{yturl}'
                )
            
            print(f"Executing download command: {download_command}")
            dl_process = subprocess.run(download_command, shell=True, capture_output=True, text=True)

            if dl_process.returncode != 0:
                # yt-dlp might still download some files with --ignore-errors.
                # Log stderr for debugging.
                print(f"yt-dlp process finished with return code {dl_process.returncode}.")
                if dl_process.stderr:
                    print(f"yt-dlp stderr: {dl_process.stderr.strip()}")
            # self.err will be set if no files are found or if conversion fails.

        except Exception as e_dl:
            self.err = True
            print(f"Error during YouTube download phase: {e_dl}")

        # Convert video(s) to mp3 if needed (for "both" option or if audio-only download failed)
        if self.download_type in ["both", "video"]:
            try:
                mp4_files_pattern = os.path.join(self.dl_path, "*.mp4")
                downloaded_mp4_files = glob.glob(mp4_files_pattern)

                if not downloaded_mp4_files:
                    if not self.err: # Only print if no prior download error was flagged
                        print("No .mp4 files found for conversion. Check URL or download step.")
                    self.err = True # Flag error if no files to process
                else:
                    print(f"Found {len(downloaded_mp4_files)} .mp4 file(s) to process.")
                    for mp4_file_path in downloaded_mp4_files:
                        base_filename_with_ext = os.path.basename(mp4_file_path)
                        title_without_ext = os.path.splitext(base_filename_with_ext)[0]

                        # Only convert to audio if download_type is "both"
                        if self.download_type == "both":
                            mp3_filename = title_without_ext + ".mp3"
                            mp3_file_full_path = os.path.join(self.dl_path, mp3_filename)
                            
                            print(f"Converting '{base_filename_with_ext}' to '{mp3_filename}'...")
                            
                            ffmpeg_command = (
                                f'ffmpeg -i "{mp4_file_path}" -b:a {self.bit} -vn "{mp3_file_full_path}"'
                            )
                            
                            ffmpeg_process = subprocess.run(ffmpeg_command, shell=True, capture_output=True, text=True)

                            if ffmpeg_process.returncode == 0:
                                print(f"Successfully converted '{base_filename_with_ext}' to '{mp3_filename}'.")
                            else:
                                self.err = True
                                print(f"Error converting '{base_filename_with_ext}'.")
                                if ffmpeg_process.stderr:
                                    print(f"FFmpeg stderr: {ffmpeg_process.stderr.strip()}")
                        
                        # For "video" type, keep the video file as is
                        print(f"Keeping video file: {base_filename_with_ext}")

            except Exception as e_convert:
                self.err = True
                print(f"Error during ffmpeg conversion or file processing stage: {e_convert}")

        if not self.err:
            return "All downloads and conversions complete."
        else:
            return "One or more errors occurred during download or conversion. Please check logs."

    @property
    def dl_path(self):
        # return r"D:\Programming\ytdl_v2\files" + "\\"
        return r"/files/"
