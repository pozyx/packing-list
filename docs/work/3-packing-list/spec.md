# Spec: Write down what to pack for a trip and tick off what's in the bag (#3)

Status: approved by Martin on 2026-12-29 (in chat)
Intent: [intent.md](intent.md)

## Behaviour

Everything is on the page at `/`, under the heading "Packing list" (as today).

- **Adding:** a text box and an **Add** button. Pressing Enter in the box does the same as the button. The new thing
  appears unticked at the end of "Still to pack", and the box is empty again, ready for the next one.
- **Two parts:** "Still to pack" on top and "Packed" below, each with the number of its things in the heading, e.g.
  "Still to pack (2)". Both parts keep the order in which the things were added.
- **Ticking:** every thing has a tick box. Ticking it moves it to "Packed"; unticking it moves it back to "Still to
  pack", to its place in the order. The change is saved at once.
- **Removing:** every thing, ticked or not, has a **Remove** button. It removes the thing at once, without a question.
- **Next trip:** an **Untick everything** button, shown only when at least one thing is packed. It first asks "Untick
  everything?". On a yes, all things are back in "Still to pack"; on a cancel, nothing changes.
- **Empty states:** with no things at all, the page says "Your list is empty. Add the first thing to pack." and shows
  neither part. When everything is ticked, "Still to pack (0)" says "Everything is packed." With things on the list but
  none ticked, "Packed (0)" says "Nothing is packed yet."
- **Refused input:** nothing is added, a message by the box says why, and the typed text stays in the box.
  - Blank: "Write what you want to pack."
  - Longer than 100 characters: "Use at most 100 characters."
  - Already on the list: "<the thing as it's on the list> is already on the list."
- **Kept:** the list and its ticks stay after the browser is closed and after the app is restarted.

## Edge cases

- Spaces: those before and after the text are dropped, and several in a row inside it become one. Only spaces counts
  as blank. The length and the duplicate check use the text after this.
- Duplicates: upper and lower case count as the same, also for letters like "Č" and "č". An accent makes a different
  thing ("Sal" and "Sál" can both be on the list). A thing in "Packed" counts too. After a thing is removed, it can be
  added again; it then goes to the end, unticked.
- Length: exactly 100 characters is accepted, 101 is refused.
- Special characters: `<b>Hat</b>`, `50% off & "more"` and emoji are shown exactly as typed.
- Reload: reloading the page after adding, ticking or removing doesn't repeat the action.
- A page left open in a second tab: ticking a thing that's already ticked leaves it ticked. Ticking, unticking or
  removing a thing that's gone changes nothing and shows the current list, not an error page.
- First start: with no saved data yet, the app starts and shows the empty list.

## Acceptance criteria

1. **AC1:** Given no saved data, when I open `/`, then I see the heading "Packing list" and "Your list is empty. Add
   the first thing to pack.", and neither "Still to pack", "Packed (" nor "Untick everything".
2. **AC2:** Given an empty list, when I add "Passport" and then "Socks", then "Still to pack (2)" shows Passport and
   Socks in that order, both unticked, "Packed (0)" says "Nothing is packed yet.", and the text box is empty.
3. **AC3:** Given Passport, Socks and Charger, all unticked, when I tick Socks, then "Still to pack (2)" shows Passport
   and Charger, and "Packed (1)" shows Socks, ticked.
4. **AC4:** Given Passport, Socks and Charger with only Socks ticked, when I untick Socks, then "Still to pack (3)"
   shows Passport, Socks, Charger in that order, and "Packed (0)" says "Nothing is packed yet."
5. **AC5:** Given Passport and Socks, when I tick Socks and then Passport, then "Still to pack (0)" says "Everything is
   packed." and "Packed (2)" shows Passport and Socks in that order.
6. **AC6:** Given Passport unticked and Socks ticked, when I remove Passport, then only Socks is on the list, still
   ticked; when I then remove Socks, then the page shows the empty list as in AC1.
7. **AC7:** Given Passport unticked, and Socks and Charger ticked, when I press "Untick everything" and confirm, then
   "Still to pack (3)" shows Passport, Socks, Charger in that order, and "Untick everything" is no longer shown.
8. **AC8:** Given Socks ticked, when I press "Untick everything" and cancel, then Socks is still ticked.
9. **AC9:** Given Passport unticked and Socks ticked, when the app is stopped and started again and I open `/`, then
   Passport is in "Still to pack (1)" and Socks is in "Packed (1)".
10. **AC10:** Given an empty list, when I add a text of only three spaces, then nothing is added and I see "Write what
    you want to pack."
11. **AC11:** Given an empty list, when I add a text of 101 letters "a", then nothing is added, I see "Use at most 100
    characters." and the text is still in the box; when I add a text of 100 letters "a", then it's on the list.
12. **AC12:** Given Socks on the list, when I add " socks ", then the list still holds one thing and I see "Socks is
    already on the list."; the same happens when Socks is ticked.
13. **AC13:** Given "Čepice" on the list, when I add "čepice", then it's refused with "Čepice is already on the list.";
    when I add "Cepice", then it's added.
14. **AC14:** Given an empty list, when I add "  Rain   jacket ", then the list shows "Rain jacket"; when I then add
    "rain jacket", then it's refused with "Rain jacket is already on the list."
15. **AC15:** Given an empty list, when I add `<b>Hat</b>` and `50% off & "more"`, then the page shows both texts
    exactly as typed, with nothing in bold.
16. **AC16:** Given an empty list, when I add "Socks" and reload the page, then Socks is on the list once and there's no
    message.
17. **AC17:** Given the page open in two tabs with Passport and Socks unticked, when I tick Socks in the first tab and
    then tick Socks in the second, then Socks is ticked; when I remove Passport in the first tab and then tick or remove
    Passport in the second, then the page shows only Socks, ticked, and no error.
18. **AC18:** Given Passport and Socks with Passport ticked, when I remove Passport and add "Passport" again, then
    "Still to pack (2)" shows Socks and Passport in that order.
