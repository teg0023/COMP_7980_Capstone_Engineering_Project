import hashlib
import pathlib
import sqlite3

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

    path = pathlib.Path("/")
    for cwd, subdirs, files in path.walk():
        for file in files:
            try:
                if str(cwd.as_posix()) == '/':
                    filepath = f"{cwd.as_posix()}{file}"
                    filehash = hash_file(filepath)
                    data = (filepath, filehash)
                    res.execute("""INSERT INTO file_root_hashes VALUES(?, ?)""", data)
                else:
                    filepath = f"{cwd.as_posix()}/{file}"
                    filehash = hash_file(filepath)
                    data = (filepath, filehash)
                    res.execute("""INSERT INTO file_root_hashes VALUES(?, ?)""", data)
            except Exception:
                if str(cwd.as_posix()) == '/':
                    print(f"{cwd.as_posix()}{file} does not exist or cannot be opened")
                else:
                    print(f"{cwd.as_posix()}/{file} does not exist or cannot be opened")