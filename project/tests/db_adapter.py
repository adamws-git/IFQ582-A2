"""SQLite adapter ONLY for isolated tests; the application still uses MySQL.

It exercises real SQL, foreign keys and transactions without requiring a running
MySQL server. It does not validate MySQL installation or row-lock behaviour.
"""
import re
import sqlite3
import sys
import types
from pathlib import Path

class Cursor:
    def __init__(self, con):
        self.cur = con.cursor()
    def execute(self, sql, params=()):
        sql = sql.replace('%s','?').replace(' FOR UPDATE','')
        params = tuple(p.isoformat(sep=' ') if hasattr(p,'isoformat') else p for p in params)
        self.cur.execute(sql,params)
        return self
    def fetchone(self):
        row = self.cur.fetchone()
        return dict(row) if row else None
    def fetchall(self):
        return [dict(row) for row in self.cur.fetchall()]
    @property
    def lastrowid(self):
        return self.cur.lastrowid
    def close(self):
        self.cur.close()

class Connection:
    def __init__(self):
        self.raw = sqlite3.connect(':memory:',isolation_level=None,check_same_thread=False)
        self.raw.row_factory = sqlite3.Row
        self.raw.execute('PRAGMA foreign_keys=ON')
    def cursor(self):
        return Cursor(self.raw)
    def begin(self):
        self.raw.execute('BEGIN')
    def commit(self):
        self.raw.commit()
    def rollback(self):
        self.raw.rollback()

class TestMySQL:
    def init_app(self, app):
        pass
    @property
    def connection(self):
        return self.test_connection

def install():
    module = types.ModuleType('flask_mysqldb')
    module.MySQL = TestMySQL
    sys.modules['flask_mysqldb'] = module

def populate(connection, root):
    sql = (Path(root)/'schema.sql').read_text()
    for create in re.findall(r'CREATE TABLE .*?ENGINE\s*=\s*InnoDB;',sql,re.S):
        create = re.sub(r'ENGINE\s*=\s*InnoDB','',create)
        create = re.sub(r'\bUNSIGNED\b|\bAUTO_INCREMENT\b','',create)
        create = re.sub(r'\bINT\b','INTEGER',create)
        connection.raw.execute(create)
    seed = (Path(root)/'seed.sql').read_text()
    dev_hash = re.search(r"SET @dev_hash = '([^']+)';",seed).group(1)
    seed = re.sub(r'^--.*$','',seed,flags=re.M)
    seed = re.sub(r'USE library;|SET @dev_hash = .*?;','',seed,flags=re.S)
    seed = seed.replace('@dev_hash',"'"+dev_hash+"'").replace('START TRANSACTION;','BEGIN;')
    connection.raw.executescript(seed)
