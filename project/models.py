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

def assign_roles(userID, roleID): # This would be required to administer the site, but is not a requirement at this stage
    cur = mysql.connection.cursor()
    cur.execute("INSERT IGNORE INTO UserRole (userID, roleID) VALUES (%s, %s)", (userID, roleID))
    mysql.connection.commit()
    cur.close()

def remove_roles(userID, roleID): # This would be required to administer the site, but is not a requirement at this stage
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM UserRole WHERE userID = %s AND roleID = %s", (userID, roleID))
    mysql.connection.commit()
    cur.close()

def get_item_communities(itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT c.communityID, c.name, ic.relationshipType, ic.traditionalName, ic.communityDescription "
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


def collection_query(sql, params=(), one=False):
    """Read catalogue data using parameterised SQL and always close the cursor."""
    cur = mysql.connection.cursor()
    try:
        cur.execute(sql, params)
        return cur.fetchone() if one else cur.fetchall()
    finally:
        cur.close()


def get_collection(collectionID):
    return collection_query(
        "SELECT collectionID, title, description FROM Collection WHERE collectionID = %s",
        (collectionID,), one=True,
    )


def get_collection_filters(collectionID=None):
    # Only public items contribute to discovery filters.
    where = "i.statusID = 2"
    params = []
    if collectionID is not None:
        where += " AND i.collectionID = %s"
        params.append(collectionID)
    formats = collection_query(
        "SELECT DISTINCT i.format FROM Item i WHERE " + where +
        " AND i.format IS NOT NULL AND i.format <> '' ORDER BY i.format", params,
    )
    communities = collection_query(
        "SELECT DISTINCT c.communityID, c.name FROM Community c "
        "JOIN ItemCommunity ic ON ic.communityID = c.communityID "
        "JOIN Item i ON i.itemID = ic.itemID WHERE " + where + " ORDER BY c.name", params,
    )
    return {"formats": [row["format"] for row in formats], "communities": communities}


def search_collections(search="", item_format="", communityID=None):
    conditions, params = [], []
    if search:
        conditions.append(
            "(LOCATE(%s, LOWER(c.title)) > 0 OR "
            "LOCATE(%s, LOWER(COALESCE(c.description, ''))) > 0)"
        )
        params.extend([search.lower(), search.lower()])
    item_conditions = ["i.collectionID = c.collectionID", "i.statusID = 2"]
    if item_format:
        item_conditions.append("i.format = %s")
        params.append(item_format)
    if communityID:
        item_conditions.append(
            "EXISTS (SELECT 1 FROM ItemCommunity ic "
            "WHERE ic.itemID = i.itemID AND ic.communityID = %s)"
        )
        params.append(communityID)
    if item_format or communityID:
        conditions.append("EXISTS (SELECT 1 FROM Item i WHERE " + " AND ".join(item_conditions) + ")")
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    return collection_query(
        "SELECT c.collectionID, c.title, c.description, "
        "(SELECT COUNT(*) FROM Item i WHERE i.collectionID = c.collectionID "
        "AND i.statusID = 2) AS public_count FROM Collection c" + where +
        " ORDER BY c.title, c.collectionID", params,
    )


def get_collection_items(collectionID, search="", item_format="", communityID=None):
    conditions = ["i.collectionID = %s", "i.statusID = 2"]
    params = [collectionID]
    if search:
        conditions.append(
            "(LOCATE(%s, LOWER(i.title)) > 0 OR "
            "LOCATE(%s, LOWER(COALESCE(i.description, ''))) > 0 OR "
            "LOCATE(%s, LOWER(COALESCE(i.creator, ''))) > 0)"
        )
        params.extend([search.lower()] * 3)
    if item_format:
        conditions.append("i.format = %s")
        params.append(item_format)
    if communityID:
        conditions.append(
            "EXISTS (SELECT 1 FROM ItemCommunity ic "
            "WHERE ic.itemID = i.itemID AND ic.communityID = %s)"
        )
        params.append(communityID)
    return collection_query(
        "SELECT i.itemID, i.title, i.description, i.creator, i.year, i.circa, i.format "
        "FROM Item i WHERE " + " AND ".join(conditions) +
        " ORDER BY i.title, i.itemID", params,
    )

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

def get_item_protocols(itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT icp.protocolID, cp.label, cp.description
        FROM ItemCulturalProtocol icp
        JOIN CulturalProtocol cp ON icp.protocolID = cp.protocolID
        WHERE icp.itemID = %s
        ORDER BY cp.label
         """,(itemID,)
    )   
    protocols = cur.fetchall()
    cur.close()
    return protocols

def get_all_protocols():
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT protocolID, label
        FROM CulturalProtocol
        ORDER BY label
         """
    )   
    protocols = cur.fetchall()
    cur.close()
    return protocols

def get_access_requests(itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT ar.requestID, ar.statement, ar.requestedAt, u.firstName, u.lastName
        FROM AccessRequest ar
        JOIN User u ON u.userID = ar.userID
        WHERE ar.itemID = %s
        ORDER BY ar.requestedAt DESC
         """,(itemID,)
    )   
    requests = cur.fetchall()
    cur.close()
    return requests

def get_request_decisions(itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT rd.requestID, rd.communityID, rd.outcomeID, o.outcome, rd.decidedAt,
            rd.notes, rd.expiresAt, u.firstName, u.lastName, c.name AS communityName
        FROM RequestDecision rd
        JOIN AccessRequest ar ON ar.requestID = rd.requestID
        JOIN User u ON u.userID = rd.userID
        JOIN Community c ON c.communityID = rd.communityID
        JOIN RequestOutcome o ON o.outcomeID = rd.outcomeID
        WHERE ar.itemID = %s
        ORDER BY rd.decidedAt DESC, rd.requestDecisionID DESC
         """,(itemID,)
    )   
    decisions = cur.fetchall()
    cur.close()
    return decisions

def record_request_decision(requestID, userID, communityID, outcomeID, notes, expiresAt):
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO RequestDecision (requestID, userID, communityID, outcomeID, notes, expiresAt) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (requestID, userID, communityID, outcomeID, notes, expiresAt),
    )
    mysql.connection.commit()
    cur.close()

def replace_item_protocols(itemID, protocolIDs):
    cur = mysql.connection.cursor()
    try:
        cur.execute("DELETE FROM ItemCulturalProtocol WHERE itemID = %s", (itemID,))
        if protocolIDs:
            cur.executemany(
                "INSERT INTO ItemCulturalProtocol (itemID, protocolID) VALUES (%s, %s)",
                [(itemID, pid) for pid in protocolIDs]
            )
        mysql.connection.commit()
    except Exception:
        mysql.connection.rollback()
        raise
    finally:
        cur.close()

def get_decision_history(itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT ad.date, ad.notes, u.firstName, u.lastName, c.name AS communityName, s.status
        FROM AccessDecision ad
        JOIN User u ON u.userID = ad.userID
        JOIN Community c on c.communityID = ad.communityID
        JOIN AccessStatus s on s.statusID = ad.outcomeStatusID
        WHERE ad.itemID = %s
        ORDER BY ad.date DESC, ad.decisionID DESC
         """,(itemID,)
    )   
    decisions = cur.fetchall()
    cur.close()
    return decisions

def record_release_decision(itemID, userID, communityID, statusID, notes):
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            "INSERT INTO AccessDecision (itemID, userID, communityID, outcomeStatusID, notes) "
            "VALUES (%s, %s, %s, %s, %s)",
            (itemID, userID, communityID, statusID, notes),
        )
        cur.execute(
            """
            SELECT ic.communityID,
                   (SELECT ad.outcomeStatusID
                    FROM AccessDecision ad
                    WHERE ad.itemID = ic.itemID AND ad.communityID = ic.communityID
                    ORDER BY ad.date DESC, ad.decisionID DESC
                    LIMIT 1) AS latest
            FROM ItemCommunity ic
            WHERE ic.itemID = %s
            """, (itemID,)
        )
        latest = [row["latest"] for row in cur.fetchall()]

        # 3. Most restrictive wins logic:
        if 3 in latest:
            new_status = 3 # any no is a no
        elif not latest or None in latest or 1 in latest:
            new_status = 1 # no communities yet, someone hasn't decided, or someone has asked for more time
        else:
            new_status = 2 # everyone approves

        # 4. Update the item
        cur.execute("UPDATE Item SET statusID = %s WHERE itemID = %s", (new_status, itemID))
        mysql.connection.commit()
        return new_status
    except Exception:
        mysql.connection.rollback()
        raise
    finally:
        cur.close()

def update_item_community(itemID, communityID, traditionalName, communityDescription):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        UPDATE ItemCommunity
        SET traditionalName = %s, communityDescription = %s
        WHERE itemID = %s AND communityID = %s
        """, (traditionalName, communityDescription, itemID, communityID)
    )   
    mysql.connection.commit()
    cur.close()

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

# gets latest request descision result
def get_decision(userID, itemID):
    cur = mysql.connection.cursor()
    cur.execute(
        """
        SELECT rd.communityID, rd.outcomeID, rd.expiresAt
        FROM RequestDecision rd
        JOIN AccessRequest ar ON ar.requestID = rd.requestID
        WHERE ar.userID = %s AND ar.itemID = %s
        ORDER BY rd.decidedAt DESC, rd.requestDecisionID DESC
         """,(userID, itemID)
    )   
    decision = cur.fetchall()
    cur.close()
    return decision

