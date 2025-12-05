"""Miscellaneous regression tests"""
import pytest

from httpie.compat import is_windows
from .utils.matching import assert_output_matches, Expect
from .utils import HTTP_OK, MockEnvironment, http


def test_Host_header_overwrite(httpbin):
    """
    https://github.com/httpie/cli/issues/235

    """
    host = 'pie.dev'
    url = httpbin + '/get'
    r = http('--print=hH', url, f'host:{host}')
    assert HTTP_OK in r
    assert r.lower().count('host:') == 1
    assert f'host: {host}' in r


@pytest.mark.skipif(is_windows, reason='Unix-only')
def test_output_devnull(httpbin):
    """
    https://github.com/httpie/cli/issues/252

    """
    http('--output=/dev/null', httpbin + '/get')


def test_verbose_redirected_stdout_separator(httpbin):
    """

    <https://github.com/httpie/cli/issues/1006>
    """
    r = http(
        '-v',
        httpbin + '/post',
        'a=b',
        env=MockEnvironment(stdout_isatty=False),
    )
    assert '}HTTP/' not in r
    assert_output_matches(r, [
        Expect.REQUEST_HEADERS,
        Expect.BODY,
        Expect.SEPARATOR,
        Expect.RESPONSE_HEADERS,
        Expect.BODY,
    ])

def test_field_value_with_spaces(httpbin):
    r = http('--offline', 'POST', httpbin.url + '/post', 'name=Foo Bar')
    assert '"name": "Foo Bar"' in str(r)

def test_empty_field_value(httpbin):
    """
    Regression test: Ensure empty string values are preserved correctly.
    """
    r = http('--offline', 'POST', httpbin.url + '/post', 'empty=')
    assert '"empty": ""' in str(r)


def test_field_value_with_multiple_spaces(httpbin):
    """
    Regression test: Ensure multiple spaces inside values are preserved.
    """
    r = http('--offline', 'POST', httpbin.url + '/post', 'spaced=hello   world')
    assert '"spaced": "hello   world"' in str(r)
