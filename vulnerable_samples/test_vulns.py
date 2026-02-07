import os
API_KEY = "123456SECRET"
def get_data(user, cursor):
    cursor.execute(f"SELECT * FROM users WHERE name='{user}'")
def run(cmd):
    os.system(cmd)
