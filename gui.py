#!/usr/bin/env python3

import gi
gi.require_version("Gtk", "4.0")

from gi.repository import Gtk, GLib
import json
import urllib.request
import subprocess
import threading
import pathlib
import re
import signal
import os
import re
#import wget
from pathlib import Path


APP_TITLE = "Lazy yt-dlp GTK4"


class LazyYTDLP(Gtk.Application):
    

    
    ###Version check
    
    def on_check_version(self, button):
	    try:
		    # Installed version
		    installed = subprocess.check_output(
		        ["yt-dlp", "--version"],
		        text=True
		    ).strip()

		    # Ubuntu repository version
		    apt_output = subprocess.check_output(
		        ["apt-cache", "policy", "yt-dlp"],
		        text=True
		    )

		    ubuntu_version = "Unknown"

		    for line in apt_output.splitlines():
		        if "Candidate:" in line:
		            ubuntu_version = line.split(":", 1)[1].strip()
		            break

		    # GitHub latest release
		    with urllib.request.urlopen(
		        "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
		    ) as response:
		        github_version = json.load(response)["tag_name"]

		    msg = (
		        f"Installed :                   :{installed}\n"
		        f"Ubuntu Repo Ver    :{ubuntu_version}\n"
		        f"GitHub                        :{github_version}\n\n"
		    )

		    if installed == github_version:
		        msg += "✓ Installed version matches latest GitHub release"
		    else:
		        msg += "⚠ GitHub has a newer release available"

		    self.show_message(
		        "yt-dlp Version Information",
		        msg
		    )

	    except Exception as e:
		    self.show_message(
		        "Version Check Error",
		        str(e)
		    )   

    def show_message(self, title, text):
	    dialog = Gtk.Dialog(
		    title=title,
		    transient_for=self.window,
		    modal=True
	    )

	    dialog.set_default_size(500, 200)

	    content = dialog.get_content_area()

	    label = Gtk.Label()
	    label.set_selectable(True)
	    label.set_wrap(True)
	    label.set_xalign(0)
	    label.set_text(text)

	    content.append(label)

	    close_btn = Gtk.Button(label="OK")
	    close_btn.connect(
		    "clicked",
		    lambda b: dialog.close()
	    )

	    content.append(close_btn)

	    dialog.present()



  
  ###About and Credits button

    def on_about(self, button):
	    dialog = Gtk.AboutDialog()

	    dialog.set_transient_for(self.window)
	    dialog.set_modal(True)

	    dialog.set_program_name("Lazy yt-dlp GTK4")
	    dialog.set_version("1.0")

	    dialog.set_comments(
		    "A simple GTK4 frontend for yt-dlp that "
		    "downloads audio and video and automatically "
		    "cleans up filenames."
	    )

	    dialog.set_website(
		    "https://github.com/yt-dlp/yt-dlp"
	    )

	    dialog.set_authors([
		    "Francis Fiorillo"
	    ])

	    dialog.set_license_type(
		    Gtk.License.MIT_X11
	    )
     
        
        #url = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp"
        
        #folder = os.path.expanduser(
            #"~/Downloads"
        #)
        
        #os.makedirs(folder, exist_ok=True)
        
        #wget.download (
            #url, 
            #out=os.path.join(folder, "yt-dlp")
        #)


	    dialog.present() 
    
        ##Create application ID to track processes
        
    def __init__(self):
        super().__init__(
            application_id="com.ff.lazyytdlp"
        )
        self.process = None
        
        ### Create Main Window GTK4

    def do_activate(self):

        self.window = Gtk.ApplicationWindow(
            application=self,
            title=APP_TITLE
        )

        self.window.set_default_size(1000, 700)

        outer = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=10
        )

        outer.set_margin_top(10)
        outer.set_margin_bottom(10)
        outer.set_margin_start(10)
        outer.set_margin_end(10)

        self.window.set_child(outer)

        #
        ####### URL input from youtube
        #

        url_label = Gtk.Label(label="Video URL")
        url_label.set_halign(Gtk.Align.START)

        self.url_entry = Gtk.Entry()
        self.url_entry.set_hexpand(True)
        self.url_entry.set_tooltip_text(
            "Paste YouTube or other supported video URL"
        )

        outer.append(url_label)
        outer.append(self.url_entry)

        #
        ####### Save Folder for audio or video
        #

        folder_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=5
        )

        self.folder_entry = Gtk.Entry()
        self.folder_entry.set_hexpand(True)

        self.folder_entry.set_text(
            str(pathlib.Path.home() / "Downloads")
        )

        self.folder_button = Gtk.Button(
            label="Browse"
        )
        self.folder_button.connect(
            "clicked",
            self.on_browse_folder
        )
        
        self.folder_entry.set_tooltip_text(
            "This is where the downloaded files will be saved"
        )
        
        self.folder_button.set_tooltip_text(
            "Browse for a download folder"
        )   

        folder_box.append(self.folder_entry)
        folder_box.append(self.folder_button)

        outer.append(Gtk.Label(
            label="Save Folder",
            halign=Gtk.Align.START
        ))

        outer.append(folder_box)

        #
        ############ Download Format Type
        #

        frame = Gtk.Frame(label="Download Type")

        radio_box = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=4
        )

        self.mode_mp3 = Gtk.CheckButton(
            label="MP3 Quick"
        )
        
        self.mode_mp3.set_tooltip_text(
            "This is preset quality 5 MP3."
        )

        self.mode_custom = Gtk.CheckButton(
            label="Custom Audio"
        )
        
        self.mode_custom.set_tooltip_text(
            "When selected set your format and quality."
        )

        self.mode_video = Gtk.CheckButton(
            label="Best MP4 Video"
        )
        
        self.mode_video.set_tooltip_text(
            "Retrieves the Best Video available."
        )

        self.mode_audio = Gtk.CheckButton(
            label="Best m4a Audio"
        )
        
        self.mode_audio.set_tooltip_text(
            "Retrieves the Best Best Audio available."
        )

        self.mode_custom.set_group(
            self.mode_mp3
        )

        self.mode_video.set_group(
            self.mode_mp3
        )

        self.mode_audio.set_group(
            self.mode_mp3
        )

        self.mode_mp3.set_active(True)

        radio_box.append(self.mode_mp3)
        radio_box.append(self.mode_custom)
        radio_box.append(self.mode_video)
        radio_box.append(self.mode_audio)

        frame.set_child(radio_box)

        outer.append(frame)

        #
        ######## Audio Settings Quality
        #

        options_grid = Gtk.Grid(
            column_spacing=10,
            row_spacing=10
        )

        format_label = Gtk.Label(label="Format")
        quality_label = Gtk.Label(label="Quality")

        self.format_combo = Gtk.ComboBoxText()

        for item in [
            "mp3",
            "m4a",
            "aac",
            "ogg",
            "opus",
            "wav",
            "flac"
        ]:
            #self.format_combo.append_text(item)
            self.format_combo.append(None, item)
            #selected = self.format_combo.get_active_text()

        self.format_combo.set_active(0)
        
        self.format_combo.set_tooltip_text(
            "Select the output audio format"
        )
        
        self.quality_entry = Gtk.Entry()
        self.quality_entry.set_text("5")
        self.quality_entry.set_tooltip_text(
            "Audio quality: 0=best, 10=least file"
        )

        options_grid.attach(format_label,0,0,1,1)
        options_grid.attach(self.format_combo,1,0,1,1)

        options_grid.attach(quality_label,0,1,1,1)
        options_grid.attach(self.quality_entry,1,1,1,1)

        outer.append(options_grid)

        #
        ######### Buttons  About Download ShowFormats and Stop
        #

        button_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8
        )

        
        ## Buttons and tool tips
        
        self.download_btn = Gtk.Button(
            label="Download"
        )
        
        self.download_btn.connect(
            "clicked",
            self.on_download
        )
        
        self.download_btn.set_tooltip_text(
            "This will download the selected URL and format selected"
        )
        
        self.formats_btn = Gtk.Button(
            label="Show Formats"
        )
        
        self.formats_btn = Gtk.Button(label="Show Formats")
        self.formats_btn.set_tooltip_text(
            "Display all available audio and video formats of the URL selected"
        )

        self.formats_btn.connect(
            "clicked",
            self.on_show_formats
        )

        self.stop_btn = Gtk.Button(
            label="Stop"
        )
        
        self.stop_btn = Gtk.Button(label="Stop")
        self.stop_btn.set_tooltip_text(
            "Stop the current download"
        )

        self.stop_btn.connect(
            "clicked",
            self.on_stop
        )
        
        self.cleanup_btn = Gtk.Button(
            label="CleanUp"
        )
        
        self.cleanup_btn = Gtk.Button(label="CleanUp")
        self.cleanup_btn.set_tooltip_text(
            "This will remane the downloaed files and remove unwanted text and symbols. If you stop the download early run this event to clean up the folder file names."
        )
        
        self.cleanup_btn.connect(
            "clicked",
            self.on_cleanup
        )
        
        self.update_btn = Gtk.Button(
            label="Check yt-dlp Version"
        )
        
        self.update_btn = Gtk.Button(label="Check yt-dlp Version")
        self.update_btn.set_tooltip_text(
            "Compare installed yt-dlp version with GitHub release"
        )
        
        self.update_btn.connect(
            "clicked", self.on_check_version
        )
        
        self.about_btn = Gtk.Button(
            label="About"
        )
        
        self.about_btn = Gtk.Button(label="About")
        self.about_btn.set_tooltip_text(
            "Program information and credits"
        )
        
        self.about_btn.connect(
            "clicked",
            self.on_about
        )
        
        
        
        button_box.append(
            self.download_btn
        )

        button_box.append(
            self.formats_btn
        )

        button_box.append(
            self.stop_btn
        )
        
        button_box.append(
            self.cleanup_btn
        )
        
        button_box.append(
            self.update_btn
        )
        
        button_box.append(
            self.about_btn
        )

        outer.append(button_box)

        #
        # ######Progress bar
        #

        self.progress = Gtk.ProgressBar()
        self.progress.set_show_text(True)

        outer.append(self.progress)
        
        self.progress.set_tooltip_text(
            "Current download progress"
        )    

        #
        # ######Log Output Terminal window and auto scroll
        #

        self.text_view = Gtk.TextView()

        self.text_view.set_editable(False)
        self.text_view.set_monospace(True)

        self.buffer = self.text_view.get_buffer()

        self.scroll = Gtk.ScrolledWindow()
        self.scroll.set_vexpand(True)
        self.scroll.set_child(self.text_view)
        outer.append(self.scroll)

        self.window.present()
        
    def log(self, text):
        def update():
            end = self.buffer.get_end_iter()
            self.buffer.insert(end, text + "\n")

            vadj = self.scroll.get_vadjustment()
            GLib.idle_add(
                vadj.set_value,
                vadj.get_upper() - vadj.get_page_size()
            )

            return False

        GLib.idle_add(update)        
        
        

    #def log(self, text):

        #def update():

            #end = self.buffer.get_end_iter()

            #self.buffer.insert(
                #end,
                #text + "\n"
            #)

            #return False

        #GLib.idle_add(update)

    def set_progress(self, value):

        def update():

            self.progress.set_fraction(value)

            self.progress.set_text(
                f"{int(value*100)}%"
            )

            return False

        GLib.idle_add(update)

    def on_browse_folder(self, button):

        dialog = Gtk.FileDialog()

        dialog.select_folder(
            self.window,
            None,
            self.on_folder_selected
        )


    def on_folder_selected(self, dialog, result):

        try:
            folder = dialog.select_folder_finish(result)

            if folder:
                self.folder_entry.set_text(
                    folder.get_path()
                )

        except Exception:
            pass

    def get_url(self):

        return self.url_entry.get_text().strip()

    def get_folder(self):

        return self.folder_entry.get_text().strip()

    def on_download(self, button):

        threading.Thread(
            target=self.download_worker,
            daemon=True
        ).start()

    def build_command(self):

        url = self.get_url()
        folder = self.get_folder()

        if self.mode_mp3.get_active():

            return [
                "yt-dlp",
                "--newline",
                "-x",
                "--audio-format",
                "mp3",
                "--audio-quality",
                "5",
                "-P",
                folder,
                url
            ]

        if self.mode_custom.get_active():

            fmt = self.format_combo.get_active_text()

            quality = self.quality_entry.get_text()

            return [
                "yt-dlp",
                "--newline",
                "-x",
                "--audio-format",
                fmt,
                "--audio-quality",
                quality,
                "-P",
                folder,
                url
            ]

        if self.mode_video.get_active():

            return [
                "yt-dlp",
                "--newline",
                "-f",
                "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b",
                "-P",
                folder,
                url
            ]

        return [
            "yt-dlp",
            "--newline",
            "-f", "bestaudio",
            "-x",
            "--format", "m4a",
            "-P",
            folder,
            url
        ]

    def jls_extract_def(self):
        return self

    def download_worker(self):

        url = self.get_url()

        if not url:
            self.log("URL Required")
            return

        cmd = self.build_command()

        self.log("")
        self.log("Running:")
        self.log(" ".join(cmd))
        self.log("")

        try:

            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )

            regex = re.compile(
                r'(\d+(?:\.\d+)?)%'
            )

            for line in self.process.stdout:

                self.log(line.rstrip())

                m = regex.search(line)

                if m:

                    pct = float(
                        m.group(1)
                    )

                    self.set_progress(
                        pct / 100.0
                    )

            self.process.wait()

            self.set_progress(1.0)

            self.log("")
            self.log("Finished.")

            self.cleanup_filenames(self.get_folder())

        except Exception as e:

            self.log(
                f"ERROR: {e}"
            )
            
    def on_cleanup(self, button):
        folder = self.get_folder()
        
        if not folder:
            self.log("No folder selected.")
            return
        
        try:
            self.cleanup_filenames(folder)
            self.log("Filename cleanup completed.")
        except Exception as e:
            self.log(f"Cleanup failed. {e}")
            
    def cleanup_filenames(self, folder):
        folder_path = Path(folder)

        for file in folder_path.iterdir():
            if not file.is_file():
                continue

            # Remove brackets and parentheses
            #new_name = re.sub(r'[\[\]\(\)]', '', file.name)
            new_name = re.sub(r'\([^)]*\)|\[[^]]*\]', '', file.name)

            # Replace underscores with spaces
            new_name = new_name.replace('_', ' ')

            # Remove duplicate spaces
            new_name = re.sub(r'\s+', ' ', new_name).strip()

            if new_name != file.name:
                new_file = file.with_name(new_name)

                try:
                    file.rename(new_file)
                    self.log(f"Renamed: {file.name} -> {new_name}")

                except Exception as e:
                    self.log(f"Rename failed: {e}")

    def on_stop(self, button):

        if self.process:

            try:

                self.process.terminate()

                self.log(
                    "Download stopped."
                )

            except Exception as e:

                self.log(str(e))

    def on_show_formats(self, button):

        threading.Thread(
            target=self.formats_worker,
            daemon=True
        ).start()

    def formats_worker(self):

        url = self.get_url()

        if not url:
            self.log(
                "Enter URL first."
            )
            return

        try:

            output = subprocess.check_output(
                [
                    "yt-dlp",
                    "--list-formats",
                    url
                ],
                text=True
            )

            self.log("")
            self.log(
                "======= FORMATS ======="
            )

            self.log(output)

        except Exception as e:

            self.log(f"ERROR: {e}")

app = LazyYTDLP()
app.run()
