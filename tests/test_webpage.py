"""The page prints text written by strangers, and its headers block anything inline."""

import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import catalogue
import webpage


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projects, categories, cls.rows = catalogue.catalogue()
        cls.html = webpage.render(cls.projects, categories, cls.rows,
                                  catalogue.sort_queue(cls.rows), catalogue.tag)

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

    def test_the_board_leads_to_every_tool_once(self):
        board = re.search(r'<div class="board".*?<p>', self.html, re.DOTALL).group()
        self.assertEqual(sorted(re.findall(r'<a href="#([^"]+)"', board)),
                         sorted(t["id"] for t in self.rows))

    def test_every_id_is_used_once_and_every_shape_is_drawn(self):
        ids = re.findall(r'\sid="([^"]+)"', self.html)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertLessEqual(set(re.findall(r'<use href="#([^"]+)"', self.html)), set(ids))

    def test_the_site_uses_the_logos_from_the_brand_kit(self):
        for name in ("icon.svg", "logo.svg", "logo-light.svg"):
            self.assertEqual((webpage.SITE / "public" / name).read_bytes(),
                             (webpage.ROOT / "brand" / name).read_bytes(), name)

    def test_nothing_inline_that_the_security_policy_would_block(self):
        self.assertNotRegex(self.html, r"<style|<script(?! src=)|\sstyle=|\son[a-z]+=")


if __name__ == "__main__":
    unittest.main()
