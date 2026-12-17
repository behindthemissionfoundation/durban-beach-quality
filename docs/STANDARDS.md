# Standards for the beach water-quality engine

Every piece of this project must follow these rules. They exist so that the engine is accurate, honest, safe to run and easy to
keep going for years. A change that breaks a rule is not finished, however well it works.

## In plain words (for Andrew)

| Area | What it means | Why it matters |
|---|---|---|
| **Science** | We decide how to judge the engine *before* we look at the results, test it only on lab results it has never seen, and publish failures as well as successes. | Otherwise any engine can be made to look good. This is what makes our claims hold up to the city, journalists and courts. |
| **Honesty with the public** | Show how sure we are, when the beach was last tested, and "not enough information" when we don't know. Official closures and spill alerts beat the forecast. | People make health decisions with this. A confident wrong answer is worse than "we don't know". |
| **Traceability** | Every number can be traced back to the original document it came from, unchanged. | "Fact first": anyone can check us, and the city cannot claim we invented data. |
| **Quality checks** | Every piece of code is checked automatically (tests, style, type checks, security scans) before it is accepted. | Mistakes are caught by machines, not by the public. |
| **Security** | No passwords in the code, the public can only read, everything downloaded is treated as possibly dangerous, the servers are locked down. | A public site run by an accountability organisation will be a target. |
| **Privacy** | No tracking of visitors, no personal data unless needed, and it is protected under POPIA. | Trust, and the law. |
| **Accessible** | Works on cheap phones and slow data, readable by people with poor eyesight or colour blindness, in English, isiZulu and Afrikaans. | The people most affected by sewage are least likely to have new phones and fast data. |
| **Maintainable** | Clear structure, plain explanations in the code, one place for each setting, written decisions. | Someone new (or a future you) must be able to understand and fix it. |

## 1. Scientific method

1. **Write the test before the experiment.** The evaluation protocol (`docs/EVALUATION.md`) fixes the test period, the
   measures, the yardsticks to beat and the pass marks before a model is scored. Changes to it are dated and justified in
   the same file; results scored under an earlier protocol are labelled as such.
2. **Never test on what was used to build.** Split by time only, never at random. A forecast for a day may use only
   information that existed at the moment the forecast would have been made (lab results already published, weather
   forecasts as they were issued, not as the weather turned out).
3. **A locked final test.** The most recent unseen period is locked: models are compared on it once per release, never tuned
   on it. Data from 2024 to December 2026 has already been seen by the first prototype and is development data only. Data
   from 2027 on is the first truly untouched test.
4. **Beat the yardsticks.** Every model is compared, on the same samples, with: always "safe", repeat the last result
   (persistence), the beach's own track record, and CWQM where it covers the beach. A model that does not beat the beach's
   track record by more than chance is not used.
5. **Measure what matters.** Report missed unsafe days and false alarms, the overall penalty (with `miss_cost` from the
   settings), ranking skill (AUC), and calibration (does "1 in 5" really happen 1 time in 5?), with 95% ranges from resampling
   whole weeks. Report per beach and overall. Never report accuracy alone: "always safe" is 85% accurate.
6. **Simplest model that wins.** Extra complexity must earn its place on the test, not in theory.
7. **Record everything.** Every forecast the live engine makes is stored with the model version and the exact inputs, so the
   public record can be audited later and a yearly accuracy report published.
8. **Reproducible.** Fixed random seeds, locked software versions, saved inputs: anyone can rerun a result and get the same
   numbers.
9. **Uncertainty is part of the answer.** Every chance comes with a range, and every rating with its inputs and their age.
10. **Measurement limits are kept.** Results reported as "<10" or ">24196" are stored as limits, not as numbers, and models
    treat them as such.

## 2. Data

1. **Raw files are never changed.** Every downloaded page, PDF or file is stored exactly as received, with its content
   fingerprint (SHA-256), with where and when it was fetched, in `data/raw/`, and listed in the manifest.
2. **Every record knows its source.** Each lab result links to the raw file it came from, the parser version that read it,
   and the date it became public.
3. **Validate at the door.** Parsed records are checked against a strict schema (allowed beaches, plausible dates and values,
   units). Records that fail are quarantined with a reason, never silently dropped or fixed.
4. **Corrections are explicit.** Any manual correction lives in a corrections file with the reason and the evidence, applied
   by code, so it can be reviewed and reversed.
5. **Dates and times are unambiguous.** Stored in UTC with the source's time zone known; dates in documents are read with
   the publication date as a check (the city mixes day-first and month-first).
6. **Sources and licences are tracked.** Each source has an entry in the source register with its licence and attribution
   rule. Data under no licence (such as CWQM's) is used only for comparison, never copied into the engine, without written
   permission.

## 3. Code

1. **Python for the engine and API, TypeScript for the website.** Strict type checking in both.
2. **Small, single-purpose modules** with plain-English docstrings that say what a function does and why.
3. **No hidden numbers.** Thresholds, dates and choices live in the settings file, which is validated when loaded.
4. **Tests for everything that matters:** parsers tested on real raw documents with known answers, property-based tests
   for edge cases, a time-travel test proving features never use future information, and database tests against a real
   PostgreSQL. Code coverage must not fall.
5. **Automatic checks on every change:** formatting and lint (ruff), types (mypy strict), tests (pytest), dependency audit
   (pip-audit, npm audit), secret scan (gitleaks). A change that fails is not merged.
6. **Locked dependencies** (uv.lock, package-lock.json), added only when used, updated deliberately.
7. **Fail loudly.** Errors stop the job and are logged with context; no bare `except`, no silent defaults. A missing input
   becomes "not enough information", never "Good".
8. **Jobs are repeatable.** Running a job twice gives the same result and does not duplicate data.
9. **Structured logs** for every job: what ran, on which inputs, how long, what failed.
10. **Decisions are written down** in `docs/decisions/` (one short file per important choice: what, why, alternatives).

## 4. Security

1. **No secrets in the repository.** Passwords and keys live only in environment files on the servers, never committed;
   gitleaks scans every change.
2. **Treat everything downloaded as hostile.** PDFs and pages from the internet are parsed with size limits and timeouts, in
   a separate process, never executed; text taken from them is escaped before it is shown anywhere.
3. **The public can only read.** The API has no write endpoints; it validates every input, limits request rates, and uses a
   database role that can only read published tables.
4. **No hand-built SQL.** All database access uses parameterised queries through SQLAlchemy.
5. **Least privilege everywhere.** Separate database roles for the pipeline (write) and the API (read). Containers run as
   non-root users with read-only file systems where possible.
6. **Web hardening.** HTTPS only (automatic certificates), strict security headers (Content-Security-Policy, HSTS,
   X-Content-Type-Options, Referrer-Policy), no third-party scripts.
7. **Servers.** SSH keys only (no passwords), firewall allowing only web and SSH, automatic security updates, fail2ban,
   backups that are encrypted, kept on the second server and restored in a test at least monthly. See
   `docs/DEPLOYMENT.md`.
8. **Dependencies.** Automated alerts for vulnerable packages; fixes applied promptly.
9. **Polite fetching.** Our collectors identify themselves honestly, respect robots.txt and rate limits, and only read public
   pages.

## 5. Public product

1. **Accessibility:** WCAG 2.2 AA; colour is never the only signal; plain language (aim for a reading age of about 12).
2. **Fast on cheap phones:** small pages, works on 3G, no heavy frameworks sent to the browser where not needed.
3. **Languages:** English, isiZulu, Afrikaans; translations checked by fluent people before release.
4. **Privacy:** no tracking cookies; privacy-friendly, self-hosted visit counts at most; a POPIA privacy notice.
5. **Honest framing:** method, sources and limits one click away from every rating; "not swim advice" until the specialist
   review; official closures and spill alerts override the model; never present the long-term grade as today's condition.

## 6. How work is done

1. Work happens on branches; `main` only receives reviewed changes.
2. Every change says what and why in its commit message.
3. Before a release: all checks pass, the evaluation is rerun, the accuracy report is updated, and the change log says what
   changed for the public.
