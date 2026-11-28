"""Download the four source zips, verify their SHA-256, and unzip them.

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
    # Added 2026-11-28 (downloaded 2026-11-25): MEPS 2024 full-year file, pooled with 2023 (SUMMARY D8).
    "h256": Source("https://meps.ahrq.gov/data_files/pufs/h256/h256dta.zip",
                   "81a14caebc57fe3eb71b0e47bea7c113091d756e09c4c1b95c74e309da78aca5", MEPS_DIR),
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
