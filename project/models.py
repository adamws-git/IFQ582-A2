from . import mysql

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

def get_collection_by_id(collectionID):
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            "SELECT collectionID, title, description, image FROM Collection WHERE collectionID = %s",
            (collectionID,),
        )
        return cur.fetchone()
    finally:
        cur.close()

def get_public_items_by_collection(collectionID):
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            """
            SELECT itemID, title, description, creator, year, circa, format
            FROM Item
            WHERE collectionID = %s AND statusID = %s
            ORDER BY title, itemID
            """,
            (collectionID, 2),
        )
        return cur.fetchall()
    finally:
        cur.close()

def get_item_by_id(itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT Item.*, ItemCommunity.traditionalName, ItemCommunity.communityDescription
        FROM Item
        JOIN ItemCommunity ON Item.ItemID = ItemCommunity.itemID
        WHERE Item.itemID = %s
         """,(itemID,)
    )   
    item = cur.fetchone()
    cur.close()
    return item

def submit_access_request(itemID, userID, statement):
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO AccessRequest (itemID, userID, statement) VALUES (%s, %s, %s)"
        , (itemID, userID, statement),
        )
    mysql.connection.commit()
    cur.close()
