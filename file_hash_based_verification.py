import pathlib
import sqlite3
import file_hash_storage

SCOPED_FILE_EXTENSIONS = ["txt", "pdf", "png", "jpg", "jpeg", "doc", "docx", "pptx", "ppt", "xlsx",
                          ]


def find_modified_files(res, modified_files, modified_files_count):
    res.execute(
        """SELECT temp_hashes.filepath, temp_hashes.filehash, file_root_hashes.filehash FROM temp_hashes INNER JOIN file_root_hashes ON temp_hashes.filepath = file_root_hashes.filepath ORDER BY temp_hashes.filepath""")
    rows = res.fetchall()

    for row in rows:
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        r = r.split(",")
        if r[1] != r[2]:
            modified_files_count = modified_files_count + 1
            modified_files.append(r[0])
    return modified_files, modified_files_count


def find_deleted_files(res, deleted_files, deleted_files_count):
    for row in res.execute(
            """SELECT file_root_hashes.filepath FROM file_root_hashes WHERE file_root_hashes.filehash NOT IN (SELECT temp_hashes.filehash FROM temp_hashes) ORDER BY file_root_hashes.filepath"""):
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        deleted_files.append(r)
        deleted_files_count = deleted_files_count + 1
    return deleted_files, deleted_files_count


def find_copied_or_moved_files(res, copied_or_moved_files, copied_or_moved_files_count):
    for row in res.execute(
            """SELECT temp_hashes.filepath FROM temp_hashes EXCEPT SELECT file_root_hashes.filepath FROM file_root_hashes WHERE temp_hashes.filehash IN (SELECT file_root_hashes.filehash FROM file_root_hashes) ORDER BY temp_hashes.filepath"""):
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        copied_or_moved_files.append(r)
        copied_or_moved_files_count = copied_or_moved_files_count + 1
    return copied_or_moved_files, copied_or_moved_files_count


def find_created_files(res, created_files, created_files_count):
    for row in res.execute(
            """SELECT temp_hashes.filepath FROM temp_hashes EXCEPT SELECT file_root_hashes.filepath FROM file_root_hashes WHERE temp_hashes.filehash NOT IN (SELECT file_root_hashes.filehash FROM file_root_hashes) ORDER BY temp_hashes.filepath"""):
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        created_files.append(r)
        created_files_count = created_files_count + 1
    return created_files, created_files_count


def display_verification_results(modified_files, modified_files_count, deleted_files, deleted_files_count,
                                 copied_or_moved_files, copied_or_moved_files_count, created_files,
                                 created_files_count):
    if modified_files_count == 0 and created_files_count == 0 and copied_or_moved_files_count == 0 and deleted_files_count == 0:
        display_string = "----------------------------VERIFICATION RESULTS----------------------------"
        display_string += "\nNo files have been modified, deleted or copied/moved."
        return display_string
    else:
        display_string = "----------------------------VERIFICATION RESULTS----------------------------"
        display_string += "\nFILES MODIFIED: " + str(modified_files_count)
        display_string += "\n" + str(modified_files)
        display_string += "\n\nFILES DELETED: " + str(deleted_files_count)
        display_string += "\n" + str(deleted_files)
        display_string += "\n\nFILES COPIED/MOVED: " + str(copied_or_moved_files_count)
        display_string += "\n" + str(copied_or_moved_files)
        display_string += "\n\nFILES CREATED: " + str(created_files_count)
        display_string += "\n" + str(created_files)
        return display_string


def hash_verification_process():
    deletedFiles = []
    deletedFilesCount = 0
    modifiedFiles = []
    modifiedFilesCount = 0
    createdFiles = []
    createdFilesCount = 0
    copiedOrMovedFiles = []
    copiedOrMovedFilesCount = 0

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

    modifiedFiles, modifiedFilesCount = find_modified_files(res, modifiedFiles, modifiedFilesCount)

    deletedFiles, deletedFilesCount = find_deleted_files(res, deletedFiles, deletedFilesCount)

    copiedOrMovedFiles, copiedOrMovedFilesCount = find_copied_or_moved_files(res, copiedOrMovedFiles,
                                                                             copiedOrMovedFilesCount)

    createdFiles, createdFilesCount = find_created_files(res, createdFiles, createdFilesCount)

    return display_verification_results(modifiedFiles, modifiedFilesCount, deletedFiles, deletedFilesCount,
                                        copiedOrMovedFiles, copiedOrMovedFilesCount, createdFiles, createdFilesCount)