# TOEFL iBT Prep Kit

**Built for the test as it exists now — the version ETS launched on 21 January 2026.**

---

## Read this part first, even if you read nothing else

The TOEFL was **completely redesigned** in January 2026. Not tweaked — redesigned. If you
have bought a book, downloaded a PDF, or watched a YouTube course that was made before
2026, **the format it teaches no longer exists.**

Here is what disappeared:

| Gone from the test | What people still teach |
|---|---|
| 700-word reading passages with 10 questions each | "Skim the passage for 2 minutes, then..." |
| 5-minute lectures with 6 questions each | Elaborate Cornell note-taking systems |
| Integrated Writing (read + listen + summarise the contradiction) | The "The lecture casts doubt on the reading" template |
| The 4-task Speaking section (1 independent + 3 integrated) | "45 seconds, state your opinion and two reasons" |
| The 0–30 per section / 0–120 total score | "I need 100+" |

All five of those are obsolete. If a resource mentions any of them, it is teaching you
the pre-2026 test.

**The practical consequence:** you can still use old material to *build skill* — English
is English, and a 2019 listening lecture is still good listening practice. But do not use
old material to learn *strategy, timing, or task structure*, and do not let an old mock
test tell you what your score will be.

---

## The test as it actually is

| Section | Task types | Items | Base time |
|---|---|---|---|
| **Reading** | Complete the Words · Read in Daily Life · Read an Academic Passage | 50 | ~30 min |
| **Listening** | Listen and Choose a Response · Listen to a Conversation · Listen to an Announcement · Listen to an Academic Talk | 47 | ~29 min |
| **Writing** | Build a Sentence · Write an Email · Write for an Academic Discussion | 12 | ~23 min |
| **Speaking** | Listen and Repeat · Take an Interview | 11 | ~8 min |

- **~90 minutes of base time.** Allow about two hours for the whole appointment including
  directions. There is no scheduled break.
- **Reading and Listening are adaptive.** How you do early on sets the difficulty of what
  comes next, so item counts and timing vary between test takers.
- Ten task types, most of them new. Note how short Speaking is now — 8 minutes, 11 items.
- Offered at a test centre or as the **Home Edition** with a live human proctor.
- You may take notes during the test.

> ETS lists the sections in the order Reading → Listening → Writing → Speaking on its
> content page, but does not explicitly state that this is the order of administration.
> Confirm the running order when you take the official practice test, so test day holds
> no surprises.

---

## Scoring — this is the part that confuses everyone

**Each section gets a score from 1 to 6, in half-point steps. So does your overall score.**

Your **overall score is the AVERAGE of the four sections, rounded to the nearest half
band** — not the sum. This is the single most misunderstood thing about the new test.

- Average of 5.125 → you get **5**
- Average of 5.25 → you get **5.5**

Because it is an average, **one weak section drags everything down and cannot be
compensated for by a strong one.** Under the old 0–120 sum, a 29 in Reading could paper
over a 19 in Speaking. It can't any more. Balance beats peaks.

### What the bands mean (CEFR)

| Band | CEFR |
|---|---|
| 6 | C2 |
| 5 – 5.5 | C1 |
| 4 – 4.5 | B2 |
| 3 – 3.5 | B1 |
| 2 – 2.5 | A2 |
| 1 – 1.5 | A1 |

### Translating old score requirements

Many universities still publish requirements in the old 0–120 numbers. ETS's own
recommended equivalents:

| Old requirement | New band to aim for |
|---|---|
| 100 | **5** |
| 90 | **4.5** |
| 80 | **4** |
| 70 | **3.5** |

ETS explicitly advises that a school that used to want 100 should accept a **5** — do not
assume you need 5.5. And during the two-year transition (January 2026 to January 2028)
your score report shows the CEFR level, the 1–6 scores, **and** a comparable 0–120 overall
score, so you can satisfy a school that hasn't updated its website yet without converting
anything yourself.

### Admin facts worth knowing

- Scores appear in your ETS account **3 days** after the test; PDF report 1 day later.
- Scores are valid **2 years**.
- Your fee includes **4 free score reports** — add recipients up to 10 p.m. on test day.
  Extra reports cost US$25 each. Decide your four *before* test day; it is free money.

---

## How to use this kit

| File | What it is |
|---|---|
| `01-test-format.md` | All ten task types, one by one — what each measures and how to attack it |
| `02-reading.md` | Reading strategy, including the self-made drill for Complete the Words |
| `03-listening.md` | Listening strategy and a note system built for short clips |
| `04-speaking.md` | Shadowing protocol for Listen and Repeat; answer frames for the Interview |
| `05-writing.md` | Word-order rules, email templates, Academic Discussion template + model answer |
| `06-vocabulary.md` | Academic vocabulary and word-formation tables (these feed Complete the Words directly) |
| `07-study-plan.md` | 8-week schedule, 4-week compression, and a diagnostic to start from |
| `08-resources.md` | What to use, what to avoid, and how to spot obsolete material |
| `ctest.py` | **The daily drill tool** — generates and scores Complete the Words practice |
| `texts/` | Source passages for the drill. Add your own `.txt` files here |

### The drill tool

Complete the Words is the most trainable task on the test and the one nobody sells
practice for. There are two ways to drill it, and both keep a log of every word you miss:

- **On the website** — open the **Drill** page. Pick a bundled passage or paste your own
  text. Your miss log is saved in that browser. Works on a phone.
- **From the command line** — `ctest.py`, no dependencies, Python 3.8+:

```
python ctest.py practice
```

Full usage in `02-reading.md`.

---

## Day one — do this before any studying

1. **Take the official ETS free practice test.** Not a third-party mock. You need to see
   the real interface and the real 2026 task types before you build any habits. Details
   in `08-resources.md`.
2. **Write down your four section bands** from that test. That is your baseline.
3. **Find your actual target.** Look up the real, current requirement for your specific
   programmes — not a number you half-remember. Note whether they list 1–6 or 0–120.
4. **Open `07-study-plan.md` and count backwards from your test date.**

Do step 1 before you read the rest of this kit. Everything is easier to absorb once you
have seen the real thing once.
