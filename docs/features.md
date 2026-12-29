# Features: what the app does now

Status: draft

The current behaviour of the app, one section per area, for the team: product owner, tester, developer, and Claude when
it writes a spec ("as today" starts here). Each section links to the work items that shaped it; their `spec.md` has the
acceptance criteria and the reasons. For how to *use* the app, see the [user guide](user-guide.md).

Kept by the chain: a work item that changes behaviour updates this file on its own branch, and the review checks it.
When this file and the code disagree, that's a bug in one of them. One page for a small app; for a bigger one, a page
per area, linked from here.

A web app for packing for a trip: one list of what to pack, with ticks for what's already in the bag. It runs in a
browser on the computer that runs the app.

## Home page

- **Title:** the address `/` shows a page with the heading "Packing list". The list is on the same page.

Shaped by: the project's setup, [#3](work/3-packing-list/spec.md).

## The list

- **Adding:** a text box with an "Add" button; Enter does the same. A new thing goes to the end, unticked.
- **Two parts:** "Still to pack" on top and "Packed" below, each with its number of things. Both keep the order in which
  the things were added.
- **Ticking:** a tick moves a thing to "Packed", unticking moves it back to its place in the order. Saved at once.
- **Scrolling:** after a tick, a removal or "Untick everything", the page stays where it was scrolled to.
- **Removing:** "Remove" takes one thing off the list at once, without a question.
- **Untick everything:** shown when something is packed. After a question, all things are back in "Still to pack".
- **Messages:** with no things, "Your list is empty. Add the first thing to pack." and no parts. An empty "Still to pack"
  says "Everything is packed.", an empty "Packed" says "Nothing is packed yet."
- **Spaces:** those before and after the text are dropped, several in a row become one.
- **Refused:** blank text, more than 100 characters, and a thing that's already on the list, ticked or not. Upper and
  lower case count as the same; an accent makes a different thing. A message says why and the typed text stays.
- **Reload and old tabs:** a reload never repeats a change. A change to a thing that's gone does nothing and shows the
  current list.
- **Stored:** the list and its ticks stay after a restart, in the database file that `PACKING_LIST_DB` names (default
  `packing-list.db` in the folder where the app is started).

Shaped by: [#3](work/3-packing-list/spec.md).
