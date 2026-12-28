# Features: what the app does now

Status: draft

The current behaviour of the app, one section per area, for the team: product owner, tester, developer, and Claude when
it writes a spec ("as today" starts here). Each section links to the work items that shaped it; their `spec.md` has the
acceptance criteria and the reasons. For how to *use* the app, see the [user guide](user-guide.md).

Kept by the chain: a work item that changes behaviour updates this file on its own branch, and the review checks it.
When this file and the code disagree, that's a bug in one of them. One page for a small app; for a bigger one, a page
per area, linked from here.

A web app for packing lists for trips. So far it is only a starting point: it can't make or store lists yet.

## Home page

- **Title:** the address `/` shows a page with the heading "Packing list" and nothing else.

Shaped by: the project's setup.
