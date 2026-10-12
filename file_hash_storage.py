import hashlib
import pathlib
import sqlite3

SCOPED_FILE_EXTENSIONS = ["txt", "pdf", "png", "jpg", "jpeg", "doc", "docx", "pptx", "ppt", "xlsx",
                          ]

def hash_file(filepath : str):

    try:
        with open(filepath, "rb") as file:
           filehash = hashlib.file_digest(file, "SHA256").hexdigest()

        return filehash
    except OSError:
        print(f"{filepath} may not exist or is not readable")
        return ""

def collect_store_file_hashes():

    conn = sqlite3.connect("root_hashes.db")
    conn.autocommit = True
    c = conn.cursor()
    res = c.execute("""CREATE TABLE IF NOT EXISTS file_root_hashes(filepath, hash)""")
    res.execute("""DELETE FROM file_root_hashes""")
    data = []
    path = pathlib.Path("/")
    for cwd, subdirs, files in path.walk():
        for file in files:
            f = file.split('.', maxsplit=1)
            if len(f) > 1 and f[-1].lower() in SCOPED_FILE_EXTENSIONS:
                try:
                    if str(cwd.as_posix()) == '/':
                        filepath = f"{cwd.as_posix()}{file}"
                        filehash = hash_file(filepath)
                        data.append((filepath, filehash))
                    else:
                        filepath = f"{cwd.as_posix()}/{file}"
                        filehash = hash_file(filepath)
                        data.append((filepath, filehash))
                except Exception:
                    if str(cwd.as_posix()) == '/':
                        print(f"{cwd.as_posix()}{file} does not exist or cannot be opened")
                    else:
                        print(f"{cwd.as_posix()}/{file} does not exist or cannot be opened")

    for row in data:
        res.execute("""INSERT INTO file_root_hashes VALUES (?, ?)""", row)
    res.close()