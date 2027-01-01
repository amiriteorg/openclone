"""The book of a repair shop for tin robots, as one spreadsheet, and every answer that it holds.

    python3 plan.py folder    writes book.csv, as the shop kept it, parts.csv, the shelf, and post.csv, for the step that writes an email

Nobody in it is real. The phone numbers belong to nobody: https://en.wikipedia.org/wiki/Fictitious_telephone_number
"""

import csv
import datetime
import pathlib
import sys

HOUR = 40  # what an hour of work costs
OWNERS = {  # and their phones
    "Ada Kettle": "01632960017", "Zoë Ångström": "+441632960018", "Łucja Nowak": "01632960023", "Seán O'Brien": "01632960031",
    "Smith, Jones & Co.": "01632960040", "Ivy Marsh": "01632960052", "Tom Reed": "01632960066", "Museum of Moving Things": "01632960071",
    "Noor Haddad": "01632960078", "Per Lind": "01632960085", "Grace Poole": "01632960090", "Bo Winter": "01632960099"}
MAIL = dict(zip(OWNERS, [f"{name}@example.org" for name in "ada zoe lucja sean smith ivy tom museum noor per grace bo".split()]))  # nobody gets this post
PARTS = {  # price, how many were bought
    "Spring": (4, 20), "Ear": (9.5, 6), "Eye": (12, 8), "Arm": (38, 5), "Leg": (42, 4), "Key": (15, 5), "Rivets": (2.5, 30), "Paint": (18, 9),
    "Aerial": (7, 4), "Gauge": (24, 3)}
ROBOTS = {  # serial number, firmware, owner. What is wrong with each one now is in NOW, and robots.py draws it
    "Bolt": ("20391", "1.1", "Ada Kettle"), "Null": ("12E5", "1.10", "Zoë Ångström"), "Nan": ("00417", "1.1", "Ada Kettle"),
    "True": ("20388", "2.0", "Tom Reed"), "Rusty": ("00093", "1.0", "Grace Poole"), "Pepper": ("20402", "1.9", "Łucja Nowak"),
    "Mabel": ("20415", "1.10", "Ivy Marsh"), "Otto": ("00688", "1.2", "Per Lind"), "Biscuit": ("20377", "1.1", "Seán O'Brien"),
    "Duke": ("00951", "1.3", "Smith, Jones & Co."), "Fig": ("20420", "2.0", "Noor Haddad"), "Gus": ("20356", "1.1", "Bo Winter"),
    "Hazel": ("20399", "1.9", "Ivy Marsh"), "Ivo": ("20431", "2.1", "Łucja Nowak"), "Juno": ("20408", "1.10", "Noor Haddad"),
    "Kit": ("20411", "1.9", "Tom Reed"), "Lottie": ("20384", "1.1", "Grace Poole"), "Moss": ("00702", "1.2", "Per Lind"),
    "Nib": ("20436", "2.1", "Bo Winter"), "Olive": ("20395", "1.1", "Seán O'Brien"), "Pip": ("20440", "2.0", "Zoë Ångström"),
    "Queenie": ("900719925474099312", "1.0", "Museum of Moving Things"), "Tock": ("00815", "1.3", "Museum of Moving Things"),
    "Echo": ("20427", "2.0", "Smith, Jones & Co.")}

# Ticket, robot, came in, to be collected, status, what is wrong, parts, screw, hours, paid, note. The price follows from the hours and the parts.
# PAST is done and gone. NOW stands in the shop: all 24 robots at once, and each has one card on the board.
PAST = [
    (1, "Otto", "05/10/2026", "2026-10-09", "Falls over when it waves", "Spring", "6-32", 1.5, "yes", ""),
    (2, "Kit", "06/10/2026", "2026-10-14", "Winds down after ten steps", "Key, Spring", "4-40", 2, "yes", "Key was from a clock"),
    (3, "Mabel", "12/10/2026", "2026-10-16", "Lost an ear in a hedge", "Ear", "6-32", 0.5, "yes", ""),
    (4, "Duke", "15/10/2026", "2026-10-23", "Walks in circles", "Leg, Rivets", "1/4-20", 3, "yes", ""),
    (5, "Queenie", "19/10/2026", "2026-11-20", "Dropped by a school class", "Arm, Eye", "1/4-20", 30, "yes", "The dent is part of history now, says the museum"),
    (6, "Bolt", "02/11/2026", "2026-11-06", "Arm is loose", "Rivets", "10-24", 0.5, "yes", ""),
    (7, "Nan", "03/11/2026", "2026-11-12", 'Says "ow" when it sits', "Spring", "6-32", 1, "yes", ""),
    (8, "Lottie", "05/11/2026", "2026-11-13", "Neck squeaks", "Spring", "6-32", 0.5, "yes", "=) since the new spring"),
    (9, "Hazel", "09/11/2026", "2026-11-17", "Chewed by a dog", "Ear, Paint", "4-40", 2.5, "yes", ""),
    (10, "Pip", "10/11/2026", "2026-11-18", "Too loud", "", "3/8", 0.5, "no", "Turned the knob. That was all"),
    (11, "Juno", "16/11/2026", "2026-11-25", "Aerial bent in a door", "Aerial", "6-32", 0.5, "yes", ""),
    (12, "Bolt", "17/11/2026", "2026-11-27", "Arm is loose again", "Spring, Rivets", "10-24", 1, "no", "Same arm as in ticket 6"),
    (13, "Gus", "23/11/2026", "2026-12-04", "Paint comes off", "Paint", "3/8", 6, "yes", ""),
    (14, "Echo", "25/11/2026", "2026-12-08", "Answers questions nobody asked", "", "4-40", 1, "no", ""),
    (15, "Moss", "01/12/2026", "2026-12-11", "Gauge stuck at full", "Gauge", "6-32", 1.5, "yes", ""),
    (16, "Tock", "02/12/2026", "2026-12-15", "Runs four minutes slow", "Spring", "4-40", 2, "no", "Send the bill to the museum"),
]
NOW = [
    (17, "Bolt", "03/12/2026", "2027-01-05", "On the bench", "Left arm came off", "Arm, Rivets", "10-24", 2, "no", "Third time. Ask Ada what it does all day"),
    (18, "Null", "03/12/2026", "2027-01-06", "On the bench", "Sees nothing", "Eye", "4-40", 1, "no", "It says its name is a mistake"),
    (19, "Nan", "04/12/2026", "2027-01-05", "Ready", "Head is on backwards", "Spring", "6-32", 1.5, "no", ""),
    (20, "True", "07/12/2026", "2027-01-07", "Ready", "Aerial bent", "Aerial", "6-32", 0.5, "yes", ""),
    (21, "Rusty", "07/12/2026", "2027-01-22", "Waiting", "Left out in the rain since May", "Paint, Rivets", "1/4-20", None, "no", "Dry it first.\nThen sand it."),
    (22, "Pepper", "08/12/2026", "2027-01-08", "Ready", "Lost an eye", "Eye", "4-40", 1, "yes", ""),
    (23, "Mabel", "08/12/2026", "2027-01-11", "On the bench", "Boils over", "Gauge", "6-32", 1, "no", ""),
    (24, "Otto", "09/12/2026", "2027-01-12", "Waiting", "Can't get up", "Spring", "6-32", None, "no", ""),
    (25, "Biscuit", "10/12/2026", "2027-01-13", "On the bench", "Head came off at breakfast", "Spring, Rivets", "1/4-20", 1.5, "no", "Head is in the blue box"),
    (26, "Duke", "10/12/2026", "2027-01-14", "Waiting", "Lost a leg", "Leg", "1/4-20", None, "no", ""),
    (27, "Fig", "11/12/2026", "2027-01-08", "Ready", "Squints", "", "4-40", 0.5, "no", ""),
    (28, "Gus", "14/12/2026", "2027-01-27", "Waiting", "Wants a colour", "Paint", "3/8", None, "no", ""),
    (29, "Hazel", "14/12/2026", "2027-01-13", "Ready", "Lost its teeth", "Rivets", "4-40", 1, "no", ""),
    (30, "Ivo", "15/12/2026", "2027-01-15", "On the bench", "Can't put its arms down", "Spring", "10-24", 0.5, "no", ""),
    (31, "Juno", "15/12/2026", "2027-01-12", "Ready", "One ear missing", "Ear", "6-32", 0.5, "yes", ""),
    (32, "Kit", "16/12/2026", "2027-01-18", "Waiting", "Nobody can find the key", "Key", "4-40", None, "no", "Look behind the sofa 🔑"),
    (33, "Lottie", "17/12/2026", "2027-01-19", "On the bench", "Neck won't go back in", "Spring", "6-32", 1, "no", ""),
    (34, "Moss", "17/12/2026", "2027-01-20", "Waiting", "Legs are stuck inside", "Spring", "1/4-20", None, "no", ""),
    (35, "Nib", "18/12/2026", "2027-01-21", "Waiting", "Stares at the cat", "", "4-40", None, "no", ""),
    (36, "Olive", "18/12/2026", "2027-01-14", "Ready", "Leans to one side", "Leg", "1/4-20", 2, "no", ""),
    (37, "Pip", "21/12/2026", "2027-01-15", "Ready", "Went through the wash", "Spring", "3/8", 1, "no", ""),
    (38, "Queenie", "21/12/2026", "2027-01-29", "Waiting", "Should shine for the opening", "Paint", "1/4-20", None, "no", ""),
    (39, "Tock", "22/12/2026", "2027-01-26", "Waiting", "Gauge fell out", "Gauge", "6-32", None, "no", ""),
    (40, "Echo", "22/12/2026", "2027-01-25", "Waiting", "Head hangs", "Spring", "6-32", None, "no", ""),
]
COLUMNS = ["Ticket", "Robot", "Serial", "Firmware", "Owner", "Phone", "Came in", "Collect", "Status", "Fault", "Parts", "Screw", "Hours", "Price", "Paid", "Note"]


def price(parts, hours):
    return hours * HOUR + sum(PARTS[part][0] for part in split(parts))


def split(parts):
    return [part for part in parts.split(", ") if part]


def rows():
    """The book, line by line, as text. That is all a CSV file has."""
    for ticket, robot, came, collect, status, fault, parts, screw, hours, paid, note in [(*row[:4], "Collected", *row[4:]) for row in PAST] + NOW:
        serial, firmware, owner = ROBOTS[robot]
        billed = f"{price(parts, hours):,.2f}" if status in ("Ready", "Collected") else ""
        yield dict(zip(COLUMNS, (f"{ticket:04}", robot, serial, firmware, owner, OWNERS[owner], came, collect, status, fault, parts, screw,
                                 "" if hours is None else f"{hours:g}", billed, paid, note)))


# Twenty values that people really write, and that programs like to take for something else: the row, the column, and what goes wrong.
TRAPS = [
    ("0007", "Ticket", "the zeros in front go away"), ("0019", "Phone", "the zero in front goes away"), ("0018", "Phone", "the plus goes away"),
    ("0038", "Serial", "18 digits are more than most programs can count, and the last ones change"), ("0018", "Serial", "12E5 becomes 1200000"),
    ("0018", "Firmware", "1.10 becomes 1.1, which is another version"), ("0017", "Screw", "10-24 becomes the 24th of October"),
    ("0013", "Screw", "3/8 becomes a day in March or August"), ("0018", "Robot", "Null becomes nothing"), ("0020", "Robot", "True becomes a tick"),
    ("0019", "Robot", "Nan becomes \"not a number\""), ("0018", "Came in", "3 December becomes 12 March"), ("0005", "Price", "1,250.00 becomes 1, or only text"),
    ("0022", "Owner", "the Ł breaks"), ("0026", "Owner", "the comma in the name makes two columns"), ("0007", "Fault", "the quotation marks go away"),
    ("0021", "Note", "the second line goes away"), ("0008", "Note", "the smile =) becomes a formula"), ("0032", "Note", "the picture of a key breaks"),
    ("0017", "Price", "nothing becomes 0"),
]


def day(text):
    """A day as the book writes it, in either of its two ways."""
    return datetime.datetime.strptime(text, "%d/%m/%Y" if "/" in text else "%Y-%m-%d").date()


def answers():
    """What the shop wants to know every Monday."""
    book = list(rows())
    done = [(row, float(row["Price"].replace(",", ""))) for row in book if row["Price"]]
    owed = {}
    for row, money in done:
        if row["Paid"] == "no":
            owed[row["Owner"]] = owed.get(row["Owner"], 0) + money
    used = {part: sum(part in split(row["Parts"]) for row in book) for part in PARTS}
    here = [row for row in book if row["Status"] in ("Waiting", "On the bench")]
    return {
        "owed": sum(owed.values()), "owed_by": owed, "left": {part: bought - used[part] for part, (_, bought) in PARTS.items()},
        "billed": sum(money for _, money in done),
        "visits": {robot: sum(row["Robot"] == robot for row in book) for robot in ROBOTS},
        "week": sorted(row["Robot"] for row in book if datetime.date(2027, 1, 11) <= day(row["Collect"]) <= datetime.date(2027, 1, 15)),
        "longest": min(here, key=lambda row: (day(row["Came in"]), row["Ticket"]))["Robot"],
    }


def post():
    """The 24 robots in the shop with the address of each owner, for the step that writes an email."""
    for row in list(rows())[len(PAST):]:
        yield {"Robot": row["Robot"], "Owner": row["Owner"], "Email": MAIL[row["Owner"]], "Status": row["Status"]}


def write(folder):
    folder = pathlib.Path(folder)
    with (folder / "post.csv").open("w", newline="", encoding="utf-8-sig") as file:  # with the mark that Excel puts in front of a CSV file
        out = csv.DictWriter(file, ["Robot", "Owner", "Email", "Status"])
        out.writeheader()
        out.writerows(post())
    with (folder / "book.csv").open("w", newline="", encoding="utf-8") as file:
        out = csv.DictWriter(file, COLUMNS)
        out.writeheader()
        out.writerows(rows())
    with (folder / "parts.csv").open("w", newline="", encoding="utf-8") as file:
        out = csv.writer(file)
        out.writerow(["Part", "Costs", "Bought"])
        out.writerows((part, f"{costs:g}", bought) for part, (costs, bought) in PARTS.items())


if __name__ == "__main__":
    write(sys.argv[1])
