"""Tests for scripts/wordcount.py."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import wordcount as wc  # noqa: E402


def count(text, base=Path(".")):
    return wc.count_text(text, base)


def test_front_matter_code_and_comments_do_not_count():
    text = (
        "---\ntitle: Five words in a title\n---\n\n"
        "One two three.\n\n"
        "```{python}\nx = 'not prose at all'\n```\n\n"
        "<!-- a hidden note -->\n"
    )
    assert count(text).total == 3


def test_captions_count_alt_text_does_not():
    text = (
        "```{python}\n"
        '#| fig-cap: "Two panels side by side."\n'
        '#| fig-alt: "Alt text is not prose here."\n'
        "plot()\n```\n"
        "![A real figure caption](fig.png)\n"
        "![The Title](./cover.png)\n"
    )
    c = count(text)
    assert c.captions == 5 + 4
    assert c.body == 0


def test_multiline_caption_list():
    text = (
        '```{python}\n#| fig-cap:\n#|   - "Left panel"\n#|   - "Right panel"\nx\n```\n'
    )
    assert count(text).captions == 4


def test_callouts_counted_separately_with_title():
    text = '::: {.callout-warning title="Double dipping"}\nThree words here.\n:::\n\nBody.\n'
    c = count(text)
    assert (c.callouts, c.body) == (2 + 3, 1)


def test_references_and_refs_div_stop_counting():
    text = "Before.\n\n## References\n\nAuthor, A. (2020). A title.\n"
    assert count(text).total == 1
    text = "Before.\n\n::: {#refs}\nGenerated list.\n:::\n\nAfter.\n"
    assert count(text).total == 2


def test_inline_tokens_count_once_and_citations_not_at_all():
    text = "The mean is `{python} m` and $\\mu = 0$ [@gao2024], see @fig-hist and [the code](https://x.y/z).\n"
    # The mean is X and X , see X and the code
    assert count(text).total == 11


def test_math_blocks_shortcodes_and_attributes_ignored():
    text = "Text.\n\n$$\na = b + c\n$$\n\n{{< series-nav >}}\n\n## Heading {#sec-h}\n"
    assert count(text).total == 2


def test_includes_are_expanded(tmp_path):
    (tmp_path / "_part.qmd").write_text("::: {.callout-note}\nFrom the include.\n:::\n")
    post = tmp_path / "index.qmd"
    post.write_text("Main text.\n\n{{< include _part.qmd >}}\n")
    c = wc.count_file(post)
    assert (c.body, c.callouts) == (2, 3)


def test_dashes_split_words():
    assert count("location—scale and shape–dependence\n").total == 5


def test_limit_exit_code(tmp_path, capsys):
    post = tmp_path / "p"
    post.mkdir()
    (post / "index.qmd").write_text("one two three four\n")
    assert wc.main([str(post), "--limit", "3"]) == 1
    assert "over by 1" in capsys.readouterr().out
    assert wc.main([str(post), "--limit", "4"]) == 0


def test_series_link_counts_as_its_rendered_words():
    text = (
        'See {{< series-link 2 >}} and {{< series-link 9 text="the shape post" >}}.\n'
    )
    assert count(text).total == 1 + 2 + 1 + 3


def test_dollar_signs_in_code_do_not_swallow_prose():
    text = (
        "```{bash}\necho $$\n```\n\n"
        "Four words of prose.\n\n"
        "$$\nx = 1\n$$\n\n"
        "Two more.\n"
    )
    assert count(text).total == 6


def test_limit_zero_flags_every_post(tmp_path):
    post = tmp_path / "index.qmd"
    post.write_text("One word.\n")
    assert wc.main([str(post), "--limit", "0"]) == 1


def test_root_relative_include_resolves_against_project(tmp_path):
    (tmp_path / "_quarto.yml").write_text("project: {}\n")
    (tmp_path / "shared").mkdir()
    (tmp_path / "shared" / "_note.qmd").write_text("Three shared words.\n")
    post = tmp_path / "posts" / "p"
    post.mkdir(parents=True)
    text = "One.\n\n{{< include /shared/_note.qmd >}}\n"
    assert count(text, post).total == 4
