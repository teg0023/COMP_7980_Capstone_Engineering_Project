import file_hash_storage as fhs
import file_hash_based_verification as fhbv
import file_activity_detection as fad
import user_authentication as uauth
from tkinter import messagebox as ms

# This is the main simple file integrity monitoring program.


def main():
    try:
        print("Simple File Integrity Monitoring Program\n")
        while (True):
            bl = -2
            inp = input("Choose an option by number: \n1 - Create User Account\n2 - Login User\n3 - Reset Password\n")
            while (inp != "1" and inp != "2" and inp != "3"):
                inp = input()
            match int(inp):
                case 1:
                    bl = uauth.setup_credentials()
                case 2:
                    bl = uauth.login()
                case 3:
                    uauth.reset_password()
            if bl == 0:
                break
    except KeyboardInterrupt:
        return

    print("Login Successful")
    fhs.collect_store_file_hashes()
    print("Root File hashes collected.")
    print("File Activity Monitoring is ON.")
    print("For a file hash-based verification scan, enter 4.")
    monitor = fad.FileActivityDetection()
    monitor.run_2()
    try:
        inp = input()
        while (True):
            while inp == "4":
                h = fhbv.hash_verification_process()
                ms.showinfo("File Hash-Based Verification Scan", h)
                inp = input()
    except KeyboardInterrupt:
        monitor.stop_2()
        return


if __name__ == "__main__":
    main()