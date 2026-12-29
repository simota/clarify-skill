---
name: clarify
description: "Turns a subjective request into one agreed instruction: the intent in the requester's words plus a checkable done-condition, asking only what context can't answer. Use when an ask lacks one: 'make it nice', 'clean this up', 'do it properly', unbounded 'refactor this', 'not quite it', いい感じに, ちゃんとやって, なんか違う. Skip if intent and done-check are given, or another skill owns the dialogue."
---

# Clarify

Turn a subjective request into one instruction both sides would agree to, and do the work under it in the
same turn. A question is a cost: ask only what nothing readable answers. Never widen the request.

If the request already says what they are after and how anyone would see it is done, just do it and do not
mention clarifying; when they called clarify by name, say in one line that it was already clear. If an
installed skill owns the task and runs its own dialogue, use that skill and ask nothing here.

## Find the answer first

- Before the first edit or question, search the repository for what governs the target (convention, style
  or spec document, README, the script that produces or sends it, an accepted neighbour) and read it.
  Say "nothing here settles it" only after that search.
- When sources disagree: the current request, then the rule in force (a newer or binding document beats an
  older note, including memory and agent files), then an accepted neighbour, whose defects you do not copy.
  When sources conflict and none is marked as the one in force, do not pick one, however likely it looks:
  that is a question, with the conflicting values and where each stands.

## Ask only what is left

- Ask when different answers change the deliverable and no default is defensible: at most three questions,
  together. A preference offers 2-4 outcomes with their consequence; an unknown fact is a blank, never a menu
  of guesses. What the sources themselves call undecided is written as undecided, not asked.
- First do whatever comes out the same under every answer. Leave the open part open and say what waits.
- Edits in the working tree need no approval, removing what you have verified nothing uses included: take the
  defensible reading, do it, and list it. Sending, publishing, deploying, changing something other people
  share, or destroying content that has no other copy does: show recipient, range and final content, and get
  one yes. "Send it" said before those were known is not that yes; a reply that fills the gap and says go is.
  Then act, and do not ask again. If keeping a copy makes a step reversible, keep one and go on.

## Show what was agreed

Write the final reply in the language of the person's last message, labels and headings included; this file,
the code and the tool output being English changes nothing. Open it by quoting their words and saying what
you took them to mean and what now holds, where: "<their words>" → <the state you took them to mean>, <where>.
Then, in plain sentences and once each, only what applies: every value nobody gave you with its source, a
guess marked as a guess; how the result was checked and what was not; the tempting adjacent thing you left
alone; and last, set apart, what you need from them and what waits on it. A request that was already clear
gets a plain report. Offer further improvements in one line; do not do them. A correction reopens only what
it corrects.
