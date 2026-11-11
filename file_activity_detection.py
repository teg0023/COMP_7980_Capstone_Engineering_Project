# This project module contains classes and functions related to file activity detection. It was imported from Watchdog,
# a Python library for detecting file activity, in which can be installed in a virtual environment by using
# this command : pip install watchdog.
#
# The python library plyer is also used to generate a notification of suspicious activity, which can be installed using
# this command: pip install plyer.
#
# References:
#   - https://www.geeksforgeeks.org/python/create-a-watchdog-in-python-to-look-for-filesystem-changes/
#   - https://pypi.org/project/watchdog/
#   - https://pypi.org/project/plyer/

import pathlib
import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import shutil
from plyer import notification

_SCOPED_FILE_EXTENSIONS = ["txt", "pdf", "png", "jpg", "jpeg", "gif", "tif", "bmp", "avi", "wav", "mp4", "mov", "mp3",
                           "asf", "mid", "wma", "wmv", "aif", "doc", "docx", "pptx", "ppt", "xlsx", "java", "c", "cpp",
                           "py", "csv", "exe", "zip", "gz", "7z", "html", "css", "php", "js", "md", "yml", "cs"
                           ] # Constant of file extensions to cover.

_IGNORE = [pathlib.Path("\\Windows").as_posix().removeprefix("C:"), pathlib.Path("\\ProgramData").as_posix().removeprefix("C:"),
           pathlib.Path("\\Program Files").as_posix().removeprefix("C:"), pathlib.Path("C:\\msys64").as_posix().removeprefix("C:"),
           pathlib.Path().cwd().as_posix().removeprefix("C:")]

__log_string = ""

def _write_log_file(log_string= ""):
    # This method writes logged file activity to a file.
    global __log_string

    if (pathlib.Path("writelog").exists()):
        pathlib.Path("writelog").chmod(0o666)
    __log_string += log_string
    try:
        if pathlib.Path("backup").is_dir() == False:
            pathlib.Path("backup").mkdir(0x444)

        with open("writelog", "w") as log_file:
            log_file.write(__log_string)
        log_timestamp = time.strftime("_%H_%M_%S__%d_%m_%Y", time.localtime())
        shutil.copy("writelog", f"backup/readlog-{log_timestamp}")
        pathlib.Path(f"backup/readlog-{log_timestamp}").chmod(0o444)
    except OSError:
        return

class FileActivityDetection:
#   This class is used to set a current working directory of the filesystem to monitor,
#   and then runs detection until termination.

    current_directory = pathlib.Path("/").as_posix()

    def __init__(self):
        self.observer = Observer()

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

        if (event.src_path.replace('\\','/').startswith(_IGNORE[0]) or event.src_path.replace('\\','/').startswith(_IGNORE[1]) or
            event.src_path.replace('\\','/').startswith(_IGNORE[2]) or event.src_path.replace('\\','/').startswith(_IGNORE[3]) or
            event.src_path.replace('\\','/').startswith(_IGNORE[4])) == False:

            if event.is_directory:
                return
            if (event.src_path.replace('\\','/').startswith(pathlib.Path.home().parent.as_posix().removeprefix("C:"))
                and (event.src_path.replace('\\','/').startswith(pathlib.Path(f"{pathlib.Path.home().parent}\\Public\\").as_posix().removeprefix("C:"))
                or event.src_path.replace('\\','/').startswith(pathlib.Path(f"{pathlib.Path.home().parent}\\Default").as_posix().removeprefix("C:"))
                or event.src_path.replace('\\','/').startswith(f"{pathlib.Path.home().as_posix().removeprefix("C:")}/")) == True):
                if "AppData" in event.src_path.replace('\\', '/'):
                    return
                else:
                    if event.event_type == 'created':
                        timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
                        f = str(event.src_path).rsplit('.', maxsplit=1)
                        if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                            print(f"File Created - {event.src_path.replace('\\', '/')} - {timestamp}")
                            log_string = f"File Created - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                            _write_log_file(log_string)

                    elif event.event_type == 'modified':
                        timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
                        f = str(event.src_path).rsplit('.', maxsplit=1)
                        if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                            print(f"FILE MODIFIED - {event.src_path.replace('\\', '/')} - {timestamp}")
                            log_string = f"FILE MODIFIED - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                            _write_log_file(log_string)

                    elif event.event_type == 'deleted':
                        timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
                        f = str(event.src_path).rsplit('.', maxsplit=1)
                        if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                            print(f"FILE DELETED - {event.src_path.replace('\\', '/')} - {timestamp}")
                            log_string = f"FILE DELETED - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                            _write_log_file(log_string)
            elif (event.src_path.replace('\\','/').startswith(pathlib.Path.home().parent.as_posix().removeprefix("C:")) and
                  event.src_path.replace('\\', '/').count("/") > 2):

                if "AppData" in event.src_path.replace('\\', '/'):
                    return

                suspicious_timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
                print(f"SUSPICIOUS ACTIVITY DETECTED: Access to another user's directory and files! - {suspicious_timestamp}")
                print(f"\tUSER DIRECTORY ACCESSED: {event.src_path.replace('\\', '/').split('/', maxsplit=3)[1]}/{event.src_path.replace('\\', '/').split('/', maxsplit=3)[2]}")
                suspicious_string = f"SUSPICIOUS ACTIVITY DETECTED: Access to another user's directory and files! - {suspicious_timestamp}\n"
                suspicious_string += f"\tUSER DIRECTORY ACCESSED: {event.src_path.replace('\\', '/').split('/', maxsplit=3)[1]}/{event.src_path.replace('\\', '/').split('/', maxsplit=3)[2]}\n"
                _write_log_file(suspicious_string)
                notification.notify(title="SUSPICIOUS ACTIVITY ALERT", message=suspicious_string, timeout=10)

                if event.event_type == 'created':
                    timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
                    f = str(event.src_path).rsplit('.', maxsplit=1)
                    if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                        print(f"File Created - {event.src_path.replace('\\', '/')} - {timestamp}")
                        log_string = f"File Created - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                        _write_log_file(log_string)

                elif event.event_type == 'modified':
                    timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
                    f = str(event.src_path).rsplit('.', maxsplit=1)
                    if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                        print(f"FILE MODIFIED - {event.src_path.replace('\\', '/')} - {timestamp}")
                        log_string = f"FILE MODIFIED - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                        _write_log_file(log_string)

                elif event.event_type == 'deleted':
                    timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
                    f = str(event.src_path).rsplit('.', maxsplit=1)
                    if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                        print(f"FILE DELETED - {event.src_path.replace('\\', '/')} - {timestamp}")
                        log_string = f"FILE DELETED - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                        _write_log_file(log_string)
            else:
                if event.event_type == 'created':
                    timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
                    f = str(event.src_path).rsplit('.', maxsplit=1)
                    if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                        print(f"File Created - {event.src_path.replace('\\', '/')} - {timestamp}")
                        log_string = f"File Created - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                        _write_log_file(log_string)

                elif event.event_type == 'modified':
                    timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
                    f = str(event.src_path).rsplit('.', maxsplit=1)
                    if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                        print(f"FILE MODIFIED - {event.src_path.replace('\\', '/')} - {timestamp}")
                        log_string = f"FILE MODIFIED - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                        _write_log_file(log_string)

                elif event.event_type == 'deleted':
                    timestamp = time.strftime("%H:%M:%S %d/%m/%Y", time.localtime())
                    f = str(event.src_path).rsplit('.', maxsplit=1)
                    if len(f) > 1 and f[-1].lower() in _SCOPED_FILE_EXTENSIONS:
                        print(f"FILE DELETED - {event.src_path.replace('\\', '/')} - {timestamp}")
                        log_string = f"FILE DELETED - {event.src_path.replace('\\', '/')} - {timestamp}\n"
                        _write_log_file(log_string)