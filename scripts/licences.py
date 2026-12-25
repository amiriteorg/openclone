"""Decide what a licence text allows, from the text itself.

Hosts label a licence from its best-known file and miss the interesting cases: a project whose
LICENSE says "MIT, except the ee/ directory", or a paid module with its own licence file.
"""

import re

# Licences that let people read the code but restrict what they do with it. Checked first,
# because several of them quote or embed an open source licence.
RESTRICTED = [
    ("Sustainable Use License", r"sustainable use licen[sc]e"),
    ("Business Source License", r"business source licen[sc]e"),
    ("Elastic License", r"elastic licen[sc]e"),
    ("Server Side Public License", r"server side public licen[sc]e"),
    ("Functional Source License", r"functional source licen[sc]e"),
    ("Fair Core License", r"fair core licen[sc]e"),
    ("Fair Use License", r"fair use licen[sc]e"),
    ("Commons Clause", r"commons clause"),
    ("PolyForm", r"polyform"),
    ("Any Source Available License", r"any source available licen[sc]e"),
    ("Open WebUI License", r"open webui licen[sc]e"),
    ("tldraw licence", r"tldraw licen[sc]e"),
    ("community licence with limits", r"community licen[sc]e agreement"),
    # Not "allowed only for noncommercial distribution": that sentence is part of the GPL itself.
    ("non-commercial terms", r"(solely|only) for non-?commercial,? (use|purposes?|evaluation)"),
]

# (identifier, pattern, how far into the text to look). The GPL family quote each other further
# down, so those are matched on the title only.
OPEN = [
    ("CERN-OHL-S-2.0", r"cern open hardware licen[sc]e version 2 - strongly reciprocal", 1500),
    ("CERN-OHL-W-2.0", r"cern open hardware licen[sc]e version 2 - weakly reciprocal", 1500),
    ("CERN-OHL-P-2.0", r"cern open hardware licen[sc]e version 2 - permissive", 1500),
    ("EUPL-1.2", r"european union public licen[sc]e", 1500),
    ("AGPL-3.0", r"gnu affero general public licen[sc]e", 400),
    ("LGPL", r"gnu (lesser|library) general public licen[sc]e", 400),
    ("GPL", r"gnu general public licen[sc]e", 400),
    ("Apache-2.0", r"apache licen[sc]e", None),
    ("MPL-2.0", r"mozilla public licen[sc]e", None),
    ("EPL-2.0", r"eclipse public licen[sc]e", None),
    ("OSL-3.0", r"open software licen[sc]e", None),
    ("AAL", r"attribution assurance licen[sc]e", None),
    ("CeCILL", r"cecill", None),
    ("MIT", r"permission is hereby granted, free of charge", None),
    ("BSD", r"redistribution and use in source and binary forms", None),
    ("ISC", r"permission to use, copy, modify, and/?(or)? distribute", None),
    ("Zlib", r"this software is provided 'as-is', without any express or implied", None),
    ("Unlicense", r"free and unencumbered software", None),
    ("CC0-1.0", r"cc0 1\.0 universal", None),
    ("AGPL-3.0", r"gnu affero general public licen[sc]e|agpl-?v?3", None),
    ("LGPL", r"gnu (lesser|library) general public licen[sc]e", None),
    ("GPL", r"gnu general public licen[sc]e|\bgpl-?v?[23]", None),
]

# Wording that carves paid parts out of an otherwise open repository.
CARVE_OUT = re.compile(
    r"enterprise (edition|licen[sc]e|directory|features?)|[\"'`/\s]ee[/\"'`]"
    r"|under (a|the) commercial licen[sc]e|\"?enterprise\"? director"
    r"|portions of this software are licen[sc]ed as follows"
)

COMMERCIAL_PATH = re.compile(
    r"(^|/)\(?(ee|enterprise|premium|commercial|proprietary|pro|x-pack)\)?/", re.IGNORECASE
)
COMMERCIAL_NAME = re.compile(
    r"(^|[-_.])(ee|enterprise|commercial|proprietary|bitwarden)([-_.]|$)", re.IGNORECASE
)
LICENCE_NAME = re.compile(
    r"^([a-z0-9]+[-_])*(licen[sc]es?|copying|copyright|unlicen[sc]e)([-_.].*)?$", re.IGNORECASE
)
REUSE_NAME = re.compile(r"^LICENSES/(?!LicenseRef)[^/]+$")
NOT_CODE = re.compile(
    r"\.(py|js|ts|tsx|go|rs|java|c|cc|cpp|h|rb|php|cs|kt|svg|png|json|sh|vue|html|yml|yaml)$",
    re.IGNORECASE,
)
IGNORED = re.compile(
    r"(^|/)(node_modules|vendor|vendors|third[-_]?party|3rdparty|external|deps|thirdparty|extern"
    r"|tests?|testdata|fixtures|assets|examples?|locales?|i18n|lang|translations|docs?|licenses"
    r"|\.agents|\.claude|\.github)/",
    re.IGNORECASE,
)


def classify(text):
    """Return (kind, name): kind is open, mixed, restricted or unknown."""
    flat = re.sub(r"\s+", " ", text.lower().replace("’", "'").replace("“", '"').replace("”", '"'))
    if not flat.strip():
        return "unknown", None
    opened = next(
        (name for name, pattern, limit in OPEN if re.search(pattern, flat[:limit])), None
    )
    restricted = next((name for name, pattern in RESTRICTED if re.search(pattern, flat)), None)
    if restricted:
        return "restricted", restricted
    if opened in ("GPL", "LGPL"):
        version = re.search(r"version ([23](\.\d)?)", flat)
        number = version and version.group(1)
        opened = f"{opened}-{number if '.' in number else number + '.0'}" if version else opened
    if opened and CARVE_OUT.search(flat):
        return "mixed", opened
    if opened:
        return "open", opened
    return "unknown", None


def is_root_licence(path):
    return (
        "/" not in path
        and bool(LICENCE_NAME.match(path))
        and not NOT_CODE.search(path)
        and not COMMERCIAL_NAME.search(path)
    )


def is_reuse_licence(path):
    """A licence text laid out the REUSE way (https://reuse.software), used when no root file exists."""
    return bool(REUSE_NAME.match(path))


def is_commercial_licence(path):
    """A licence file that sits in, or is named after, a paid part of the project."""
    name = path.rsplit("/", 1)[-1]
    if IGNORED.search(path) or NOT_CODE.search(name) or path.count("/") > 6:
        return False
    if not LICENCE_NAME.match(name):
        return False
    return bool(COMMERCIAL_PATH.search(path) or COMMERCIAL_NAME.search(name))
