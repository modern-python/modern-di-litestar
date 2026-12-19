import sys
import sysconfig
import typing

import litestar
import pytest
from litestar.testing import TestClient
from modern_di import Container

import modern_di_litestar
from tests.dependencies import Dependencies


@pytest.fixture
async def app() -> litestar.Litestar:
    return litestar.Litestar(debug=True, plugins=[modern_di_litestar.ModernDIPlugin(Container(groups=[Dependencies]))])


@pytest.fixture
def client(app: litestar.Litestar) -> typing.Iterator[TestClient[litestar.Litestar]]:
    with TestClient(app=app, raise_server_exceptions=True) as client:
        yield client


@pytest.fixture(scope="session", autouse=True)
def _check_gil_after_tests() -> typing.Iterator[None]:
    yield
    assert (
        sys.version_info < (3, 13) or not sysconfig.get_config_var("Py_GIL_DISABLED") or not sys._is_gil_enabled()  # noqa: SLF001
    ), "GIL was enabled during the test session"
