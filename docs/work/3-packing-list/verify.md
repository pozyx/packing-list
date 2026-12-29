# Verify: Write down what to pack for a trip and tick off what's in the bag (#3)

Status: approved by Martin on 2026-12-29 (in chat)
Spec: [spec.md](spec.md), plan: [plan.md](plan.md). Verified on commit `0a9e301`, 2026-12-29.

## Build and tests
`.venv/bin/python -m ruff check .` and `.venv/bin/python -m pytest -q` on `0a9e301`: lint clean; 26 passed, 0 failed,
0 skipped. The 25 new tests were red on `51fd734`, before the code.

## Acceptance criteria

Tests are in `tests/test_packing_list.py`.

| AC | Covered by | Result |
|---|---|---|
| AC1 | `test_first_start_shows_the_empty_list`, step 1 | Pass |
| AC2 | `test_added_things_are_listed_in_order_in_still_to_pack`, step 2 | Pass |
| AC3 | `test_ticking_moves_a_thing_to_packed`, step 4 | Pass |
| AC4 | `test_unticking_puts_a_thing_back_in_its_place`, step 10 | Pass |
| AC5 | `test_ticking_everything_shows_everything_is_packed`; the message also in step 7 | Pass |
| AC6 | `test_removing_things_down_to_the_empty_list`, step 16 | Pass |
| AC7 | `test_untick_everything_puts_all_things_back`, step 9 | Pass |
| AC8 | Step 6 (browser only: the question is JavaScript) | Pass |
| AC9 | `test_list_and_ticks_survive_a_restart`, step 8 | Pass |
| AC10 | `test_blank_text_is_refused`, step 12 | Pass |
| AC11 | `test_101_characters_are_refused_and_100_accepted`, step 13 | Pass |
| AC12 | `test_duplicate_is_refused` (unticked, ticked), step 11 | Pass |
| AC13 | `test_case_is_ignored_and_accents_are_not`, step 14 | Pass |
| AC14 | `test_spaces_are_cleaned`, step 14 | Pass |
| AC15 | `test_special_characters_are_shown_as_typed`, `test_special_characters_are_kept_as_typed_when_refused`, step 14 | Pass |
| AC16 | `test_reload_after_adding_does_not_add_again`, step 3 | Pass |
| AC17 | `test_stale_tab_does_no_harm`, steps 5 and 7 | Pass |
| AC18 | `test_removed_thing_added_again_goes_to_the_end_unticked` | Pass |
| — | Reload after ticking and removing: every tick and removal in the tests checks for a redirect (`follow`); step 6 | Pass |
| — | Length after cleaning: `test_length_is_counted_after_cleaning_the_spaces` | Pass |
| — | Emoji: `test_emoji_is_shown_as_typed` | Pass |
| — | "Sal" and "Sál": `test_things_differing_only_by_an_accent_can_both_be_added` | Pass |
| — | The two ways to store "č": `test_composed_and_decomposed_letters_are_the_same_thing` | Pass |
| — | An old tab and a newer thing: `test_stale_tab_cannot_act_on_a_newer_thing` | Pass |

## Re-verification
| Commit | Date | What changed since the row before | Redone | Result |
|---|---|---|---|---|
| `8496f4e` | 2026-12-29 | Finding 1 fixed: a script in the page keeps the scroll position; a line in `docs/features.md` | Build and tests (26 passed); steps 17 to 20, which tick, remove, untick everything (cancel and yes) and add again (AC2, AC3, AC6, AC7, AC8) | Pass |

## Browser smoke test
Driven by Claude in a real browser (Chrome DevTools). App: commit `0a9e301`, started from the profile's `app` settings on
port 5301, with throwaway data (never the user's own). Setup: no database file at the start.
Steps 17 to 20 ran on `8496f4e`, with new throwaway data of 38 things.
**Control:** for the scroll fix, `0a9e301`: the same code without the fix, with a list of the same length. The other steps
need none: this is a new feature, and the page before it had only the heading.

| # | Step | Expected (AC) | Result |
|---|---|---|---|
| 1 | Open `/` | Heading and the empty message, no parts (AC1) | Pass; the cursor is in the box |
| 2 | Type Passport and Enter; Socks and click Add; Charger and Enter | All three in order, unticked, empty box (AC2) | Pass; the cursor is back in the box |
| 3 | Reload after the last add | Three things, no message (AC16) | Pass |
| 4 | Click the box of Socks | "Still to pack (2)", "Packed (1)" with Socks ticked (AC3) | Pass |
| 5 | In a second tab opened before step 4, click the box of Socks | Socks stays ticked (AC17) | Pass |
| 6 | "Untick everything", cancel, reload | The question "Untick everything?"; Socks still ticked (AC8) | Pass |
| 7 | Remove Passport in tab 1, tick it in tab 2; remove Charger in tab 1, remove it in tab 2 | The current list, no error (AC17); then "Everything is packed." (AC5) | Pass |
| 8 | Add Passport, stop the app, start it again on the same data | Passport to pack, Socks packed (AC9) | Pass |
| 9 | "Untick everything", yes | Socks and Passport to pack, button gone (AC7) | Pass |
| 10 | Tick Socks, then untick it | Back before Passport (AC4) | Pass |
| 11 | Type " socks " and Enter | "Socks is already on the list.", text still in the box (AC12) | Pass |
| 12 | Type three spaces and Enter | "Write what you want to pack." (AC10) | Pass |
| 13 | Type 101 letters "a" and Enter; delete one, Enter | Refused with the text in the box, then added (AC11) | Pass |
| 14 | Type `<b>Hat</b>`, `50% off & "more"`, "  Rain   jacket ", Čepice, Cepice, čepice | As typed, nothing bold; "Rain jacket"; only the last one refused (AC13, AC14, AC15) | Pass |
| 15 | Look at a 390px wide window with a 100-letter word | Nothing cut off, no sideways scrolling | Pass |
| 16 | Remove the last thing, a ticked one | The empty list (AC6) | Pass |
| 17 | 38 things: scroll to the middle and tick one there | The page stays where it is (not in the spec; a risk in the plan) | Failed, fixed in `8496f4e`, pass: 738 before and after. **Control fails:** from 880 to 0 |
| 18 | Remove a thing in the middle | The page stays where it is | Pass: 738 before and after |
| 19 | At the bottom, "Untick everything", cancel; then again, yes | Nothing changes; then all to pack, still at the bottom (AC7, AC8) | Pass |
| 20 | Add Hat | At the end of the list; the page is at the top with the cursor in the box (AC2) | Pass |

## Findings
1. **After a tick, the page jumped to the top** (step 17). No AC was broken, but with a list longer than the window you had to
   scroll back after every tick. Fixed in `8496f4e`, as Martin chose. The automated tests can't see scrolling, so only
   the browser steps cover it.

## Notes
- Text was typed key by key and boxes and buttons were clicked; in steps 17 to 19 they were pressed with the keyboard. The
  long lists for step 17 and its control, most removals before
  step 16 and the list in the screenshot were sent straight to the app.
- A word of 100 letters without spaces starts on the line below its tick box. Only the looks.
- Chrome's console shows a refused input as an error (status 422), and once a missing page icon (404). Neither is visible
  on the page.

Screenshot: [smoke-test.png](smoke-test.png) (one of four things packed)
