from datetime import datetime
from pathlib import Path
import re

import pytest

from uniqlo_test.config import Settings
from uniqlo_test.driver import create_driver


@pytest.fixture(scope="session")
def settings():
    return Settings.from_env()


@pytest.fixture
def driver(request, settings):
    app_driver = create_driver(settings)
    yield app_driver
    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        folder = Path("artifacts")
        folder.mkdir(exist_ok=True)
        name = re.sub(r"[^A-Za-z0-9_.-]+", "_", request.node.nodeid)
        prefix = folder / f"{datetime.now():%Y%m%d_%H%M%S}_{name}"
        try:
            app_driver.save_screenshot(str(prefix.with_suffix(".png")))
            prefix.with_suffix(".xml").write_text(app_driver.page_source, encoding="utf-8")
            print(f"\nFailure screenshot and UI: {folder.resolve()}")
        except Exception as exc:
            print(f"\nCould not save failure artifacts: {exc}")
    app_driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    result = yield
    setattr(item, f"rep_{call.when}", result.get_result())
