# Wendy's Flask template hand-off

This package converts the three improved HTML pages into Flask/Jinja templates.
It is the **front-end hand-off for Adam**, who will connect the Python routes,
form processing, authentication and SQL functions.

## What to give Adam

Copy these folders into the corresponding locations in the group project:

- `project/templates/`: three pages, `base.html` and two reusable components.
- `project/static/`: CSS, bundled Bootstrap, fonts, licences and sample graphics.

Back up or review the existing templates and CSS before replacing them. This
package contains no replacement `models.py`, `forms.py`, `views.py`, application
factory or SQL scripts. The earlier full-application ZIP is a different package;
use this template hand-off for the responsibility split in Adam's message.

The pages remain `.html` files. Flask renders the Jinja statements inside them;
there is no need to rename the pages to `.py`.

## What changed from the static HTML

- Shared layout moved into `base.html`; every page extends it and fills its
  `title` and `content` blocks.
- CSS, fonts and decorative images load from Flask's `static` folder.
- Catalogue and item links use `url_for()` rather than literal `.html` links.
- Item cards, metadata, communities, protocols, comments, history and requests
  are Jinja variables and loops, ready for records from Adam's SQL functions.
- Form field names match the selected team database, including `statement`,
  `communityID`, `communityDescription`, `outcomeStatusID` and `outcomeID`.
- Pages display backend validation errors and preserve submitted text.
- Forms use POST, support Flask-WTF CSRF tokens and stay disabled until an
  action URL and CSRF setup are supplied. Their Python handlers are Adam's task.
- Item and request review sections are clearly distinguished on the assessment
  page. The current item information stays alongside the forms.
- Presentation flags control which buttons/sections are shown. Adam must also
  enforce the corresponding permissions in every Flask route.

## View the conversion without SQL

The separate preview is for layout review only. It loads fictional dictionaries
from `preview_data.py`, has no accounts or database and disables submissions.
Do not replace the team's `run.py` with the preview.

1. Extract the ZIP and open a terminal in the extracted package folder.
2. Install its preview dependency:

   ```sh
   python -m pip install -r requirements-preview.txt
   ```

3. Run:

   ```sh
   python preview.py
   ```

4. Open `http://127.0.0.1:5003`.
5. Open the public programme record, the restricted recording record and the
   Assessments link. Search, filter and reset the fictional catalogue. Load the
   selected community's existing guidance in the assessment form.

On Windows, `py` can be used in place of `python` if that is your Python command.
To stop the preview, press Ctrl+C in its terminal.

## Checks

```sh
python -m unittest discover -s tests -v
```

The 11 template tests cover rendering, URL/static paths, empty search results,
restricted-response presentation, disabled preview submissions, loading the
selected community, backend errors and escaping displayed text. Responsive
checks cover desktop, tablet and phone sizes. These checks do not test SQL,
authentication or persistent form submissions.

## Source and illustration notes

The blue/lime design and reading-room illustration come from the improved A1
prototype. The reading room is a fictional architectural illustration. The
programme image is an original, labelled typographic teaching sample, not a
reproduction of cultural collection material. Actual collection images should
be served through a backend route that enforces their access conditions.
Bootstrap and font licence notices are included under `project/static/licenses`.

See `HANDOFF_FOR_ADAM.md` for the exact route names, context fields and POST data.
No changes from this package have been uploaded or merged into GitHub.
