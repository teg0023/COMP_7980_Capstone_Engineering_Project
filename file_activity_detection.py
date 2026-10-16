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

SCOPED_FILE_EXTENSIONS = ["txt", "pdf", "png", "jpg", "jpeg", "doc", "docx", "pptx", "ppt", "xlsx",
                          ] # Constant of file extensions to cover.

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

class FileActivityHandler(FileSystemEventHandler):
#   This class is used to detect file activity based on file system events.

    @staticmethod
    def on_any_event(event):
#       This method is used to detect file activity based on file system events, in which the file is created,
#       modified, or deleted.
#
#       :param event: The file system event.

        if event.is_directory:
            return
        if event.event_type == 'created':
            timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
            f = str(event.src_path).rsplit('.', maxsplit=1)
            if len(f) > 1 and f[-1].lower() in SCOPED_FILE_EXTENSIONS:
                print(f"File Created - {event.src_path.replace('\\', '/')} - {timestamp}")
        elif event.event_type == 'modified':
            timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
            f = str(event.src_path).rsplit('.', maxsplit=1)
            if len(f) > 1 and f[-1].lower() in SCOPED_FILE_EXTENSIONS:
                print(f"FILE MODIFIED - {event.src_path.replace('\\', '/')} - {timestamp}")
        elif event.event_type == 'deleted':
            timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
            f = str(event.src_path).rsplit('.', maxsplit=1)
            if len(f) > 1 and f[-1].lower() in SCOPED_FILE_EXTENSIONS:
                print(f"FILE DELETED - {event.src_path.replace('\\', '/')} - {timestamp}")