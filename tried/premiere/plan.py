"""The plan of the film: every cut, every sentence, and the mistakes that prepare.sh plants. Written before any editor was started.

One picture of a source is one picture of the film, which has 24 a second. Nothing in between is made up."""

RATE = 24
PICTURES = 1488  # 62 seconds

# Each clip begins at its picture "from" and stays for "pictures". The one after a "soft" clip fades in for a second, half of it before
# the cut and half after.
CUTS = [
    {"clip": "stars", "from": 40, "pictures": 192, "soft": True},
    {"clip": "spain", "from": 20, "pictures": 240},
    {"clip": "sea", "from": 30, "pictures": 84, "soft": True},
    {"clip": "dawn", "from": 30, "pictures": 120},
    {"clip": "italy", "from": 6, "pictures": 84},
    {"clip": "cities", "from": 150, "pictures": 96},
    {"clip": "storm", "from": 14, "pictures": 132, "soft": True},
    {"clip": "aurora", "from": 24, "pictures": 180},
    {"clip": "nile", "from": 4, "pictures": 108},
    {"clip": "sunrise", "from": 8, "pictures": 108, "soft": True},
    {"clip": "day", "from": 60, "pictures": 144},
]

# What is said, and the picture of the film where each sentence begins. In the recording a "slip" comes right before its sentence, and a
# "pause" is so many seconds of silence. "sounds" is the same text in the letters that the voice reads, one group for each word: misaki
# made them, and we read them through.
SAID = [
    {"at": 140, "text": "This is one night on Earth, seen from the Space Station.", "sounds": "ðˌɪs ɪz wˈʌn nˈIt ˌɔn ˈɜɹθ, sˈin fɹʌm ðə spˈAs stˈAʃən."},
    {"at": 264, "slip": "It flies fourteen hundred kilometres above us.", "slip_sounds": "ˌɪt flˈIz fˌɔɹtˈin hˈʌndɹəd kəlˈɑməTəɹz əbˈʌv ˌʌs.",
     "text": "It flies four hundred kilometres above us, and circles the planet about every ninety minutes.",
     "sounds": "ˌɪt flˈIz fˈɔɹ hˈʌndɹəd kəlˈɑməTəɹz əbˈʌv ˌʌs, ænd sˈɜɹkᵊlz ðə plˈænət əbˈWt ˈɛvəɹi nˈIndi mˈɪnəts."},
    {"at": 534, "text": "So its crew can see sixteen sunrises in a day.", "sounds": "sˌO ɪts kɹˈu kæn sˈi sˌɪkstˈin sˈʌnɹˌIzᵻz ɪn ɐ dˈA.", "pause": 4.0},
    {"at": 648, "slip": "The yellow webs.", "slip_sounds": "ðə jˈɛlO wˈɛbz.", "text": "The yellow webs are cities.", "sounds": "ðə jˈɛlO wˈɛbz ɑɹ sˈɪTiz."},
    {"at": 840, "text": "The blue flashes are thunderstorms.", "sounds": "ðə blˈu flˈæʃᵻz ɑɹ θˈʌndəɹstˌɔɹmz."},
    {"at": 956, "text": "And the green curtain is the aurora: particles from space, hitting the air high above the ground.",
     "sounds": "ˌænd ðə ɡɹˈin kˈɜɹtᵊn ɪz ði əɹˈɔɹə: pˈɑɹTəkᵊlz fɹʌm spˈAs, hˈɪTɪŋ ði ˈɛɹ hˈI əbˈʌv ðə ɡɹˈWnd."},
    {"at": 1150, "text": "Then the sun comes up, for the first time today.", "sounds": "ðˈɛn ðə sˈʌn kˈʌmz ˌʌp, fɔɹ ðə fˈɜɹst tˈIm tədˈA."},
    {"at": 1246, "text": "Everything you see and hear was put together with programs that are free for everyone.",
     "sounds": "ˈɛvəɹiθˌɪŋ ju sˈi ænd hˈɪɹ wʌz pˌʊt təɡˈɛðəɹ wɪð pɹˈOɡɹˌæmz ðæt ɑɹ fɹˈi fɔɹ ˈɛvɹiwən."},
]
VOICE = {"am_michael": 0.5, "am_puck": 0.5}  # two of Kokoro's voices, half and half
SPEED = 0.8

# The raw clips: which film they are from, its first and last picture, and how far down 1080 lines are cut out of the higher picture (the
# middle, if nothing is said). The storm is 94 photos, each shown twice.
RAW = {
    "stars": ("Stars-ISS_2018-10.mp4", 150, 429),
    "spain": ("BalearicSea-LakeTurkana.mp4", 189, 484, 60),
    "sea": ("BalearicSea-LakeTurkana.mp4", 605, 779, 60),
    "dawn": ("Canada-night_2018-09.mp4", 800, 999),
    "italy": ("Ireland-to-Egypt_op-flow.mp4", 464, 559),
    "cities": ("aurBorealis_ISS_20170928.mp4", 672, 1039),
    "storm": ("lightningstorms_iss_20120218_IMAGERY.zip", 0, 187),
    "aurora": ("slights_iss_20170817.mp4", 92, 319),
    "nile": ("Ireland-to-Egypt_op-flow.mp4", 658, 775),
    "sunrise": ("Canada-night_2018-09.mp4", 1216, 1349),
    "day": ("WestAfrica-Alps_2017-12.mp4", 1185, 1489),
}

WRONG = {"spain": (0.55, 0.70, 0.95)}  # red, green and blue times this: too blue and too dark
HUM = -46.0   # dB below full scale: 50 Hz, with a quieter 100 and 150 Hz
HISS = -52.0  # white noise
RAMP = (200, 328)  # the grey ramp goes through these ten-bit values, so it has 128 steps
