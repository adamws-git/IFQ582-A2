"""Collection catalogue queries and transactional collection management."""
import hashlib
import json
from . import mysql


class CollectionConflict(Exception):
    pass


def revision(record):
    values = [record.get(key) for key in ('collectionID', 'title', 'description', 'image')]
    return hashlib.sha256(json.dumps(values, ensure_ascii=False).encode()).hexdigest()


def fetch_one(sql, params=()):
    cur = mysql.connection.cursor()
    try:
        cur.execute(sql, params)
        return cur.fetchone()
    finally:
        cur.close()


def fetch_all(sql, params=()):
    cur = mysql.connection.cursor()
    try:
        cur.execute(sql, params)
        return list(cur.fetchall())
    finally:
        cur.close()


def collection_record(collection_id):
    return fetch_one('SELECT * FROM Collection WHERE collectionID=%s', (collection_id,))


def filter_options(collection_id=None):
    where = 'i.statusID=2'
    params = []
    if collection_id is not None:
        where += ' AND i.collectionID=%s'
        params.append(collection_id)
    communities = fetch_all(
        'SELECT DISTINCT c.communityID, c.name FROM Community c '
        'JOIN ItemCommunity ic ON ic.communityID=c.communityID '
        'JOIN Item i ON i.itemID=ic.itemID WHERE ' + where + ' ORDER BY c.name', params)
    formats = fetch_all('SELECT DISTINCT i.format FROM Item i WHERE ' + where +
                        " AND i.format IS NOT NULL AND i.format<>'' ORDER BY i.format", params)
    return {'communities': communities, 'formats': [row['format'] for row in formats]}


def browse_collections(filters, page, per_page=6):
    clauses, params = [], []
    if filters['q']:
        clauses.append('(LOCATE(%s, LOWER(c.title))>0 OR LOCATE(%s, LOWER(COALESCE(c.description,\'\')))>0)')
        params.extend([filters['q'].lower()] * 2)
    item_clauses = ['i.collectionID=c.collectionID', 'i.statusID=2']
    item_params = []
    if filters['format']:
        item_clauses.append('i.format=%s')
        item_params.append(filters['format'])
    if filters['community']:
        item_clauses.append('EXISTS (SELECT 1 FROM ItemCommunity ic WHERE ic.itemID=i.itemID AND ic.communityID=%s)')
        item_params.append(int(filters['community']))
    if filters['available'] == 'yes' or item_params:
        clauses.append('EXISTS (SELECT 1 FROM Item i WHERE ' + ' AND '.join(item_clauses) + ')')
        params.extend(item_params)
    where = ' WHERE ' + ' AND '.join(clauses) if clauses else ''
    total = fetch_one('SELECT COUNT(*) AS total FROM Collection c' + where, params)['total']
    order = {'title': 'c.title ASC, c.collectionID ASC', 'title_desc': 'c.title DESC, c.collectionID ASC',
             'most_items': 'public_count DESC, c.title ASC, c.collectionID ASC'}[filters['sort']]
    rows = fetch_all('SELECT c.*, (SELECT COUNT(*) FROM Item i WHERE i.collectionID=c.collectionID AND i.statusID=2) '
                     'AS public_count FROM Collection c' + where + ' ORDER BY ' + order + ' LIMIT %s OFFSET %s',
                     params + [per_page, (page-1)*per_page])
    return rows, total


def browse_items(collection_id, filters, page, per_page=12):
    clauses, params = ['i.collectionID=%s', 'i.statusID=2'], [collection_id]
    if filters['q']:
        clauses.append('(LOCATE(%s, LOWER(i.title))>0 OR LOCATE(%s, LOWER(COALESCE(i.description,\'\')))>0 '
                       'OR LOCATE(%s, LOWER(COALESCE(i.creator,\'\')))>0)')
        params.extend([filters['q'].lower()] * 3)
    if filters['format']:
        clauses.append('i.format=%s')
        params.append(filters['format'])
    if filters['community']:
        clauses.append('EXISTS (SELECT 1 FROM ItemCommunity ic WHERE ic.itemID=i.itemID AND ic.communityID=%s)')
        params.append(int(filters['community']))
    for field, operator in [('year_from', '>='), ('year_to', '<=')]:
        if filters[field]:
            clauses.append('i.year ' + operator + ' %s')
            params.append(int(filters[field]))
    where = ' WHERE ' + ' AND '.join(clauses)
    total = fetch_one('SELECT COUNT(*) AS total FROM Item i' + where, params)['total']
    order = {'title': 'i.title ASC, i.itemID ASC', 'newest': 'i.year IS NULL, i.year DESC, i.title, i.itemID',
             'oldest': 'i.year IS NULL, i.year ASC, i.title, i.itemID'}[filters['sort']]
    rows = fetch_all('SELECT i.itemID, i.title, i.description, i.creator, i.year, i.circa, i.format, '
                     '(SELECT GROUP_CONCAT(c.name ORDER BY c.name SEPARATOR ", ") FROM ItemCommunity ic '
                     'JOIN Community c ON c.communityID=ic.communityID WHERE ic.itemID=i.itemID) AS communities '
                     'FROM Item i' + where + ' ORDER BY ' + order + ' LIMIT %s OFFSET %s',
                     params + [per_page, (page-1)*per_page])
    return rows, total


def save_collection(values, collection_id=None, expected_revision=None):
    connection = mysql.connection
    cur = connection.cursor()
    try:
        if collection_id is not None:
            cur.execute('SELECT * FROM Collection WHERE collectionID=%s FOR UPDATE', (collection_id,))
            current = cur.fetchone()
            if current is None or revision(current) != expected_revision:
                raise CollectionConflict('This collection changed while you were editing. Reload it before saving.')
        cur.execute('SELECT collectionID FROM Collection WHERE LOWER(TRIM(title))=LOWER(%s) '
                    'AND collectionID<>%s LIMIT 1', (values['title'], collection_id or 0))
        if cur.fetchone():
            raise CollectionConflict('A collection with this title already exists. Choose another title.')
        data = (values['title'], values['description'] or None, values['image'] or None)
        if collection_id is None:
            cur.execute('INSERT INTO Collection (title, description, image) VALUES (%s,%s,%s)', data)
            collection_id = cur.lastrowid
        else:
            cur.execute('UPDATE Collection SET title=%s, description=%s, image=%s WHERE collectionID=%s',
                        data + (collection_id,))
        connection.commit()
        return collection_id
    except Exception:
        connection.rollback()
        raise
    finally:
        cur.close()


def delete_empty_collection(collection_id):
    connection = mysql.connection
    cur = connection.cursor()
    try:
        cur.execute('SELECT * FROM Collection WHERE collectionID=%s FOR UPDATE', (collection_id,))
        if cur.fetchone() is None:
            raise CollectionConflict('This collection has already been removed.')
        cur.execute('SELECT COUNT(*) AS total FROM Item WHERE collectionID=%s', (collection_id,))
        if cur.fetchone()['total']:
            raise CollectionConflict('This collection contains items and cannot be deleted. No records were removed.')
        cur.execute('DELETE FROM Collection WHERE collectionID=%s', (collection_id,))
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cur.close()
