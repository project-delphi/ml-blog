"""Tests for scripts/check_posts.py."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_posts as cp  # noqa: E402


def test_executes_code_ignores_eval_false_and_diagrams():
    assert cp.executes_code("```{python}\nprint(1)\n```\n")
    assert not cp.executes_code("```{python}\n#| eval: false\nprint(1)\n```\n")
    assert not cp.executes_code("```{mermaid}\nflowchart LR\n```\n")
    assert cp.executes_code("```{r}\nx <- 1\n```\n")


def test_check_freeze_reports_drift(tmp_path, monkeypatch):
    monkeypatch.setattr(cp, "FREEZE", tmp_path / "_freeze")
    src = tmp_path / "index.qmd"
    src.write_text("---\ntitle: t\n---\nhello\n")
    rec = tmp_path / "_freeze" / "slug" / "index" / "execute-results" / "html.json"
    rec.parent.mkdir(parents=True)
    rec.write_text(json.dumps({"hash": hashlib.md5(src.read_bytes()).hexdigest()}))
    assert cp.check_freeze("slug", src, executes=True) == []
    src.write_text("---\ntitle: t\n---\nhello, edited\n")
    problems = cp.check_freeze("slug", src, executes=True)
    assert len(problems) == 1 and "freeze-realign" in problems[0]


def test_check_freeze_missing_record_is_clean_unless_legacy(tmp_path, monkeypatch):
    monkeypatch.setattr(cp, "FREEZE", tmp_path / "_freeze")
    src = tmp_path / "index.qmd"
    src.write_text("x")
    assert cp.check_freeze("not-legacy", src, executes=False) == []
    assert cp.check_freeze("data-types", src, executes=True)


def test_categories_parses_inline_and_block_lists():
    inline = '---\ntitle: t\ncategories: [Machine Learning, "Statistics"]\n---\n'
    block = "---\ntitle: t\ncategories:\n  - Python\n  - 'NLP'\ntags: [a]\n---\n"
    assert cp.categories(inline) == ["Machine Learning", "Statistics"]
    assert cp.categories(block) == ["Python", "NLP"]
    assert cp.categories("---\ntitle: t\n---\n") == []


def test_check_categories_flags_unknown_and_missing():
    canon = {"Machine Learning", "Python"}
    assert cp.check_categories(["Machine Learning"], canon) == []
    assert cp.check_categories([], canon) == ["has no categories."]
    problems = cp.check_categories(["machine learning", "Docker"], canon)
    assert any("`machine learning`" in p and "Machine Learning" in p for p in problems)
    assert any("`Docker`" in p for p in problems)


def test_one_category_has_one_spelling():
    canon = {"LLM", "Machine Learning", "Statistics", "World Models"}
    for stray, name in {
        "LLMs": "LLM",
        "machine-learning": "Machine Learning",
        "world model": "World Models",
    }.items():
        # The post is told which name to use, and the list may not take both.
        assert f"use `{name}`" in cp.check_categories([stray], canon)[0]
        problems = cp.check_vocabulary(canon | {stray})
        assert len(problems) == 1
        assert f"`{name}`" in problems[0] and f"`{stray}`" in problems[0]
    assert cp.check_vocabulary(canon) == []
    # Other punctuation is part of the name.
    assert cp.check_vocabulary({"C", "C++", "C#"}) == []


def test_a_listed_series_counts_for_the_parts_its_page_links_to(tmp_path, monkeypatch):
    listings = tmp_path / "docs" / "listings.json"
    page = tmp_path / "docs" / "series" / "games" / "index.html"
    parts = tmp_path / "series" / "games" / "parts.yml"
    for path in (page, parts):
        path.parent.mkdir(parents=True)
    listings.write_text(
        json.dumps([{"items": ["/posts/other/index.html", "/series/games/index.html"]}])
    )
    parts.write_text(
        "- part: 1\n  slug: games-one\n  title: a\n"
        "- part: 2\n  slug: games-two\n  title: b\n"
    )
    (parts.parent / "more-posts.yml").write_text("- slug: games-extra\n  title: d\n")
    page.write_text(
        '<a href="../../posts/games-one/">a</a> <a href="../../posts/elsewhere/">c</a>'
        '<a href="../../posts/games-extra/">d</a>'
    )
    monkeypatch.setattr(cp, "LISTINGS", listings)
    monkeypatch.setattr(cp, "SERIES", tmp_path / "series")
    monkeypatch.setattr(cp, "DOCS_SERIES", tmp_path / "docs" / "series")
    # games-two is in parts.yml but not on the built page; `elsewhere` is on the
    # page but no part of the series. Neither counts.
    assert cp.listed_slugs() == {"other", "games-one", "games-extra"}
    assert set(cp.check_listed(["other", "games-one", "games-two"])) == {
        "posts/games-two/"
    }


def _fixture_repo(tmp_path, category):
    """One post, one stubbed kernel, one listing entry: enough for main()."""
    post = tmp_path / "posts" / "slug"
    post.mkdir(parents=True)
    (post / "index.qmd").write_text(
        f'---\ntitle: t\ndate: "2026-01-01"\ncategories: [{category}]\n---\nprose\n'
    )
    canon = tmp_path / "categories.txt"
    canon.write_text("Machine Learning\n")
    listings = tmp_path / "listings.json"
    listings.write_text(json.dumps([{"items": ["/posts/slug/index.html"]}]))
    return post, canon, listings


def test_categories_check_runs_by_default_and_no_categories_skips_it(
    tmp_path, monkeypatch
):
    _, canon, listings = _fixture_repo(tmp_path, "Statistics")
    monkeypatch.setattr(cp, "POSTS", tmp_path / "posts")
    monkeypatch.setattr(cp, "SERIES", tmp_path / "series")
    monkeypatch.setattr(cp, "FREEZE", tmp_path / "_freeze")
    monkeypatch.setattr(cp, "CATEGORIES", canon)
    monkeypatch.setattr(cp, "LISTINGS", listings)
    monkeypatch.setattr(cp, "MAKEFILE", tmp_path / "Makefile")
    (tmp_path / "Makefile").write_text(
        "kernels-stub: install\n\t@for k in blog-base \\\n\t          ; do :; done\n"
    )
    # `Statistics` is absent from this fixture's canonical list, so the default
    # run must fail and only `--no-categories` may pass.
    assert cp.main([]) != 0
    assert cp.main(["--no-categories"]) == 0
    # A series' landing page is held to the same list.
    canon.write_text("Machine Learning\nStatistics\n")
    assert cp.main([]) == 0
    landing = tmp_path / "series" / "games" / "index.qmd"
    landing.parent.mkdir(parents=True)
    landing.write_text("---\ntitle: t\ncategories: [Statistic]\n---\n")
    assert cp.main([]) != 0
    assert cp.main(["--no-categories"]) == 0


def test_named_parts_share_one_listing_but_keep_separate_freezes(
    tmp_path, monkeypatch, capsys
):
    post, canon, listings = _fixture_repo(tmp_path, "Machine Learning")
    folder = post.parent / "jepa-series"
    folder.mkdir()
    source = folder / "part-1-demo.qmd"
    source.write_text((post / "index.qmd").read_text())
    other = folder / "part-2-demo.qmd"
    other.write_text(source.read_text())
    freeze = tmp_path / "_freeze"
    record = freeze / folder.name / other.stem / "execute-results" / "html.json"
    record.parent.mkdir(parents=True)
    record.write_text(json.dumps({"hash": hashlib.md5(other.read_bytes()).hexdigest()}))
    monkeypatch.setattr(cp, "POSTS", post.parent)
    monkeypatch.setattr(cp, "SERIES", tmp_path / "series")
    monkeypatch.setattr(cp, "FREEZE", freeze)
    monkeypatch.setattr(cp, "CATEGORIES", canon)
    monkeypatch.setattr(cp, "LISTINGS", listings)
    (folder / "index.qmd").write_text(source.read_text())
    # The fixture puts listings.json at the root, so put built pages in the
    # corresponding posts/ directory next to it.
    landing = folder / "index.html"
    landing.write_text('<a href="part-1-demo.html">One</a>')
    source.with_suffix(".html").touch()
    other.with_suffix(".html").touch()
    urls = ["/posts/slug/index.html", "/posts/jepa-series/index.html"]
    listings.write_text(json.dumps([{"items": urls}]))
    assert cp.main(["--no-listing"]) == 0
    assert cp.main([]) != 0
    assert "part-2-demo.html" in capsys.readouterr().out
    landing.write_text(
        landing.read_text()
        + '<a href="../../posts/jepa-series/part-2-demo.html#start">Two</a>'
    )
    assert cp.main([]) == 0
    listings.write_text(
        json.dumps([{"items": urls + ["/posts/jepa-series/part-1-demo.html"]}])
    )
    assert cp.main([]) != 0
    assert "List only" in capsys.readouterr().out
    listings.write_text(json.dumps([{"items": urls[:1]}]))
    assert cp.main([]) != 0
    assert "posts/jepa-series/" in capsys.readouterr().out
    listings.write_text(json.dumps([{"items": urls}]))
    other.with_suffix(".html").unlink()
    assert cp.main([]) != 0
    assert "part-2-demo.html" in capsys.readouterr().out
    other.write_text(other.read_text() + "An edit.\n")
    assert cp.main(["--no-listing"]) != 0
    assert "frozen output is stale" in capsys.readouterr().out
