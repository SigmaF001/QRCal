from datetime import datetime, timedelta, timezone

import pytest

from app.db import Repository

T0 = datetime(2026, 12, 13, 13, 15, tzinfo=timezone.utc)
HOUR = timedelta(hours=1)


@pytest.fixture
def repo(tmp_path):
    return Repository(tmp_path / "q.db")


def test_insert_then_get_unsaved(repo, sample):
    rec = repo.get(repo.insert(sample, "a.jpg"))
    assert rec.saved is False
    assert rec.food_name_th == "ข้าวกะเพราไก่ไข่ดาว"
    assert rec.image_url == f"/api/images/{rec.id}"
    assert rec.calories_kcal == 620 and rec.portion_grams == 400


def test_created_at_roundtrips_as_utc(repo, sample):
    rec = repo.get(repo.insert(sample, "a.jpg", now=T0))
    assert rec.created_at == T0


def test_list_saved_only_newest_first(repo, sample):
    a = repo.insert(sample, "a.jpg", now=T0)
    b = repo.insert(sample, "b.jpg", now=T0 + HOUR)
    repo.insert(sample, "c.jpg")
    repo.mark_saved(a)
    repo.mark_saved(b)
    assert [r.id for r in repo.list_saved()] == [b, a]
    assert [r.id for r in repo.list_saved(limit=1)] == [b]


def test_mark_saved_idempotent(repo, sample):
    i = repo.insert(sample, "a.jpg")
    repo.mark_saved(i)
    assert repo.mark_saved(i).saved is True
    assert repo.mark_saved(9999) is None


def test_delete_returns_filename_then_none(repo, sample):
    i = repo.insert(sample, "a.jpg")
    assert repo.image_filename(i) == "a.jpg"
    assert repo.delete(i) == "a.jpg"
    assert repo.delete(i) is None
    assert repo.get(i) is None and repo.image_filename(i) is None


def test_purge_unsaved_keeps_saved(repo, sample):
    old = repo.insert(sample, "old.jpg", now=T0)
    kept = repo.insert(sample, "kept.jpg", now=T0)
    fresh = repo.insert(sample, "fresh.jpg", now=T0 + 2 * HOUR)
    repo.mark_saved(kept)
    assert repo.purge_unsaved(T0 + HOUR) == ["old.jpg"]
    assert repo.get(kept) is not None and repo.get(fresh) is not None and repo.get(old) is None
