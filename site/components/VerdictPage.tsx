/**
 * The shared verdict renderer. Both loaders in lib/verdict.ts feed this exact
 * component - that is what makes the dual path safe, and what the contract test
 * pins.
 *
 * Data-faithful, not yet fully styled: the approved visual design lives in
 * mockups/kenshi-verdict.html and lands with 3.1. What matters here and is
 * already load-bearing:
 *
 *   - every rate ships with its evidence count in English (invariant 13),
 *     never a bare percentage and never the raw field name
 *   - citations render only inside the collapsed receipts element (invariant 9,
 *     blast-radius); <details> is closed by default with no JS involved
 *   - citation_verdict is carried in the data and never rendered as claim
 *     valence (invariant 13)
 */

import { CaseHero } from "./CaseHero";
import { Receipts } from "./Receipts";
import { asOfDate, flagEvidence } from "../lib/verdict";
import type { DistortionFlag, Sourcing, Verdict } from "../lib/verdict";

/**
 * The sourcing disclosure (B2). Tier 1 is unconditional on every cohort that
 * renders claims, because divergence between the pool rate and the cited
 * sample is the catalog's NORMAL state - measured 2026-08-17, 21.4% of cohort
 * sections diverge by more than 40 points and only 1 of 1,077 diverges the
 * other way. A note that appeared only on the tail would tell a reader, by its
 * silence, that every other claim list was drawn representatively.
 *
 * Deliberately numberless. The counts sit in the JSON as diagnostics and must
 * not reach this function - see the Sourcing type and invariant 13.
 *
 * "more negative" is safe to state unconditionally on the divergent trigger:
 * pipeline/sourcing.py tests the LOWER binomial tail only, so that rule cannot
 * fire in the other direction.
 *
 * THE REPETITION IS A DELIBERATE NON-FIX (owner, 2026-08-17). On a title whose
 * cohorts all escalate - Counter-Strike (10) is the example, 7 titles carry 3
 * or more - the same baseline sentence renders four times down the page. The
 * structural alternative (hoist the baseline sentence to the Split Bar, keep
 * only the escalation clause per cohort) was considered and declined: the note
 * is about the claim list directly beneath it, and moving it away from that
 * list to save words costs the thing it is for. Do not re-litigate unless an
 * audit read flags it as genuinely bad - that would be evidence, which is the
 * bar.
 */
export function sourcingNote(s: Sourcing | null): string | null {
  if (!s) return null;
  const base =
    "The rate above covers all reviews in this cohort. " +
    "The points below come from the reviews that described something specific";
  const thin = s.triggers.includes("thin");
  const divergent = s.triggers.includes("divergent");
  if (thin && divergent) {
    return `${base} — here, an unusually small set of them, leaning more negative than the cohort above.`;
  }
  if (thin) return `${base} — here, an unusually small set of them.`;
  if (divergent) {
    return `${base} — here, reviews leaning more negative than the cohort above.`;
  }
  return `${base}.`;
}

/** Must cover every value in pipeline/extract_claims.py THEMES - asserted by
 *  lib/__tests__/theme-labels.contract.test.ts, because the `?? t.theme`
 *  fallback below renders a missing one as a raw lowercase enum value rather
 *  than failing, which is the kind of thing that ships. */
export const THEME_LABEL: Record<string, string> = {
  performance: "Performance",
  content: "Content",
  difficulty: "Difficulty",
  access: "Access",
  monetization: "Monetization",
  other: "Other",
};

/**
 * One side of the fit split.
 *
 * Renders nothing at all for an empty list - which is what a pre-split verdict
 * coming off the `verdicts` branch normalizes to, so those pages keep the shape
 * they had rather than showing an empty box.
 *
 * The polarity is carried by the tint AND the glyph, never by colour alone
 * (DESIGN.md). Nothing here colours text: the heading stays --text-dim, because
 * a coloured word is the verdict stamp's job and the fit boxes must not be read
 * as a second verdict.
 */
function FitBox({ kind, title, clauses }: {
  kind: "yes" | "no";
  title: string;
  clauses: string[];
}) {
  return (
    <div className={`fit ${kind}`}>
      <h3>
        <span className="glyph" aria-hidden="true">{kind === "yes" ? "▲" : "▼"}</span>{" "}
        {title}
      </h3>
      {clauses.length ? (
        <ul>
          {clauses.map((c) => <li key={c}>{c}</li>)}
        </ul>
      ) : (
        <p className="fit-empty">{FIT_EMPTY[kind]}</p>
      )}
    </div>
  );
}

/**
 * What an EMPTY list says (owner, 2026-12-13; DESIGN.md "Fit boxes"). Since the
 * pipeline dropped its two-clause floor, an empty list means the verified claims
 * held nothing for that side. Worded to stay true on every verdict word, and to
 * describe the evidence check rather than the players: "No complaints here" was
 * rejected because it reads as "nobody complained" (invariant 11), and a page
 * can still carry complaints as one-reviewer points.
 */
export const FIT_EMPTY = {
  yes: "Nothing that held up to checking says who this suits",
  no: "No complaints that held up to checking",
} as const;

/**
 * The distortion strip (DESIGN.md "Distortion flags"). Evidence sits behind a native
 * <details>, closed by default and working with no JS, like the receipts. Renders
 * nothing unless it has both its sentence and a pool figure to back it.
 */
function FlagStrip({ flag }: { flag: DistortionFlag }) {
  const rows = flagEvidence(flag);
  if (!flag.sentence || rows.length === 0) return null;
  return (
    <aside className="flag">
      <div className="label mono">SCORE DISTORTION DETECTED</div>
      <p>{flag.sentence}</p>
      <details>
        <summary className="toggle">Show evidence</summary>
        <dl className="evidence mono">
          {rows.map(([label, figure]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{figure}</dd>
            </div>
          ))}
        </dl>
      </details>
    </aside>
  );
}

/**
 * Points mentioned in only single reviews (owner, 2026-11-16; DESIGN.md "One-reviewer points").
 *
 * The meaning check (pipeline/verify_claims.py) keeps a claim only when two or more
 * of its cited reviews really say it. A point only one review makes used to be
 * padded with a second review that did not say it; now it lands here instead, in
 * the singular, with its one review behind the usual receipts expand.
 *
 * Slim and closed by default: a native <details>, working with no JS like every
 * other expand on the page. The summary carries NO COUNT. "12 points" would be a
 * post-filter number on the page, which invariant 13 forbids; the per-point
 * receipts tag ("1 review") is the carve-out it already allows.
 *
 * Renders nothing when no cohort has a point, so every verdict generated before
 * the meaning check keeps exactly the page it had.
 */
function OneReviewerPoints({ v }: { v: Verdict }) {
  const groups = v.cohorts.filter((c) => c.single_points.length > 0);
  if (!groups.length) return null;
  return (
    <details className="one-reviewer">
      <summary>
        <span className="label mono">POINTS MENTIONED IN ONLY SINGLE REVIEWS</span>
        <span className="cta">Show points</span>
      </summary>
      <p className="intro">
        Each point below was made by a single review, so it sits apart from the
        cohort sections. None of them shaped the verdict above.
      </p>
      {groups.map((c) => (
        <section key={c.bucket} className="one-group">
          <h3>{c.label}</h3>
          {c.single_points.map((p) => (
            <div key={p.point_id} className="claim">
              <p className="text">{p.text}</p>
              <Receipts
                appid={v.appid}
                verdictWord={v.verdict.word}
                bucket={c.bucket}
                citations={[p.citation]}
              />
            </div>
          ))}
        </section>
      ))}
    </details>
  );
}

export function VerdictPage({ verdict: v }: { verdict: Verdict }) {
  // Both boxes whenever the artifact carried the lists, empty or not - an empty
  // box states its absence. A pre-split artifact never had lists, so it gets
  // neither box rather than a statement about a check it never went through.
  const fit = v.verdict.has_fit_lists;
  return (
    <div className="layout">
      {/* The only navigation on the site. Most first-time visitors LAND here
          from a shared link, so without this there is no route back to the
          search box except browser back - which a pasted link opened in a new
          tab does not have.

          A CHILD of .layout, not a sibling, and absolutely positioned: .layout
          is the position:relative box it resolves against, and an abspos child
          is not a grid item, so it takes no track in the three explicitly
          placed columns/rows and adds NO flow height. That is what keeps
          CaseHero's (scrollY-40)/460 drive and the sticky case byte-identical -
          measured, see evals/home-link-scroll-2026-08-28.txt. Deliberately not
          an <h1>: the game title below owns that. */}
      <a className="site-home" href="/">
        WorthIt.gg
      </a>
      <header className="hero-copy">
      <h1>{v.game_name}</h1>
      <div className="stamp-row">
        <span className={`stamp ${v.verdict.word.toLowerCase()}`}>
          {v.verdict.word.toUpperCase()}
        </span>
        <p className="tagline">{v.verdict.tagline}</p>
      </div>
      {/* When the evidence is from (owner, 2026-11-18). The catalog refresh
          leaves pages on different dates, so a reader needs to see it up here,
          not only in the footer. */}
      {asOfDate(v.generated_at) ? (
        <p className="as-of mono">As of {asOfDate(v.generated_at)}</p>
      ) : null}

      {fit ? (
        <div className="fit-grid">
          <FitBox kind="yes" title="For you if" clauses={v.verdict.for_you_if} />
          <FitBox kind="no" title="Not for you if" clauses={v.verdict.not_for_you_if} />
        </div>
      ) : null}

      <section className="spine" aria-label="Sentiment by playtime cohort">
        <h2>How satisfaction changes with playtime</h2>
        <p className="sub">
          Percent of reviewers who&rsquo;d recommend it, grouped by how long they
          played before reviewing.
        </p>
        {v.split_bar.map((b, i) => (
          <div key={b.bucket} className={b.muted ? "bar-row muted" : "bar-row"}>
            <span className="bar-label">
              {b.label}{" "}
              <span className="mono">
                {b.muted
                  ? `${b.pool_n ?? 0} reviews · too few to call`
                  : `· based on ${b.pool_n} reviews`}
              </span>
            </span>
            <span className="bar-track">
              {/* No reviews in the pool means no rate: an empty track, and no
                  percentage, because invariant 13 forbids one without a
                  denominator and 0 of 0 is not a rate. */}
              {b.pct_positive === null || b.pct_positive === undefined ? null : (
                <span className="bar-fill" style={{ ["--delay" as string]: `${420 + 60 * i}ms` } as React.CSSProperties}>
                  <span className="bar-pos" style={{ width: `${b.pct_positive}%` }} />
                  <span className="bar-neg" style={{ width: `${100 - b.pct_positive}%` }} />
                </span>
              )}
            </span>
            <span className="bar-pct mono">
              {b.pct_positive === null || b.pct_positive === undefined
                ? null
                : `${b.pct_positive.toFixed(1)}%`}
            </span>
          </div>
        ))}
      </section>
      </header>

      <div className="case-col">
        <CaseHero
          appid={v.appid}
          gameName={v.game_name}
          splitBar={v.split_bar}
          art={v.art}
        />
      </div>

      <main className="main-col">
      {v.distortion_flags.map((f) => <FlagStrip key={f.flag_id} flag={f} />)}
      <OneReviewerPoints v={v} />
      {v.cohorts.map((c) => (
        <section key={c.bucket} className="cohort">
          <h2>{c.label}</h2>
          <div className="stats mono">
            {c.hours_range} ·{" "}
            {c.pct_positive === null || c.pct_positive === undefined
              ? "no reviews in this cohort"
              : `${c.pct_positive.toFixed(1)}% positive, based on ${c.pool_n} reviews`}
          </div>
          {c.summary ? <p className="summary">{c.summary}</p> : null}
          {/* Sits directly above the claim list because that is what it is
              about ("the points below"), and renders nothing when the cohort
              renders no claims. */}
          {sourcingNote(c.sourcing) ? (
            <p
              className={
                c.sourcing?.level === "escalated"
                  ? "sourcing escalated"
                  : "sourcing"
              }
            >
              {sourcingNote(c.sourcing)}
            </p>
          ) : null}
          {c.themes.map((t) => (
            <div key={t.theme} className="theme">
              <h3>{THEME_LABEL[t.theme] ?? t.theme}</h3>
              {t.claims.map((cl) => (
                <div key={cl.claim_id} className="claim">
                  <p className="text">{cl.claim}</p>
                  {/* invariant 9: review text only behind a citation expand.
                      The <details> moved into Receipts (a client component) so
                      it can carry `citation_expand` - same markup, verified
                      byte-identical across all 539 committed verdicts, see
                      evals/citation-expand-markup-diff-2026-08-26.txt. */}
                  <Receipts
                    appid={v.appid}
                    verdictWord={v.verdict.word}
                    bucket={c.bucket}
                    citations={cl.citations}
                  />
                </div>
              ))}
            </div>
          ))}
        </section>
      ))}

      </main>
      <footer className="mono verdict-footer">
        Data: {v.footer.pool_n.toLocaleString("en-US")} reviews across{" "}
        {v.footer.cohort_count} cohorts · generated{" "}
        {v.generated_at.slice(0, 10)} ·{" "}
        <a href="/methodology">how this works &rarr;</a>
      </footer>
    </div>
  );
}
