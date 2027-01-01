---
name: story-writing
description: "Writing stories and scripts for a short or a video of a given length: a series with A/B voting, a series without voting, or a single standalone video. Use to come up with a new story, or to write or fix a season or an episode."
---

# Story writing

**Shape and duration:** read `shape` and `duration` in `series/<name>/series.json` and the section "Shape and duration" in the `production-rules` skill. The numbers in this skill are for a 30 s short; recalculate them for anything else. Write the total duration and the number of frames at the top of `STORY.md`. Read `adult` and the section "Who it is for" as well, and stay within it.

**Story format:** read `format` in `series/<name>/series.json` and the section "Formats" in the `production-rules` skill. Everything about the A/B choice in this skill applies only to `voting`. For `serial` write a single line without branches, and instead of the "Choice" field write **Hook for the next part:** the image and text of the last 5 s and the question that stays open. For `single` skip the season question and write **Ending:** what is seen in the last 5 s and how it resolves the story.

Goal: a story someone understands the first time, without sound, and still wants to see continue.

## Order of work

Do not start with scenes. First settle the foundations and write them in `BIBLE.md`.

1. **The truth.** What really happened, in 5–8 sentences, in chronological order. The audience learns it piece by piece.
2. **Rules of the world.** Five at most. What is possible, what is not, and when. With realistic logic a rule is never broken for effect. In fantasy, fairy tales and absurd stories it may be, and nothing magical has to be explained (see "Logic and genre" in the `production-rules` skill).
3. **Characters.** For each: what they want, why now, what they know, what they hide, what they would never do.
4. **The season question.** One sentence the audience carries from episode to episode.
5. **Endings.** Write them before the middle. Every clue has to lead to them.
6. **Clues.** A table: clue, where it is planted, where it is explained.
7. **Only then the episodes**, in `STORY.md`.

## Cause and effect

Between any two events there has to be a "therefore" or a "but". If it is only "and then", the scene is unnecessary or a reason is missing.

## Episode (measured for 30 seconds)

- **One change.** At the end of the episode one thing is different from the start. Write it in one sentence before the scenes.
- One place, two at most. Moving from one place to another has to be **seen**.
- At most 45 spoken words. Say only what the picture cannot show.
- Everything important is visible. An event that is only heard in the dark did not happen for the audience.
- Fear, laughter or surprise come from the situation, not from a loud sound.

## The A/B choice

The choice is part of the story, not a poll glued to the end.

- The last shot has to **ask the question before it is written out**.
- At that moment the character really can do both A and B, and has at least a moment to decide.
- Both options promise something and risk something. Neither is stupid.
- If the threat has just attacked the character, a calm choice cannot follow immediately. First show how they got out of it.
- Both variants of the next episode end in the same place, with the same knowledge and the same question. Hidden points carry the consequences to the end.

**Example of a mistake:** someone attacks the narrator in a hallway, the screen goes black, and then it asks "Open the door or hide?" The audience does not know where the character is, who is behind which door, or why the attack stopped. Correct: we see them get into the flat and lock the door, through the peephole we see the attacker outside, the bell rings, and only then comes the question.

## Episode layout in STORY.md

- **Change:** one sentence
- **State at the start:** who is where, who knows what, what they are holding, what time it is
- **Scenes:** time, what is seen, what is heard, the exact speech in the language of the video
- **State at the end:** the same fields as at the start
- **Choice:** the question, A, B, and why it is asked right now

The state at the end of one episode has to match the state at the start of the next.

## Speech style

Natural language, short sentences, nothing the character would not say out loud. Do not explain the story in dialogue. Read every line as if you were speaking it.

## Before you hand over

Tell the episode in three sentences to someone who knows nothing. If you have to add "actually" or "it is supposed to mean", fix the script.
