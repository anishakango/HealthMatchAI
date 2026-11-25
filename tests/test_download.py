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
