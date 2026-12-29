"""An article says what the results say, and nothing in it gets to the page unseen."""

import pathlib
import re
import sys
import tempfile
import tomllib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import webpage
from scripts import blog

FILM = "/maya/walk-result-blender.webp"


class Blog(unittest.TestCase):
    def test_text_is_escaped_and_only_safe_links_are_links(self):
        self.assertEqual(blog.block('A <b> & "c" with [a **page**](https://a.example/?x&y)\nand [ours](/maya/).'),
                         '<p>A &lt;b&gt; &amp; &quot;c&quot; with <a href="https://a.example/?x&amp;y">a <strong>page</strong></a> '
                         'and <a href="/maya/">ours</a>.</p>')
        for address in ("javascript:alert(1)", "http://a.example/", "data:text/html,x"):
            with self.subTest(address=address), self.assertRaises(ValueError):
                blog.block(f"[x]({address})")

    def test_markdown_it_does_not_know_is_an_error_and_not_a_strange_page(self):
        for text in ("# Too large", "### Too small", "> said", "1. one", "| a |", "* star", "```", "a `b`", "**open", "-x",
                     "![](/maya/walk-result-blender.webp)", f"![about]({FILM})\nand words", "see ![about](/x.webp)", "## A\nheading"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                blog.block(text)

    def test_bold_words_can_begin_a_paragraph_and_a_list_keeps_its_lines(self):
        self.assertEqual(blog.block("**One.** Two"), "<p><strong>One.</strong> Two</p>")
        self.assertEqual(blog.block("- a\n- b"), "<ul>\n<li>a</li>\n<li>b</li>\n</ul>")

    def test_a_film_has_a_still_picture_for_less_motion_and_in_the_list(self):
        self.assertIn(f'<source media="(prefers-reduced-motion: reduce)" srcset="{blog.still(FILM)}">', blog.block(f"![walk]({FILM})"))
        article = {"id": "x", "picture": FILM, "title": "x", "said": "x", "day": webpage.datetime.date(2026, 12, 29)}
        self.assertNotIn(FILM, blog.entry(article, True))

    def test_the_size_of_each_kind_of_picture_is_read(self):
        """What `sips -g pixelWidth -g pixelHeight` says about them, for a plain picture, a film and a cut-out one."""
        for file, real in {"maya/build-window-blender": (1500, 938), "maya/cloth-result-blender": (900, 600),
                           "photoshop/psd-result-before": (400, 424)}.items():
            self.assertEqual(blog.size(webpage.PUBLIC / f"{file}.webp"), real, file)
        lossless = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory())) / "a.webp"
        lossless.write_bytes(b"RIFF\0\0\0\0WEBPVP8L\0\0\0\0\x2f" + (299 | 199 << 14).to_bytes(4, "little") + bytes(9))
        self.assertEqual(blog.size(lossless), (300, 200))

    def test_every_article_can_be_found_and_the_newest_comes_first(self):
        found, page = blog.articles(), blog.pages()[webpage.PUBLIC / "blog" / "index.html"]
        self.assertEqual(sorted(article["id"] for article in found), webpage.ARTICLES)
        self.assertEqual(re.findall(r'<li><a href="/blog/([a-z0-9-]+)/">', page), [article["id"] for article in found])
        self.assertEqual([article["day"] for article in found], sorted((article["day"] for article in found), reverse=True))

    def test_thirty_jobs_counts_what_the_results_say(self):
        counts, scores = {"yes": 0, "partly": 0, "no": 0}, {}
        for tool in ("photoshop", "substance-painter", "maya"):
            results = tomllib.loads((webpage.ROOT / "tried" / tool / "results.toml").read_text(encoding="utf-8"))
            for program, came in results["programs"].items():
                scores[program] = sum(job["verdict"] == "yes" for job in came.values())
                for job in came.values():
                    counts[job["verdict"]] += 1
        self.assertEqual(counts, {"yes": 44, "partly": 16, "no": 0})
        self.assertEqual(scores, {"photocraft": 9, "gimp": 6, "krita": 5, "texturecraft": 9, "armorpaint": 5, "blender": 10})
        said = (blog.ARTICLES / "thirty-jobs.md").read_text(encoding="utf-8")
        for words in ("Of 60 tries, 44 came out as we had asked, 16 in part, and none", "PhotoCraft did nine of the ten jobs as we had asked, "
                      "GIMP six and Krita five", "TextureCraft did nine and ArmorPaint five", "Blender did all ten"):
            self.assertIn(words, said)


if __name__ == "__main__":
    unittest.main()
