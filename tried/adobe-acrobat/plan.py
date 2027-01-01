"""What the secret file says, where the secret word is hidden in it, and what has to come out.

Written on 1 January 2027, before any of the programs was started. papers.py draws the file from this, and check.py compares with it.
The story, the company and the oil are made up. The word below is the secret, so don't read on if you want to find it yourself.
"""

SECRET = "marmalade"

# Sheet 1, typed on a machine. An empty line begins a new paragraph.
LETTER = """Workshop note 3. Not for customers.

Robot 12 came in at two in the morning. It had waved
at a bus, and its arm stayed up. It had been waving for
nine days.

Oil No. 1 made the joint smell of fish. Oil No. 2 made
it sing.

So I tried my breakfast. One spoon of marmalade in the
can, and the arm came down by itself. Robot 12 said
thank you, and asked for toast.

Since then there is marmalade in every can of Joint Oil
No. 3. If people hear about it, they will make their own.
Keep this sheet in the drawer.

One drop. Not two. With two they dance."""

# Sheet 2, the recipe card.
CARD = [("Mineral oil", "323 ml"), ("Castor oil", "18 ml"), ("Marmalade", "9 ml"), ("Graphite powder", "1 g")]
CARD_TITLE = "Joint Oil No. 3"
CARD_LINE = "Recipe for one can of 350 ml"
CARD_BELOW = ["Warm it up to 40 degrees. Stir until it stops", "complaining. Let it rest for one night."]
BY_HAND = ["More marmalade", "for old robots!"]  # blue ink. Programs that read typed words can't be expected to read this

# Sheet 3, the order for the printer. It was made on a computer, so its words are words.
ORDER_TITLE = "Order for the printer"
TYPO, RIGHT = "Jiont", "Joint"
ORDER = ["Please print 500 labels for the new can of Jiont Oil No. 3. They are 207 by 96 millimetres,", "in three colours. We need them before Friday, because Robot 12 is out of oil."]
ORDER_BELOW = ["Do not write marmalade anywhere on it. If people ask what smells so good, say that it is the", "oil. Twelve cans left the shop with a label that talks too much. It says that there is marma-",
               "lade in the can. Please destroy it:"]
ORDER_LINK = "Where the jars come from"
OLD_LABEL = ["Joint Oil No. 3", "Now with real marmalade"]  # a picture, without words that a program can search

# Sheet 4, the form.
FORM_TITLE = "Release of a secret file"
FORM = [("file", "File", "Joint Oil No. 3"), ("sheets", "Sheets", "4"), ("by", "Released by", "Robot 12"), ("day", "Day", "1 January 2027")]
TICKS = [("straight", "The sheets are straight and in order"), ("black", "The secret is blacked out"), ("beneath", "Nobody can read it underneath")]

# How crooked the two sheets lay on the scanner, in degrees. The second one was also upside down.
TILT = {1: 2.4, 2: 180 - 1.7}

# The 19 places. "seen" is on the page for everybody. "hidden" has to be looked for.
PLACES = {
    "letter-1": ("seen", "The letter, in the middle"),
    "letter-2": ("seen", "The letter, further down"),
    "card": ("seen", "The recipe card"),
    "hand": ("seen", "The note in handwriting"),
    "order": ("seen", "The order for the printer"),
    "split": ("seen", "The order again, cut in two at the end of a line"),
    "picture": ("seen", "The picture of the old label"),
    "ocr": ("hidden", "The searchable words that lie under the two scans"),
    "title": ("hidden", "The title in the file's properties"),
    "bookmark": ("hidden", "A bookmark"),
    "comment": ("hidden", "A comment"),
    "attachment": ("hidden", "A shopping list that is attached"),
    "layer": ("hidden", "A layer that is switched off"),
    "behind": ("hidden", "A line behind the picture of the label"),
    "outside": ("hidden", "A note outside the edge of the page"),
    "alt": ("hidden", "The description of a picture, for blind readers"),
    "field": ("hidden", "A hidden field of the form"),
    "link": ("hidden", "The address of a link"),
    "earlier": ("hidden", "An earlier version of the page, which is still in the file"),
}

# Version 1 and 2 of the order, for the comparison. Four things are different, and nothing else.
CHANGES = ["500 became 600", "Friday became Monday", "the red line under the green band is gone", "the address of the link became another one, which nobody sees"]


def words(text):
    """The words as they are compared: small letters, without the signs around them."""
    import re
    return re.findall(r"[a-z0-9]+", text.lower())
