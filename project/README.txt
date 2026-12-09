HARBOUR UNIVERSITY LIBRARY — LOCAL DESIGN INTEGRATION

Purpose
This is a local working copy of Wendy's improved A1 design adapted to the
team's Flask/MySQL A2 project. No code from this package has been pushed.
The separate remote branch wendy/library-design-integration was created from
main; the code in this package still needs review before being copied there.

What changed
1. All templates extend a shared base with navigation, footer, messages and
   content blocks. CSS, Bootstrap, images and fonts use Flask static paths.
2. Navigation uses url_for and real routes for catalogue, details, assessment,
   login, registration, requests, collection editing and account roles.
3. Pages load the team's real Item, Collection, Community, CulturalProtocol,
   User and decision records. Request purpose maps to AccessRequest.statement
   (255 characters); no unsupported preferred-date field is stored.
4. Forms validate inputs, use CSRF protection and save through parameterised
   SQL. Role and community checks run on protected routes and model writes.

The existing 15-table schema is retained. The revision adds five fictional
items to meet the 15-item minimum and a third example access request. It fixes
seeded request decisions that used public users as assessors, an unrelated
community and the case of the Comment table name. Existing item IDs 1–10
are retained. Unrecorded traditional names use NULL and placeholder community
guidance is replaced with clearly fictional teaching text. Cultural text and
records are teaching examples.

Prerequisites
- Python 3.10 or later and a local MySQL/MariaDB server.
- MySQL Workbench or the mysql command-line client for database setup.
- The permitted packages in requirements-1.txt. Flask-MySQLdb/mysqlclient may
  need the platform's MySQL/MariaDB development libraries on macOS/Linux.
- No JavaScript or alternative web framework is used.

Local setup (Windows PowerShell)
1. Open a terminal in the folder containing run.py.
2. Create an environment:
      py -m venv .venv
      .\.venv\Scripts\Activate.ps1
      python -m pip install -r requirements-1.txt
3. Open project/database.sql in MySQL Workbench and run the whole script.
   Alternatively, in a shell that supports input redirection:
      mysql -u root -p < project/database.sql
   This script recreates the library teaching tables and replaces their data.
   Use a disposable local teaching database; do not run it against data you
   need to retain. It is not run automatically by the application.
4. Configure the local connection if needed:
      $env:MYSQL_HOST = "localhost"
      $env:MYSQL_PORT = "3306"
      $env:MYSQL_USER = "root"
      $env:MYSQL_PASSWORD = "your-local-database-password"
      $env:MYSQL_DB = "library"
5. Run the read-only native database check:
      python -m project.check_database
6. Start the application:
      python run.py
   Open http://127.0.0.1:5001 in your browser.

macOS/Linux equivalents
      python3 -m venv .venv
      source .venv/bin/activate
      python -m pip install -r requirements-1.txt
      mysql -u root -p < project/database.sql
      export MYSQL_PASSWORD='your-local-database-password'
      python -m project.check_database
      python run.py
Other connection environment variables have the same names as above.

Session and upload files
- DEBUG is False. The app does not start a public deployment.
- SECRET_KEY can be provided through the environment. Otherwise a persistent
  random local key is created under instance/. Keep that file private.
- Uploaded object images are stored under instance/uploads, outside static/.
  They are served through an item route that checks access on each request.
- .gitignore excludes instance/, .env, virtual environments and Python caches.
- Fonts, Bootstrap CSS and its licence notices are bundled for local use.
- The reading-room image is a supplied fictional architectural illustration.
  Catalogue symbols are not photographs or reproductions of Indigenous items.
  Items 12 and 14 include original, clearly labelled typographic sample
  layouts for their fictional documents. These are stored in protected
  project/sample_images and served through the same access-controlled route.
  Other seeded object photographs are not supplied and show image-unavailable
  panels until an authorised staff member uploads an appropriate file.

Sample accounts (development data only)
All seeded accounts use the password: library-dev-2026
Admin:       sarah.mitchell@library.example.edu.au
Library Staff: daniel.ng@library.example.edu.au
Elder (Communities A and H): margaret.walker@example.com
Elder (Communities A and B): thomas.bennett@example.com
Public User: grace.turner@example.com
Public User: oliver.shaw@example.com
New registrations always receive Public User role 4. An administrator assigns
system roles; existing UserCommunity records determine Elder review scope.
The app does not add a separate community-assignment administration screen.

Access and review rules
- Public items display their full catalogue information.
- Restricted records show only limited discovery information to public users;
  descriptions, object images and internal cultural guidance are withheld.
- Under Review records are not publicly discoverable, including by direct URL.
- Only Admin and relevant Elders enter assessment pages. Admin can assess all
  associated communities; an Elder can act only for their own communities.
- Staff can create/edit items, upload images and read access requests. Staff
  cannot finalise decisions through these routes. Admin alone deletes items
  and assigns user roles. A role change is checked on the next request.
- A Public User can request a Restricted item. A blank or overlong statement
  is rejected. Duplicate pending requests are rejected while the item is locked.
- Request review saves RequestDecision and a corresponding AccessDecision in
  one transaction, then updates Item.statusID. The form explicitly explains
  this A2 behaviour and requires confirmation. This is not an appointment or
  a grant of reproduction rights.
- For each item, the latest decision from each associated community is used.
  Restricted takes priority; any missing/Pending decision keeps Under Review;
  Public requires all associated communities to approve. A timestamp tie is
  resolved by the larger decision ID. Historical decisions remain available.
- Metadata edits record new Under Review decisions before updating status.
  Editing an item preserves existing community associations and guidance.
- All community decisions use Brisbane time (AEST). Review histories include
  the database-derived actor identity, outcome, reason and timestamp.
- Admin deletion uses the schema's existing cascading foreign keys and removes
  that item's dependent history. It requires an explicit confirmation page.

Suggested local walkthrough
1. Browse and filter the catalogue while logged out; try an empty search.
2. Register/login as a Public User, open Restricted item 13 and submit a purpose.
3. Log in as Thomas Bennett and assess that request for Community B. Review the
   full item data first. Confirm the request/item outcome, then check history
   and the changed catalogue status. This action changes your local sample data.
4. Log in as Library Staff, create an item with communities and protocols, and
   upload an appropriate sample image. Check that its Under Review content is
   hidden when logged out and that staff cannot enter assessment pages.
5. Log in as Margaret Walker and review item 1 for Community A; verify that
   she cannot submit a decision for Community B by changing submitted fields.
6. Log in as Admin, review both communities of item 5 and check the aggregate
   status. Edit metadata and verify that an Under Review audit is added.
7. Test admin role assignment and the explicit delete confirmation with a new
   disposable item. Check direct URLs with a Public User or logged-out session.

Automated checks and limits
      python -m unittest discover -s tests -t . -v
15 automated workflow tests pass using real SQL, foreign keys and transactions
through an isolated SQLite test adapter. They cover authentication, validation,
CSRF, record privacy, community checks, audit/status updates, transaction rollback,
item creation/editing/deletion, uploads, role changes and custom error pages.
The adapter exists only in tests; the application uses Flask-MySQLdb.

Native MySQL installation, server configuration and concurrent MySQL row-lock
behaviour were not executable in the preparation environment. Run
python -m project.check_database and the walkthrough above on your local MySQL
server before accepting the changes. Do not interpret the isolated tests as
proof that a particular local MySQL installation is configured correctly.

Architecture
project/views.py: Flask routes, role decorators and form-to-model coordination.
project/forms.py: WTForms validation and field lengths matching schema.sql.
project/models.py: SQL, community policy and transactions; no status-only edits.
project/templates/: Jinja templates with shared base and form/item components.
project/static/: bundled CSS, fonts, vendor files and decorative illustration.
project/sample_images/: original fictional document layouts, not public files.
project/database.sql: one runnable schema-and-sample-data setup script.
project/check_database.py: read-only native MySQL verification.
tests/: isolated SQL and HTTP workflow tests plus a disposable visual preview.

Pushing later
Read UPLOAD_LATER.md. Copy reviewed files into a clone of the separate branch,
run the checks, inspect the diff, commit and push when you choose. Nothing is
merged into main or deployed automatically by this package.
