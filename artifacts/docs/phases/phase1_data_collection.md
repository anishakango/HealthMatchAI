# Phase 1: Data collection

This is the first of five phase documents. Each one says what to build, why, how to test it, and when it is
done. They build on the [data guide](../01_data_guide.md), which explains every file and column. This doc
links to the guide instead of repeating it.

How numbers in this doc were made:
- **(CLAUDE.md)** or **(guide)**: copied from `CLAUDE.md` or `01_data_guide.md`, both checked against the raw files.
- **(computed)**: calculated from the local files with Python on 2026-11-23 while writing this doc.
- **UNVERIFIED**: not confirmed. Treat it as a guess.

---

## 1. What this phase is and why it matters

**Data collection** means getting the raw data files onto your computer, and proving they are the right files.

For this project the download is already done. The three original zip files are in `artifacts/data/raw/`,
they are unzipped, and both are committed to git. So this phase is about making the download **repeatable**
and **checkable**:

1. A small program (`download.py`) that could fetch the files again from the official websites.
2. A **checksum** check. A checksum is a short "fingerprint" computed from every byte of a file. If even one
   byte changes, the fingerprint changes. Example: the fingerprint of `h250dta.zip` starts with `d526b99f`.
   If you download it again and the fingerprint still starts with `d526b99f` (and the rest matches), you
   have exactly the same file. We use the **SHA-256** fingerprint, a standard one.
3. A small program (`load.py`) that reads the files into **DataFrames**. A DataFrame is pandas' name for a
   table in memory: rows and columns, like a spreadsheet.
4. A **data contract**: a list of facts about the data (row counts, a median, a percentage) written as tests.
   If someone swaps in a different file by mistake, a test fails and tells you. Example: "HC-251 has exactly
   18,919 rows". If it suddenly has 19,000, something is wrong.

Why it matters: your grader (or you, in three weeks) must be able to get the same numbers. Slide 17, step 1
promises exactly this: "Freeze data: source versions, checksums, data dictionary -> DATA.md + reproducible
loading".

---

## 2. Inputs and outputs

### Inputs (already on disk, do not edit them)

| Path | What it is | Size in bytes (computed) | SHA-256 (computed, matches the plan) |
|---|---|---|---|
| `artifacts/data/raw/h251dta.zip` | MEPS 2023 full-year file | 4,770,908 | `82e321f4b372043154355de3257758a89728873b171ef2d12f5efff01fb7c0b1` |
| `artifacts/data/raw/h250dta.zip` | MEPS 2023 insurance file | 587,288 | `d526b99f7f1611433fa68a231f58516a9e34330f256dcd1e7e6555f034a0f276` |
| `artifacts/data/raw/illinoissbepuf2026.zip` | CMS Illinois 2026 plan files | 711,662 | `59c46abf772009bc4783ae7336f4f27d72d67b13749eb1b9b5b649339491fb5e` |

What is inside each zip (computed with `unzip -l`), already extracted:

| Extracted file | Size in bytes |
|---|---|
| `artifacts/data/raw/meps/h251.dta` | 47,062,321 |
| `artifacts/data/raw/meps/h250.dta` | 6,820,309 |
| `artifacts/data/raw/cms_il_2026/ILBenefits05052026.csv` | 14,317,071 |
| `artifacts/data/raw/cms_il_2026/ILRates05052026.csv` | 6,751,361 |
| `artifacts/data/raw/cms_il_2026/ILPlans05052026.csv` | 1,525,405 |
| `artifacts/data/raw/cms_il_2026/ILBusinessRules05052026.csv` | 21,833 |
| `artifacts/data/raw/cms_il_2026/ILServiceAreas05052026.csv` | 46,743 |
| `artifacts/data/raw/cms_il_2026/ILNetworks05052026.csv` | 1,924 |
| `artifacts/data/reference/il_county_rating_area.csv` | built by hand, 102 counties ([guide 6.9](../01_data_guide.md#69-referenceil_county_rating_areacsv-county-to-rating-area)) |

Source URLs (from the implementation plan):
- `https://meps.ahrq.gov/data_files/pufs/h251/h251dta.zip`
- `https://meps.ahrq.gov/data_files/pufs/h250/h250dta.zip`
- `https://www.cms.gov/files/zip/illinoissbepuf2026.zip`

Note: `research/cms_notes.md` lists a different CMS link (`https://www.cms.gov/files/zip/illinois-sbe-qhp-puf.zip`).
Both links were downloaded on 2026-11-23 and gave the identical file (same sha256 `59c46abf...`), so either works.

### Outputs (you create these)

| Path | What it is |
|---|---|
| `src/healthmatch/download.py` | Fetch, verify and unzip the three sources |
| `src/healthmatch/load.py` | Read the extracted files into DataFrames |
| `tests/test_download.py` | Tests for the checksum logic (no internet needed) |
| `tests/test_load.py` | The data contract tests |
| `artifacts/DATA.md` | One page: sources, URLs, checksums, download date, file list, contract numbers |
| `pyproject.toml` (edit) | Add `requests` to `dependencies` |

Already done, reuse them: `src/healthmatch/paths.py` (every folder) and `src/healthmatch/schema.py` (every
MEPS column name the project uses).

---

## 3. Step-by-step tasks

### Step 0: set up Python

A **virtual environment** ("venv") is a private folder of Python packages for one project, so this project's
package versions do not clash with other projects.

```bash
cd /Users/shreyaskulkarni/Documents/HealthMatchAI
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"      # installs this package plus pytest and ruff
```

`pip install -e .` means "install my own package in editable mode": Python can now `import healthmatch`
from anywhere, and your code edits take effect without reinstalling.

Facts about this machine (computed): Python 3.13.5; pandas 2.3.3, scikit-learn 1.8.0, joblib 1.5.3 and
requests 2.32.5 are installed; xgboost, shap, streamlit, pyarrow and matplotlib are **not** installed yet.
`pyproject.toml` asks for Python 3.12 or newer.

Add each package to `pyproject.toml` in the phase that first needs it (phase 1: `requests`; phase 2:
`pyarrow`; phase 3: `scikit-learn`, `xgboost`; phase 4: `shap`, `matplotlib`, `joblib`; phase 5: `streamlit`).
When everything works, run `pip freeze > requirements.txt` so the exact versions are written down. That is
called **pinning**: the Colab notebook installs the same versions you tested with.

Every module is run the same way: `python -m healthmatch.<module>`, for example `python -m healthmatch.load`.
Before each commit run `ruff check --fix src tests` (ruff is a style checker; `--fix` also sorts imports)
and `pytest`.

### Step 1: `src/healthmatch/download.py`

What it does, in plain words:
1. For each source, if the zip is already in `artifacts/data/raw/` and its fingerprint matches, skip it.
   (This is what happens on your machine, because the zips are committed.)
2. Otherwise download it to a temporary name ending in `.part`, check the fingerprint, and only then rename it.
   If the fingerprint is wrong, delete the file and stop with a clear error. This is called **failing closed**:
   when in doubt, refuse, rather than carry on with a bad file.
3. Unzip MEPS zips into `artifacts/data/raw/meps/` and the CMS zip into `artifacts/data/raw/cms_il_2026/`.

Signatures:

```python
class ChecksumError(Exception): ...
class UnknownSourceError(KeyError): ...

@dataclass(frozen=True)
class Source:
    url: str
    sha256: str
    extract_to: Path

SOURCES: dict[str, Source]                       # keys "h251", "h250", "cms_il_2026"
def sha256_of(path: Path) -> str: ...
def fetch(name: str, dest_dir: Path = RAW) -> Path: ...
def extract(zip_path: Path, dest_dir: Path) -> list[Path]: ...
def main() -> None: ...
```

The code:

```python
"""Download the three source zips, verify their SHA-256, and unzip them.

Run:  python -m healthmatch.download
"""
import hashlib
import logging
import zipfile
from dataclasses import dataclass
from pathlib import Path

import requests

from healthmatch.paths import CMS_DIR, MEPS_DIR, RAW

log = logging.getLogger(__name__)
CHUNK = 1 << 20  # read 1 MB at a time so big files never fill memory


class ChecksumError(Exception):
    """A file's SHA-256 does not match the frozen value."""


class UnknownSourceError(KeyError):
    """The name is not one of the frozen sources."""


@dataclass(frozen=True)
class Source:
    url: str
    sha256: str
    extract_to: Path

    @property
    def filename(self) -> str:
        return self.url.rsplit("/", 1)[-1]


# Frozen on 2026-11-23. Changing a checksum means the data changed: update DATA.md and the contract tests too.
SOURCES: dict[str, Source] = {
    "h251": Source("https://meps.ahrq.gov/data_files/pufs/h251/h251dta.zip",
                   "82e321f4b372043154355de3257758a89728873b171ef2d12f5efff01fb7c0b1", MEPS_DIR),
    "h250": Source("https://meps.ahrq.gov/data_files/pufs/h250/h250dta.zip",
                   "d526b99f7f1611433fa68a231f58516a9e34330f256dcd1e7e6555f034a0f276", MEPS_DIR),
    "cms_il_2026": Source("https://www.cms.gov/files/zip/illinoissbepuf2026.zip",
                          "59c46abf772009bc4783ae7336f4f27d72d67b13749eb1b9b5b649339491fb5e", CMS_DIR),
}


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch(name: str, dest_dir: Path = RAW) -> Path:
    """Return the verified zip for `name`, downloading it only if needed."""
    if name not in SOURCES:
        raise UnknownSourceError(f"unknown source {name!r}; expected one of {sorted(SOURCES)}")
    source = SOURCES[name]
    target = dest_dir / source.filename
    if target.exists() and sha256_of(target) == source.sha256:
        log.info("%s already present and verified", target.name)
        return target

    dest_dir.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    log.info("downloading %s", source.url)
    with requests.get(source.url, stream=True, timeout=60) as response:
        response.raise_for_status()
        with part.open("wb") as f:
            for chunk in response.iter_content(CHUNK):
                f.write(chunk)

    actual = sha256_of(part)
    if actual != source.sha256:
        part.unlink()  # never leave a bad file behind
        raise ChecksumError(f"{source.filename}: expected {source.sha256}, got {actual}")
    part.replace(target)
    return target


def extract(zip_path: Path, dest_dir: Path) -> list[Path]:
    """Unzip a verified archive and return the extracted file paths."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        archive.extractall(dest_dir)
        return [dest_dir / member for member in archive.namelist()]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    for name, source in SOURCES.items():
        for path in extract(fetch(name), source.extract_to):
            log.info("extracted %s", path.name)


if __name__ == "__main__":
    main()
```

Why we only unzip after the checksum passes: we only ever open a file we have proven is the official one.

### Step 2: `src/healthmatch/load.py`

What it does: one function per data source that returns a DataFrame. Every later phase calls these instead
of reading files itself, so a path or a read option is set in exactly one place.

Two read options matter:
- MEPS `.dta` files (Stata format): `convert_categoricals=False`. Without it, pandas turns codes like `1` into
  text like `"1 YES"`, and the missing codes like `-8` into text too. We want the numbers.
- CMS CSV files: `dtype=str`. Read every cell as text first. Otherwise pandas guesses types and can damage
  values: an ID like `0-14` (an age band) or a county code could be changed. Phase 2 converts the few columns
  we need into numbers on purpose.

Signatures:

```python
CMS_FILES: dict[str, str]   # key -> file name, keys: plans, rates, service_areas, benefits, networks, business_rules
def load_hc251(columns: list[str] | None = None, meps_dir: Path = MEPS_DIR) -> pd.DataFrame: ...
def load_hc250(columns: list[str] | None = None, meps_dir: Path = MEPS_DIR) -> pd.DataFrame: ...
def load_cms(names: tuple[str, ...] = tuple(CMS_FILES), cms_dir: Path = CMS_DIR) -> dict[str, pd.DataFrame]: ...
def load_counties(reference_dir: Path = REFERENCE) -> pd.DataFrame: ...
```

The code:

```python
"""Read the extracted raw files into DataFrames. Paths come only from healthmatch.paths."""
import logging
from pathlib import Path

import pandas as pd

from healthmatch.paths import CMS_DIR, MEPS_DIR, REFERENCE

log = logging.getLogger(__name__)

CMS_FILES: dict[str, str] = {
    "plans": "ILPlans05052026.csv",
    "rates": "ILRates05052026.csv",
    "service_areas": "ILServiceAreas05052026.csv",
    "benefits": "ILBenefits05052026.csv",
    "networks": "ILNetworks05052026.csv",
    "business_rules": "ILBusinessRules05052026.csv",
}


def _require(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(f"{path} is missing. Run: python -m healthmatch.download")
    return path


def _read_meps(stem: str, columns: list[str] | None, meps_dir: Path) -> pd.DataFrame:
    df = pd.read_stata(_require(meps_dir / f"{stem}.dta"), convert_categoricals=False, columns=columns)
    log.info("%s: %d rows x %d columns", stem, *df.shape)
    return df


def load_hc251(columns: list[str] | None = None, meps_dir: Path = MEPS_DIR) -> pd.DataFrame:
    """MEPS 2023 full-year file: one row per person. Pass `columns` to read only what you need (faster)."""
    return _read_meps("h251", columns, meps_dir)


def load_hc250(columns: list[str] | None = None, meps_dir: Path = MEPS_DIR) -> pd.DataFrame:
    """MEPS 2023 person-round-plan insurance file: several rows per person."""
    return _read_meps("h250", columns, meps_dir)


def load_cms(names: tuple[str, ...] = tuple(CMS_FILES), cms_dir: Path = CMS_DIR) -> dict[str, pd.DataFrame]:
    """CMS Illinois 2026 files, every cell as text."""
    unknown = set(names) - set(CMS_FILES)
    if unknown:
        raise KeyError(f"unknown CMS file keys: {sorted(unknown)}")
    return {name: pd.read_csv(_require(cms_dir / CMS_FILES[name]), dtype=str) for name in names}


def load_counties(reference_dir: Path = REFERENCE) -> pd.DataFrame:
    """Illinois county FIPS -> rating area (hand-built from the CMS il-gra page)."""
    return pd.read_csv(_require(reference_dir / "il_county_rating_area.csv"),
                       dtype={"county_fips": str, "county_name": str, "rating_area": int})


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    load_hc251(columns=["DUPERSID"])
    load_hc250(columns=["DUPERSID"])
    for key, frame in load_cms().items():
        log.info("%s: %d rows x %d columns", key, *frame.shape)
```

Tip: `load_hc251()` with no `columns` reads all 1,374 columns (47 MB file). Most of the project only needs
about 30 columns, so pass `columns=[...]` built from `healthmatch.schema`.

### Step 3: write `artifacts/DATA.md`

A one-page record, written by hand. It is the "DATA.md" promised on slide 17. Include:
- the three source URLs and their SHA-256 values (the table in section 2 above),
- the download date (2026-11-23) and release dates (MEPS HC-251 released August 2025; CMS files dated
  May 5, 2026, see the guide),
- the extracted file list with sizes,
- the folder layout (`raw/` committed, `processed/` regenerated and gitignored, `reference/` hand-built),
- the data contract numbers from section 4 below,
- the source page of the county table: `https://www.cms.gov/cciio/programs-and-initiatives/health-insurance-market-reforms/il-gra`.

Do not copy column explanations here. Link to `docs/01_data_guide.md` and `docs/data_dictionary/`.

---

## 4. Tests that prove each step works

Tests live in `tests/`. Run them with `pytest -v`. Tests that need the real files carry the marker
`@pytest.mark.data` (already declared in `pyproject.toml`), so `pytest -m "not data"` runs only the quick
ones.

### `tests/test_download.py` (no internet needed)

A **fake** (or "monkeypatch") replaces a real function during a test. Here we replace `requests.get` so the
test never touches the internet.

```python
import hashlib

import pytest

from healthmatch import download
from healthmatch.download import SOURCES, ChecksumError, Source, UnknownSourceError, fetch, sha256_of


class FakeResponse:
    def __init__(self, body: bytes) -> None:
        self.body = body

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *exc: object) -> None:
        return None

    def raise_for_status(self) -> None:
        return None

    def iter_content(self, size: int):
        yield self.body


def test_fetch_rejects_bad_checksum(tmp_path, monkeypatch):
    monkeypatch.setattr(download.requests, "get", lambda *a, **k: FakeResponse(b"not the file"))
    with pytest.raises(ChecksumError):
        fetch("h250", tmp_path)
    assert list(tmp_path.iterdir()) == []          # no .part and no zip left behind


def test_fetch_skips_valid_existing_file(tmp_path, monkeypatch):
    body = b"pretend zip"
    fake = Source("https://example.org/x.zip", hashlib.sha256(body).hexdigest(), tmp_path)
    monkeypatch.setitem(SOURCES, "fake", fake)
    (tmp_path / "x.zip").write_bytes(body)
    monkeypatch.setattr(download.requests, "get", lambda *a, **k: pytest.fail("must not download"))
    assert fetch("fake", tmp_path) == tmp_path / "x.zip"


def test_unknown_source_raises():
    with pytest.raises(UnknownSourceError):
        fetch("h999")


@pytest.mark.data
def test_committed_zips_match_frozen_checksums():
    from healthmatch.paths import RAW
    for source in SOURCES.values():
        assert sha256_of(RAW / source.filename) == source.sha256
```

### `tests/test_load.py` (the data contract, all `@pytest.mark.data`)

Every number below is from `CLAUDE.md` "Settled facts" or the data guide, both checked on the raw files.

```python
import pytest

from healthmatch.load import load_cms, load_counties, load_hc250, load_hc251
from healthmatch.schema import TARGET

pytestmark = pytest.mark.data


def test_meps_shapes_and_link():
    a, b = load_hc251(), load_hc250(columns=["DUPERSID"])
    assert a.shape == (18919, 1374)
    assert len(b) == 35064
    assert a.DUPERSID.isin(b.DUPERSID).sum() == 10935


def test_target_contract():
    t = load_hc251(columns=[TARGET])[TARGET]
    assert t.median() == 1816
    assert round(t.mean()) == 8422
    assert round((t == 0).mean() * 100, 1) == 14.0
    assert round(t.quantile(0.9), 2) == 20883.40
    assert (t >= 20883).sum() == 1893
    assert t.min() == 0                               # no missing codes in the target


def test_known_odd_rows():
    a = load_hc251(columns=["AGE23X", "REGION23", "PERWT23F"])
    assert (a.AGE23X == -1).sum() == 148
    assert ((a.AGE23X == -1) == (a.REGION23 == -1)).all()   # the same 148 rows
    assert (a.PERWT23F == 0).sum() == 456


def test_no_minus_nine_anywhere():
    a = load_hc251()
    numeric = a.select_dtypes("number")
    assert (numeric == -9).sum().sum() == 0           # -9 is not a 2023 missing code


def test_cms_contract():
    c = load_cms()
    assert len(c["plans"]) == 1151
    assert (c["plans"]["DENTAL ONLY PLAN"] == "Yes").sum() == 36
    assert len(c["rates"]) == 49368
    assert len(c["service_areas"]) == 367
    assert len(c["benefits"]) == 77121
    assert len(c["networks"]) == 22
    assert len(c["business_rules"]) == 198


def test_county_reference():
    counties = load_counties()
    assert len(counties) == 102 and counties.county_fips.is_unique
    assert set(counties.rating_area) == set(range(1, 14))
    lookup = counties.set_index("county_fips").rating_area
    assert lookup["17031"] == 1 and lookup["17019"] == 9      # Cook, Champaign
```

If a contract test fails, **do not change the number in the test**. Find out why the data differs first
(wrong file, wrong read option). The numbers were checked against the official files.

---

## 5. Milestones

- [x] **M1.1 Environment.** Done when `pip install -e ".[dev]"` works in `.venv` and `pytest tests/test_schema.py` passes.
- [x] **M1.2 Download.** Done when `pytest tests/test_download.py -m "not data"` passes and
      `python -m healthmatch.download` logs "already present and verified" three times (no download happens).
- [x] **M1.3 Load.** Done when `python -m healthmatch.load` logs the 8 shapes listed in the guide's
      [file table](../01_data_guide.md#6-every-data-file-we-have).
- [x] **M1.4 Contract.** Done when `pytest -m data tests/test_load.py tests/test_download.py` passes, all green.
- [x] **M1.5 DATA.md.** Done when `artifacts/DATA.md` exists with URLs, checksums, dates, file list and contract numbers.
- [x] **M1.6 Commit.** Done when the code, tests and DATA.md are committed (the raw data is already in git).

---

## 6. Common mistakes to avoid

- **Editing anything in `artifacts/data/raw/`.** Raw files are read-only evidence. All changes happen in code
  and land in `artifacts/data/processed/`.
- **Typing a path by hand** like `"artifacts/data/raw/meps/h251.dta"`. Import `MEPS_DIR` from
  `healthmatch.paths`. Then the code works from any folder and in Colab.
- **Forgetting `convert_categoricals=False`.** You get text labels instead of codes and the missing codes vanish
  into text.
- **Reading CMS files without `dtype=str`.** Money cells look like `"$10,600 "` (with a trailing space) and
  percents like `"40.00%"`; let phase 2 parse them on purpose.
- **"Fixing" a failing contract test by editing the number.** The test is the alarm; the data is the fire.
- **Using `print`.** Use `logging` so messages have a level (INFO, WARNING) and can be turned off in tests.
- **Catching every error with a bare `except:`.** Catch the specific error you expect (`ChecksumError`,
  `FileNotFoundError`) and let surprises crash loudly.

---

## 7. What this phase feeds

| Feeds | How |
|---|---|
| Slide 17, step 1 ("Freeze data") | `download.py`, checksums, `DATA.md`, `load.py` are exactly that deliverable |
| Slide 10 (datasets) | The contract tests confirm the slide's counts: 18,919 x 1,374; 35,064 x 56; 285 standard plans (phase 2) |
| Slide 19 (learning goals, "reproducible Colab notebook") | The notebook in phase 4 calls `download.main()` first |
| RQ1 and RQ2 | Indirectly: every later number starts from these loaders |
| PR2.2 topic 3 ("methods ... and what your process was") | One sentence: "We froze three public files by SHA-256 and checked about 20 facts about them as tests." |
| PR2.2 topic 2 ("differences from the proposal") | Only addition here: the hand-built county-to-rating-area table (the CMS files do not include it) |

Next: [Phase 2: Cleaning](phase2_cleaning.md).
