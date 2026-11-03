# This project module contains functions for collecting root hashes of files and storing them in a database.

import hashlib
import pathlib
import sqlite3

__SCOPED_FILE_EXTENSIONS = ["txt", "pdf", "png", "jpg", "jpeg", "gif", "tif", "bmp", "avi", "wav", "mp4", "mov", "mp3",
                           "asf", "mid", "wma", "wmv", "aif", "doc", "docx", "pptx", "ppt", "xlsx", "java", "c", "cpp",
                           "py", "csv", "exe", "zip", "gz", "7z", "html", "css", "php", "js", "md", "yml", "cs"
                           ] # Constant of file extensions to cover.

__IGNORE = [pathlib.Path(f"{pathlib.Path.home()}\\AppData").as_posix().removeprefix("C:"), pathlib.Path("C:\\Windows").as_posix().removeprefix("C:"),
          pathlib.Path("C:\\ProgramData").as_posix().removeprefix("C:"), pathlib.Path("C:\\Program Files").as_posix().removeprefix("C:"),
            pathlib.Path("C:\\msys64").as_posix().removeprefix("C:"), pathlib.Path.cwd().as_posix().removeprefix("C:")]
# Constant of filepaths to ignore.
def __hash_file(filepath : str):
#   This functions computes the SHA256 hash of the file given by filepath.
#
#   :param filepath: The path to the file
#   :return: SHA 256 hash of the file, otherwise an empty string.

    try:
        with open(filepath, "rb") as file:
           filehash = hashlib.file_digest(file, "SHA256").hexdigest()

        return filehash
    except OSError:
        print(f"{filepath} may not exist or is not readable")
        return ""
def collect_store_file_hashes():
#   Collects file hashes and then stores them in a database.

    conn = sqlite3.connect("program.db")
    conn.autocommit = True
    c = conn.cursor()
    res = c.execute("""CREATE TABLE IF NOT EXISTS file_root_hashes(filepath, filehash)""")
    res.execute("""DELETE FROM file_root_hashes""")
    data = []

    # Scan the files recursively from the current working directory.
    path = pathlib.Path("/")
    print("Scanning files ...")
    for cwd, subdirs, files in path.walk():
        if (cwd.as_posix().startswith(__IGNORE[0]) or cwd.as_posix().startswith(__IGNORE[1]) or cwd.as_posix().startswith(__IGNORE[2])
            or cwd.as_posix().startswith(__IGNORE[3]) or cwd.as_posix().startswith(__IGNORE[4]) or cwd.as_posix().startswith(__IGNORE[5])) == False:

            if cwd.parent.as_posix().removeprefix("C:").startswith(
                    pathlib.Path.home().parent.as_posix().removeprefix("C:")):
                if (cwd.as_posix().removeprefix("C:").startswith(
                        pathlib.Path(f"{pathlib.Path.home().parent}\\Default").as_posix().removeprefix("C:")) or
                    cwd.as_posix().removeprefix("C:").startswith(
                        pathlib.Path(f"{pathlib.Path.home().parent}\\Public").as_posix().removeprefix("C:")) or
                    cwd.as_posix().removeprefix("C:").startswith(
                        pathlib.Path.home().as_posix().removeprefix("C:"))) == False:
                    continue

            for file in files:
                f = file.rsplit('.', maxsplit=1)
                if len(f) > 1 and f[-1].lower() in __SCOPED_FILE_EXTENSIONS:
                    # Collect the filepath and hash of the file.
                    try:
                        if str(cwd.as_posix()) == '/':
                            filepath = f"{cwd.as_posix()}{file}"
                            filehash = __hash_file(filepath)
                            data.append((filepath, filehash))
                        else:
                            filepath = f"{cwd.as_posix()}/{file}"
                            filehash = __hash_file(filepath)
                            data.append((filepath, filehash))
                    except Exception:
                        if str(cwd.as_posix()) == '/':
                            print(f"{cwd.as_posix()}{file} does not exist or cannot be opened")
                        else:
                            print(f"{cwd.as_posix()}/{file} does not exist or cannot be opened")

    for row in data:
        res.execute("""INSERT INTO file_root_hashes VALUES (?, ?)""", row)
    res.close()
    print("Scan complete.")