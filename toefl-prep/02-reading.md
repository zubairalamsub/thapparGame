# Reading — Strategy and Drills

**50 items, ~30 minutes, adaptive. About 36 seconds per item.**

The old Reading section rewarded careful, slow analysis of long passages. This one rewards
**automaticity** — recognising words, structures, and meanings fast enough that you aren't
consciously decoding. Train for speed, not just accuracy.

---

## The pacing problem

At 36 seconds per item, you cannot afford to reread. Two habits to build:

1. **One pass, committed.** Read, decide, move. If you are genuinely stuck after ~20
   seconds, guess and move on. An item you agonise over for 90 seconds costs you two other
   items you would have got right.
2. **No backtracking while reading.** Most slow readers reread sentences without noticing.
   For two weeks, practise with a finger or cursor moving steadily under the line. It feels
   silly and it works.

Because the section is adaptive, early items matter more than usual — they set the
difficulty of what follows. Don't open the test cold. Warm up before you walk in: read a
page of English on your phone in the waiting area.

---

## Complete the Words — the task nobody has practised

This is the one you can gain the most on, because it is unfamiliar to almost everyone and
it is **highly trainable**.

### What it is

A C-test. The second half of selected words is removed; you restore them.

> Scien\_\_\_\_\_ have long sus\_\_\_\_\_\_ that slee\_\_ plays a cri\_\_\_\_\_ role in mem\_\_\_
> consol\_\_\_\_\_\_\_\_. Recent stu\_\_\_\_\_ confirm th\_\_ the brain rep\_\_\_\_ patterns of
> neur\_\_ activity dur\_\_\_ deep sleep.

(Answers: Scientists, suspected, sleep, critical, memory, consolidation, studies, that, replays, neural, during)

### The solving routine

Run this in order. It is faster than it reads.

1. **Read the whole sentence first, gaps and all.** Resist filling the first gap on sight.
2. **Fix the part of speech.** What slot is this — noun, verb, adjective, adverb? The
   surrounding grammar usually forces exactly one answer.
3. **Check the letter count.** Your candidate must fit exactly. If "important" won't fit a
   7-letter slot, the word is "crucial" or "central" — the count is doing your work for you.
4. **Apply collocation.** English words travel in packs. "play a \_\_\_\_\_ role" is
   overwhelmingly "key", "crucial", "central", "vital", "significant". Learn the packs
   (see `06-vocabulary.md`).
5. **Verify agreement and tense** against neighbouring verbs.
6. **Never leave it blank.**

### Build your own practice — free, unlimited

This is the single highest-value drill in the kit, and no publisher sells it yet.

**Manual method (5 minutes to set up):**
1. Copy a paragraph of academic English — a Wikipedia science article, a news feature, any
   page from an academic text.
2. From the second sentence onward, delete the **second half of every second word** (round
   up: a 5-letter word loses 2 letters, a 7-letter word loses 3).
3. Leave it 24 hours so you don't remember it.
4. Fill it in under time: aim for 2 minutes per 80-word passage.
5. Score yourself. **Spelling counts.** Note every miss in a log.

**Your misses are a vocabulary list.** A word you couldn't restore from half its letters
plus full context is a word you don't own yet. That log is the most useful study list you
will have, because it is drawn from your actual gaps rather than someone else's frequency
table.

**Automated version — use this one:** `ctest.py` in this folder does all of the above.

```
python ctest.py practice
```

That picks a random passage from `texts/`, drills you gap by gap, times you, scores you,
and **logs every word you miss** to `~/.toefl-prep/miss-log.csv` in your home folder (kept out
of this folder on purpose, so it never gets published with the website). That log is the study list described
above, maintained for you.

Other commands:

| Command | What it does |
|---|---|
| `python ctest.py practice` | Interactive drill on a random bundled text |
| `python ctest.py practice article.txt` | Drill on your own text file |
| `python ctest.py generate article.txt` | Print a gapped passage plus answer key (for paper) |
| `python ctest.py html article.txt` | Export a self-contained HTML drill — open it on your phone |
| `python ctest.py log` | Review your misses, with repeat offenders ranked first |

Useful options: `--gaps N` (default 25), `--min-len N` (default 3 — raise to 4 or 5 to skip
trivial function words), `--every N` (damage every Nth word, default 2).

**To add your own source texts,** drop any `.txt` file into `texts/`. Paste in articles you
find interesting — the drill is far more effective on material you actually want to read.
Five bundled academic passages are there to start with.

**The manual method above still matters** when you're away from a computer. But for the
daily five minutes, run the tool — frictionless beats virtuous, and a drill you skip
teaches nothing.

### Where the letters come from

Most restorable gaps are one of four things. Learn these and you cover the majority:

| Category | Examples |
|---|---|
| **Suffixes** | develop**ment**, signific**ance**, produc**tion**, activ**ity**, effect**ive**, dang**erous**, compar**able** |
| **Function words** | that, which, with, from, their, these, would, because, although, however |
| **Inflections** | studi**es**, requir**ed**, grow**ing**, larg**est**, children |
| **Common academic stems** | research, evidence, analysis, approach, process, factor, structure, significant |

---

## Read in Daily Life

Short practical texts: notices, emails, schedules, policy notes.

### Routine
1. **Question first.** These texts are short; read what you're being asked, then hunt.
2. **Locate, don't absorb.** You are looking for one fact or one inference.
3. **Check the exception clause.** Almost every notice has one, and it is prime item
   material: "open to all students *except* those registered part-time."

### What "implied meaning" items look for
- What must be true if this text is true? ("Applications close Friday" → applying Saturday fails.)
- Why did the writer bother writing this? (A reminder implies people have been forgetting.)
- What is the writer's attitude? (Apologetic, firm, enthusiastic?)
- What should the reader do next?

### Practice sources
Real ones are everywhere and free: university websites (notices, academic-policy pages,
library and housing FAQs), public-transport service announcements, workplace emails you
already receive. Spend five minutes a day reading one and asking the four questions above.

---

## Read an Academic Passage

### Routine
1. **First sentence and last sentence** → main idea.
2. **Scan the middle for structure words**, not content: *however, because, for example,
   in contrast, therefore*. These tell you the argument's shape.
3. **Answer detail items by locating**, not by recalling.
4. **For vocabulary-in-context: substitute and reread.** The correct answer leaves the
   sentence meaning the same.

### Argument shapes to recognise instantly
- **Claim + evidence + qualification** — "X is true. Studies show Y. However, in cases of Z…"
- **Two competing explanations** — items ask which evidence supports which
- **Process or chronology** — items ask about order and causation
- **Problem and solution** — items ask what the solution addresses
- **Classification** — items ask which category something falls into

Naming the shape within the first 15 seconds makes every subsequent item faster.

### A warning about outside knowledge
If you studied the topic, you are at *higher* risk on these items, not lower. You will
answer from what you know rather than from what the passage says. The passage is the only
authority. Underline the sentence that justifies your answer before you commit.

---

## Weekly reading routine

| Day | Work | Time |
|---|---|---|
| Daily | One self-made C-test passage | 10 min |
| Daily | Read one academic article, name its argument shape | 15 min |
| 3×/week | Timed practice set at full speed | 20 min |
| Weekly | Review the C-test miss log; drill word families from it | 20 min |

Timed practice is non-negotiable. Reading comfortably at your own pace builds comprehension
but does nothing for the skill this section actually tests, which is comprehension **at 36
seconds an item**.
