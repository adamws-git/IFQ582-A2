# Upload the reviewed changes later

The branch `wendy/library-design-integration` already exists on GitHub. It was
created from `main`; this package's code has **not** been uploaded.

## 1. Get the branch on your computer

With Git installed, open a terminal in the folder where you keep your projects:

```sh
git clone --branch wendy/library-design-integration --single-branch https://github.com/adamws-git/IFQ582-A2.git
cd IFQ582-A2
```

Sign in to GitHub if Git asks. Do not paste passwords or access tokens into
project files or chat.

If you already have a clone, save your current work first, then use:

```sh
git fetch origin
git switch wendy/library-design-integration
```

## 2. Copy and test the local update

Extract the supplied ZIP to a separate folder. Copy the **contents** of its
`IFQ582-A2-Design-Update` folder into your cloned `IFQ582-A2` folder. Allow
replacement of the matching source files. Do not place a second project folder
inside `project/` and do not copy `.git`, a virtual environment or `instance/`.

Follow README.txt to install the permitted dependencies, initialise a disposable
local teaching database and run:

```sh
python -m unittest discover -s tests -t . -v
python -m project.check_database
python run.py
```

Check the role-based walkthrough in README.txt. The SQL setup script recreates
the teaching tables; keep any database records you need before running it.

## 3. Review what will change

```sh
git branch --show-current
git status --short
git diff --stat
git diff
```

The branch name should be `wendy/library-design-integration`. Check that no
credentials, upload files, virtual environments or generated caches are staged.
The CSS and templates should match the design you want your team to review.

## 4. Commit and push when you are ready

Stage only the source and documentation you have reviewed:

```sh
git add project/templates project/static project/sample_images project/forms.py project/models.py project/views.py project/__init__.py project/check_database.py project/database.sql run.py README.txt schema.sql seed.sql .gitignore tests UPLOAD_LATER.md
git diff --cached --stat
git commit -m "Integrate library design with Flask routes and community review workflows"
git push origin wendy/library-design-integration
```

If Git says the remote branch has moved, stop and review the other changes with
your team. Do not force-push over someone else's work.

## 5. Ask the team to review the branch

Open the repository and create a pull request comparing
`wendy/library-design-integration` against `main`. Explain the changes and the
checks you completed. Leave merging for the team's agreed review process.
Pushing a branch shares the code; it does not deploy a running website.

Suggested pull-request description:

> Updates the library design into shared Flask templates, fixes static asset
> and navigation paths, loads the team's MySQL collection records, and connects
> registration, search, access requests and community assessments to validated
> forms and database transactions. Adds collection editing, controlled image
> delivery, role administration and custom errors needed by those workflows.
>
> Retains the schema structure and adds the required sample records. Review
> decisions and status changes are recorded together. The latest result from
> every relevant community determines the item's overall access status.
>
> Validation: 15 isolated SQL/HTTP workflow tests. Add your native MySQL and
> manual role-check results here after completing them locally.
