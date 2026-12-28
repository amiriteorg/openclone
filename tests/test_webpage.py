"""The page prints text written by strangers, and its headers block anything inline."""

import pathlib
import re
import sys
import tomllib
import unittest
import xml.etree.ElementTree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import catalogue
import webpage


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projects, categories, cls.rows = catalogue.catalogue()
        cls.categories = categories
        cls.site = webpage.site(cls.projects, categories, cls.rows, catalogue.sort_queue(cls.rows), catalogue.tag,
                                catalogue.creative, catalogue.PLACES)
        cls.html = cls.site[webpage.PUBLIC / "index.html"]

    def test_project_names_are_escaped(self):
        project = {"id": "x", "name": "<script>x</script>", "url": 'https://a.example/"><b>'}
        self.assertEqual(webpage.link(project), '<a href="https://a.example/&quot;&gt;&lt;b&gt;">'
                                                "&lt;script&gt;x&lt;/script&gt;</a>")

    def test_only_https_links(self):
        with self.assertRaises(ValueError):
            webpage.link({"id": "x", "name": "x", "url": "javascript:alert(1)"})

    def test_every_tool_is_listed_once_and_the_filters_add_up(self):
        listed = re.findall(r'<li id="([^"]+)" data-state=', self.html)
        self.assertEqual(sorted(listed), sorted(t["id"] for t in self.rows))
        filters = re.search(r'<div class="filters".*?</div>', self.html, re.DOTALL).group()
        total, *parts = [int(n) for n in re.findall(r"<span>(\d+)</span>", filters)]
        self.assertEqual((total, sum(parts)), (len(self.rows), len(self.rows)))

    def test_every_tool_is_on_the_page_of_its_field(self):
        for key in self.categories:
            page = self.site[webpage.PUBLIC / webpage.path(key).strip("/") / "index.html"]
            self.assertEqual(re.findall(r'<li id="([^"]+)" data-state=', page),
                             [t["id"] for t in self.rows if t["category"] == key])

    def test_a_field_says_how_far_it_is_covered(self):
        tools = [{"status": status} for status in ("exists", "young", "partial", "none")]
        self.assertEqual(webpage.summary(tools), "1 of these 4 paid tools has an open source alternative that does the job. 1 more "
                         "has one that is new, falls short or is hardly looked after, and 2 have nothing open that does it all.")
        self.assertEqual(webpage.summary(tools[:1] * 2), "2 of these 2 paid tools have an open source alternative that does the job.")

    def test_search_engines_get_every_page_and_no_link_inside_the_site_is_dead(self):
        listed = re.findall(r"<loc>https://openclone\.sh/(.*?)</loc>", self.site[webpage.PUBLIC / "sitemap.xml"])
        tried = {webpage.PUBLIC / tool / "index.html" for tool in webpage.TRIED}  # scripts/try/page.py writes these
        self.assertEqual({webpage.PUBLIC / page / "index.html" for page in listed},
                         {file for file in self.site if file.suffix == ".html"} | tried)
        for file, page in [*self.site.items(), *((file, file.read_text()) for file in tried)]:
            for link in re.findall(r'(?:href|src)="/([^"#]*)[^"]*"', page):
                target = webpage.PUBLIC / link
                self.assertTrue(target.is_file() or target / "index.html" in [*self.site, *tried], f"{file}: /{link}")

    def test_where_a_project_runs_reads_as_a_sentence(self):
        for places, text in (("mac", "Runs on Mac"), ("mac windows linux", "Runs on Mac, Windows and Linux"),
                             ("web", "Runs in the browser"), ("ios web", "Runs on iOS and the browser"),
                             ("device", "Its own device or system"),
                             ("windows web device", "Its own device or system, with software for Windows and the browser")):
            self.assertEqual(webpage.runs(places.split(), catalogue.PLACES), text)

    def test_the_filter_knows_every_place_and_so_does_the_style_sheet(self):
        self.assertEqual(re.findall(r'<option value="([^"]+)"', self.html), list(catalogue.PLACES))
        style = (webpage.SITE / "public" / "styles.css").read_text()
        for place in catalogue.PLACES:
            self.assertIn(f'body[data-on="{place}"] a[data-on]:not([data-on~="{place}"])', style)
        for tool, places in re.findall(r'<li id="([^"]+)" data-state="[a-z]+" data-on="([^"]*)"', self.html):
            self.assertLessEqual(set(places.split()), set(catalogue.PLACES), tool)

    def test_every_asterisk_leads_to_the_explanation(self):
        self.assertIn('class="star" href="#creative-commons"', self.html)
        self.assertIn('<p id="creative-commons">* ', self.html)

    def test_a_tool_that_was_tried_leads_to_its_page(self):
        links = set(re.findall(r'<a href="/([a-z-]+)/">See ten of its jobs', self.html))
        self.assertEqual(links, webpage.TRIED)
        names = webpage.tried(self.rows)
        self.assertEqual(set(re.findall(r'<a href="/([a-z-]+)/">', names)), webpage.TRIED)
        self.assertIn(names, self.html)
        self.assertIn(names, self.site[webpage.PUBLIC / "about" / "index.html"])

    def test_no_page_skips_a_heading_level(self):
        """A screen reader walks a page by its headings, and a gap sounds like something was left out."""
        pages = {file: text for file, text in self.site.items() if file.suffix == ".html"}
        pages |= {file: file.read_text() for file in (webpage.PUBLIC / tool / "index.html" for tool in webpage.TRIED)}
        for file, text in pages.items():
            levels = [int(level) for level in re.findall(r"<h([1-6])[ >]", text)]
            with self.subTest(page=file.parent.name):
                self.assertEqual(levels[0], 1)
                self.assertEqual([], [(a, b) for a, b in zip(levels, levels[1:]) if b > a + 1])

    def test_a_drawing_is_solid_as_far_as_its_category_is_covered(self):
        groups = re.findall(r'<details.*?<span class="count">(\d+) of (\d+)</span>.*?data-edge="(\d+)".*?'
                            r'<svg width="(\d+)"(.*?)</details>', self.html, re.DOTALL)
        self.assertEqual(sum(int(size) for _, size, *_ in groups), len(self.rows))
        for covered, size, edge, solid, rows in groups:
            self.assertEqual(rows.count('data-state="covered"'), int(covered))
            self.assertEqual(int(edge), round(20 + 160 * int(covered) / int(size)))
            self.assertEqual(edge, solid)

    def test_every_status_has_a_state_and_the_middle_one_says_why(self):
        self.assertEqual(set(webpage.STATE_OF), set(catalogue.STATUS))
        self.assertEqual({s for s, state in webpage.STATE_OF.items() if state == "almost"}, set(webpage.WHY))
        self.assertEqual(webpage.said({"status": "young"}), "Almost covered: new or unfinished")
        self.assertEqual(webpage.said({"status": "partial"}), "Missing")

    def test_every_id_is_used_once_and_every_shape_is_drawn(self):
        for file, page in self.site.items():
            ids = re.findall(r'\sid="([^"]+)"', page)
            self.assertEqual(len(ids), len(set(ids)), file)
            self.assertLessEqual(set(re.findall(r'href="#([^"]+)"', page)), set(ids), file)

    def test_the_site_uses_the_logos_from_the_brand_kit(self):
        for name in ("icon.svg", "logo.svg", "social.png"):
            self.assertEqual((webpage.SITE / "public" / name).read_bytes(),
                             (webpage.ROOT / "brand" / name).read_bytes(), name)

    def test_the_feed_has_all_news_and_every_page_leads_to_it(self):
        atom = "{http://www.w3.org/2005/Atom}"
        feed = xml.etree.ElementTree.fromstring(self.site[webpage.PUBLIC / "feed.xml"])
        news = tomllib.loads(webpage.NEWS.read_text())["news"]
        entries = feed.findall(f"{atom}entry")
        self.assertEqual([entry.findtext(f"{atom}title") for entry in entries], [item["title"] for item in news])
        self.assertEqual(len({entry.findtext(f"{atom}id") for entry in entries}), len(news))
        days = [entry.findtext(f"{atom}updated") for entry in entries]
        self.assertEqual(days, sorted(days, reverse=True))
        self.assertEqual(feed.findtext(f"{atom}updated"), days[0])
        for entry in entries:  # a link inside the site has to lead to a page
            address = entry.find(f"{atom}link").get("href")
            self.assertTrue(address.startswith("https://"), address)
            if address.startswith(webpage.ADDRESS):
                page = address.removeprefix(webpage.ADDRESS).split("#")[0]
                self.assertTrue((webpage.PUBLIC / page / "index.html").is_file(), address)
        for file in [*(file for file in self.site if file.suffix == ".html"), *(webpage.PUBLIC / t / "index.html" for t in webpage.TRIED)]:
            text = self.site.get(file) or file.read_text()
            self.assertIn('<link rel="alternate" type="application/atom+xml" title="New on openclone" href="/feed.xml">', text, file)

    def test_news_from_strangers_or_in_the_wrong_order_is_refused(self):
        item = {"id": "a", "day": webpage.datetime.date(2026, 12, 2), "title": "A <b>", "text": "B & c", "link": "https://a.example/?x&y"}
        self.assertIn("<title>A &lt;b&gt;</title>", webpage.feed([item]))
        xml.etree.ElementTree.fromstring(webpage.feed([item]))
        later = item | {"id": "b", "day": webpage.datetime.date(2026, 12, 3)}
        for wrong in ([item, item], [item, later], [item | {"link": "javascript:alert(1)"}]):
            with self.assertRaises(ValueError):
                webpage.feed(wrong)

    def test_the_about_page_says_how_many_projects_come_from_the_makers_of_our_tool(self):
        about = self.site[webpage.PUBLIC / "about" / "index.html"]
        count = sum(p["url"].startswith("https://github.com/storytold/") for p in self.projects.values())
        self.assertGreater(count, 1)
        self.assertIn(f"{count} of the projects on this list", about)

    def test_nothing_inline_that_the_security_policy_would_block(self):
        for file, page in self.site.items():
            self.assertNotRegex(page, r"<style|<script(?! src=)|\sstyle=|\son[a-z]+=", file)


if __name__ == "__main__":
    unittest.main()
