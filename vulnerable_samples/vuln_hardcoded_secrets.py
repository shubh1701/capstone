# sample vulnerable python file
API_KEY = "ABCD1234SECRET"
def get_user(user, cursor):
    cursor.execute(f"SELECT * FROM users WHERE name='{user}'")
