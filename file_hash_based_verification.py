# This project module contains functions to verify modification and deletion (or copy/moved/creation)
# of files in a filesystem.

import pathlib
import sqlite3
import file_hash_storage



__SCOPED_FILE_EXTENSIONS = ["txt", "pdf", "png", "jpg", "jpeg", "gif", "tif", "bmp", "avi", "wav", "mp4", "mov", "mp3",
                           "asf", "mid", "wma", "wmv", "aif", "doc", "docx", "pptx", "ppt", "xlsx", "java", "c", "cpp",
                           "py", "csv", "exe", "zip", "gz", "7z", "html", "css", "php", "js", "md", "yml", "cs"
                           ] # Constant of file extensions to cover.

__IGNORE = [pathlib.Path(f"{pathlib.Path.home()}\\AppData").as_posix().removeprefix("C:"), pathlib.Path("C:\\Windows").as_posix().removeprefix("C:"),
          pathlib.Path("C:\\ProgramData").as_posix().removeprefix("C:"), pathlib.Path("C:\\Program Files").as_posix().removeprefix("C:"),
            pathlib.Path("C:\\msys64").as_posix().removeprefix("C:"), pathlib.Path.cwd().as_posix().removeprefix("C:")]
# Constant of filepaths to ignore.
def __find_modified_files(res, modified_files, modified_files_count):
#   Finds files that have been modified via sqlite query.
#
#   :param res: SQLite cursor object.
#   :param modified_files: List of names of files modified
#   :param modified_files_count: Number of modified files
#   :return: List of names of files modified, and number of modified

    res.execute(
        """SELECT temp_hashes.filepath, temp_hashes.filehash, file_root_hashes.filehash FROM temp_hashes INNER JOIN file_root_hashes ON temp_hashes.filepath = file_root_hashes.filepath ORDER BY temp_hashes.filepath""")
    rows = res.fetchall()

    for row in rows:
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        r = r.rsplit(",", maxsplit=2)
        if r[1] != r[2]:
            modified_files_count = modified_files_count + 1
            modified_files.append(r[0])
    return modified_files, modified_files_count
def __find_deleted_files(res, deleted_files, deleted_files_count):
#   Finds files that have been deleted via sqlite query.
#
#   :param res: SQLite cursor object.
#   :param modified_files: List of names of files deleted
#   :param modified_files_count: Number of deleted files
#   :return: List of names of files deleted, and number of deleted files

    for row in res.execute("""SELECT filepath FROM file_root_hashes WHERE filepath NOT IN (SELECT filepath FROM temp_hashes) ORDER BY file_root_hashes.filepath"""):
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        deleted_files.append(r)
        deleted_files_count = deleted_files_count + 1
    return deleted_files, deleted_files_count

def __find_copied_or_moved_files(res, copied_or_moved_files, copied_or_moved_files_count):
#   Finds files that have been copied/moved/created via sqlite query.
#
#   :param res: SQLite cursor object.
#   :param modified_files: List of names of files copied/moved/created
#   :param modified_files_count: Number of copied/moved/created files
#   :return: List of names of files copied/moved/created, and number of copied/moved/created files

    for row in res.execute("""SELECT filepath FROM temp_hashes 
                                EXCEPT 
                                SELECT filepath FROM file_root_hashes 
                                [WHERE temp_hashes.filehash IN (SELECT file_root_hashes.filehash FROM file_root_hashes)] 
                                ORDER BY temp_hashes.filepath"""):
        r = str(row)
        r = r.removeprefix("(").removesuffix(")")
        copied_or_moved_files.append(r)
        copied_or_moved_files_count = copied_or_moved_files_count + 1
    return copied_or_moved_files, copied_or_moved_files_count

def __display_verification_results(modified_files, modified_files_count, deleted_files, deleted_files_count, copied_or_moved_files, copied_or_moved_files_count):
#   Displays the results of hash-based verification of files.
#
#   :param modified_files: List of names of files modified
#   :param modified_files_count: Number of modified files
#   :param deleted_files: List of names of files deleted
#   :param deleted_files_count: Number of deleted files
#   :param copied_or_moved_files: List of names of files copied/moved/created
#   :param copied_or_moved_files_count: Number of copied/moved/created files
#   :return: The string of the verification results.

    if modified_files_count == 0 and copied_or_moved_files_count == 0 and deleted_files_count == 0:
        display_string = "\t\tVERIFICATION RESULTS"
        display_string += "\nNo files have been modified, deleted or copied/moved."
        return display_string
    else:
        display_string = "\t\tVERIFICATION RESULTS"
        display_string += "\nFILES MODIFIED: " + str(modified_files_count)
        display_string += "\n" + str(modified_files)
        display_string += "\n\nFILES DELETED: " + str(deleted_files_count)
        display_string += "\n" + str(deleted_files)
        display_string += "\n\nFILES COPIED/MOVED/CREATED: " + str(copied_or_moved_files_count)
        display_string += "\n" + str(copied_or_moved_files)
        return display_string


def hash_verification_process():
#    The functions conducts the whole hash-based verification process.
#
#    :return: The verification results as string.

    deletedFiles = []
    deletedFilesCount = 0
    modifiedFiles = []
    modifiedFilesCount = 0
    copiedOrMovedFiles = []
    copiedOrMovedFilesCount = 0

    conn = sqlite3.connect("program.db")
    conn.autocommit = True
    c = conn.cursor()
    res = c.execute("""CREATE TABLE IF NOT EXISTS file_root_hashes(filepath, filehash)""")
    res.execute("""CREATE TEMPORARY TABLE temp_hashes(filepath, filehash)""")
    data = []

    # Scan the files recursively from the current working directory.
    path = pathlib.Path("/")
    print("Verifying files ...")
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
                            filehash = file_hash_storage.__hash_file(filepath)
                            data.append((filepath, filehash))
                        else:
                            filepath = f"{cwd.as_posix()}/{file}"
                            filehash = file_hash_storage.__hash_file(filepath)
                            data.append((filepath, filehash))
                    except Exception:
                        if str(cwd.as_posix()) == '/':
                            print(f"{cwd.as_posix()}{file} does not exist or cannot be opened")
                        else:
                            print(f"{cwd.as_posix()}/{file} does not exist or cannot be opened")

    for d in data:
        res.execute("""INSERT INTO temp_hashes VALUES(?, ?)""", d)

    # Find modified files.
    modifiedFiles, modifiedFilesCount = __find_modified_files(res, modifiedFiles, modifiedFilesCount)

    # Find deleted files.
    deletedFiles, deletedFilesCount = __find_deleted_files(res, deletedFiles, deletedFilesCount)

    # Find copied/moved/created files.
    copiedOrMovedFiles, copiedOrMovedFilesCount = __find_copied_or_moved_files(res, copiedOrMovedFiles, copiedOrMovedFilesCount)

    res.close()
    print("Complete")
    return __display_verification_results(modifiedFiles, modifiedFilesCount, deletedFiles, deletedFilesCount, copiedOrMovedFiles, copiedOrMovedFilesCount)