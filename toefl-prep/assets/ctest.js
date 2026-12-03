/*
 * ctest.js - C-test generation, in the browser.
 *
 * A faithful port of the algorithm in ctest.py: the first sentence is left
 * whole to establish context, then every Nth eligible word is damaged by
 * keeping ceil(len/2) letters. When a text offers more candidates than the
 * requested gap count, gaps are spread evenly across the whole passage
 * rather than taken from the front.
 */

const WORD_RE = /[A-Za-z]+(?:['’][A-Za-z]+)*/g;
const SENT_END_RE = /[.!?]["'’”)\]]*\s/;

const PUNCT_MAP = {
  "‘": "'", "’": "'", "“": '"', "”": '"',
  "–": "-", "—": "-", "…": "...", " ": " ",
};

export function normalise(text) {
  let out = text.normalize("NFC");
  for (const [bad, good] of Object.entries(PUNCT_MAP)) {
    out = out.split(bad).join(good);
  }
  return out
    .split(/\n\s*\n/)
    .map((p) => p.replace(/\s+/g, " ").trim())
    .filter(Boolean)
    .join("\n\n");
}

/** Classic C-test split: keep ceil(n/2) letters, delete the rest. */
export function damage(word) {
  const keep = Math.ceil(word.length / 2);
  return [word.slice(0, keep), word.slice(keep)];
}

/**
 * Build a C-test.
 * @returns {{text: string, gaps: Array<{index,start,end,word,kept,missing}>}}
 */
export function build(rawText, opts = {}) {
  const { every = 2, minLen = 3, maxGaps = 25, intactLead = true } = opts;
  const text = normalise(rawText);

  let offset = 0;
  if (intactLead) {
    const m = SENT_END_RE.exec(text);
    if (m) offset = m.index + m[0].length;
  }

  const words = [];
  WORD_RE.lastIndex = 0;
  let m;
  while ((m = WORD_RE.exec(text)) !== null) {
    if (m.index >= offset) {
      words.push({ word: m[0], start: m.index, end: m.index + m[0].length });
    }
  }

  const eligible = words.filter(
    (w) => w.word.length >= minLen && !w.word.includes("'")
  );

  let candidates = eligible.filter((_, i) => i % every === every - 1);

  // Spread evenly instead of truncating, so the back half isn't left untouched.
  if (maxGaps && candidates.length > maxGaps) {
    const stride = candidates.length / maxGaps;
    const picked = [];
    for (let i = 0; i < maxGaps; i++) picked.push(candidates[Math.floor(i * stride)]);
    candidates = picked;
  }

  const gaps = [];
  for (const c of candidates) {
    const [kept, missing] = damage(c.word);
    if (!missing) continue;
    gaps.push({
      index: gaps.length + 1,
      start: c.start,
      end: c.end,
      word: c.word,
      kept,
      missing,
    });
  }

  return { text, gaps };
}

/** True if `given` correctly completes `gap` (accepts tail or whole word). */
export function isCorrect(gap, given) {
  const v = (given || "").trim().toLowerCase();
  if (!v) return false;
  const word = gap.word.toLowerCase();
  return (
    v === gap.missing.toLowerCase() ||
    v === word ||
    gap.kept.toLowerCase() + v === word
  );
}

/* ------------------------------------------------------------------ */
/* Miss log, kept in localStorage                                      */
/* ------------------------------------------------------------------ */

const LOG_KEY = "toefl.ctest.misslog.v1";

function safeRead(key) {
  try {
    return localStorage.getItem(key);
  } catch {
    return null; // private mode, blocked storage, etc.
  }
}

function safeWrite(key, value) {
  try {
    localStorage.setItem(key, value);
    return true;
  } catch {
    return false;
  }
}

export function loadLog() {
  const raw = safeRead(LOG_KEY);
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function appendLog(entries) {
  if (!entries.length) return false;
  const log = loadLog().concat(entries);
  // Keep the file from growing without bound.
  const trimmed = log.slice(-2000);
  return safeWrite(LOG_KEY, JSON.stringify(trimmed));
}

export function clearLog() {
  try {
    localStorage.removeItem(LOG_KEY);
    return true;
  } catch {
    return false;
  }
}

/** Summarise the log: counts per word, repeat offenders first. */
export function summariseLog(log) {
  const counts = new Map();
  const byDate = new Map();
  for (const e of log) {
    const w = (e.correct || "").toLowerCase();
    counts.set(w, (counts.get(w) || 0) + 1);
    byDate.set(e.date, (byDate.get(e.date) || 0) + 1);
  }
  const repeats = [...counts.entries()]
    .filter(([, n]) => n > 1)
    .sort((a, b) => b[1] - a[1]);
  return { counts, byDate, repeats, total: log.length, distinct: counts.size };
}

export function toCSV(log) {
  const esc = (s) => `"${String(s ?? "").replace(/"/g, '""')}"`;
  const head = "date,source,correct,given,context";
  const rows = log.map((e) =>
    [e.date, e.source, e.correct, e.given, e.context].map(esc).join(",")
  );
  return [head, ...rows].join("\n");
}
