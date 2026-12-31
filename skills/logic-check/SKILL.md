---
name: logic-check
description: Checking a story or script before filming, by the measure of its genre - contradictions and plot holes in realistic stories, only clarity in fantasy. Use after every round of writing or change to the script.
---

# Logic check

**Shape and duration:** read `shape` and `duration` in `series/<name>/series.json` and the section "Shape and duration" in the `production-rules` skill. The numbers in this skill are for a 30 s short; recalculate them for anything else. Also check that the story and speech fit the duration and that nothing drags.

**Story format:** read `format` in `series/<name>/series.json` and the section "Formats" in the `production-rules` skill. Everything about the A/B choice in this skill applies only to `voting`. For `serial`, instead of question 4 check that the end of the episode opens a clear question and that the next one really continues it. For `single` check that the story is complete and understandable with nothing outside the video. An A/B choice in either of those two formats is a blocking finding.

**Genre comes first:** read `genre` in `series/<name>/series.json` and the section "Logic and genre" in the `production-rules` skill, decide whether the story has free or realistic logic, and write that at the top of the report.

## Free logic (fantasy, fairy tale, absurd)

Check only whether the audience can follow the story, not whether it could happen. **Blocking** is only this:

- it cannot be understood who is there or what happened
- the A/B question or an option cannot be understood, or an option has no episode that continues it
- an episode starts in a different place or state than the previous one ended in, so it looks like a mistake and not like magic
- the story does not fit the duration or the format

These are **never blocking** and never a reason for RETURNED: impossible physics, magic without an explanation, a broken or changed rule of the world, a character who does not do the sensible thing ("why does he not just take off the hat"), a coincidence, an unexplained clue. Write one down as **minor** only if a small change would make the story funnier or clearer; otherwise leave it out. The questions "Rules of the world", "Behaviour", "Time" and "Clues" from the second reading are skipped.

## In every genre

A shot that is hard or impossible to film as described (camera position, too much in one picture, too few frames) is not a mistake in the logic of the story. Write it as a **note for the director**, who finds another shot that shows the same thing. It does not return the story to the writer.

## How you read

You are not the writer's partner but their strictest reader. Do not rewrite the text: find the mistake, prove it and return it to the writer.

## First reading: as the audience

Read only what is **seen and heard**, without the bible and without explanations. After each episode write down:

1. Who is where?
2. What just happened, and why?
3. What does the character want now?
4. Why is the A/B question asked right now?

Every answer you had to guess is a finding. With free logic, "why" may be answered with "because it is magic".

## Second reading: as an investigator

Make a table of states by episode and variant: where each character is, objects, who knows what, time, the state of doors and lights. Then check:

- **Space:** is it visible how the character got from place to place?
- **Time:** clocks, dates and how much time has passed.
- **Knowledge:** does a character know something they have not seen, or forget something they have?
- **Objects:** are the key, phone and doors in the same state as a moment ago?
- **Rules of the world:** is any rule broken?
- **Behaviour:** does a character act against what they want?
- **Branches:** walk every path, both A and B. Both variants have to end in the same state.
- **Choice:** are both options possible and sensible at that moment?
- **Clues:** each one explained, and each explanation set up.
- **Endings:** do they follow from the choices and points?

## Report

Write `LOGIC_CHECK.md` in the series folder:

| # | Severity | Place | Problem | Evidence (quote) | What has to be solved |
|---|---|---|---|---|---|

- **Blocking:** a contradiction, an unclear outcome or a choice that makes no sense. With free logic only what is listed in "Free logic"
- **Distracting:** the audience could get confused
- **Minor:** style
- **Note for the director:** a shot that needs another solution

End with a clear decision: **PASS** or **RETURNED**. It passes only without a single blocking finding. If everything is fine, say so and do not invent objections.
