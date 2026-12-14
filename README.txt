IFQ582 — Indigenous collections web application

Wendy's collection work: /collections
- Database-driven collection cards and public item browsing.
- Search title/description; search item title/description/creator.
- Combine format/community filters, year range on items, and sorting.
- Pagination retains search/filter selections and provides empty-result feedback.
- Admin and Library Staff can create and edit collections; only Admin can delete an empty collection.
- CSRF validation, current database role checks, field limits, duplicate-title feedback,
  signed edit revisions and database foreign keys protect collection management.
- Item assessment and access-request processing are separate team workflows.

LOCAL SETUP (Windows PowerShell)
1. Install Python 3.12 or 3.13 and MySQL 8.4 or MariaDB. Start the database server.
2. Open this repository's root folder (containing run.py) in VS Code.
3. Create the environment and install the pinned packages:
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements-1.txt
4. In MySQL Workbench or your SQL client, open database.sql and execute the whole file once.
   This is a complete schema AND sample-data script, with 10 collections and 25 items.
   IMPORTANT: it recreates the library teaching tables and replaces their existing data.
   Use a disposable local database/server, not a shared or production library database.
   CLI alternative (Command Prompt or a shell supporting redirection):
   mysql -u root -p < database.sql
5. Set your own local connection details in the terminal (do not commit a password):
   $env:MYSQL_USER = 'root'
   $env:MYSQL_PASSWORD = 'your-local-password'
   $env:MYSQL_DB = 'library'
   MYSQL_HOST defaults to localhost and MYSQL_PORT defaults to 3306; override if needed.
6. Start the app:
   .\.venv\Scripts\python.exe run.py
7. Open http://127.0.0.1:5001/collections in a browser.
   The terminal must remain running. Stop the server with Ctrl+C.

macOS/Linux: python3 -m venv .venv, then .venv/bin/python -m pip install -r requirements-1.txt.
Export the same MYSQL_* variables and run .venv/bin/python run.py.
mysqlclient may require your platform's MySQL/MariaDB client development libraries.
A random session secret is generated at app startup unless SECRET_KEY is supplied in the
process environment. Restarting with a new random secret signs users out and expires open forms.
Debug mode is disabled. Set a stable, private SECRET_KEY for a persistent deployment.

SAMPLE ACCOUNTS (development data only)
All sample accounts use the password printed in seed.sql: library-dev-2026.
Admin: sarah.mitchell@library.example.edu.au
Library Staff: daniel.ng@library.example.edu.au
Elder: margaret.walker@example.com
Public User: grace.turner@example.com
Roles are read from UserRole/Role; do not grant roles through a public registration form.

COLLECTION WALKTHROUGH FOR MARKERS
1. Logged out, open /collections. Follow collection cards and breadcrumbs.
2. Search for 'language'; clear filters. Combine a community and format. Try a search
   such as 'no-such-record' and confirm the no-result message. Move between result pages.
3. Open Field Recordings (/collections/1). Search 'archive example', select Manuscript,
   combine community/year filters, and sort newest first. Restricted item 3 is not listed.
   Filters and counts operate only on public items; the list does not release private records.
4. Log in as Library Staff. Create 'Demonstration collection', enter a description and save.
   It appears in the catalogue and initially has no public items. Edit its description.
   Refresh to confirm database persistence. Blank/overlong titles and duplicate titles
   must show useful errors. A changed record in another session must not be silently overwritten.
5. As Public User or Elder, manually visit /collections/new and /collections/1/edit.
   These management routes must return a permission page. Anonymous users are sent to login.
6. As Admin, delete only the new EMPTY collection after typing its title and checking the
   confirmation box. Collections containing any item, including private records, cannot be deleted.
   Direct POSTs still require a valid CSRF token and the correct database role.
7. Open /collections/999999 and an invalid page/filter URL. Expect a custom error page
   or useful validation feedback, not a traceback. Test desktop and mobile widths.

DESIGN AND IMPLEMENTATION NOTES FOR THE VIA
collection_routes.py validates GET filters and POST forms, checks roles, and selects templates.
collection_models.py uses parameterised SQL and transactions; ORDER BY values come from fixed maps.
collections.html loops through database results; collection-items.html displays public items only.
The existing collection schema is retained. There is no category column on Collection: format and
community filters use the related public Item/ItemCommunity records through EXISTS subqueries.
Changing a collection's metadata does not change Item.statusID or grant access to an item.
Collection delete checks all child items while holding a parent-row lock; the database also
retains ON DELETE RESTRICT. No item, consultation history or access request is cascaded away.
Collection imagery is optional and limited to existing local image filenames. Missing images
use a generic library illustration. No cultural photographs are invented or published by this feature.
The additional sample items are explicitly synthetic examples for testing, not real cultural records.

REMAINING TEAM INTEGRATION
The collection contribution does not by itself satisfy every rubric row. Complete and review item
creation/update, full cultural metadata, request assessment and community decision permissions with
the responsible teammates. Test the whole app after merging; a passed collection check is not proof
that all assessment or access-request workflows are complete.
