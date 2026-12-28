import pytest
import web

from infogami.core import db
from infogami.infobase import client


class MockSite:
    def __init__(self, types):
        self.types = types

    def get(self, key, revision=None):
        if key in self.types:
            return client.Thing(self, key, {'key': key, 'type': self.types[key]})


@pytest.fixture
def get_i18n_key(monkeypatch):
    """Returns the key of the page get_i18n_page picks, given the type of each page."""

    def get_key(types, lang, key='/about/lib'):
        site = MockSite({k: client.Thing(None, t, {}) for k, t in types.items()})
        monkeypatch.setattr(web, 'ctx', web.storage(site=site, lang=lang))
        i18n_page = db.get_i18n_page(web.storage(key=key))
        return i18n_page and i18n_page.key

    return get_key


@pytest.mark.parametrize(
    ('lang', 'expected'),
    [
        ('fr', '/about/lib.fr'),  # translated
        ('de', '/about/lib.en'),  # deleted
        ('es', '/about/lib.en'),  # never created
        (None, '/about/lib.en'),
    ],
)
def test_get_i18n_page(get_i18n_key, lang, expected):
    types = {
        '/about/lib.en': '/type/page',
        '/about/lib.fr': '/type/page',
        '/about/lib.de': '/type/delete',
    }
    assert get_i18n_key(types, lang) == expected


def test_get_i18n_page_with_only_deleted_translations(get_i18n_key):
    types = {'/about/lib.en': '/type/delete', '/about/lib.de': '/type/delete'}
    assert get_i18n_key(types, 'de') is None


def test_get_i18n_page_uses_index_for_the_home_page(get_i18n_key):
    assert get_i18n_key({'/index.en': '/type/page'}, 'en', key='/') == '/index.en'
