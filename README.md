This is project consists of a program that verify and detect whether files are modified
in the filesystem. This would contain the following modules:

    File Hash Storage System
        Generate and store root SHA-256 hashes of files.

    File Hash-Based Verification
        Use SHA-256 to scan files and compare their hashes against root hashes for integrity verification.

    User Authentication
        Using this system would require credentials to authenticate users authorized to use it.

    File Activity Detection
        Detecting suspicious critical file activity.
        Recording critical file activity such as accessing, modifying, and deleting files.

This simple program only handles the following types of files (via their extensions):

    "txt", "pdf", "png", "jpg", "jpeg", "gif", "tif", "bmp", "avi", "wav", "mp4", "mov", "mp3",
    "asf", "mid", "wma", "wmv", "aif", "doc", "docx", "pptx", "ppt", "xlsx", "java", "c", "cpp",
    "py", "csv", "exe", "zip", "gz", "7z", "html", "css", "php", "js", "md", "yml", "cs".

Make sure Python is installed in the system.
To activate the virtual environment in Windows, type this command:

    path\to\venv\Scripts\activate

Type this command to make sure the watchdog package is install in the virtual environment.

    pip install watchdog

Watchdog is a python library that consist of file system monitoring.
References: 
    - https://www.geeksforgeeks.org/python/create-a-watchdog-in-python-to-look-for-filesystem-changes/
    - https://pypi.org/project/watchdog/

Type this command to execute the main program

    python path\to\main.py

Development in progress . . .