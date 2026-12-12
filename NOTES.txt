To start:

Initialise database

mysql -u root < project/database

Make sure you are in the right directory (ifq582-test-env)

python -m venv venv

source venv/bin/activate

python run.py

## Structure of project
```
Root Folder
├── run.py
├── README.txt
└── project/
├── static/
│ ├── css/
│ └── img/
├── templates/
├── forms.py
├── models.py
├── views.py
├── __init__.py
└── database.sql
```
