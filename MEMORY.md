# Project memory

Things learned while working on HealthMatch AI: scope corrections and working preferences.
Newest first. Add an entry whenever the user corrects course or confirms an approach.
`CLAUDE.md` holds the settled facts and decisions; this file holds the why and the history.

## 2026-11-25

### User wants feature work considered (O13)
User: no features were built; wants a correlation plot, combined features ("specific arithmetics") and asked why no
finance inputs. Recorded as SUMMARY O13. Any new feature set is judged by CV on training rows only, because the test
set was already used once; report it as an extra experiment.

### Phase 4: judge the spending model by plan-choice regret, not R2
User saw R2 0.014 and asked what to do; agreed ("go ahead, add those to phase 4") to: judge task 1 by RQ2 regret,
compare log / plain-dollar / Tweedie targets, add expected-cost ranking, report capped R2. The ranking variant is
chosen on training out-of-fold regret only; `expected` won and is "HealthMatch" (SUMMARY E13 to E16). Why: plan
choice depends on the spread of possible costs, not one predicted number. Do not re-pick the variant from test
results.

### User questions answered, no change
Stratified split: not needed, class shares already match (SUMMARY M14). MEPS 2024 / 2025: 2025 does not exist yet;
2024 (HC-256) is an optional out-of-time test after phase 4 (O12), not a reason to redo phases 1 to 3.

### The hidden .pth flag comes back without a reinstall
macOS re-hid the editable `.pth` file between two commands. Run modules with `PYTHONPATH=src` as a fallback.

### Decisions go in SUMMARY.md, steps go in STEPS.md
User: "All the decisions that you are talking should go into a SUMMARY.md file and all Steps for all phases in
STEPS.md." Why: one place to see every decision and every step, instead of hunting through phase docs and chat.
How to apply: whenever a decision is made, changed or proposed, add or edit its row in `SUMMARY.md` and a dated
line in its decision log. When a step finishes, tick it in `STEPS.md` with the date. Same commit as the work.

### Unknown ages are left unknown
User: "begin with leaving those ages unknown." The 148 people with `AGE23X == -1` stay in the person table with
age and region NaN; no age is guessed (SUMMARY C5). Whether phase 3 leaves them out of modeling is open (O1).

### Float cutoffs bit twice: now exact
After the pandas fix, numpy gave $4,372.999999999996 for the training 2/3 point (exactly $4,373). Cutoffs are
now computed with fractions (`targets.exact_quantile`). Lesson: for thresholds that people are sorted by, compute
exactly; do not trust float quantiles near whole-dollar values.

### Phase 3 finding to carry into phase 4
All regression winners use the log target, which under-predicts big spenders. Check its effect on RQ2 (O11, resolved in phase 4 by E13 to E15).

### O1 and O4 decided: defaults
User chose the defaults: the 148 unknown-age people are left out of modeling (18,771 rows), and models train on
all ages 0 to 85. Recorded as SUMMARY M9 and M10.

### Tier cutoff count corrected by one person
The 'settled' tier counts 6,310 / 6,302 / 6,307 came from a pandas 2.3.3 rounding error (2/3 point computed as
$4,406.999999999978; exact value $4,407). The new venv has pandas 3.1.1, which exposed it when the contract test
failed. Now computed with numpy: 6,310 / 6,303 / 6,306. Lesson: a cutoff that lands exactly on a data value is
sensitive to float rounding; compute it with one library everywhere and test the exact value.

### Report in as much detail as possible
User asked for detailed reports after each piece of work: what was built, every number checked, what passed or
failed, and what is still open.

## 2026-11-23

### The classification tasks are changes from the proposal
The proposal had only regression (RQ1) and plan ranking (RQ2). The three classification tasks are additions, so the
PR2.2 report must list them under topic 2 ("differences from your project proposal in terms of data and methods"),
each with its reason. Keep a running list of every change from the proposal for that section.

### MEPS missing codes corrected by official docs
Earlier assumption `-1 -7 -8 -9 -15` was wrong. AHRQ 2023 codes are `-1 -2 -7 -8 -10 -15`; -9 never appears
(verified: 0 cells), -2 is in 41 columns, -10 in 15. Some income columns are truly negative, so "negative = missing"
is wrong. Lesson: check conventions against the official docs, not memory.

### The assignment needs ALL task types, not only regression
The user corrected me when I framed the project as regression only. Every doc, phase and code module covers:
1. Regression: `TOTEXP23` (2023 total spending, dollars). RQ1.
2. Binary classification: any spending (`TOTEXP23 > 0`); 14% of people spend $0.
3. Multiclass classification: care-need tier low / moderate / high (slide 5: "place each patient on this spectrum").
4. Binary classification: very high spender, top 10% (`TOTEXP23 >= 20,883`).
5. Ranking / decision: rank 2026 Illinois plans by `12 x premium + out-of-pocket`, scored by regret. RQ2.

### The slide deck is the primary spec
`artifacts/docs/HealthMatch AI — Project Proposal (1).pptx` (20 slides + speaker notes) first, `proposal.pdf`
second. Final deliverable: the PR2.2 report (500 to 1,000 words, PDF, 7 required topics).

### Docs must be beginner-friendly
The first implementation plan was rejected as "assumes I know everything". The user is new to data science and
explores the data alongside Claude. Every doc explains each term in plain words with a concrete example.
Planned docs: `01_data_guide.md` (goal, all 5 tasks with targets and inputs, every file and column), an EDA doc,
and 5 phase docs (data collection, cleaning, preprocessing + model selection, training + validation, UI).

### Explanations come from official sources
The user asked for web research (AHRQ MEPS documentation, CMS Public Use File dictionaries) so column
explanations are accurate, not guessed. Anything not confirmed from an official source is marked UNVERIFIED.

### Do the obvious next step without asking
"Unzip the files. Why am I spoon-feeding everything?" Do routine follow-through (unzip, create the folders a plan
names, commit + push) without waiting. Ask only when blocked or before irreversible / outward-facing actions.

### Python best practices
`src/` package layout, `pyproject.toml`, type hints, small single-purpose modules, specific exceptions,
`logging`, tests in `tests/`. All paths from `healthmatch.paths`, MEPS columns from `healthmatch.schema`.

### Data lives in artifacts/
Docs in `artifacts/docs/`, data in `artifacts/data/` (raw zips + extracted files committed; they are small:
6 MB zipped, 77 MB extracted). Google Cloud storage is not needed.

## Open decisions (from the phase docs; defaults apply until the user decides)

| # | Decision | Default in the phase docs |
|---|---|---|
| 1 | 148 rows with unknown age (`AGE23X = -1`) | Drop from modeling (18,771 rows; split 14,997 / 3,774) |
| 2 | 9 plans have a separate drug deductible ($500 to $8,100) | Ignored by the cost formula |
| 3 | Primary metric for tasks 2 / 3 / 4 | ROC AUC / macro F1 / F1 |
| 4 | Train on all ages or 18 to 64 only | All ages |
| 5 | 2023 to 2026 inflation factor | 1.10 assumed (UNVERIFIED); could use a published medical price index |
| 6 | Dental + vision inside `TOTEXP23` | State as a limitation only |
| 7 | `plan_features` strategy rule | Lowest 12 x premium + deductible |
| 8 | Colab Python version | UNVERIFIED; private repo needs a read-only token in Colab Secrets |

## 2026-11-28: pooled run (user plan)

- User set the order: out-of-time test of 2023 models on 2024 first, then pool, correlations, a few features
  ("only those which make sense"), preprocessing, more models, new hold-out test, store runs apart, report.
  Why: check patterns hold across years before pooling. Applied: `oot_2024.py`, `reports/results.md`.
- Runs are never overwritten: the 2023-only run lives in `reports/2023_only/` and `artifacts/models/2023_only/`.
- `tests/test_select.py` takes about 7 minutes (21 grid searches on toy data); the pre-push hook is slower now.
