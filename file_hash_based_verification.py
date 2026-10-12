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

SCOPED_FILE_EXTENSIONS = ["txt", "pdf", "png", "jpg", "jpeg", "doc", "docx", "pptx", "ppt", "xlsx",
                          ]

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
    for row in res.execute("""SELECT file_root_hashes.filepath FROM file_root_hashes WHERE file_root_hashes.filehash NOT IN (SELECT temp_hashes.filehash FROM temp_hashes) ORDER BY file_root_hashes.filepath"""):
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        deletedFiles.append(r)
        deletedFilesCount = deletedFilesCount + 1

def find_copied_or_moved_files(res):

    for row in res.execute("""SELECT temp_hashes.filepath FROM temp_hashes EXCEPT SELECT file_root_hashes.filepath FROM file_root_hashes WHERE temp_hashes.filehash IN (SELECT file_root_hashes.filehash FROM file_root_hashes) ORDER BY temp_hashes.filepath"""):
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        copiedOrMovedFiles.append(r)
        copiedOrMovedFilesCount = copiedOrMovedFilesCount + 1

def find_created_files(res):
    for row in res.execute("""SELECT temp_hashes.filepath FROM temp_hashes EXCEPT SELECT file_root_hashes.filepath FROM file_root_hashes WHERE temp_hashes.filehash NOT IN (SELECT file_root_hashes.filehash FROM file_root_hashes) ORDER BY temp_hashes.filepath"""):
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        createdFiles.append(r)
        createdFilesCount = createdFilesCount + 1

def display_verification_results():

    if modifiedFilesCount == 0 and createdFilesCount == 0 and copiedOrMovedFilesCount == 0 and deletedFilesCount == 0:
        display_string = "----------------------------VERIFICATION RESULTS----------------------------"
        display_string += "\nNo files have been modified, deleted or copied/moved."
        return display_string
    else:
        display_string = "----------------------------VERIFICATION RESULTS----------------------------"
        display_string += "\nFILES MODIFIED: " + str(modifiedFilesCount)
        display_string += "\n" + str(modifiedFiles)
        display_string += "\n\nFILES DELETED: " + str(deletedFilesCount)
        display_string += "\n" + str(deletedFiles)
        display_string += "\n\nFILES COPIED/MOVED: " + str(modifiedFilesCount)
        display_string += "\n" + str(copiedOrMovedFiles)
        display_string += "\n\nFILES CREATED: " + str(createdFilesCount)
        display_string += "\n" + str(createdFiles)
        return display_string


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
            f = file.split('.', maxsplit=1)
            if len(f) > 1 and f[-1].lower() in SCOPED_FILE_EXTENSIONS:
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

    find_copied_or_moved_files(res)

    find_created_files(res)

    return display_verification_results()