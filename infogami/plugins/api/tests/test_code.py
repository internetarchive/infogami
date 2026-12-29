from unittest.mock import Mock

import pytest
import web

from infogami.plugins.api import code


@pytest.fixture
def call_api(monkeypatch):
    """Returns a function that sends a request to /api/<name> with a mocked infobase connection."""
    conn = Mock()
    conn.request.return_value = '{}'
    monkeypatch.setattr(code.infobase_request, 'create_connection', lambda self: conn)

    def call(method, name, can_write=False):
        monkeypatch.setattr(code, 'can_write', lambda: can_write)
        web.ctx.clear()
        web.ctx.update(
            method=method,
            path=f'/api/{name}',
            status='200 OK',
            headers=[],
            site=Mock(),
            env={
                'REQUEST_METHOD': method,
                'QUERY_STRING': 'query=[]',
                'wsgi.input': None,
            },
            data=b'[]',
        )
        try:
            code.api().delegate(name)
        except web.HTTPError:
            pass  # web.HTTPError sets web.ctx.status; the api page also raises it for 200s
        return web.ctx.status

    call.conn = conn
    yield call
    web.ctx.clear()


@pytest.mark.parametrize('name', ['write', 'save_many'])
@pytest.mark.parametrize('can_write', [True, False])
def test_write_endpoints_reject_get(call_api, name, can_write):
    assert call_api('GET', name, can_write=can_write) == '405 Method Not Allowed'
    call_api.conn.request.assert_not_called()


@pytest.mark.parametrize('name', ['write', 'save_many'])
def test_write_endpoints_check_permission_on_post(call_api, name):
    assert call_api('POST', name, can_write=False) == '403 Forbidden'
    call_api.conn.request.assert_not_called()

    assert call_api('POST', name, can_write=True) == '200 OK'
    call_api.conn.request.assert_called_once()


@pytest.mark.parametrize('name', ['get', 'things', 'versions', 'get_many'])
def test_read_endpoints_allow_get(call_api, name):
    assert call_api('GET', name) == '200 OK'
    call_api.conn.request.assert_called_once()
