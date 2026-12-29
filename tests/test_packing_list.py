from html.parser import HTMLParser
from urllib.parse import urlsplit

import pytest

from packing_list import create_app

EMPTY = "Your list is empty. Add the first thing to pack."
BLANK = "Write what you want to pack."
TOO_LONG = "Use at most 100 characters."


class Page(HTMLParser):
    """What a page shows, read by the page contract in the plan."""

    def __init__(self, html):
        super().__init__()
        self.tags = set()
        self.text = ""  # what the user can read: no scripts or styles
        self.h1 = ""
        self.alert = ""
        self.box = None  # what is in the add form's text box
        self.sections = {}
        self.buttons = {}  # form action -> the text of its button
        self._open = []
        self._section = None
        self._thing = None
        self._form = None
        self._alert_tag = None
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.add(tag)
        if attrs.get("role") == "alert":
            self._alert_tag = tag
        if tag == "input":
            if attrs.get("name") == "name" and self._form == "/":
                self.box = attrs.get("value") or ""
            if attrs.get("type") == "checkbox" and self._thing is not None:
                self._thing["packed"] = "checked" in attrs
                self._thing["tick_url"] = self._form
            return
        self._open.append(tag)
        if tag == "section":
            self._section = {"heading": "", "text": "", "things": []}
            self.sections[attrs.get("id")] = self._section
        elif tag == "li" and self._section is not None:
            self._thing = {"name": "", "packed": None, "tick_url": None, "remove_url": None}
            self._section["things"].append(self._thing)
        elif tag == "form":
            self._form = attrs.get("action")
        elif tag == "button":
            self.buttons[self._form] = ""

    def handle_endtag(self, tag):
        if tag in self._open:
            while self._open.pop() != tag:
                pass
        if tag == self._alert_tag:
            self._alert_tag = None
        if tag == "section":
            self._section = None
        elif tag == "li":
            self._thing = None
        elif tag == "form":
            self._form = None

    def handle_data(self, data):
        if "script" in self._open or "style" in self._open:
            return
        self.text += data
        if "h1" in self._open:
            self.h1 += data
        if self._alert_tag:
            self.alert += data
        if self._section is not None:
            self._section["text"] += data
            if "h2" in self._open:
                self._section["heading"] += data
        if "label" in self._open and self._thing is not None:
            self._thing["name"] += data
        if "button" in self._open:
            self.buttons[self._form] += data
            if data.strip() == "Remove" and self._thing is not None:
                self._thing["remove_url"] = self._form

    def heading(self, part):
        return self.sections[part]["heading"].strip()

    def says(self, part, message):
        return message in " ".join(self.sections[part]["text"].split())

    def names(self, part):
        return [thing["name"].strip() for thing in self.sections.get(part, {}).get("things", [])]

    def ticks(self, part):
        return [thing["packed"] for thing in self.sections.get(part, {}).get("things", [])]

    def all_names(self):
        return self.names("to-pack") + self.names("packed")

    def thing(self, name):
        found = [
            thing
            for section in self.sections.values()
            for thing in section["things"]
            if thing["name"].strip() == name
        ]
        assert len(found) == 1, f"expected {name!r} once on the page, found {len(found)}"
        return found[0]


@pytest.fixture
def client():
    return create_app().test_client()


def open_page(client, url="/"):
    response = client.get(url)
    assert response.status_code == 200
    return Page(response.text)


def follow(client, response):
    """A successful change answers with a redirect to `/`, so a reload doesn't repeat it."""
    assert response.status_code in (302, 303)
    location = urlsplit(response.headers["Location"])
    assert location.path == "/"
    return open_page(client, response.headers["Location"])


def add(client, name):
    response = client.post("/", data={"name": name})
    assert urlsplit(response.headers.get("Location", "")).query == "added=1", response.status
    return follow(client, response)


def add_all(client, *names):
    for name in names:
        page = add(client, name)
    return page


def refused(client, name):
    response = client.post("/", data={"name": name})
    assert response.status_code == 422
    return Page(response.text)


def set_packed(client, url, packed):
    return follow(client, client.post(url, data={"packed": "1" if packed else "0"}))


def tick(client, name):
    return set_packed(client, open_page(client).thing(name)["tick_url"], True)


def untick(client, name):
    return set_packed(client, open_page(client).thing(name)["tick_url"], False)


def remove(client, name):
    return follow(client, client.post(open_page(client).thing(name)["remove_url"]))


def untick_all(client):
    assert open_page(client).buttons["/untick-all"].strip() == "Untick everything"
    return follow(client, client.post("/untick-all"))


def assert_empty_list(page):
    assert page.h1 == "Packing list"
    assert EMPTY in " ".join(page.text.split())
    assert page.sections == {}
    assert "Still to pack" not in page.text
    assert "Packed (" not in page.text
    assert "Untick everything" not in page.text


# AC1: with no saved data, the heading and the empty message, no parts and no button
def test_first_start_shows_the_empty_list(database):
    assert not database.exists()

    assert_empty_list(open_page(create_app().test_client()))


# AC2: two added things are listed in order, unticked, and the box is empty again
def test_added_things_are_listed_in_order_in_still_to_pack(client):
    page = add_all(client, "Passport", "Socks")

    assert page.heading("to-pack") == "Still to pack (2)"
    assert page.names("to-pack") == ["Passport", "Socks"]
    assert page.ticks("to-pack") == [False, False]
    assert page.heading("packed") == "Packed (0)"
    assert page.says("packed", "Nothing is packed yet.")
    assert page.box == ""
    assert EMPTY not in page.text
    assert "Untick everything" not in page.text


# AC3: a ticked thing moves to "Packed"
def test_ticking_moves_a_thing_to_packed(client):
    add_all(client, "Passport", "Socks", "Charger")

    page = tick(client, "Socks")

    assert page.heading("to-pack") == "Still to pack (2)"
    assert page.names("to-pack") == ["Passport", "Charger"]
    assert page.heading("packed") == "Packed (1)"
    assert page.names("packed") == ["Socks"]
    assert page.ticks("packed") == [True]


# AC4: an unticked thing goes back to its place in the order
def test_unticking_puts_a_thing_back_in_its_place(client):
    add_all(client, "Passport", "Socks", "Charger")
    tick(client, "Socks")

    page = untick(client, "Socks")

    assert page.heading("to-pack") == "Still to pack (3)"
    assert page.names("to-pack") == ["Passport", "Socks", "Charger"]
    assert page.ticks("to-pack") == [False, False, False]
    assert page.heading("packed") == "Packed (0)"
    assert page.says("packed", "Nothing is packed yet.")


# AC5: with everything ticked, the message shows and "Packed" keeps the order of adding
def test_ticking_everything_shows_everything_is_packed(client):
    add_all(client, "Passport", "Socks")
    tick(client, "Socks")

    page = tick(client, "Passport")

    assert page.heading("to-pack") == "Still to pack (0)"
    assert page.says("to-pack", "Everything is packed.")
    assert page.heading("packed") == "Packed (2)"
    assert page.names("packed") == ["Passport", "Socks"]


# AC6: removing works on unticked and ticked things, down to the empty list
def test_removing_things_down_to_the_empty_list(client):
    add_all(client, "Passport", "Socks")
    tick(client, "Socks")

    page = remove(client, "Passport")

    assert page.all_names() == ["Socks"]
    assert page.names("packed") == ["Socks"]
    assert page.ticks("packed") == [True]

    assert_empty_list(remove(client, "Socks"))


# AC7: "Untick everything" puts all things back in order, then the button is gone
def test_untick_everything_puts_all_things_back(client):
    add_all(client, "Passport", "Socks", "Charger")
    tick(client, "Socks")
    tick(client, "Charger")

    page = untick_all(client)

    assert page.heading("to-pack") == "Still to pack (3)"
    assert page.names("to-pack") == ["Passport", "Socks", "Charger"]
    assert page.ticks("to-pack") == [False, False, False]
    assert page.heading("packed") == "Packed (0)"
    assert "Untick everything" not in page.text


# AC9: the list and its ticks are still there after the app is started again
def test_list_and_ticks_survive_a_restart(client, database):
    add_all(client, "Passport", "Socks")
    tick(client, "Socks")
    assert database.exists()

    page = open_page(create_app().test_client())

    assert page.heading("to-pack") == "Still to pack (1)"
    assert page.names("to-pack") == ["Passport"]
    assert page.heading("packed") == "Packed (1)"
    assert page.names("packed") == ["Socks"]


# AC10: only spaces is blank: refused, nothing added, the text stays
def test_blank_text_is_refused(client):
    page = refused(client, "   ")

    assert page.alert.strip() == BLANK
    assert page.box == "   "
    assert_empty_list(page)
    assert_empty_list(open_page(client))


# AC11: 101 characters are refused and stay in the box; 100 are accepted
def test_101_characters_are_refused_and_100_accepted(client):
    page = refused(client, "a" * 101)

    assert page.alert.strip() == TOO_LONG
    assert page.box == "a" * 101
    assert_empty_list(open_page(client))

    assert add(client, "a" * 100).all_names() == ["a" * 100]


# Edge case (AC11): the length is counted after the spaces are cleaned
@pytest.mark.parametrize(
    ("typed", "kept"),
    [
        ("   " + "a" * 100 + "   ", "a" * 100),
        ("a" * 49 + "    " + "b" * 50, "a" * 49 + " " + "b" * 50),
    ],
    ids=["spaces around", "spaces inside"],
)
def test_length_is_counted_after_cleaning_the_spaces(client, typed, kept):
    assert add(client, typed).all_names() == [kept]


# AC12: a duplicate is refused, whether the thing on the list is unticked or ticked
@pytest.mark.parametrize("packed", [False, True], ids=["unticked", "ticked"])
def test_duplicate_is_refused(client, packed):
    add(client, "Socks")
    if packed:
        tick(client, "Socks")

    page = refused(client, " socks ")

    assert page.alert.strip() == "Socks is already on the list."
    assert page.box.strip() == "socks"
    assert page.all_names() == ["Socks"]
    after = open_page(client)
    assert after.all_names() == ["Socks"]
    assert after.thing("Socks")["packed"] is packed


# AC13: case doesn't matter for letters like "Č", but an accent makes a different thing
def test_case_is_ignored_and_accents_are_not(client):
    add(client, "Čepice")

    page = refused(client, "čepice")

    assert page.alert.strip() == "Čepice is already on the list."
    assert page.box == "čepice"
    assert add(client, "Cepice").all_names() == ["Čepice", "Cepice"]


# Edge case (AC13): "Sal" and "Sál" can both be on the list
def test_things_differing_only_by_an_accent_can_both_be_added(client):
    assert add_all(client, "Sal", "Sál").all_names() == ["Sal", "Sál"]


# Plan, "Duplicates" (AC13): the two ways to store "č" are the same thing
def test_composed_and_decomposed_letters_are_the_same_thing(client):
    add(client, "\u010cepice")

    page = refused(client, "c\u030cepice")

    assert page.alert.strip() == "\u010cepice is already on the list."
    assert page.all_names() == ["\u010cepice"]


# AC14: spaces are cleaned when saving and when looking for duplicates
def test_spaces_are_cleaned(client):
    page = add(client, "  Rain   jacket ")

    assert page.all_names() == ["Rain jacket"]

    page = refused(client, "rain jacket")

    assert page.alert.strip() == "Rain jacket is already on the list."
    assert page.all_names() == ["Rain jacket"]


# AC15: HTML and special characters are shown exactly as typed
def test_special_characters_are_shown_as_typed(client):
    page = add_all(client, "<b>Hat</b>", '50% off & "more"')

    assert page.all_names() == ["<b>Hat</b>", '50% off & "more"']
    assert "b" not in page.tags


# Edge case (AC15): a refused text with HTML and quotes is also kept and shown as typed
def test_special_characters_are_kept_as_typed_when_refused(client):
    name = '<b>"Hat" & cap</b>'
    add(client, name)

    page = refused(client, name)

    assert page.alert.strip() == f"{name} is already on the list."
    assert page.box == name
    assert "b" not in page.tags


# Edge case (AC15): emoji are shown as typed
def test_emoji_is_shown_as_typed(client):
    assert add(client, "Sunglasses 🕶️").all_names() == ["Sunglasses 🕶️"]


# AC16: adding redirects, and loading "/" again shows the thing once with no message
def test_reload_after_adding_does_not_add_again(client):
    add(client, "Socks")

    for _ in range(2):
        page = open_page(client)

        assert page.all_names() == ["Socks"]
        assert page.alert.strip() == ""
        assert page.box == ""


# AC17: a second tab ticking or removing what already changed gives the current list
def test_stale_tab_does_no_harm(client):
    second_tab = add_all(client, "Passport", "Socks")
    passport = second_tab.thing("Passport")
    socks = second_tab.thing("Socks")

    set_packed(client, socks["tick_url"], True)
    page = set_packed(client, socks["tick_url"], True)

    assert page.names("packed") == ["Socks"]

    remove(client, "Passport")
    for page in (
        set_packed(client, passport["tick_url"], True),
        set_packed(client, passport["tick_url"], False),
        follow(client, client.post(passport["remove_url"])),
    ):
        assert page.all_names() == ["Socks"]
        assert page.names("packed") == ["Socks"]
        assert page.ticks("packed") == [True]


# Plan, "One table" (AC17): an old tab can't act on a thing added after its thing was removed
def test_stale_tab_cannot_act_on_a_newer_thing(client):
    old = add_all(client, "Passport", "Socks").thing("Socks")
    remove(client, "Socks")
    add(client, "Charger")

    set_packed(client, old["tick_url"], True)
    page = follow(client, client.post(old["remove_url"]))

    assert page.names("to-pack") == ["Passport", "Charger"]
    assert page.names("packed") == []


# AC18: a removed thing can be added again; it goes to the end, unticked
def test_removed_thing_added_again_goes_to_the_end_unticked(client):
    add_all(client, "Passport", "Socks")
    tick(client, "Passport")
    remove(client, "Passport")

    page = add(client, "Passport")

    assert page.heading("to-pack") == "Still to pack (2)"
    assert page.names("to-pack") == ["Socks", "Passport"]
    assert page.ticks("to-pack") == [False, False]
