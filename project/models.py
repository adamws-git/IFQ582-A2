from flask import session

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

def assign_roles(userID, roleID): # gonna need an admin page to manage user roles.
    cur = mysql.connection.cursor()
    cur.execute("INSERT IGNORE INTO UserRole (userID, roleID) VALUES (%s, %s)", (userID, roleID))
    mysql.connection.commit()
    cur.close()

def remove_roles(userID, roleID): # gonna need an admin page to manage user roles. 
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM UserRole WHERE userID = %s AND roleID = %s", (userID, roleID))
    mysql.connection.commit()
    cur.close()

def get_item_communities(itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT c.communityID, c.name "
        "FROM ItemCommunity ic "
        "JOIN Community c ON c.communityID = ic.communityID "
        "WHERE ic.itemID = %s",
        (itemID,)
    )
    communities = cur.fetchall()
    cur.close()
    return communities

def get_user_item_communities(userID, itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT c.communityID, c.name "
        "FROM ItemCommunity ic "
        "JOIN UserCommunity uc ON uc.communityID = ic.communityID "
        "JOIN Community c ON c.communityID = ic.communityID "
        "WHERE uc.userID = %s AND ic.itemID = %s",
        (userID, itemID)
    )
    communities = cur.fetchall()
    cur.close()
    return communities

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

def get_item_by_id(itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT Item.*, ItemCommunity.traditionalName, ItemCommunity.communityDescription
        FROM Item
        LEFT JOIN ItemCommunity ON Item.ItemID = ItemCommunity.itemID
        WHERE Item.itemID = %s
         """,(itemID,)
    )   
    item = cur.fetchone()
    cur.close()
    return item

def get_item_record(itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT i.*, col.title AS collectionTitle, s.status
        FROM Item i
        JOIN Collection col ON col.collectionID = i.collectionID
        JOIN AccessStatus s ON s.statusID = i.statusID
        WHERE i.itemID = %s
         """,(itemID,)
    )   
    item = cur.fetchone()
    cur.close()
    return item

def get_comments(itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT cm.body, cm.postedAt, u.firstName, u.lastName, c.name AS communityName
        FROM Comment cm
        JOIN User u ON u.userID = cm.userID
        LEFT JOIN Community c ON c.communityID = cm.communityID
        WHERE cm.itemID = %s
        ORDER BY cm.postedAt
         """,(itemID,)
    )   
    comments = cur.fetchall()
    cur.close()
    return comments

def add_comment(itemID, userID, communityID, body):
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO Comment (itemID, userID, communityID, body) VALUES (%s, %s, %s, %s)",
        (itemID, userID, communityID if communityID != 0 else None, body)
    )
    mysql.connection.commit()
    cur.close()

def submit_access_request(itemID, userID, statement):
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO AccessRequest (itemID, userID, statement) VALUES (%s, %s, %s)"
        , (itemID, userID, statement),
        )
    mysql.connection.commit()
    cur.close()
