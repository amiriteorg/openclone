"""The search on the front page, run on the words it really gets. It needs Node, which GitHub's machines have."""

import json
import pathlib
import re
import shutil
import subprocess
import sys
import unittest
from html import unescape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import webpage

NODE = shutil.which("node")
ASK = pathlib.Path(__file__).resolve().parent / "find.mjs"


def on_the_page():
    """Every tool as app.js reads it from the page."""
    page = (webpage.PUBLIC / "index.html").read_text(encoding="utf-8")
    tools = []
    for found in re.finditer(r'<li id="[^"]+" data-state="[a-z]+" data-on="[^"]*" data-pain="(\d)"(?: data-words="([^"]*)")?(?: data-like="([^"]*)")?>'
                             r"(.*?)</li>", page, re.DOTALL):
        pain, words, like, row = found.groups()
        name, what = re.search(r"<h3>(.*?) <small>(.*?)</small></h3>", row).groups()
        tools.append({"name": unescape(name), "words": [unescape(what), *unescape(words or "").split("|")],
                      "like": unescape(like).split("|") if like else [], "pain": int(pain), "text": unescape(re.sub("<[^>]+>", " ", row)),
                      "open": [unescape(name) for name in re.findall(r'<a [^>]*data-on="[^"]*">(.*?)</a>', row)]})
    return tools


@unittest.skipUnless(NODE, "needs Node")
class Find(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tools = on_the_page()

    def ask(self, *asked, tools=None):
        run = subprocess.run([NODE, str(ASK)], input=json.dumps({"tools": tools or self.tools, "asked": asked}).encode(),
                             capture_output=True, check=True, timeout=60)
        return json.loads(run.stdout)

    def first(self, wanted):
        for (typed, name), fits in zip(wanted.items(), self.ask(*wanted), strict=True):
            with self.subTest(typed=typed):
                self.assertEqual(fits[0]["name"] if fits else None, name)

    def test_every_tool_is_found_first_by_its_own_name(self):
        names = [tool["name"] for tool in self.tools]
        self.assertGreater(len(names), 800)
        for name, fits in zip(names, self.ask(*names), strict=True):
            self.assertEqual(fits[0]["name"], name)

    def test_other_names_and_parts_of_a_bundle(self):
        self.first({"excel": "Microsoft 365", "power point": "Microsoft 365", "gmail": "Google Workspace", "fusion 360": "SolidWorks and Fusion",
                    "chat gpt": "ChatGPT Business", "aws": "Amazon Web Services", "visio": "Microsoft Visio", "siri": "Alexa and Google Home speakers",
                    "pokemon": "Pokémon"})

    def test_what_a_tool_is_for(self):
        self.first({"photo editor": "Adobe Photoshop", "photo edi": "Adobe Photoshop", "video editor": "Adobe Premiere Pro", "password manager": "1Password and LastPass",
                    "to do list": "Todoist Pro", "website builder": "Squarespace and Wix", "3d printer": "Bambu Lab and Prusa 3D printers",
                    "vpn": "NordVPN and ExpressVPN", "mesh vpn": "Tailscale", "ocr": "ABBYY FineReader", "local ai": "OpenAI API and Amazon Bedrock"})

    def test_the_words_around_a_name_are_left_out_when_they_find_nothing(self):
        self.first({"free alternative to photoshop": "Adobe Photoshop", "photoshop al": "Adobe Photoshop", "free excel": "Microsoft 365",
                    "photoshop online": "Adobe Photoshop", "best app for my notes": "Evernote", "private ai": "ChatGPT Business",
                    "davinci resolve alternative": "Adobe Premiere Pro", "free exel": "Microsoft 365", "spotify alternative": "Spotify and Apple Music",
                    "facebook for mac": "Facebook", "windows 11": "Microsoft Windows"})
        self.assertEqual(self.ask("open source crm")[0], self.ask("crm")[0])
        self.assertEqual(self.ask("alternative", "tripadvisor alternative", "tripadvisor for mac"), [[], [], []])
        # They stay where they belong to the name.
        self.first({"to do app": "Todoist Pro", "app store": "App Store and Google Play", "source control": "GitHub Team", "pro tools": "Pro Tools"})

    def test_a_spelling_mistake_finds_the_tool_and_says_that_it_is_a_guess(self):
        self.first({"fotoshop": "Adobe Photoshop", "ilustrator": "Adobe Illustrator", "exel": "Microsoft 365", "figam": "Figma",
                    "salesfroce": "Salesforce", "firefx": "Google Chrome and Microsoft Edge", "singal": "WhatsApp and Telegram"})
        self.assertTrue(self.ask("figam")[0][0]["guess"])
        self.assertFalse(self.ask("figma")[0][0]["guess"])

    def test_no_wild_guesses(self):
        for typed, fits in zip(("tripadvisor", "glassdoor", "taskrabbit", "yelp", "zzzz"), self.ask("tripadvisor", "glassdoor", "taskrabbit", "yelp", "zzzz"), strict=True):
            self.assertEqual(fits, [], typed)

    def test_an_unlisted_tool_leads_to_one_that_does_the_same_work(self):
        fit = self.ask("davinci r")[0][0]
        self.assertEqual((fit["name"], fit["like"]), ("Adobe Premiere Pro", "DaVinci Resolve"))

    def test_an_open_project_finds_the_tools_it_can_replace(self):
        self.assertIn("Adobe Photoshop", [fit["name"] for fit in self.ask("krita")[0]])
        # Its full name says more than the start of another tool's words, like "firefox relay" or "microgrid".
        self.first({"firefox": "Google Chrome and Microsoft Edge", "signal": "WhatsApp and Telegram", "n8n": "Zapier and Make",
                    "microg": "iOS and Google's Android"})
        # Ordinary words that are a project's name too.
        self.first({"macro": "Keyboard Maestro and BetterTouchTool", "elementary": "macOS"})

    def test_words_match_from_their_start_and_signs_alone_find_nothing(self):
        tool = {"name": "Vault", "words": ["Password store"], "like": [], "open": [], "text": "", "pain": 1}
        self.assertEqual([len(fits) for fits in self.ask("word", "pass", "  ", "<>", tools=[tool])], [0, 1, 0, 0])


if __name__ == "__main__":
    unittest.main()
