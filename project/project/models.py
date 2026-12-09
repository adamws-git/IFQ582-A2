"""Parameterised SQL and atomic writes against schema.sql (no ORM)."""
from contextlib import contextmanager
from datetime import datetime
from zoneinfo import ZoneInfo
from . import mysql

ADMIN, ELDER, STAFF, PUBLIC = 1, 2, 3, 4
PENDING, PUBLIC_ACCESS, RESTRICTED = 1, 2, 3
STATUS_LABELS = {1:'Under Review', 2:'Public', 3:'Restricted'}

def now():
    return datetime.now(ZoneInfo('Australia/Brisbane')).replace(tzinfo=None)

def query(sql, params=(), one=False):
    cur = mysql.connection.cursor()
    try:
        cur.execute(sql, params)
        return cur.fetchone() if one else cur.fetchall()
    finally:
        cur.close()

def execute(sql, params=()):
    cur = mysql.connection.cursor()
    try:
        cur.execute(sql, params)
        return cur.lastrowid
    finally:
        cur.close()

@contextmanager
def transaction():
    con = mysql.connection
    con.begin()
    try:
        yield
        con.commit()
    except Exception:
        con.rollback()
        raise

def get_user_by_email(email):
    return query('SELECT * FROM User WHERE email=%s', (email,), one=True)

def get_user(user_id):
    return query('SELECT u.userID,u.roleID,u.firstName,u.lastName,u.email,r.title AS roleTitle '
                 'FROM User u JOIN Role r ON r.roleID=u.roleID WHERE u.userID=%s', (user_id,), one=True)

def create_user(roleID, firstName, lastName, traditionalName, email, password_hash):
    # Registration never accepts a caller-selected privileged role.
    with transaction():
        return execute('INSERT INTO User (roleID,firstName,lastName,traditionalName,email,password_hash) '
                       'VALUES (%s,%s,%s,%s,%s,%s)',
                       (PUBLIC,firstName.strip(),lastName.strip(),traditionalName,email.strip().lower(),password_hash))

def lookups():
    return {'collections': query('SELECT * FROM Collection ORDER BY title'),
            'communities': query('SELECT * FROM Community ORDER BY name'),
            'protocols': query('SELECT * FROM CulturalProtocol ORDER BY label')}

def community_rows(item_id):
    return query('SELECT ic.*,c.name,c.region FROM ItemCommunity ic JOIN Community c '
                 'ON c.communityID=ic.communityID WHERE ic.itemID=%s ORDER BY c.name', (item_id,))

def latest_decisions(item_id):
    rows = query('SELECT d.* FROM AccessDecision d WHERE d.itemID=%s AND NOT EXISTS '
                 '(SELECT 1 FROM AccessDecision newer WHERE newer.itemID=d.itemID '
                 'AND newer.communityID=d.communityID AND (newer.date>d.date '
                 'OR (newer.date=d.date AND newer.decisionID>d.decisionID)))', (item_id,))
    return {r['communityID']: r for r in rows}

def effective_status(communities, decisions):
    states = [decisions.get(c['communityID'],{}).get('outcomeStatusID',PENDING) for c in communities]
    if RESTRICTED in states:
        return RESTRICTED
    if not states or PENDING in states:
        return PENDING
    return PUBLIC_ACCESS

def get_item(item_id):
    item = query('SELECT i.*,c.title AS collectionTitle FROM Item i JOIN Collection c '
                 'ON c.collectionID=i.collectionID WHERE i.itemID=%s', (item_id,), one=True)
    if item:
        item['communities'] = community_rows(item_id)
        item['latest_decisions'] = latest_decisions(item_id)
        item['effectiveStatus'] = effective_status(item['communities'], item['latest_decisions'])
        item['statusLabel'] = STATUS_LABELS[item['effectiveStatus']]
        item['protocols'] = query('SELECT p.* FROM CulturalProtocol p JOIN ItemCulturalProtocol ip '
                                  'ON ip.protocolID=p.protocolID WHERE ip.itemID=%s ORDER BY p.label', (item_id,))
    return item

def assigned_community_ids(user_id):
    return {r['communityID'] for r in query('SELECT communityID FROM UserCommunity WHERE userID=%s', (user_id,))}

def reviewer_communities(user, item):
    if not user:
        return []
    if user['roleID'] == ADMIN:
        return item['communities']
    if user['roleID'] == ELDER:
        allowed = assigned_community_ids(user['userID'])
        return [c for c in item['communities'] if c['communityID'] in allowed]
    return []

def may_manage(user):
    return bool(user and user['roleID'] in (ADMIN, STAFF))

def may_read_internal(user, item):
    return may_manage(user) or bool(reviewer_communities(user, item))

def list_items(user=None, search='', collection='', community='', access='', format_name='', workspace=False):
    # Fetch once per item for clarity at the assignment's small catalogue size.
    ids = query('SELECT itemID FROM Item ORDER BY itemID')
    result = []
    for row in ids:
        item = get_item(row['itemID'])
        internal = may_read_internal(user, item)
        if workspace and not (may_manage(user) or reviewer_communities(user,item)):
            continue
        if not workspace and item['effectiveStatus'] == PENDING and not internal:
            continue
        if collection and str(item['collectionID']) != str(collection):
            continue
        if community and not any(str(c['communityID']) == str(community) for c in item['communities']):
            continue
        if access and str(item['effectiveStatus']) != str(access):
            continue
        if format_name and (item['format'] or '') != format_name:
            continue
        # Restricted discovery searches must not reveal confidential descriptions.
        fields = [item['title'], item['format'] or '', item['collectionTitle']]
        if item['effectiveStatus'] == PUBLIC_ACCESS or internal:
            fields.extend([item['description'] or '', item['creator'] or ''])
        if search.casefold() not in ' '.join(fields).casefold():
            continue
        item['can_read_full'] = item['effectiveStatus'] == PUBLIC_ACCESS or internal
        result.append(item)
    return result

def item_history(item_id):
    return query('SELECT d.*,c.name,u.firstName,u.lastName FROM AccessDecision d '
                 'JOIN Community c ON c.communityID=d.communityID JOIN User u ON u.userID=d.userID '
                 'WHERE d.itemID=%s ORDER BY d.date DESC,d.decisionID DESC', (item_id,))

def comments(item_id):
    return query('SELECT co.*,u.firstName,u.lastName,c.name AS communityName FROM Comment co '
                 'JOIN User u ON u.userID=co.userID LEFT JOIN Community c ON c.communityID=co.communityID '
                 'WHERE co.itemID=%s ORDER BY co.postedAt,co.commentID', (item_id,))

def _lock_item(item_id):
    if not query('SELECT itemID FROM Item WHERE itemID=%s FOR UPDATE', (item_id,), one=True):
        raise LookupError('Item not found')

def _check_reviewer(user_id, item, community_id):
    user = get_user(user_id)
    if community_id not in {c['communityID'] for c in reviewer_communities(user,item)}:
        raise PermissionError('Not an authorised reviewer for this community and item')

def _append_item_decision(item_id, user_id, community_id, outcome, notes):
    execute('INSERT INTO AccessDecision (itemID,userID,communityID,outcomeStatusID,date,notes) '
            'VALUES (%s,%s,%s,%s,%s,%s)', (item_id,user_id,community_id,outcome,now(),notes.strip()))

def _sync_status(item_id):
    item = get_item(item_id)
    execute('UPDATE Item SET statusID=%s WHERE itemID=%s', (item['effectiveStatus'],item_id))

def add_comment(item_id, user_id, body):
    with transaction():
        _lock_item(item_id)
        item = get_item(item_id)
        allowed = reviewer_communities(get_user(user_id),item)
        if not allowed:
            raise PermissionError('Not assigned to this item')
        community_id = None if get_user(user_id)['roleID'] == ADMIN else allowed[0]['communityID']
        execute('INSERT INTO Comment (userID,communityID,itemID,body,postedAt) VALUES (%s,%s,%s,%s,%s)',
                (user_id,community_id,item_id,body.strip(),now()))

def update_cultural_metadata(item_id, user_id, community_id, name, description):
    with transaction():
        _lock_item(item_id)
        item = get_item(item_id)
        _check_reviewer(user_id,item,community_id)
        execute('UPDATE ItemCommunity SET traditionalName=%s,communityDescription=%s '
                'WHERE itemID=%s AND communityID=%s', (name.strip() or None,description.strip(),item_id,community_id))
        _append_item_decision(item_id,user_id,community_id,PENDING,'Cultural metadata updated; renewed community review required.')
        _sync_status(item_id)

def record_item_decision(item_id, user_id, community_id, outcome, notes):
    with transaction():
        _lock_item(item_id)
        item = get_item(item_id)
        _check_reviewer(user_id,item,community_id)
        if outcome not in (PUBLIC_ACCESS,RESTRICTED):
            raise ValueError('Invalid outcome')
        _append_item_decision(item_id,user_id,community_id,outcome,notes)
        _sync_status(item_id)

def save_item(user_id, values, communities, protocols, item_id=None):
    with transaction():
        if item_id:
            _lock_item(item_id)
        if not may_manage(get_user(user_id)):
            raise PermissionError('Collection editing requires library staff or admin')
        if item_id:
            _lock_item(item_id)
            existing = {c['communityID'] for c in community_rows(item_id)}
            # Preserve existing community guidance and decision history.
            if not existing.issubset(set(communities)):
                raise ValueError('Existing community associations cannot be removed through this form.')
            execute('UPDATE Item SET collectionID=%s,title=%s,description=%s,creator=%s,year=%s,circa=%s,format=%s,image=%s '
                    'WHERE itemID=%s', (*values,item_id))
        else:
            existing = set()
            item_id = execute('INSERT INTO Item (collectionID,title,description,creator,year,circa,format,image) '
                              'VALUES (%s,%s,%s,%s,%s,%s,%s,%s)', values)
        for community_id in set(communities)-existing:
            execute('INSERT INTO ItemCommunity (itemID,communityID,relationshipType) VALUES (%s,%s,%s)',
                    (item_id,community_id,'Associated'))
        execute('DELETE FROM ItemCulturalProtocol WHERE itemID=%s', (item_id,))
        for protocol_id in set(protocols):
            execute('INSERT INTO ItemCulturalProtocol (itemID,protocolID) VALUES (%s,%s)', (item_id,protocol_id))
        for community_id in set(communities):
            _append_item_decision(item_id,user_id,community_id,PENDING,'Catalogue metadata saved; community review required.')
        _sync_status(item_id)
        return item_id

def delete_item(user_id, item_id):
    with transaction():
        _lock_item(item_id)
        if get_user(user_id)['roleID'] != ADMIN:
            raise PermissionError('Only administrators may delete items')
        execute('DELETE FROM Item WHERE itemID=%s', (item_id,))

def get_request(request_id):
    row = query('SELECT ar.*,u.firstName,u.lastName,u.email,i.title FROM AccessRequest ar '
                'JOIN User u ON u.userID=ar.userID JOIN Item i ON i.itemID=ar.itemID '
                'WHERE ar.requestID=%s', (request_id,), one=True)
    if row:
        row['decisions'] = query('SELECT rd.*,c.name,u.firstName,u.lastName FROM RequestDecision rd '
                                 'JOIN Community c ON c.communityID=rd.communityID JOIN User u ON u.userID=rd.userID '
                                 'WHERE rd.requestID=%s ORDER BY rd.decidedAt DESC,rd.requestDecisionID DESC', (request_id,))
        latest = {}
        for dec in row['decisions']:
            if dec['communityID'] not in latest:
                latest[dec['communityID']] = dec
        states = []
        for c in community_rows(row['itemID']):
            dec = latest.get(c['communityID'])
            expires = dec.get('expiresAt') if dec else None
            if isinstance(expires,str):
                expires = datetime.fromisoformat(expires)
            states.append(dec['outcomeID'] if dec and (not expires or expires>now()) else PENDING)
        row['state'] = 'Declined' if 3 in states else ('Approved' if states and all(s==2 for s in states) else 'Pending')
    return row

def create_request(item_id, user_id, statement):
    with transaction():
        _lock_item(item_id)
        item = get_item(item_id)
        if get_user(user_id)['roleID'] != PUBLIC or item['effectiveStatus'] != RESTRICTED:
            raise PermissionError('Access requests are for restricted catalogue records')
        for r in query('SELECT requestID FROM AccessRequest WHERE itemID=%s AND userID=%s', (item_id,user_id)):
            if get_request(r['requestID'])['state'] == 'Pending':
                raise ValueError('You already have a pending request for this item.')
        return execute('INSERT INTO AccessRequest (itemID,userID,requestedAt,statement) VALUES (%s,%s,%s,%s)',
                       (item_id,user_id,now(),statement.strip()))

def list_requests(user):
    result = []
    for row in query('SELECT requestID FROM AccessRequest ORDER BY requestedAt DESC,requestID DESC'):
        r = get_request(row['requestID'])
        item = get_item(r['itemID'])
        if user['roleID'] in (ADMIN,STAFF) or r['userID'] == user['userID'] or reviewer_communities(user,item):
            result.append(r)
    return result

def record_request_decision(request_id, user_id, community_id, outcome, notes):
    request = get_request(request_id)
    if not request:
        raise LookupError('Request not found')
    item_id = request['itemID']
    with transaction():
        # Lock the item before the first consistent read in this transaction.
        _lock_item(item_id)
        request = get_request(request_id)
        if not request or request['itemID'] != item_id:
            raise LookupError('Request no longer available')
        item = get_item(request['itemID'])
        _check_reviewer(user_id,item,community_id)
        if outcome not in (2,3):
            raise ValueError('Invalid outcome')
        execute('INSERT INTO RequestDecision (requestID,communityID,userID,outcomeID,decidedAt,notes) '
                'VALUES (%s,%s,%s,%s,%s,%s)', (request_id,community_id,user_id,outcome,now(),notes.strip()))
        # A2 requires request review to update item status with a recorded audit.
        # Both histories are saved together; no unrecorded status-only write.
        _append_item_decision(item['itemID'],user_id,community_id,outcome,
                              'Access request #'+str(request_id)+': '+notes.strip())
        _sync_status(item['itemID'])

def all_users():
    return query('SELECT u.userID,u.firstName,u.lastName,u.email,u.roleID,r.title AS roleTitle '
                 'FROM User u JOIN Role r ON r.roleID=u.roleID ORDER BY u.userID')

def set_role(actor_id, user_id, role_id):
    with transaction():
        if get_user(actor_id)['roleID'] != ADMIN:
            raise PermissionError('Only an administrator may assign roles')
        if actor_id == user_id:
            raise ValueError('Use another administrator to change your own role.')
        if role_id not in (ADMIN,ELDER,STAFF,PUBLIC):
            raise ValueError('Invalid role')
        if not get_user(user_id):
            raise LookupError('User not found')
        execute('UPDATE User SET roleID=%s WHERE userID=%s', (role_id,user_id))
