import pytest

from infogami.infobase import common, dbstore


@pytest.fixture
def recentchanges_calls(monkeypatch):
    calls = []

    class FakeRecentChanges:
        def __init__(self, db):
            pass

        def recentchanges(self, **kw):
            calls.append(kw)
            return []

    monkeypatch.setattr(dbstore, "RecentChanges", FakeRecentChanges)
    return calls


def make_store():
    store = dbstore.DBSiteStore.__new__(dbstore.DBSiteStore)
    store.db = None
    return store


def test_recentchanges_takes_query_string_limit_and_offset(recentchanges_calls):
    make_store().recentchanges({"limit": "5", "offset": "10", "bot": "false"})
    assert recentchanges_calls == [{"limit": 5, "offset": 10, "bot": "false"}]


def test_recentchanges_defaults_missing_limit_and_offset(recentchanges_calls):
    make_store().recentchanges({"limit": None})
    assert recentchanges_calls == [{"limit": 1000, "offset": 0}]


@pytest.mark.parametrize("query", [{"offset": "x"}, {"limit": "1; select 1"}])
def test_recentchanges_rejects_non_integer_limit_and_offset(recentchanges_calls, query):
    with pytest.raises(common.BadData):
        make_store().recentchanges(query)
    assert recentchanges_calls == []
