"""Reads what came out of each program and compares it with the book in plan.py, cell by cell.

    python3 check.py book exported.csv    what was lost on the way in and out
    python3 check.py shop folder          the four tables that Teable wrote at the end: links, sums, both drags and the form
    python3 check.py grist Robots.grist   the same links and sums in Grist's own file, which is an SQLite database
    python3 check.py post folder Null …   the letters that left: one for each of these robots, to its owner, and no other
"""

import csv
import datetime
import email
import email.policy
import importlib.util
import json
import pathlib
import re
import sqlite3
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("plan", HERE / "plan.py")
plan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plan)

NUMBERS, DAYS = ("Hours", "Price"), ("Came in", "Collect")
WAYS = ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S.%fZ"]  # how programs write a day


def table(path):
    """A CSV file as a list of rows, each with the names of its columns."""
    with pathlib.Path(path).open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def number(text):
    try:
        return float(text.replace(",", "").replace("€", "").strip())
    except ValueError:
        return None


def days(column):
    """All days of a column. A program writes them all in one way, and only one way fits them all: no month has number 29."""
    for way in WAYS:
        try:
            return [datetime.datetime.strptime(text, way).date() if text else None for text in column]
        except ValueError:
            continue
    return [None] * len(column)


def readable(was, now):
    """Whether the text still says what it said. 20391.00 is still number 20391, but 688.00 isn't 00688."""
    return was == now or re.fullmatch(re.escape(was) + ("0+" if "." in was else r"\.0+"), now) is not None


def book(rows):
    """Compare the rows that came out with the book. A value is kept when it still says the same text, number or day, and when no other value of
    its column became the same: a program that writes 1.1 and 1.10 both as 1.10 has lost both."""
    asked = list(plan.rows())
    lost = []
    if len(rows) != len(asked):
        return {"rows": len(rows), "lost": None, "traps": None}
    for name in plan.COLUMNS:
        was, now = [row[name] for row in asked], [(row.get(name) or "").replace("\r\n", "\n") for row in rows]
        if name in NUMBERS:
            same = [a == b or (a != "" and number(a) == number(b)) for a, b in zip(was, now)]
        elif name in DAYS:
            same = [a == b or plan.day(a) == day for a, b, day in zip(was, now, days(now))]
        else:
            same = [readable(a, b) for a, b in zip(was, now)]
        for row, a, b, fine in zip(asked, was, now, same):
            twins = {x for x, y in zip(was, now) if y == b and x != a} if name not in NUMBERS + DAYS else set()
            if not fine or twins:
                lost.append((row["Ticket"], name, a, b))
    gone = {(ticket, name) for ticket, name, _, _ in lost}
    return {"rows": len(rows), "lost": lost, "traps": [(ticket, name, why) for ticket, name, why in plan.TRAPS if (ticket, name) in gone]}


# What changed after the file came in: two drags, and one form that a customer filled in.
DRAGGED = {("0018", "Status"): "Ready", ("0039", "Collect"): "2027-01-27"}
SENT = {"Owner": "Ada Kettle", "Phone": "01632960017", "Fault": "Bolt again. The arm is off. I said sorry to it."}


def names(text):
    """The names in a cell that links to several rows. They may be in any order."""
    return sorted(next(csv.reader([text], skipinitialspace=True), []))


def shop(folder):
    """Every claim about the finished shop, and whether the four tables bear it out."""
    folder = pathlib.Path(folder)
    came, robots, owners, parts = (table(folder / f"{name}.csv") for name in ("book", "robots", "owners", "parts"))
    asked, truth = list(plan.rows()), plan.answers()
    for row in asked:
        row.update({name: value for (ticket, name), value in DRAGGED.items() if ticket == row["Ticket"]})
    kept, sent = came[:len(asked)], came[len(asked):]
    left = [name for name in plan.COLUMNS if [row[name] for row in asked] != [row[name].replace("\r\n", "\n") for row in kept]]
    wrong = []  # a cell that says something else than the book with its two changes
    for name in left:
        now = [row[name].replace("\r\n", "\n") for row in kept]
        for row, text, day in zip(asked, now, days(now) if name in DAYS else now):
            same = number(row[name]) == number(text) if name in NUMBERS else plan.day(row[name]) == day if name in DAYS else row[name] == text
            if not same:
                wrong.append((row["Ticket"], name, row[name], text))
    tickets = {robot: [row["Ticket"] for row in asked if row["Robot"] == robot] for robot in plan.ROBOTS}
    return {
        "40 repairs, with 16 columns and two changes": (len(kept) == len(asked) and not wrong, wrong),
        "24 robots, each with its repairs": ({row["Robot"]: names(row["book"]) for row in robots} == tickets and len(robots) == len(tickets), len(robots)),
        "each robot has its owner": ({row["Robot"]: row["Owner"] for row in robots} == {robot: owner for robot, (_, _, owner) in plan.ROBOTS.items()}, ""),
        "each robot has its picture": (all(row["Picture"].startswith(f"{row['Robot'].lower()}.jpg") for row in robots), ""),
        "12 owners, each with its robots": (
            {row["Owner"]: names(row["robots"]) for row in owners}
            == {owner: sorted(robot for robot, (_, _, whose) in plan.ROBOTS.items() if whose == owner) for owner in plan.OWNERS}, len(owners)),
        "what each of them owes": ({row["Owner"]: number(row["Owed"]) for row in owners if number(row["Owed"])} == truth["owed_by"], truth["owed"]),
        "what is left on the shelf": ({row["Part"]: number(row["Left"]) for row in parts} == truth["left"], ""),
        "the price of each finished repair": (all(number(row["Bill"]) == number(row["Price"]) for row in kept if row["Price"]), ""),
        "one form, as the customer wrote it": (
            [{name: row[name] for name in SENT} for row in sent] == [SENT] and sent[0]["Photo"].startswith("bolt.jpg"), len(sent)),
    }


def grist(path):
    """The links and sums in Grist's file. A link is the number of a row in the other table, and a list of links is a list of such numbers."""
    base = sqlite3.connect(f"{pathlib.Path(path).resolve().as_uri()}?mode=ro", uri=True)
    base.row_factory = sqlite3.Row
    came, robots, owners, parts, owes, used = ({row["id"]: row for row in base.execute(f"select * from {name} order by id")}
                                               for name in ("Book", "Robots", "Owners", "Parts", "Book_summary_Owner_Paid", "Book_summary_Parts"))
    base.close()
    asked, truth = list(plan.rows()), plan.answers()
    return {
        "40 repairs, each with its robot and owner": (
            [(row["Ticket"], robots[row["Robot"]]["Robot"], owners[row["Owner"]]["Owner"]) for row in came.values()]
            == [(row["Ticket"], row["Robot"], row["Owner"]) for row in asked], len(came)),
        "each repair has its parts": (
            [[parts[part]["Part"] for part in json.loads(row["Parts"] or "[]")] for row in came.values()] == [plan.split(row["Parts"]) for row in asked], ""),
        "24 robots, each with its owner": (
            {row["Robot"]: (row["Serial"], row["Firmware"], owners[row["Owner"]]["Owner"]) for row in robots.values()} == plan.ROBOTS and len(robots) == 24, len(robots)),
        "12 owners, each with a phone": ({row["Owner"]: row["Phone"] for row in owners.values()} == plan.OWNERS and len(owners) == 12, len(owners)),
        "what each of them owes": (
            {owners[row["Owner"]]["Owner"]: row["Price"] for row in owes.values() if row["Paid"] == "no" and row["Price"]} == truth["owed_by"], truth["owed"]),
        "what is left on the shelf": ({parts[row["Parts"]]["Part"]: row["A"] for row in used.values() if row["Parts"]} == truth["left"], ""),
        "the price of each finished repair": (
            all(row["Bill"] == number(line["Price"]) for row, line in zip(came.values(), asked) if line["Price"]), ""),
    }


def post(folder, robots):
    """One letter for each robot, to the address of its owner and with its name, and no other letter."""
    letters = [email.message_from_bytes(path.read_bytes(), policy=email.policy.default) for path in sorted(pathlib.Path(folder).glob("*.eml"))]
    left = sorted((letter["X-Sent-To"], letter["Subject"]) for letter in letters)
    asked = sorted((plan.MAIL[plan.ROBOTS[robot][2]], f"{robot} is ready") for robot in robots)
    return {
        "every owner got a letter": (not [one for one in asked if one not in left], [one for one in asked if one not in left]),
        "and nobody else did": (not [one for one in left if left.count(one) > 1 or one not in asked], left),
    }


if __name__ == "__main__":
    what, path, *more = sys.argv[1:]
    if what != "book":
        claims = shop(path) if what == "shop" else grist(path) if what == "grist" else post(path, more)
        for claim, (fine, said) in claims.items():
            print("yes" if fine else "NO ", claim, "" if fine else said)
        sys.exit(not all(fine for fine, _ in claims.values()))
    found = book(table(path))
    print(f"{found['rows']} rows, {len(found['lost'])} of {len(plan.COLUMNS) * found['rows']} cells lost, {len(found['traps'])} of {len(plan.TRAPS)} traps")
    for trap in found["traps"]:
        print("  trap:", *trap)
    for name in plan.COLUMNS:
        bad = [(was, now) for _, column, was, now in found["lost"] if column == name]
        if bad:
            print(f"  {name}: {len(bad)} lost, such as {bad[0][0]!r} as {bad[0][1]!r}")
