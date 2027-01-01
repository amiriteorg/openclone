"""The robot shop of the Airtable article: its book has the twenty traps, the file that people can take is that book, the measuring counts right, the
letters are kept, the pictures show what was measured, every robot has its fault, and the article says what came out."""

import asyncio
import csv
import importlib.util
import json
import sqlite3
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from types import SimpleNamespace as Thing
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "tried" / "airtable"
PUBLIC = ROOT / "site/public/blog/airtable"
TRIED = tomllib.loads((ROOT / "tried/airtable.toml").read_text(encoding="utf-8"))
MEASURED = tomllib.loads((HERE / "measured.toml").read_text(encoding="utf-8"))
ARTICLE = (ROOT / "blog/airtable.md").read_text(encoding="utf-8")

# Our programs, each by its own path, because other folders have a plan.py and a check.py too. Blender's and Pillow's libraries are stand-ins here.
STANDINS = mock.patch.dict(sys.modules, {name: mock.MagicMock() for name in ("bpy", "mathutils", "PIL")})
FOLDERS = mock.patch.object(sys, "path", sys.path[:])
began = STANDINS.start(), FOLDERS.start()
plan_file = importlib.util.spec_from_file_location("plan", HERE / "plan.py")
plan = importlib.util.module_from_spec(plan_file)
sys.modules[plan_file.name] = plan
plan_file.loader.exec_module(plan)
check_file = importlib.util.spec_from_file_location("check", HERE / "check.py")
check = importlib.util.module_from_spec(check_file)
sys.modules[check_file.name] = check
check_file.loader.exec_module(check)
letters_file = importlib.util.spec_from_file_location("letters", HERE / "letters.py")
letters = importlib.util.module_from_spec(letters_file)
letters_file.loader.exec_module(letters)
robots_file = importlib.util.spec_from_file_location("robots", HERE / "robots.py")
robots = importlib.util.module_from_spec(robots_file)
robots_file.loader.exec_module(robots)
pictures_file = importlib.util.spec_from_file_location("pictures", HERE / "pictures.py")
pictures = importlib.util.module_from_spec(pictures_file)
pictures_file.loader.exec_module(pictures)
STANDINS.stop(), FOLDERS.stop()


def write(file, rows):
    with file.open("w", newline="", encoding="utf-8") as out:
        table = csv.DictWriter(out, list(rows[0]), extrasaction="ignore")
        table.writeheader()
        table.writerows(rows)


def yes(claims):
    return {claim for claim, (fine, _) in claims.items() if fine}


class Folder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)


class Plan(unittest.TestCase):
    def test_the_book_is_as_large_as_the_article_says_and_has_every_trap(self):
        book = {row["Ticket"]: row for row in plan.rows()}
        self.assertEqual((len(book), len(plan.COLUMNS), len(plan.TRAPS), len({trap[:2] for trap in plan.TRAPS})), (40, 16, 20, 20))
        self.assertEqual({column for _, column, _ in plan.TRAPS} - set(plan.COLUMNS), set())
        self.assertEqual([book[ticket][column] for ticket, column, _ in plan.TRAPS], [
            "0007", "01632960017", "+441632960018", "900719925474099312", "12E5", "1.10", "10-24", "3/8", "Null", "True", "Nan", "03/12/2026", "1,250.00", "Łucja Nowak",
            "Smith, Jones & Co.", 'Says "ow" when it sits', "Dry it first.\nThen sand it.", "=) since the new spring", "Look behind the sofa 🔑", ""])

    def test_every_robot_stands_in_the_shop_once(self):
        self.assertEqual(sorted(row[1] for row in plan.NOW), sorted(plan.ROBOTS))
        self.assertEqual(len(plan.ROBOTS), 24)

    def test_every_owner_gets_the_phone_and_the_address_that_are_theirs(self):
        self.assertEqual(set(plan.MAIL), set(plan.OWNERS))
        self.assertTrue(all(row["Email"] == plan.MAIL[plan.ROBOTS[row["Robot"]][2]] and row["Email"].endswith("@example.org") for row in plan.post()))

    def test_the_shelf_is_what_was_bought_without_what_was_used(self):
        self.assertEqual(plan.answers()["left"], {"Spring": 6, "Ear": 3, "Eye": 5, "Arm": 3, "Leg": 1, "Key": 3, "Rivets": 23, "Paint": 4, "Aerial": 2, "Gauge": 0})

    def test_every_job_that_a_desk_does_has_its_steps(self):
        for name, program in TRIED["programs"].items():
            steps = (HERE / f"{name}.sh").read_text(encoding="utf-8")
            for job in sum(program["desks"], []):
                with self.subTest(name, job=job):
                    self.assertRegex(steps, rf"(?m)^{job}\(\)")


class Files(Folder):
    def test_what_people_can_take_is_the_book_of_the_story(self):
        plan.write(self.folder)
        made = sorted(file.name for file in self.folder.iterdir())
        self.assertEqual(made, sorted(file.name for file in PUBLIC.glob("*.csv")))
        for name in made:
            with self.subTest(name):
                self.assertEqual((PUBLIC / name).read_text(encoding="utf-8"), (self.folder / name).read_text(encoding="utf-8"))
        self.assertEqual(check.book(check.table(PUBLIC / "book.csv")), {"rows": 40, "lost": [], "traps": []})


class Bringing(unittest.TestCase):
    """check.book, which counts the cells that are lost."""
    def after(self, **changes):
        """The book, after every cell of these columns went through a change."""
        found = check.book([{name: changes.get(name.replace(" ", "_"), str)(text) for name, text in row.items()} for row in plan.rows()])
        return len(found["lost"]), len(found["traps"])

    def test_another_way_to_write_the_same_is_no_loss(self):
        self.assertEqual(self.after(Came_in=lambda day: plan.day(day).strftime("%m/%d/%Y"), Price=lambda text: text.replace(",", ""), Note=lambda text: text.replace("\n", "\r\n")), (0, 0))

    def test_numbers_that_lose_their_zeros_are_lost(self):
        self.assertEqual(self.after(Ticket=lambda text: f"{float(text):.2f}"), (40, 1))
        self.assertEqual(self.after(Phone=lambda text: text.lstrip("+0")), (40, 2))

    def test_two_versions_that_become_one_are_both_lost(self):
        same = sum(row["Firmware"] in ("1.1", "1.10") for row in plan.rows())
        self.assertEqual(self.after(Firmware=lambda text: f"{float(text):.2f}"), (same, 1))

    def test_a_day_in_the_wrong_month_is_lost_even_if_it_looks_fine(self):
        def american(text):
            day, month, year = text.split("/")
            return f"{year}-{day}-{month}" if int(day) <= 12 else ""
        lost, traps = self.after(Came_in=american)
        empty = sum(american(row["Came in"]) == "" for row in plan.rows())
        said = MEASURED["bring"]["chosen"]["teable"]
        self.assertEqual((lost, traps, empty, lost - empty), (said["lost"], said["traps"], said["empty"], said["another_month"]))

    def test_an_empty_price_that_becomes_0_is_lost(self):
        self.assertEqual(self.after(Price=lambda text: text or "0"), (sum(not row["Price"] for row in plan.rows()), 1))

    def test_another_number_or_a_longer_text_is_lost(self):
        self.assertEqual(self.after(Price=lambda text: text.replace("1,250.00", "1.00")), (1, 1))
        self.assertEqual(self.after(Phone=lambda text: text + "9"), (40, 2))

    def test_a_missing_row_is_no_result(self):
        self.assertEqual(check.book(list(plan.rows())[1:]), {"rows": 39, "lost": None, "traps": None})


class Shop(Folder):
    """check.shop, which reads the four tables of Teable."""
    def tables(self, **other):
        """The four tables as they should be at the end."""
        book, truth = list(plan.rows()), plan.answers()
        for row in book:
            row |= {name: value for (ticket, name), value in check.DRAGGED.items() if ticket == row["Ticket"]} | {"Bill": row["Price"], "Photo": ""}
        tables = {
            "book": [*book, dict.fromkeys(book[0], "") | check.SENT | {"Photo": "bolt.jpg (http://localhost)"}],
            "robots": [{"Robot": robot, "Owner": owner, "Picture": f"{robot.lower()}.jpg (http://localhost)", "book": ", ".join(row["Ticket"] for row in book if row["Robot"] == robot)}
                       for robot, (_, _, owner) in plan.ROBOTS.items()],
            "owners": [{"Owner": owner, "Owed": truth["owed_by"].get(owner, 0), "robots": ", ".join(robot for robot, row in plan.ROBOTS.items() if row[2] == owner)} for owner in plan.OWNERS],
            "parts": [{"Part": part, "Left": left} for part, left in truth["left"].items()]}
        for name, rows in tables.items():
            write(self.folder / f"{name}.csv", other.get(name, lambda rows: rows)(rows))
        return check.shop(self.folder)

    def test_a_finished_shop_bears_out_every_claim(self):
        claims = self.tables()
        self.assertEqual(yes(claims), set(claims))

    def test_a_company_without_its_robots_is_noticed(self):
        def smith(rows):
            return [row | ({"robots": "", "Owed": 0} if row["Owner"].startswith("Smith") else {}) for row in rows]
        claims = self.tables(owners=smith)
        self.assertEqual(set(claims) - yes(claims), {"12 owners, each with its robots", "what each of them owes"})

    def test_each_claim_falls_when_its_cell_is_wrong(self):
        for name, place, wrong, claim in (
                ("robots", 0, {"book": "0006"}, "24 robots, each with its repairs"), ("robots", 1, {"Owner": "Tom Reed"}, "each robot has its owner"),
                ("robots", 2, {"Picture": "bolt.jpg"}, "each robot has its picture"), ("owners", 0, {"Owed": 1}, "what each of them owes"),
                ("parts", 9, {"Left": 1}, "what is left on the shelf"), ("book", 4, {"Bill": "1"}, "the price of each finished repair"),
                ("book", 40, {"Fault": "Bolt again."}, "one form, as the customer wrote it"), ("book", 40, {"Photo": "nan.jpg"}, "one form, as the customer wrote it")):
            with self.subTest(claim, wrong=wrong):
                claims = self.tables(**{name: lambda rows: [row | (wrong if number == place else {}) for number, row in enumerate(rows)]})
                self.assertEqual(set(claims) - yes(claims), {claim})

    def test_a_cell_that_changed_beside_the_dragged_ones_is_noticed(self):
        claims = self.tables(book=lambda rows: [row | ({"Status": "Ready"} if row["Ticket"] == "0035" else {}) for row in rows])
        self.assertEqual(set(claims) - yes(claims), {"40 repairs, with 16 columns and two changes"})


class Grist(Folder):
    """check.grist, which reads Grist's own file."""
    def base(self, **other):
        book, truth = list(plan.rows()), plan.answers()
        at = {name: {key: place for place, key in enumerate(table, 1)} for name, table in (("Robots", plan.ROBOTS), ("Owners", plan.OWNERS), ("Parts", plan.PARTS))}
        tables = {
            "Book": [{"Ticket": row["Ticket"], "Robot": at["Robots"][row["Robot"]], "Owner": at["Owners"][row["Owner"]], "Bill": check.number(row["Price"]),
                      "Parts": json.dumps([at["Parts"][part] for part in plan.split(row["Parts"])]) if row["Parts"] else None} for row in book],
            "Robots": [{"Robot": robot, "Serial": serial, "Firmware": firmware, "Owner": at["Owners"][owner]} for robot, (serial, firmware, owner) in plan.ROBOTS.items()],
            "Owners": [{"Owner": owner, "Phone": phone} for owner, phone in plan.OWNERS.items()],
            "Parts": [{"Part": part} for part in plan.PARTS],
            "Book_summary_Owner_Paid": [{"Owner": at["Owners"][owner], "Paid": "no", "Price": money} for owner, money in truth["owed_by"].items()],
            "Book_summary_Parts": [{"Parts": at["Parts"][part], "A": left} for part, left in truth["left"].items()]}
        file = self.folder / f"{len(list(self.folder.iterdir()))}.grist"
        base = sqlite3.connect(file)
        for name, rows in tables.items():
            rows = other.get(name, lambda rows: rows)(rows)
            base.execute(f"create table {name} (id integer primary key, {', '.join(rows[0])})")
            base.executemany(f"insert into {name} values (null, {', '.join('?' * len(rows[0]))})", [tuple(row.values()) for row in rows])
        base.commit()
        base.close()
        return check.grist(file)

    def test_a_finished_file_bears_out_every_claim(self):
        claims = self.base()
        self.assertEqual(yes(claims), set(claims))

    def test_each_claim_falls_when_its_cell_is_wrong(self):
        for name, wrong, claim in (
                ("Book", {"Robot": 1}, "40 repairs, each with its robot and owner"), ("Book", {"Parts": "[2]"}, "each repair has its parts"),
                ("Robots", {"Firmware": "1.10"}, "24 robots, each with its owner"), ("Owners", {"Phone": "1632960017"}, "12 owners, each with a phone"),
                ("Book_summary_Owner_Paid", {"Price": 1}, "what each of them owes"), ("Book_summary_Parts", {"A": 1}, "what is left on the shelf"),
                ("Book", {"Bill": 1}, "the price of each finished repair")):
            with self.subTest(claim):
                claims = self.base(**{name: lambda rows: [rows[0] | wrong, *rows[1:]]})
                self.assertEqual(set(claims) - yes(claims), {claim})


class Letters(Folder):
    """letters.py keeps each letter, and check.post reads them."""
    def send(self, *rows):
        keep = letters.Keep(self.folder / "box")
        for to, subject in rows:
            asyncio.run(keep.handle_DATA(None, None, Thing(rcpt_tos=[to], content=f"Subject: {subject}\r\n\r\nCome and fetch your robot.\r\n".encode())))
        return yes(check.post(self.folder / "box", ["Moss", "Nib"]))

    def test_both_owners_got_one(self):
        self.assertEqual(self.send(("per@example.org", "Moss is ready"), ("bo@example.org", "Nib is ready")), {"every owner got a letter", "and nobody else did"})
        self.assertEqual(sorted(file.name for file in (self.folder / "box").iterdir()), ["1.eml", "2.eml"])

    def test_a_letter_to_two_people_keeps_both_addresses(self):
        asyncio.run(letters.Keep(self.folder).handle_DATA(None, None, Thing(rcpt_tos=["per@example.org", "bo@example.org"], content=b"Subject: Hello\r\n\r\n")))
        self.assertEqual((self.folder / "1.eml").read_bytes(), b"X-Sent-To: per@example.org, bo@example.org\r\nSubject: Hello\r\n\r\n")

    def test_a_forgotten_one_is_noticed(self):
        self.assertEqual(self.send(("per@example.org", "Moss is ready")), {"and nobody else did"})

    def test_a_letter_too_many_is_noticed(self):
        good = ("per@example.org", "Moss is ready"), ("bo@example.org", "Nib is ready")
        for more in (good[0], ("bo@example.org", "Moss is ready")):
            with self.subTest(more):
                self.assertEqual(self.send(*good, more), {"every owner got a letter"})
                for file in (self.folder / "box").iterdir():
                    file.unlink()


class Robots(unittest.TestCase):
    """robots.py, which Blender runs."""
    def test_every_robot_has_its_own_paint_and_its_own_fault(self):
        self.assertEqual(set(robots.PAINT), set(plan.ROBOTS))
        self.assertEqual(len({paint for paint, _ in robots.PAINT.values()}), len(plan.ROBOTS))
        for name in plan.ROBOTS:
            with self.subTest(name):
                robot = mock.MagicMock()
                robots.fault(name, robot)
                self.assertTrue({call[0] for call in robot.method_calls} & {"turn", "move", "scale", "hide", "paint", "rust", "hole"})
        self.assertRaises(SystemExit, robots.fault, "Nobody", mock.MagicMock())

    def test_what_the_article_says_about_a_robot_is_what_is_drawn(self):
        for name, asked, done in (
                ("Duke", mock.call.leg("L"), lambda robot: mock.call.hide(robot.leg.return_value)), ("Null", mock.call.some("head-pupil"), lambda robot: mock.call.hide(robot.some.return_value)),
                ("Biscuit", mock.call.head(), lambda robot: mock.call.down(robot.head.return_value)), ("Otto", mock.call.all(), lambda robot: mock.call.down(robot.all.return_value)),
                ("Bolt", mock.call.arm("L"), lambda robot: mock.call.down(robot.arm.return_value))):
            with self.subTest(name):
                robot = mock.MagicMock()
                robots.fault(name, robot)
                self.assertIn(asked, robot.method_calls)
                self.assertIn(done(robot), robot.method_calls)

    def test_a_colour_on_the_screen_becomes_light(self):
        for made, known in zip(robots.light("ff8000"), (1, 0.2159, 0, 1), strict=True):
            self.assertAlmostEqual(made, known, delta=0.001)


class Pictures(Folder):
    """pictures.py, which shows what came out."""
    def test_the_chart_has_an_orange_square_for_each_cell_that_is_lost(self):
        file = self.folder / "book.csv"
        write(file, [row | {"Ticket": row["Ticket"].replace("000", "")} for row in plan.rows()])      # only the tickets 1 to 9
        with mock.patch.object(pictures, "save"), mock.patch("builtins.print"), mock.patch.object(pictures.ImageDraw, "Draw") as draw:
            pictures.lost([("A program", "just opened", file)])
        pen = draw.return_value
        colours = [call.args[2] for call in pen.rounded_rectangle.call_args_list]
        self.assertEqual((len(colours), colours.count(pictures.TELLS)), (640, 9))
        self.assertEqual(colours[::16], [pictures.TELLS] * 9 + ["#2b2b30"] * 31)      # the ticket is the first cell of each repair
        self.assertEqual([call.args[1] for call in pen.text.call_args_list], ["A program", "9 lost", "just opened"])

    def test_only_a_robot_without_a_letter_gets_a_cross(self):
        keep = letters.Keep(self.folder)
        asyncio.run(keep.handle_DATA(None, None, Thing(rcpt_tos=["per@example.org"], content=b"Subject: Moss is ready\r\n\r\n")))
        with mock.patch.multiple(pictures, save=mock.DEFAULT, tarfile=mock.DEFAULT, io=mock.DEFAULT), mock.patch("builtins.print") as said, \
                mock.patch.object(pictures.ImageDraw, "Draw") as draw, mock.patch.object(pictures.Image, "open") as face:
            face.return_value.convert.return_value = Thing(width=960, height=720, crop=mock.MagicMock())
            pictures.post([("A program", "The short way", self.folder, ("Moss", "Nib"))])
        self.assertEqual([call.args for call in said.call_args_list], [("A program", "Moss", "got a letter"), ("A program", "Nib", "was forgotten")])
        lines = [call.args[1] for call in draw.return_value.line.call_args_list]
        self.assertEqual(lines, [pictures.LAMP, pictures.TELLS, pictures.TELLS])


class Article(unittest.TestCase):
    def test_everything_that_came_out_is_written_down(self):
        self.assertTrue(all("came_out" in MEASURED[step["id"]] for step in TRIED["steps"]))
        self.assertEqual([step["id"] for step in TRIED["steps"] if not MEASURED[step["id"]]["came_out"]], ["bring"])
        self.assertEqual(ARTICLE.count("\ntried = "), len(TRIED["steps"]))

    def test_the_measurements_fit_the_plan(self):
        truth, bring = plan.answers(), MEASURED["bring"]
        self.assertEqual((MEASURED["sum"]["owed"], MEASURED["sum"]["owners_who_owe"]), (truth["owed"], len(truth["owed_by"])))
        self.assertEqual(MEASURED["sum"]["teable_said_at_first"], truth["owed"] - truth["owed_by"]["Smith, Jones & Co."])
        self.assertEqual(sum(bring["offered"]["teable"]["columns"].values()), bring["offered"]["teable"]["lost"])
        self.assertEqual(MEASURED["board"]["columns"], [[row["Status"] for row in plan.rows()].count(status) for status in ("Waiting", "On the bench", "Ready", "Collected")])

    def test_it_says_what_was_measured(self):
        bring, message = MEASURED["bring"], MEASURED["message"]
        offered, chosen = bring["offered"]["teable"], bring["chosen"]["teable"]
        ada = sum(row["Owner"] == "Ada Kettle" for row in plan.rows())
        self.assertEqual((ada, message["two_at_once"]), (5, {"baserow": 1, "baserow_with_iterate": 2, "apitable": 2}))
        for words in (f"APITable: {bring['offered']['apitable']['lost']} lost. Teable: {offered['lost']} lost, then {bring['plain']['teable']['lost']} with one switch off, then {bring['in_two_steps']['teable']['lost']} with",
                      f"## {offered['lost']} cells say something else", f"{chosen['empty']} days were left empty", f"the other {chosen['another_month']} had moved to another month",
                      f"{plan.answers()['owed']:.0f} euros, from seven owners", f"Teable said {MEASURED['sum']['teable_said_at_first']:.0f}", "is written five times",
                      f"Ada Kettle owes {plan.answers()['owed_by']['Ada Kettle']:.2f} euros", "in front of four cells"):
            self.assertIn(words, ARTICLE)


if __name__ == "__main__":
    unittest.main()
