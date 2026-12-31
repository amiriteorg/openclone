"""An article says what the results say, and nothing in it gets to the page unseen."""

import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest import mock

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

    def test_a_drawing_of_ours_is_saved_and_other_links_are_opened(self):
        self.assertEqual(blog.block("[x](/blog/a/badge.svg)"), '<p><a href="/blog/a/badge.svg" download>x</a></p>')
        for address in ("/blog/a/print.pdf", "https://a.example/b.svg", "/svg/"):
            self.assertEqual(blog.block(f"[x]({address})"), f'<p><a href="{address}">x</a></p>')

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

    def folder(self, **files):
        """A site with only these files. A picture is given by its width."""
        public = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name, width in files.items():
            name, _, kind = name.rpartition("_")
            (public / f"{name.replace('_', '-')}.{kind}").write_bytes(
                b"RIFF\0\0\0\0WEBPVP8L\0\0\0\0\x2f" + (width - 1 | 199 << 14).to_bytes(4, "little") + bytes(9) if width else b"x")
        self.enterContext(mock.patch.object(webpage, "PUBLIC", public))

    def test_a_film_with_sound_comes_with_its_first_picture_and_its_captions(self):
        self.folder(a_mp4=0, a_webp=300, a_vtt=0, silent_mp4=0, silent_webp=300, bare_mp4=0, bare_vtt=0)
        page = blog.block('![A <robot>](/a.mp4 "It walks.")')
        self.assertIn('poster="/a.webp" width="300" height="200" aria-label="A &lt;robot&gt;">', page)
        self.assertIn('<source src="/a.mp4" type="video/mp4"><track kind="captions" src="/a.vtt"', page)
        self.assertIn("</video><figcaption>It walks.</figcaption></figure>", page)  # and no link around it, which would take the clicks
        self.assertIn(' src="/a.webp"', blog.entry({"id": "x", "picture": "/a.mp4", "title": "x", "said": "x", "day": webpage.datetime.date(2026, 12, 31)}, True))
        for missing in ("silent", "bare", "none"):
            with self.subTest(missing=missing), self.assertRaises((ValueError, FileNotFoundError)):
                blog.block(f"![x](/{missing}.mp4)")

    def test_two_pictures_from_before_and_after_lie_on_each_other(self):
        self.folder(a_before_webp=300, a_after_webp=300, b_after_webp=300, c_before_webp=300, c_after_webp=301)

        def pair(first, second, caption=' "x"'):
            return blog.block(f"![x](/{first}.webp{caption})\n![x](/{second}.webp{caption})").split("\n")[0]

        self.assertEqual(pair("a-before", "a-after"), '<div class="shots compare">')
        for others in (("a-after", "a-before"), ("a-before", "b-after"), ("a-before", "a-before")):
            with self.subTest(others=others):
                self.assertEqual(pair(*others), '<div class="shots">')
        for wrong in (("c-before", "c-after"), ("a-before", "a-after", "")):  # one is wider, or nobody says which is which
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                pair(*wrong)

    def test_a_link_to_an_article_shows_the_picture_of_that_article(self):
        article = {"id": "krita", "about": 'A "red" robot'}
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(webpage, "PUBLIC", pathlib.Path(folder)):
            file = pathlib.Path(folder, "blog/krita/card.png")
            file.parent.mkdir(parents=True)
            self.assertEqual(blog.card(article), '<meta property="og:image" content="https://openclone.sh/social.png">')
            start = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"
            file.write_bytes(start + (1200).to_bytes(4) + (630).to_bytes(4))
            self.assertEqual(blog.card(article), '<meta property="og:image" content="https://openclone.sh/blog/krita/card.png">\n'
                                                 '<meta property="og:image:alt" content="A &quot;red&quot; robot">')
            for wrong in (start + (1200).to_bytes(4) + (600).to_bytes(4), b"RIFF", start + (1200).to_bytes(4) + (630).to_bytes(4) + bytes(1_000_000)):
                file.write_bytes(wrong)
                with self.assertRaises(ValueError):
                    blog.card(article)

    def opened(self, **film):
        """What blog.js does with a page that has a film and two pictures to compare."""
        run = subprocess.run([shutil.which("node"), str(pathlib.Path(__file__).resolve().parent / "blog.mjs")],
                             input=json.dumps(film).encode(), capture_output=True, check=True, timeout=60)
        return json.loads(run.stdout)

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_a_film_plays_from_memory_after_one_click(self):
        page = self.opened(answer=200, parts=[3, 1], size=4)
        self.assertEqual(page["ready"], {"controls": False, "button": "Play the film", "film": None})
        self.assertEqual(page["asked"], ["/a.mp4"])  # once, although somebody pressed twice
        self.assertEqual(page["told"], ["Loading", "Loading, 75 %", "Loading, 100 %"])
        self.assertEqual(page["played"], {"controls": True, "button": None, "film": "memory of 4, video/mp4"})
        self.assertEqual(page["did"], ["play nothing", "focus", "play memory of 4, video/mp4"])

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_a_film_that_does_not_load_is_left_to_the_browser(self):
        page = self.opened(answer=404, parts=[], size=0)
        self.assertEqual(page["played"], {"controls": True, "button": None, "film": "/a.mp4"})
        self.assertEqual(page["did"], ["play nothing", "load", "focus", "play /a.mp4"])

    @unittest.skipUnless(shutil.which("node"), "needs Node")
    def test_the_line_between_two_pictures_follows_keys_and_a_finger_that_does_not_scroll(self):
        pair = self.opened(answer=404, parts=[], size=0)["pair"]
        self.assertEqual((pair["pictures"], pair["captions"]), (["A sketch.", "A badge."],) * 2)
        self.assertEqual(pair["named"], "Compare. Left: A sketch. Right: A badge.")
        self.assertEqual({moment: pair[moment]["line"] for moment in ("middle", "keys", "over", "dragged", "scrolled", "clicked")},
                         {"middle": "50%", "keys": "80%", "over": "80%", "dragged": "25%", "scrolled": "80%", "clicked": "100%"})
        self.assertEqual(pair["keys"]["says"], "80 % before, 20 % after")

    def test_a_step_we_tried_says_what_came_out_and_the_page_says_who_did_it(self):
        day, plain, tried = webpage.datetime.date(2026, 12, 29), {"does": "Cut", "note": "x"}, {"does": "Mix", "note": "x", "tried": "It **broke** & <b>."}
        self.assertIn('</small><small class="tried"><b>Tried:</b> It <strong>broke</strong> &amp; &lt;b&gt;.</small></li>', blog.way({"steps": [tried]}, {}))
        self.assertNotIn("Tried", blog.way({"steps": [plain]}, {}))
        for steps, words in (([plain], "We haven't tried"), ([plain, tried], 'It also did the steps marked "Tried" itself.'), ([tried], "It also did all steps itself.")):
            with self.subTest(words=words):
                self.assertIn(words, blog.key({"steps": steps, "day": day}))
        # Nobody read the makers' pages again when ours got better.
        self.assertIn("on 29 December 2026", blog.key({"steps": [tried], "day": day, "changed": webpage.datetime.date(2026, 12, 31)}))

    def test_the_steps_stand_where_the_text_wants_them(self):
        project = {"name": "X", "url": "https://x.example/", "places": ["mac"], "licence": "MIT", "grade": "clean"}
        article = {"id": "premiere", "about": "A", "title": "T", "said": "S", "day": webpage.datetime.date(2026, 12, 29), "changed": webpage.datetime.date(2026, 12, 31),
                   "steps": [{"does": f"Step {n}", "full": {"x": "https://x.example/"}} for n in range(4)]}

        def page(**change):
            with mock.patch.object(blog, "articles", lambda: [article | change]):
                made = blog.pages({"x": project}, [{"id": "premiere", "name": "Premiere"}], lambda _: "", {"mac": "Mac"})
            return made[webpage.PUBLIC / "blog" / "premiere" / "index.html"]

        def order(text):
            return sorted(("<p>One</p>", 'class="way"', "<p>Two</p>", "The programs"), key=text.index)

        self.assertEqual(blog.block("[steps]"), "[steps]")
        self.assertEqual(order(page(text="<p>One</p>\n[steps]\n<p>Two</p>")), ["<p>One</p>", 'class="way"', "<p>Two</p>", "The programs"])
        self.assertEqual(order(page(text="<p>One</p>\n<p>Two</p>")), ['class="way"', "<p>One</p>", "<p>Two</p>", "The programs"])
        self.assertIn('<time datetime="2026-12-29">29 December 2026</time>. Changed on <time datetime="2026-12-31">31 December 2026</time>', page(text=""))
        with mock.patch.object(blog, "articles", lambda: [{"id": "x", "title": "T", "said": "S", "day": article["day"], "picture": FILM, "about": "x", "text": "[steps]"}]):
            with self.assertRaises(ValueError):
                blog.pages({}, [], None, {})

    def test_the_headers_of_the_site_allow_what_an_article_needs(self):
        headers = (webpage.PUBLIC / "_headers").read_text(encoding="utf-8")
        for rule in ("script-src 'self';", "media-src 'self' blob:;", "connect-src 'self';"):  # blog.js gets a film and plays it from memory
            self.assertIn(rule, headers)
        for file in (webpage.PUBLIC / "blog").glob("**/index.html"):
            self.assertNotRegex(file.read_text(encoding="utf-8"), r"<style|<script>| style=| on[a-z]+=")

    def test_every_article_can_be_found_and_the_newest_comes_first(self):
        found, page = blog.articles(), (webpage.PUBLIC / "blog" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(sorted(article["id"] for article in found), webpage.ARTICLES)
        self.assertEqual(re.findall(r'<li><a href="/blog/([a-z0-9-]+)/">', page),
                         [article["id"] for article in sorted(found, key=lambda article: "picture" not in article)])
        self.assertEqual([article["day"] for article in found], sorted((article["day"] for article in found), reverse=True))

    def test_a_step_needs_an_open_project_and_the_page_that_says_so(self):
        projects = {"good": {"grade": "clean"}, "closed": {"grade": "restricted"}}
        step = {"does": "Cut", "full": {"good": "https://a.example/"}}

        def check(change, name="tool", others=3):
            blog.check({"id": name, "steps": [step] * others + [step | change]}, projects, {"tool": {}})

        check({})
        check({"full": {}, "note": "Nobody does it."})
        for change in ({"full": {"good": "http://a.example/"}}, {"full": {"good": "javascript:alert(1)"}}, {"full": {"unknown": "https://a.example/"}},
                       {"full": {"closed": "https://a.example/"}}, {"part": {"good": "https://a.example/"}}, {"full": {}}, {"does": ""},
                       {"fulll": {}}, {"full": {}, "part": {"good": "https://a.example/"}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check(change)
        for more in ({"name": "other"}, {"others": 2}):
            with self.subTest(more=more), self.assertRaises(ValueError):
                check({}, **more)

    def test_the_steps_show_how_far_open_programs_get_and_link_to_the_proof(self):
        projects = {"a": {"name": "A<b>"}, "c": {"name": "C"}}
        page = blog.way({"steps": [{"does": "One & two", "full": {"a": "https://a.example/?x&y"}, "part": {"c": "https://c.example/"}},
                                   {"does": "Three", "part": {"c": "https://c.example/"}, "note": "Half of **it**."},
                                   {"does": "Four", "note": "Nobody."}]}, projects)
        self.assertEqual(re.findall(r'class="mark (\w+)"', page), ["covered", "almost", "missing"])
        self.assertIn('<h3>One &amp; two</h3><p><a href="https://a.example/?x&amp;y">A&lt;b&gt;</a><br><span>Partly:</span> '
                      '<a href="https://c.example/">C</a></p>', page)
        self.assertIn('<p><span>Partly:</span> <a href="https://c.example/">C</a></p><small>Half of <strong>it</strong>.</small>', page)
        self.assertIn("<p>Nothing open found</p>", page)

    def test_our_ties_to_the_makers_of_a_program_are_said(self):
        def used(address):
            project = {"name": "X", "url": address, "places": ["mac"], "licence": "MIT"}
            return blog.used({"steps": [{"full": {"x": "https://a.example/"}}] * 2}, {"x": project}, lambda _: "", {"mac": "Mac"})

        self.assertIn("The makers of X also make Craft Anything", used(webpage.TOOLMAKER + "x"))
        self.assertEqual(used("https://a.example/"), '<h2>The programs</h2>\n<ul>\n<li><a href="https://a.example/">X</a>. Runs on Mac. MIT.</li>\n</ul>\n')

    def test_next_comes_what_most_people_pay_for_from_a_field_that_was_not_just_here(self):
        def tool(key, category, pain, status="exists", asked=False):
            return {"id": key, "name": key, "category": category, "pain": pain, "status": status, "asked": asked}

        rows = [tool("done", "video", 5), tool("near", "video", 5), tool("small", "office", 2), tool("large", "notes", 4),
                tool("asked", "audio", 4, asked=True), tool("gap", "audio", 5, "none"), tool(sorted(webpage.TRIED)[0], "design", 5)]
        found = [{"id": "done", "steps": []}, {"id": "a-story"}]
        self.assertEqual([t["id"] for t in blog.following(rows, found)], ["asked", "large", "small", "near"])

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
