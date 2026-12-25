"""The licence classifier decides whether a project counts as open, so its known traps are pinned."""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))

import licences

MIT = "Permission is hereby granted, free of charge, to any person obtaining a copy"


class Classify(unittest.TestCase):
    def check(self, text, kind, name):
        self.assertEqual(licences.classify(text), (kind, name))

    def test_open_licences(self):
        self.check(MIT, "open", "MIT")
        self.check("GNU AFFERO GENERAL PUBLIC LICENSE\nVersion 3", "open", "AGPL-3.0")
        self.check("GNU LESSER GENERAL PUBLIC LICENSE\n Version 2.1", "open", "LGPL-2.1")
        self.check("Open Software License (\"OSL\") v. 3.0", "open", "OSL-3.0")

    def test_gpl2_own_wording_is_not_a_restriction(self):
        self.check("GNU GENERAL PUBLIC LICENSE Version 2, June 1991 ... This alternative is allowed "
                   "only for noncommercial distribution", "open", "GPL-2.0")

    def test_agpl_title_wins_over_the_gpl_it_mentions(self):
        text = "GNU Affero General Public License\nVersion 3\n" + "x " * 300
        self.check(text + "GNU General Public License", "open", "AGPL-3.0")

    def test_eupl_lists_compatible_licences_without_becoming_them(self):
        self.check("This software is licensed under the European Union Public License (EUPL) "
                   "... Appendix: Mozilla Public Licence v. 2", "open", "EUPL-1.2")

    def test_paid_folder_makes_it_mixed(self):
        self.check(MIT + " Content in the ee/ directory is under the enterprise license",
                   "mixed", "MIT")
        self.check("Portions of this software are licensed as follows: " + MIT, "mixed", "MIT")

    def test_source_available_beats_the_open_licence_it_quotes(self):
        for text, name in [
            ("Business Source License 1.1. Change License: Apache License 2.0",
             "Business Source License"),
            ("Sustainable Use License. " + MIT, "Sustainable Use License"),
            ("Apache License with the Commons Clause", "Commons Clause"),
            ("PolyForm Noncommercial License 1.0.0", "PolyForm"),
            ("TENCENT HUNYUAN 3D 2.1 COMMUNITY LICENSE AGREEMENT", "community licence with limits"),
        ]:
            self.check(text, "restricted", name)

    def test_unreadable_text_is_unknown_not_open(self):
        self.check("", "unknown", None)
        self.check("All rights reserved.", "unknown", None)


class Paths(unittest.TestCase):
    def test_root_licence(self):
        for path in ("LICENSE", "LICENCE.md", "COPYING", "LICENSE-MIT", "license.txt"):
            self.assertTrue(licences.is_root_licence(path), path)
        for path in ("src/LICENSE", "LICENSE_EE", "license.py", "README.md"):
            self.assertFalse(licences.is_root_licence(path), path)

    def test_paid_licence(self):
        for path in ("ee/LICENSE", "packages/ee/LICENSE", "LICENSE.enterprise", "apps/web/(ee)/LICENSE"):
            self.assertTrue(licences.is_commercial_licence(path), path)
        for path in ("LICENSE", "vendor/enterprise/LICENSE", "ui/assets/kenney/commercial/License.txt"):
            self.assertFalse(licences.is_commercial_licence(path), path)


class Hardware(unittest.TestCase):
    def test_the_licence_of_open_hardware(self):
        for kind, name in (("Strongly Reciprocal", "CERN-OHL-S-2.0"), ("Weakly Reciprocal", "CERN-OHL-W-2.0"),
                           ("Permissive", "CERN-OHL-P-2.0")):
            text = f"CERN Open Hardware Licence Version 2 - {kind}\n\nPreamble\n\nCERN has developed this licence"
            self.assertEqual(licences.classify(text), ("open", name))


if __name__ == "__main__":
    unittest.main()
