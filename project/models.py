from .. import mysql

def get_user_by_email(email):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM User WHERE email = %s", (email,))
    user = cur.fetchone()
    cur.close()
    return user

def create_user(roleID, firstName, lastName, traditionalName, email, password_hash):
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO User (roleID, firstName, lastName, traditionalName, email, password_hash) VALUES (%s, %s, %s, %s, %s, %s)"
        , (roleID, firstName, lastName, traditionalName, email, password_hash),
        )
    
    mysql.connection.commit()
    cur.close()