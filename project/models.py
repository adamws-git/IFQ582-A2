from . import mysql

def get_user_by_email(email):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM User WHERE email = %s", (email,))
    user = cur.fetchone()
    cur.close()
    return user

def create_user(roleID, firstName, lastName, traditionalName, email, password_hash):
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            "INSERT INTO User (firstName, lastName, traditionalName, email, password_hash) "
            "VALUES (%s, %s, %s, %s, %s)",
            (firstName, lastName, traditionalName, email, password_hash),
        )
        userID = cur.lastrowid
        cur.execute(
            "INSERT INTO UserRole (userID, roleID) VALUES (%s, %s)",
            (userID, roleID),
        )
        mysql.connection.commit()
        return userID
    except Exception:
        mysql.connection.rollback()
        raise
    finally: 
        cur.close()

def get_user_roles(userID):
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT r.title FROM UserRole ur "
        "JOIN Role r ON ur.roleID = r.roleID "
        "WHERE ur.userID = %s",
        (userID,),
    )
    roles = [row['title'] for row in cur.fetchall()]
    cur.close()
    return roles

def assign_roles(userID, roleIDs): # gonna need an admin page to manage user roles.
    cur = mysql.connection.cursor()
    cur.execute("INSERT IGNORE INTO UserRole (userID, roleID) VALUES (%s, %s)", (userID, roleIDs))
    mysql.connection.commit()
    cur.close()

def pull_collections():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM Collection")
    collection = cur.fetchall()
    cur.close()
    return collection

def collection_count():
    cur = mysql.connection.cursor()
    cur.execute("SELECT COUNT(*) AS total FROM Collection")
    collection_count = cur.fetchone()
    cur.close()
    return collection_count['total']