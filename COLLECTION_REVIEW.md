# Collection contribution: rubric review and demonstration

This review covers Wendy's collection catalogue and collection-management contribution. It is not a prediction of the final mark or a claim that the other group workflows are finished.

| Rubric expectation | Implemented evidence |
| --- | --- |
| Database-driven content | Collection cards, counts, item metadata, format/community choices and search results come from parameterised SQL. |
| CRUD | Staff/Admin create and edit collections; Admin deletes empty collections after explicit confirmation. Transactions persist changes, foreign keys protect child records, and signed revisions detect stale edits. Item CRUD remains a separate team task. |
| Search and filters | Collection title/description search; item title/description/creator search; combined format/community/year filters; sort options; pagination retaining filters; clear/reset and no-result feedback. |
| Validation and errors | Required/length-limited titles, description limits, image-choice validation, duplicate-title feedback, invalid query handling, missing-record 404s and custom 403/404/500/503 feedback. |
| Access control | Collection management checks current UserRole/Role data on the server. Anonymous, Public User and Elder management bypass attempts are blocked. CSRF protects collection writes. |
| Professional usability | Shared navigation/footer, correct active links, responsive card grids, labelled fields, focus outlines, breadcrumbs, result counts, community guidance and descriptive calls to action. |
| Marker setup | One complete database.sql script, pinned dependencies, local connection variables, role credentials and a walkthrough in README.txt. |
| Meaningful sample data | 10 collections and 25 items; extra records are explicitly synthetic examples for demonstrating combined filters and pagination. |

## Validation completed

53 automated checks passed against native MariaDB 11.8.9 using the actual Flask routes and SQL schema. They included:
- Running database.sql twice without manual dependency fixes.
- Combined search/format/community/year criteria, sorting, pagination and no-result cases.
- Restricted/pending items excluded from collection lists and public counts.
- Real login with the supplied Admin, Library Staff, Elder and Public User accounts.
- Create/edit/delete persistence, overlong/blank values, duplicate titles and invalid images.
- CSRF rejection, direct-route permissions and a role revoked while a session remained open.
- Stale-edit conflict detection, GET/confirmation safety and non-empty collection deletion protection.
- Stored-text escaping, correct 404 status, and sanitised database/unexpected-error responses.

The viewport metadata and responsive CSS are present, but a rendered desktop/mobile browser review still needs to be performed on the running application. Automated route checks do not establish visual quality or completion of the other teammates' features.

## Explain this during the VIA

1. `/collections` validates GET fields, queries collection data, and renders `collections.html`.
2. Clicking a card passes its numeric `collectionID` to `/collections/<collectionID>`.
3. The item query always includes `statusID=2` before search/filter conditions. Counts and filter choices follow that same public-only rule.
4. `EXISTS` checks match communities without duplicating an item linked to several communities.
5. User input is passed as SQL parameters. Sorting is selected from a fixed server-side map.
6. Flask-WTF validates collection write forms and their CSRF tokens. Route guards re-read database roles rather than trusting hidden buttons or a stale role in the session.
7. Edits carry a signed revision. A changed database record returns a conflict instead of being silently overwritten.
8. Deletion locks the collection, checks every child item, and relies on `ON DELETE RESTRICT` as a second safeguard. Private item history is never removed through collection deletion.

## Team work still requiring review

The rubric separately requires full item creation/update, rich cultural metadata, restricted-item access requests, community-scoped assessment and persisted approve/reject decisions. The current team assessment template still contains prototype-only controls and static decision text. The item route also needs a team review of public/private visibility and request permissions. Those features must be completed and tested by the group before claiming HD coverage for the entire assessment.

The collection code includes the newer main-branch authentication/model functions in the shared files. Main itself has not been changed. Check the final merge with the team, preserve their item/assessment templates and image assets, and run the complete group workflow afterwards.
