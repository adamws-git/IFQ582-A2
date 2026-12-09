"""Disposable visual-check server using the isolated test database only."""
from pathlib import Path
from .db_adapter import install, Connection, populate
install()
from project import create_app, models
models.mysql.test_connection=Connection()
populate(models.mysql.test_connection,Path(__file__).resolve().parents[1])
app=create_app({'SECRET_KEY':'preview-only-not-production','TESTING':True})
if __name__=='__main__':app.run(port=5002,debug=False)
