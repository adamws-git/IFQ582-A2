This is a fully developed web application for Assignment 2 IFQ582

By Jamie Dodd, Adam Smith and Wendy Vu

To start:

Initialise database

mysql -u root -p library < schema.sql     #this adds the schema for db
mysql -u root -p library < seed.sql       # this adds sample data values

password: password

python3 -m venv venv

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
