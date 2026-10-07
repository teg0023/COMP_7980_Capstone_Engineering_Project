import pathlib
import sqlite3
import file_hash_storage

deletedFiles = []
deletedFilesCount = 0
modifiedFiles = []
modifiedFilesCount = 0
createdFiles = []
createdFilesCount = 0
copiedOrMovedFiles = []
copiedOrMovedFilesCount = 0

def find_modified_files(res):

    res.execute(
        """SELECT temp_hashes.filepath, temp_hashes.filehash, file_root_hashes.filehash FROM temp_hashes INNER JOIN file_root_hashes ON temp_hashes.filepath = file_root_hashes.filepath ORDER BY temp_hashes.filepath""")
    rows = res.fetchall()

    for row in rows:
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        r = r.split(",")
        if r[1] != r[2]:
            modifiedFilesCount = modifiedFilesCount + 1
            modifiedFiles.append(r[0])
def find_deleted_files(res):
    for row in res.execute("""SELECT file_root_hashes.filepath FROM file_root_hashes WHERE file_root_hashes.filehash NOT IN (SELECT temp_hashes.filehash FROM temp_hashes)"""):
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        deletedFiles.append(r)
        deletedFilesCount = deletedFilesCount + 1

def find_copied_or_moved_files(res):
    return
def find_created_files(res):
    return
def hash_verification_process():

    conn = sqlite3.connect("root_hashes.db")
    conn.autocommit = True
    c = conn.cursor()
    res = c.execute("""CREATE TABLE IF NOT EXISTS file_root_hashes(filepath, hash)""")
    res.execute("""CREATE TEMPORARY TABLE temp_hashes(filepath, hash)""")
    data = []
    path = pathlib.Path("/")
    for cwd, subdirs, files in path.walk():
        for file in files:
            try:
                if str(cwd.as_posix()) == '/':
                    filepath = f"{cwd.as_posix()}{file}"
                    filehash = file_hash_storage.hash_file(filepath)
                    data.append((filepath, filehash))
                else:
                    filepath = f"{cwd.as_posix()}/{file}"
                    filehash = file_hash_storage.hash_file(filepath)
                    data.append((filepath, filehash))
            except Exception:
                if str(cwd.as_posix()) == '/':
                    print(f"{cwd.as_posix()}{file} does not exist or cannot be opened")
                else:
                    print(f"{cwd.as_posix()}/{file} does not exist or cannot be opened")

    for d in data:
        res.execute("""INSERT INTO temp_hashes VALUES(?, ?)""", d)

    find_modified_files(res)

    find_deleted_files(res)

    ###find_copied_or_moved_files(res)

    ###find_created_files(res)

    ###Format the results