# Packing list: user guide

Status: draft

An app for packing for a trip: write down what you need and tick off what's in the bag. This page shows how to use it. (The exact rules, for the team, are in
[features.md](features.md).)

## Open the app

1. Start the app as described under "Commands" in [CLAUDE.md](../CLAUDE.md). Always start it from the same folder: your
   list is kept there.
2. Open http://127.0.0.1:5000 in your browser.

You see the heading **Packing list** and your list. The first time, it's empty.

## Write your list

1. Type a thing in the box, e.g. "Passport".
2. Press Enter or **Add**. It appears under **Still to pack**, and you can type the next one.

If a thing is already on the list, the app tells you and doesn't add it again. To take a thing off the list, press
**Remove** next to it. To change its text, remove it and add it again.

## Pack

Tick a thing when it's in the bag: it moves to **Packed**. What's left under **Still to pack** is still missing. If you
take a thing out of the bag again, untick it.

You can close the browser or stop the app at any time: the list and the ticks are kept.

## Use the list for the next trip

1. Press **Untick everything** under **Packed** and confirm. All things are back under **Still to pack**.
2. Remove what you don't need this time and add what's missing.
