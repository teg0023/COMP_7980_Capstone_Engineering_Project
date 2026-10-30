# This project module contains classes and functions related to file activity detection. It was imported from Watchdog,
# a Python library for detecting file activity, in which can be installed in a virtual environment by using
# this command : pip install watchdog.
#
# References:
#   - https://www.geeksforgeeks.org/python/create-a-watchdog-in-python-to-look-for-filesystem-changes/
#   - https://pypi.org/project/watchdog/

import pathlib
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

_SCOPED_FILE_EXTENSIONS = ["txt", "pdf", "png", "jpg", "jpeg", "gif", "tif", "bmp", "avi", "wav", "mp4", "mov", "mp3",
                           "asf", "mid", "wma", "wmv", "aif", "doc", "docx", "pptx", "ppt", "xlsx", "java", "c", "cpp",
                           "py", "csv", "exe", "zip", "gz", "7z", "html", "css", "php", "js", "md", "yml", "cs"
                           ] # Constant of file extensions to cover.

_IGNORE = [pathlib.Path(f"{pathlib.Path.home()}\\AppData").as_posix().removeprefix("C:"), pathlib.Path("\\Windows").as_posix().removeprefix("C:"),
          pathlib.Path("\\ProgramData").as_posix().removeprefix("C:"), pathlib.Path("\\Program Files").as_posix().removeprefix("C:"),
           pathlib.Path("C:\\msys64").as_posix().removeprefix("C:"), pathlib.Path.cwd().as_posix().removeprefix("C:")]

def _write_log_file(_log_string= ""):
    # This method writes logged file activity to a file.

    if pathlib.Path("log.txt").exists():
        with open("log.txt", "a") as log_file:
            log_file.write(_log_string)
    else:
        pathlib.Path("log.txt").touch()
        with open("log.txt", "a") as log_file:
            log_file.write(_log_string)

class FileActivityDetection:
#   This class is used to set a current working directory of the filesystem to monitor,
#   and then runs detection until termination.

    current_directory = pathlib.Path("/").as_posix()

    def __init__(self):

        self.observer = Observer()

    def run(self):
        handler = FileActivityHandler()
        self.observer.schedule(handler, self.current_directory, recursive=True)
        self.observer.start()

        try:
            while True:
                time.sleep(5)
        except KeyboardInterrupt:
            self.observer.stop()
        self.observer.join()

    def run_2(self):

        handler = FileActivityHandler()
        self.observer.schedule(handler, self.current_directory, recursive=True)
        self.observer.start()

    def stop_2(self):

        self.observer.stop()
        self.observer.join()

class FileActivityHandler(FileSystemEventHandler):
#   This class is used to detect file activity based on file system events.

    @staticmethod
    def on_any_event(event):
#       This method is used to detect file activity based on file system events, in which the file is created,
#       modified, or deleted.
#
#       :param event: The file system event.

        _log_string = ""

        if (event.src_path.replace('\\','/').startswith(_IGNORE[0]) or event.src_path.replace('\\','/').startswith(_IGNORE[1]) or
            event.src_path.replace('\\','/').startswith(_IGNORE[2]) or event.src_path.replace('\\','/').startswith(_IGNORE[3])
            or event.src_path.replace('\\','/').startswith(_IGNORE[4]) or event.src_path.replace('\\','/').startswith(_IGNORE[5])) == False:
            if event.is_directory:
                return
            if event.event_type == 'created':
                timestamp = time.strftime("%H:%M:%S %m/%d/%Y", time.localtime())
                f = str(event.src_path).rsplit('.', maxsplit=1)
                if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                    print(f"File Created - {event.src_path.replace('\\', '/')} - {timestamp}")
                    _log_string = f"File Created - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                    _write_log_file(_log_string)
            elif event.event_type == 'modified':
                timestamp = time.strftime("%H:%M:%S %m/%d/%Y", time.localtime())
                f = str(event.src_path).rsplit('.', maxsplit=1)
                if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                    print(f"FILE MODIFIED - {event.src_path.replace('\\', '/')} - {timestamp}")
                    _log_string = f"FILE MODIFIED - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                    _write_log_file(_log_string)
            elif event.event_type == 'deleted':
                timestamp = time.strftime("%H:%M:%S %m/%d/%Y", time.localtime())
                f = str(event.src_path).rsplit('.', maxsplit=1)
                if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                    print(f"FILE DELETED - {event.src_path.replace('\\', '/')} - {timestamp}")
                    _log_string = f"FILE DELETED - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                    _write_log_file(_log_string)