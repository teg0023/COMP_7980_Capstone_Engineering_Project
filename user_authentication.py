# This project module contains functions for handling user authentication of the program.
# The program is designed to hold one single account.

import base64
import hashlib
import sqlite3
import getpass


def __security_questions():
    #   This function will ask the user to enter their answers
    #   to security questions.

    QUESTIONS = ["What is your favorite color?", "What is your favorite food?",
                 "What city/country would you like to visit?", "What is your favorite sports team?",
                 ]
    conn = sqlite3.connect("program.db")
    conn.autocommit = True
    c = conn.cursor()
    res = c.execute("""CREATE TABLE IF NOT EXISTS s_qa(a)""")

    for q in QUESTIONS:
        print(q)
        while (True):
            answer = str(hashlib.sha256((base64.b64encode(input().strip().encode()))).hexdigest())
            sql = """SELECT * FROM s_qa WHERE a = ?"""
            d = (answer,)
            res.execute(sql, d)
            if len(res.fetchall()) > 0:
                break
            print("Try Again")
    res.close()


def __security_questions_answer_setup():
    #   This function will ask the user to set up answers to security questions.

    QUESTIONS = ["What is your favorite color?", "What is your favorite food?",
                 "What city/country would you like to visit?", "What is your favorite sports team?",
                 ]

    conn = sqlite3.connect("program.db")
    conn.autocommit = True
    c = conn.cursor()
    res = c.execute("""CREATE TABLE IF NOT EXISTS s_qa(a)""")

    previousAnswer: list[str] = []
    data = []
    for question in QUESTIONS:
        print(question)
        while (True):
            answer = input().strip()
            if ((answer != "") or (answer != "N/A".lower()) or (answer.lower() != "None".lower())
                    or (answer not in previousAnswer) or (answer.lower() != "NULL".lower())
                    or len(answer) != 1 or answer.isspace() == False):  # Check for invalid input.
                ans = str(hashlib.sha256((base64.b64encode(answer.encode()))).hexdigest())
                previousAnswer.append(ans)
                data.append((ans,))
                break
            print("Answer should be valid.")
    for d in data:
        res.execute("""INSERT INTO s_qa VALUES(?)""", d)
    res.close()


def setup_credentials():
    #   This function asks the user to set up the credentials for the program.

    conn = sqlite3.connect("program.db")
    conn.autocommit = True
    c = conn.cursor()
    res = c.execute("""CREATE TABLE IF NOT EXISTS c_hashes(u, p)""")
    res.execute("""SELECT * FROM c_hashes""")
    if len(res.fetchall()) > 0:
        print("An account exists since the program only holds one account")
        return -1

    while (True):
        print("Enter your username:")
        username = input().strip()
        if (len(username) >= 1 and username.isalnum()):
            username = str(hashlib.sha256((base64.b64encode(username.encode()))).hexdigest())
            break
        print("Invalid username. Try again.")

    while (True):
        p = getpass.getpass("Enter your password:").strip()
        if (len(p) >= 8 and p.isspace() == False and p.isdecimal() == False and p.isalpha() == False and " " not in p):
            p = str(hashlib.sha256((base64.b64encode(p.encode()))).hexdigest())
            break
        print("Your password should be at least 8 characters long")

    __security_questions_answer_setup()

    c = (username, p)

    res.execute("""INSERT INTO c_hashes VALUES(?, ?)""", c)
    res.close()
    return 0


def login():
    #   This function prompt the user to login to the program with valid credentials.

    conn = sqlite3.connect("program.db")
    conn.autocommit = True
    c = conn.cursor()
    res = c.execute("""CREATE TABLE IF NOT EXISTS c_hashes(u, p)""")

    while (True):
        print("Enter your username:")
        username = str(hashlib.sha256((base64.b64encode(input().strip().encode()))).hexdigest())
        p = str(hashlib.sha256((base64.b64encode(getpass.getpass("Enter your password:").strip().encode()))).hexdigest())

        sql = """SELECT * FROM c_hashes WHERE u = ? AND p = ?"""
        c = (username, p)
        res.execute(sql, c)
        if len(res.fetchall()) > 0:
            break
        print("Invalid credentials. Please try again.")
    res.close()

    return 0


def reset_password():
    #   This function will allow the user to reset/change their password along with their existing username.

    conn = sqlite3.connect("program.db")
    conn.autocommit = True
    c = conn.cursor()
    res = c.execute("""CREATE TABLE IF NOT EXISTS c_hashes(u, p)""")

    while (True):
        print("Enter your username:")
        username = str(hashlib.sha256((base64.b64encode(input().strip().encode()))).hexdigest())
        if __does_user_exist(username, res) > 0:
            break
        print("Invalid username. Try Again.")
    __security_questions()

    while (True):
        p = getpass.getpass("Enter your password:").strip()
        if (len(p) >= 8 and p.isspace() == False and p.isdecimal() == False and p.isalpha() == False and " " not in p):
            p = str(hashlib.sha256((base64.b64encode(p.encode()))).hexdigest())
            break
        print("Your password should be at least 8 characters long")

    res.execute("""DELETE FROM c_hashes""")
    res.execute("""INSERT INTO c_hashes VALUES(?, ?)""", (username, p))
    res.close()


def __does_user_exist(username, sqlite_cursor):
    #  This function will check if the username exists in the program.

    d = (username,)
    sqlite_cursor.execute("""SELECT * FROM c_hashes WHERE u = ?""", d)
    return len(sqlite_cursor.fetchall())