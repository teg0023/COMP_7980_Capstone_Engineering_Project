This project consists of a program that verify and monitor whether files are modified
in the filesystem. This would contain the following modules:

    File Hash Storage System
        Generate and store root SHA-256 hashes of files.

    File Hash-Based Verification
        Use SHA-256 to scan files and compare their hashes against root hashes for integrity verification.

    User Authentication
        Using this system would require credentials to authenticate users authorized to use it.

    File Activity Detection
        Detecting suspicious file activity.
        Recording file activity such as accessing, modifying, and deleting files.

This simple program only handles the following types of files (via their extensions):

    "txt", "pdf", "png", "jpg", "jpeg", "gif", "tif", "bmp", "avi", "wav", "mp4", "mov", "mp3",
    "asf", "mid", "wma", "wmv", "aif", "doc", "docx", "pptx", "ppt", "xlsx", "java", "c", "cpp",
    "py", "csv", "exe", "zip", "gz", "7z", "html", "css", "php", "js", "md", "yml", "cs".

Make sure Python is installed in the system.
To activate the virtual environment in Windows, type this command:

    path\to\venv\Scripts\activate

To deactivate, type this command:

    path\to\venv\Scripts\deactivate

Type the following commands to make sure the watchdog and plyer packages is install in the virtual environment.

    pip install watchdog
    pip install plyer

Watchdog is a python library that consist of file system monitoring, while plyer is a python library for
generating notifications.

References: 
    - https://www.geeksforgeeks.org/python/create-a-watchdog-in-python-to-look-for-filesystem-changes/
    - https://pypi.org/project/watchdog/
    - https://pypi.org/project/plyer/

Type this command to execute the main program

    python path\to\main.py

Program: [COMP_7980_Capstone_Engineering_Project.zip](COMP_7980_Capstone_Engineering_Project.zip)