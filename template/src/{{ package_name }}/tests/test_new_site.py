import importlib.util
from pathlib import Path
import sys
from types import ModuleType

import pytest

SCRIPT = Path(__file__).parents[3] / "scripts" / "new_site.py"
PACKAGE = "scaffold_pkg"


def load_script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("new_site", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def spiders_dir(tmp_path: Path) -> Path:
    spiders = tmp_path / "src" / PACKAGE / "spiders"
    spiders.mkdir(parents=True)
    (spiders.parent / "__init__.py").write_text("")
    (spiders / "__init__.py").write_text("")
    return spiders


def run(spiders: Path, *args: str) -> int:
    return load_script().main([*args, "--spiders-dir", str(spiders)])


def test_creates_site_files(spiders_dir: Path) -> None:
    assert run(spiders_dir, "demo", "https://example.com/") == 0

    site = spiders_dir / "demo"
    for name in ("__init__.py", "spider.py", "parsers.py", "items.py"):
        assert (site / name).is_file()
    assert (site / "tests" / "test_parsers.py").is_file()
    assert (site / "tests" / "fixtures" / "page.html").is_file()


@pytest.mark.parametrize(
    "name", ["My-Site", "class", "1abc", "Demo", "", "abc\n", "a" * 21]
)
def test_refuses_invalid_names(spiders_dir: Path, name: str) -> None:
    assert run(spiders_dir, name, "https://example.com/") == 1

    assert list(spiders_dir.iterdir()) == [spiders_dir / "__init__.py"]


@pytest.mark.parametrize(
    ("name", "reason"),
    [("class", "reserved word"), ("a" * 21, "at most 20"), ("My-Site", "lowercase")],
)
def test_invalid_name_message_says_why(
    spiders_dir: Path, capsys: pytest.CaptureFixture[str], name: str, reason: str
) -> None:
    assert run(spiders_dir, name, "https://example.com/") == 1

    assert reason in capsys.readouterr().err


def test_refuses_existing_site_and_keeps_files(spiders_dir: Path) -> None:
    site = spiders_dir / "demo"
    site.mkdir()
    (site / "spider.py").write_text("mine")

    assert run(spiders_dir, "demo", "https://example.com/") == 1

    assert (site / "spider.py").read_text() == "mine"
    assert [path.name for path in site.iterdir()] == ["spider.py"]


def test_refuses_a_non_http_url(spiders_dir: Path) -> None:
    assert run(spiders_dir, "demo", "javascript:alert(1)") == 1

    assert not (spiders_dir / "demo").exists()


def test_long_start_url_is_written_with_a_trailing_comma(spiders_dir: Path) -> None:
    url = "https://example.com/" + "segment/" * 12

    assert run(spiders_dir, "demo", url) == 0

    text = (spiders_dir / "demo" / "spider.py").read_text()
    assert f'scrapy.Request(\n            "{url}",\n        )' in text


def test_generated_spider_is_importable_and_named(
    spiders_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert run(spiders_dir, "demo_shop", 'https://example.com/a"b/\U0001f600') == 0
    monkeypatch.syspath_prepend(str(spiders_dir.parents[1]))

    module = importlib.import_module(f"{PACKAGE}.spiders.demo_shop.spider")

    assert module.DemoShopSpider.name == "demo_shop"
    for name in [name for name in sys.modules if name.startswith(PACKAGE)]:
        del sys.modules[name]
