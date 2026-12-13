/**
 * The two loaders behind a verdict page, and the one shape they both produce.
 *
 * A verdict can arrive by two routes:
 *
 *   loadVerdictStatic   - read from site/public/verdicts/ at build time. Catalog
 *                         titles, and anything already merged from the
 *                         `verdicts` branch. Prerendered.
 *   loadVerdictProxied  - fetched at request time from the `verdicts` branch
 *                         via /api/verdict/[appid]. Titles generated live and
 *                         not yet merged to main.
 *
 * Both feed the SAME component. That is the whole design, and it is also the
 * risk: two code paths producing one page can drift silently, and the drift
 * would only ever show on freshly generated titles - the least-watched pages on
 * the site. verdict-render.contract.test.tsx exists to make that drift loud.
 *
 * Anything that shapes, defaults or normalizes a verdict belongs in
 * normalizeVerdict() so both loaders inherit it. A fix applied in one loader
 * and not the other is exactly the bug the contract test is looking for.
 */

export type { Art } from "./art";
import type { Art } from "./art";

export interface Citation {
  recommendationid: string;
  hours_at_review: number | null;
  /** Raw minutes at review, carried so the DISPLAYED hours can be kept inside
   *  the cohort it is filed under. Absent on anything ingested before
   *  2026-08-22, and absent is meaningful - see citationHours below.
   *
   *  A PRECISION INPUT, NEVER A DISPLAY VALUE. Invariant 1 forbids minutes
   *  reaching an LLM prompt, and forbids showing them to a reader; the guard
   *  for the second half is citation-hours.contract.test.tsx, not this comment. */
  minutes_at_review?: number | null;
  voted_up: boolean;
  date: string | null;
  review_text: string;
  truncated?: boolean;
}

/** A Steam appid as it may travel through a URL or a request body: digits only,
 *  and short enough to be one. Everything that builds a file path or a GitHub
 *  path from an appid goes through this first - `/api/status` did not, and
 *  `?appid=..%2F..%2Fpackage` answered "published" on production. */
export const isAppid = (v: unknown): v is string | number =>
  (typeof v === "string" || typeof v === "number") &&
  /^[1-9]\d{0,9}$/.test(String(v));

/** Bucket bounds in MINUTES (invariant 2). 120 is Steam's refund window. */
const BUCKET_MINUTES: Record<string, [number, number | null]> = {
  refund_window: [0, 120],
  early: [120, 1200],
  mid: [1200, 6000],
  veteran: [6000, null],
};

/**
 * The hours figure a citation should DISPLAY, to one decimal.
 *
 * The bug this exists for: buckets are assigned on raw minutes, the display was
 * rounded from hours, and the two disagree on the boundary. 118 minutes is
 * `refund_window` and always was, but 118/60 = 1.966 rounds to "2.0 hrs" and
 * renders beneath a "<2h refund window" heading. 78 citation instances across
 * 514 verdicts read that way. The whole point of the citation UI is to let a
 * sceptical reader check the receipts, so a receipt that appears to disprove
 * its own heading is worse than a slightly imprecise one - and the reader has
 * no way to tell rounding from a broken segmentation, which is the product
 * thesis.
 *
 * With minutes: round to one decimal, but if that lands outside the cohort's
 * own bounds, round TOWARD THE INTERIOR instead (118 -> 1.9, not 2.0).
 * Without minutes: exactly today's behaviour, so pre-backfill verdicts and the
 * citations the page cache cannot supply keep rendering as they always have.
 */
export function citationHours(cit: Citation, bucket: string): string {
  const minutes = cit.minutes_at_review;
  if (minutes === null || minutes === undefined) {
    return (cit.hours_at_review ?? 0).toFixed(1);
  }
  const bounds = BUCKET_MINUTES[bucket];
  const shown = Number((minutes / 60).toFixed(1));
  if (!bounds) return shown.toFixed(1);
  const [lo, hi] = bounds;
  if (hi !== null && shown * 60 >= hi) {
    return (Math.floor((minutes / 60) * 10) / 10).toFixed(1);
  }
  if (shown * 60 < lo) {
    return (Math.ceil((minutes / 60) * 10) / 10).toFixed(1);
  }
  return shown.toFixed(1);
}

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

/**
 * "18 Nov 2026" from a verdict's generated_at, for the "As of" line under the
 * stamp (owner, 2026-11-18). The reviews are fetched in the same run, so this is
 * the date the verdict's evidence is from.
 *
 * Read straight off the ISO string's UTC date - the same YYYY-MM-DD the footer
 * prints - rather than through Date and a locale, so the server render and the
 * browser can never disagree by a timezone. Anything malformed returns null and
 * the line does not render.
 */
export function asOfDate(generatedAt: string | null | undefined): string | null {
  const m = /^(\d{4})-(\d{2})-(\d{2})T/.exec(generatedAt ?? "");
  if (!m) return null;
  const month = MONTHS[Number(m[2]) - 1];
  const day = Number(m[3]);
  if (!month || day < 1 || day > 31) return null;
  return `${day} ${month} ${m[1]}`;
}

/** Computed in pipeline/flags.py from the pool. Only `sentence` is model prose. */
export interface DistortionFlag {
  flag_id: string;
  type: string;
  direction?: string | null;
  shape?: string | null;
  sentence: string | null;
  evidence: {
    sequence?: { label: string; pct_positive: number; pool_n: number }[];
    gap_pts?: number;
    recent_pool_pct_positive?: number;
    recent_pool_n?: number;
    recent_window_days?: number;
    steam_lifetime_pct_positive?: number;
    steam_total_reviews?: number;
    delta_pts?: number;
    within_pool_older_pct_positive?: number;
    within_pool_older_n?: number;
  };
}

const n = (v: number) => v.toLocaleString("en-US");
const rate = (pct: number, count: number) =>
  `${pct.toFixed(1)}% positive, based on ${n(count)} reviews`;

/**
 * A flag's evidence as [label, figure] rows, or [] if it cannot cite a pool figure.
 *
 * DESIGN.md: "A flag that cannot cite a pool figure does not ship", and invariant 13:
 * no percentage without its denominator. So [] means the flag does not render at all,
 * and every rate here is built by `rate`, which cannot omit the count. Field names
 * never reach the page.
 */
export function flagEvidence(f: DistortionFlag): [string, string][] {
  const e = f.evidence ?? {};
  if (e.sequence?.length && typeof e.gap_pts === "number") {
    return [
      ...e.sequence.map((s): [string, string] => [s.label, rate(s.pct_positive, s.pool_n)]),
      ["gap", `${e.gap_pts.toFixed(1)} pts between lowest and highest cohort`],
    ];
  }
  if (
    typeof e.recent_pool_pct_positive === "number" &&
    typeof e.recent_pool_n === "number" &&
    typeof e.steam_lifetime_pct_positive === "number" &&
    typeof e.steam_total_reviews === "number"
  ) {
    const rows: [string, string][] = [
      [
        `last ${e.recent_window_days ?? 365} days, reviews we read`,
        rate(e.recent_pool_pct_positive, e.recent_pool_n),
      ],
    ];
    if (
      typeof e.within_pool_older_pct_positive === "number" &&
      typeof e.within_pool_older_n === "number"
    ) {
      rows.push([
        "older, reviews we read",
        rate(e.within_pool_older_pct_positive, e.within_pool_older_n),
      ]);
    }
    rows.push(["all time, on Steam", rate(e.steam_lifetime_pct_positive, e.steam_total_reviews)]);
    return rows;
  }
  return [];
}

/**
 * Steam's markup in a review, removed for display. A named list, not any [word],
 * because reviewers write brackets of their own: "[spoiler]" is markup and "[sic]" is
 * not. Only tags go: every word the reviewer wrote still renders, and QR-4 still reads
 * the stored text, unchanged.
 */
const BBCODE =
  /\[\/?(?:h[1-3]|b|i|u|strike|spoiler|noparse|hr|code|quote(?:=[^\]]*)?|url(?:=[^\]]*)?|list|olist|table|tr|th|td|\*)\]/gi;
export const stripBBCode = (text: string) => text.replace(BBCODE, "");

export interface Claim {
  claim_id: string;
  claim: string;
  citation_verdict: string;
  citation_split: { positive: number; negative: number };
  citations: Citation[];
}

/**
 * Where this cohort's claims came from, computed in pipeline/sourcing.py.
 *
 * `level` and `triggers` are the ONLY fields that may drive rendering, and the
 * disclosure they drive is deliberately numberless (owner decision,
 * 2026-08-17). The counts below are pipeline diagnostics carried for the
 * contract test, on the same footing as every other post-filter count
 * invariant 13 keeps off the page: DESIGN.md:238 calls the per-claim receipts
 * tag the one sanctioned non-pool number, and a cohort-level count would be a
 * second one. Rendering `cited_reviews` - as a count, a rate, or a share -
 * needs an explicit DESIGN.md amendment first, as its own decision.
 *
 * null when nothing renders beneath the heading: a muted cohort (invariant 12)
 * or an unmuted one whose claims all dropped.
 */
export interface Sourcing {
  level: "baseline" | "escalated";
  triggers: ("thin" | "divergent")[];
  cited_reviews: number;
  cited_recommend: number;
  divergence_p: number | null;
  basis: string;
}

/**
 * A point the meaning check found only ONE cited review conveying
 * (pipeline/verify_claims.py, owner 2026-11-16). It is not a claim: invariant 3
 * still holds for every claim, and these never feed the summary, the fit lists or
 * the verdict word. They render only in their own labelled, collapsed section.
 * `text` always starts "One reviewer" - enforced in the pipeline, not here.
 */
export interface SinglePoint {
  point_id: string;
  text: string;
  theme: string | null;
  citation: Citation;
}

export interface Cohort {
  bucket: string;
  label: string;
  hours_range: string;
  pool_n: number;
  /** null when the pool holds no review at all for this cohort - a game too
   *  short to have 100-hour players can reach this. See VerdictPage. */
  pct_positive: number | null;
  muted: boolean;
  n_note: string | null;
  summary: string | null;
  sourcing: Sourcing | null;
  themes: { theme: string; claims: Claim[] }[];
  /** [] on every verdict generated before the meaning check, and on a muted
   *  cohort (invariant 12 applies to these exactly as to claims). */
  single_points: SinglePoint[];
}

export interface Verdict {
  appid: string;
  game_name: string;
  generated_at: string;
  /** Cover art captured at generation time (pipeline/art.py). TYPING ONLY -
   *  normalizeVerdict spreads `...v` first, so the block has always survived at
   *  runtime; it was simply never modelled, which is why CaseHero could not
   *  reach it. Absent on verdicts generated before 2026-08-13. */
  art?: Art;
  verdict: {
    word: string;
    /** One line about the game. Never an audience, never a condition. */
    tagline: string;
    /** Short clauses, 0-4 each since 2026-12-13 (owner): an empty list is the
     *  pipeline saying the verified claims hold nothing for that side. */
    for_you_if: string[];
    not_for_you_if: string[];
    /** True when the artifact carried BOTH lists. Only then does an empty list
     *  mean "checked, nothing held up" and render its fixed line; a pre-split
     *  artifact never had lists, and stating an absence for it would be false. */
    has_fit_lists: boolean;
  };
  split_bar: {
    bucket: string;
    label: string;
    pool_n: number;
    pct_positive: number | null;
    muted: boolean;
  }[];
  distortion_flags: DistortionFlag[];
  cohorts: Cohort[];
  footer: {
    pool_n: number;
    steam_total_reviews: number;
    cohort_count: number;
    basis: string;
  };
}

/** The pre-split header: one sentence doing the job the three fields now do. */
interface LegacyVerdictBlock {
  word: string;
  for_whom?: string;
  tagline?: string;
  for_you_if?: string[];
  not_for_you_if?: string[];
}

/**
 * Single source of shaping. Both loaders end here, so neither can apply a
 * default the other misses.
 *
 * THE LEGACY SHIM IS NOT DEFENSIVE PADDING. The `verdicts` branch is
 * append-only artifact storage that is never pruned, and /api/verdict serves
 * straight off it - so a title generated before the header split is still one
 * fetch away from a reader for as long as that copy exists. Without this, its
 * page renders `undefined` where the tagline goes, on the proxied path only,
 * which is the least-watched path on the site.
 *
 * A pre-split verdict maps to: tagline = the old for-whom sentence, both lists
 * empty, has_fit_lists false. VerdictPage renders no fit boxes at all for it, so
 * it degrades to exactly the page it had before. (A split verdict with an EMPTY
 * list is different: has_fit_lists is true and the box states the absence.)
 *
 * EVERY COMMITTED VERDICT NOW CARRIES THE SPLIT SHAPE. Hades (1145360) and
 * Hollow Knight (367520) were the last two on the pre-split header — generated
 * live on the CI runner, so their data/claims/ artifacts never reached the dev
 * machine and the rollout could not re-synthesize them — and both were
 * re-ingested end to end on 2026-08-10.
 *
 * The shim stays anyway, for the reason it was written: the `verdicts` branch
 * is append-only artifact storage that is never pruned, and /api/verdict serves
 * straight off it, so a title generated before the split is still one fetch
 * away from a reader. Retire it only once nothing older than the rollout
 * survives on that branch — not because the catalog looks clean.
 */
export function normalizeVerdict(raw: unknown): Verdict {
  const v = raw as Verdict;
  const block = (v.verdict ?? {}) as LegacyVerdictBlock;
  return {
    ...v,
    appid: String(v.appid),
    verdict: {
      word: block.word,
      tagline: block.tagline ?? block.for_whom ?? "",
      for_you_if: block.for_you_if ?? [],
      not_for_you_if: block.not_for_you_if ?? [],
      has_fit_lists:
        Array.isArray(block.for_you_if) && Array.isArray(block.not_for_you_if),
    },
    split_bar: (v.split_bar ?? []).map((b) => ({ ...b, muted: Boolean(b.muted) })),
    distortion_flags: v.distortion_flags ?? [],
    cohorts: (v.cohorts ?? []).map((c) => ({
      ...c,
      muted: Boolean(c.muted),
      n_note: c.n_note ?? null,
      summary: c.summary ?? null,
      // Absent on any verdict generated before 2026-08-17. Normalising to null
      // means those pages render without the note rather than throwing - the
      // backfill is what puts it on them, not the renderer.
      sourcing: c.sourcing ?? null,
      themes: (c.themes ?? []).map((t) => ({
        ...t,
        claims: (t.claims ?? []).map((cl) => ({
          ...cl,
          citations: cl.citations ?? [],
        })),
      })),
      // Absent before 2026-11-16. A muted cohort renders none even if the file
      // carries some: invariant 12 is enforced here too, not only in synthesis.
      // A point without its citation cannot be checked, so it does not render.
      single_points: c.muted
        ? []
        : (c.single_points ?? []).filter((p) => p && p.text && p.citation),
    })),
  };
}

/** Build-time path: the committed artifact. */
export async function loadVerdictStatic(
  appid: number | string,
  readFile: (p: string) => Promise<string>,
  dir = "public/verdicts",
): Promise<Verdict> {
  const text = await readFile(`${dir}/${appid}.json`);
  return normalizeVerdict(JSON.parse(text));
}

/** Request-time path: the same bytes, from the `verdicts` branch. */
export async function loadVerdictProxied(
  appid: number | string,
  fetchImpl: typeof fetch = fetch,
  base = "",
): Promise<Verdict> {
  const res = await fetchImpl(`${base}/api/verdict/${appid}`);
  if (!res.ok) throw new Error(`verdict ${appid}: ${res.status}`);
  return normalizeVerdict(await res.json());
}
