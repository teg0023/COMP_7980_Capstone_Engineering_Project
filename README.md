This is project consists of a program that verify and detect whether files are modified
in the filesystem. This would contain the following modules:

    File Hash Storage System
        Generate and store root SHA-256 hashes of files.
        Implementation Details: SQLite3 via Python.

    File Hash-Based Verification
        Use SHA-256 to scan files and compare their hashes against root hashes for integrity verification.
        Implementation Details: Python via hashlib and pathlib built-in libraries.

    User Authentication
        Using this system would require credentials to authenticate users authorized to use it.

    File Activity Detection
        Detecting suspicious critical file activity.

        Logging System
            Recording critical file activity such as accessing, modifying, and deleting files.

        Notification System
            Generate alerts of critical file activity.

        Possible Implementation Details: Python Library watchdog, …
Development in progress . . .