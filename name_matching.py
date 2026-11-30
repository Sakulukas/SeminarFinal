import re
import unicodedata


def name_variants(name):
    """Ways an artist name can be written, so Spotify and Last.fm names can be compared.

    '東京酒吐座(Tokyo Shoegazer)' -> {'東京酒吐座tokyoshoegazer', '東京酒吐座', 'tokyoshoegazer'}
    'Tokyo Shoegazers'          -> {'tokyoshoegazers', 'tokyoshoegazer'}
    """
    text = unicodedata.normalize("NFKC", str(name)).casefold() #same width/case for all scripts (e.g. Ｔｏｋｙｏ -> tokyo)
    parts = [text] + re.split(r"[()\[\]]", text) #the full name, plus the parts outside and inside brackets
    variants = set()
    for part in parts:
        key = re.sub(r"[\W_]+", "", part) #keep only letters and digits (also Japanese, Korean, ...)
        if len(key) < 2:
            continue
        variants.add(key)
        if key.endswith("s") and len(key) > 4: #"Shoegazers" vs "Shoegazer"
            variants.add(key[:-1])
    return variants


def minutes_by_variant(minutes_per_artist):
    """{variant: minutes} for all your artists; names that are written differently add up."""
    known = {}
    for name, minutes in minutes_per_artist.items():
        for variant in name_variants(name):
            known[variant] = known.get(variant, 0) + minutes
    return known


def minutes_listened(candidate, known):
    """How many minutes you listened to an artist, however Last.fm writes the name."""
    return max((known.get(v, 0) for v in name_variants(candidate)), default=0)