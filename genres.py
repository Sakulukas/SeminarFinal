"""General idea: last.fm(api) tag an artist with a main genre, the genres are then weighted to see progression of genres over time"""
"""Structure: look at plays with pick_artists() function, to see which artists are listened to most
   then use last.fm tags for each artist (one main genre), get share of each genre for listening time with genre_shares()"""

import re #allows for "normal" usage of python specific characters. Ex: \
import pandas as pd

"""Dont know how yet, but idea: main genres with keywords like popular subgenres -- identify which subgenres belong to which genre (maybe look up on rym?)
more niche ones first, bcs i want to iterate through the list (pop last, bcs everything has a pop tag), in general specific genres before broad ones"""
ARTIST = "master_metadata_album_artist_name"
GENRE_CODING =  [
    ("Metal", ["metal", "metalcore", "deathcore", "djent", "grindcore", "mathcore", "thrash",
               "doom", "sludge", "nu metal"]),
    ("Punk & Emo", ["punk", "punk rock", "pop punk", "post punk", "hardcore punk", "skate punk",
                    "ska punk", "emo", "emocore", "screamo", "post hardcore", "melodic hardcore",
                    "easycore"]),
    ("Rock", ["rock", "classic rock", "hard rock", "soft rock", "blues rock", "southern rock",
              "psychedelic", "psychedelic rock", "progressive rock", "prog rock", "prog", "grunge",
              "post grunge", "glam rock", "krautrock", "rock n roll", "rock and roll", "rockabilly",
              "garage rock", "stoner rock", "surf rock", "art rock", "arena rock", "deutschrock",
              "gothic rock"]),
    ("Indie & Alternative", ["indie", "indie rock", "indie pop", "alternative", "alternative rock",
                             "alt rock", "shoegaze", "dream pop", "bedroom pop", "post rock",
                             "math rock", "britpop", "noise rock", "noise pop", "chillwave",
                             "slowcore", "jangle pop"]),
    ("K-Pop & J-Pop", ["k pop", "kpop", "j pop", "jpop", "j rock", "jrock", "c pop", "cpop"]),
    ("Pop", ["pop", "dance pop", "electropop", "synthpop", "synth pop", "teen pop", "art pop",
             "hyperpop", "europop", "power pop", "pop rock", "new wave", "adult contemporary"]),
    ("Hip-Hop & Rap", ["hip hop", "hiphop", "rap", "trap", "grime", "drill", "uk drill", "boom bap",
                       "gangsta rap", "conscious hip hop", "underground hip hop", "cloud rap",
                       "emo rap", "pop rap", "jazz rap", "g funk", "deutschrap", "french rap",
                       "horrorcore", "crunk", "phonk"]),
    ("R&B & Soul", ["rnb", "r and b", "rhythm and blues", "soul", "neo soul", "motown",
                    "northern soul", "contemporary r and b", "alternative r and b", "alternative rnb",
                    "quiet storm", "new jack swing"]),
    ("Funk & Disco", ["funk", "disco", "nu disco", "boogie", "italo disco"]),
    ("Jazz", ["jazz", "smooth jazz", "acid jazz", "jazz fusion", "bebop", "swing", "big band",
              "cool jazz", "free jazz", "soul jazz", "vocal jazz", "nu jazz", "jazz funk"]),
    ("Blues", ["blues", "delta blues", "chicago blues", "electric blues"]),
    ("Classical", ["classical", "baroque", "opera", "orchestral", "contemporary classical",
                   "modern classical", "neoclassical", "chamber music", "symphony", "classical piano"]),
    ("Soundtrack & Musical", ["soundtrack", "score", "film score", "ost", "video game music",
                              "game music", "musical", "musicals", "broadway"]),
    ("Folk & Singer-Songwriter", ["folk", "indie folk", "folk rock", "freak folk", "neofolk",
                                  "contemporary folk", "singer songwriter", "chanson", "celtic"]),
    ("Country", ["country", "alt country", "country pop", "country rock", "bluegrass", "americana",
                 "honky tonk", "outlaw country"]),
    ("Latin", ["latin", "latin pop", "latin trap", "latin rock", "reggaeton", "salsa", "bachata",
               "cumbia", "merengue", "urbano", "bossa nova", "samba", "mpb", "tango", "flamenco",
               "corridos", "regional mexicano"]),
    ("Reggae & Dancehall", ["reggae", "dancehall", "dub", "ska", "roots reggae", "rocksteady"]),
    ("Afrobeats & Amapiano", ["afrobeats", "afrobeat", "afropop", "afro pop", "amapiano",
                              "afroswing", "highlife", "gqom"]),
    ("House", ["house", "deep house", "tech house", "progressive house", "electro house",
               "tropical house", "future house", "afro house", "acid house", "melodic house",
               "french house", "disco house"]),
    ("Techno & Trance", ["techno", "minimal", "minimal techno", "hard techno", "melodic techno",
                         "trance", "psytrance", "psychedelic trance", "progressive trance",
                         "uplifting trance", "goa", "hardstyle", "gabber"]),
    ("Drum & Bass and Dubstep", ["drum and bass", "drum n bass", "dnb", "jungle", "liquid funk",
                                 "neurofunk", "dubstep", "brostep", "riddim", "bass music",
                                 "uk garage", "future garage", "breakbeat", "future bass"]),
    ("Electronic (other)", ["electronic", "electronica", "edm", "electro", "idm", "synthwave",
                            "retrowave", "vaporwave", "glitch", "big beat", "industrial", "ebm",
                            "dance", "electronic dance music"]),
    ("Ambient & Lo-fi", ["ambient", "dark ambient", "chillout", "downtempo", "trip hop", "lofi",
                         "lo fi", "lofi hip hop", "lo fi hip hop", "chillhop", "new age", "drone"]),
    ("Schlager & Volksmusik", ["schlager", "volksmusik", "partyschlager"]),
    ("Christian & Gospel", ["gospel", "christian", "christian rock", "ccm", "worship"]),
]
OTHER = "Other" #does not match a genre
NOT_LOOKED_UP = "Not looked up" #artist not among the looked up artists


"""next: clean up tags, s.t. everything has a uniform tag, Note: dont know if this is needed, include anyways"""
def normalize_tag(tag):
    """stuff like Hip-Hip to hip hop, etc."""
    text = tag.lower().replace("&", " and ")
    for char in "-/_'":
        text = text.replace(char, " ")
    return " ".join(text.split()) #has additional benefit of removing double spaces

_KEYWORDS = [ #note: _... is a naming convention for an internal variable that should not be changed outside, pls dont :)
    (genre, len(normalize_tag(keyword)), position,
     re.compile(r"\b" + re.escape(normalize_tag(keyword)) + r"\b")) #yields string with "\b"string"\b", which finds whole word, only if not part of another word (ex: "\b"emo"\b" finds midwest emo but not emotional)
    for position, (genre, keywords) in enumerate(GENRE_CODING)
    for keyword in keywords
] #list explanation: turns GENRE_CODING into simple list (with 1 entry per keyword). entries hold severything needed for quick checking later, good prepwork for later fct. coming

"""next: actually return the genres assigned above for artists"""
def genre_of_tag(tag):
    text = normalize_tag(tag)
    matches = [(length, -position, genre) for genre, length, position, pattern in _KEYWORDS if pattern.search(text)] #matches is now the main genre of a single tag, only not the case if tag is not a genre tag, so add another line:
    if not matches:
        return None
    return max(matches)[2] #this is the longest keyword first, then the genre listed before

def map_tags_to_genre(tags):
    for tag in tags:
        genre = genre_of_tag(tag)
        if genre is not None:
            return genre
    #for future: still need to do something, if this is None here (dont push before addedè!)
    return OTHER

"""lastly: measure genre plays and look at over time"""
def pick_artists(plays, coverage=0.8, max_artists=150): #stops at 80% coverage, bcs more than that is just random artists that you only listen to once, not needed in analysis
    time_per_artist = plays.groupby(ARTIST)["sec_played"].sum().sort_values(ascending=False) #sums up time played for each artist, then sorts it in descending order
    cumulative_share = time_per_artist.cumsum() / time_per_artist.sum() #cumsum makes sure that the share does not exceed a defined threshhold (for us its 80%)
    needed = int((cumulative_share < coverage).sum()) + 1  # +1: the artist that crosses the threshold (bcs False is 0 and True is 1)
    chosen = time_per_artist.index[:min(needed, max_artists)].tolist() #takes list above until either share is full or no more artists left
    covered = time_per_artist.loc[chosen].sum() / time_per_artist.sum() #calculates actual coverage (might be above 0.8, bcs before might be 0.78, so include 1 more which brings it to 0.82)
    return chosen, covered #function returns how much of listening time is accounted for, and the list of artists to look up

def genre_shares(plays, genre_of, freq="Q", max_genres=None): #goal: in each quarter, what share of my listening time went to which genre?
    data = plays[["ts", ARTIST, "sec_played"]].copy() #creates copy of time, artist and seconds played, important for making seperate table, s.t. original plays are not tampered with
    data["genre"] = data[ARTIST].map(genre_of).fillna(NOT_LOOKED_UP) #.map(genre_of) looks up each play's artist, fillna fills NotaNumber
    data["period"] = data["ts"].dt.tz_localize(None).dt.to_period(freq).astype(str)
    seconds = data.pivot_table(index="period", columns="genre", values="sec_played",seconds = data.pivot_table, 
                               aggfunc="sum", fill_value=0)

    if max_genres is not None:
        totals = seconds.drop(columns=[OTHER, NOT_LOOKED_UP], errors="ignore").sum()
        rest = totals.sort_values(ascending=False).index[max_genres:]
        if len(rest):
            seconds[OTHER] = seconds.get(OTHER, 0) + seconds[rest].sum(axis=1)
            seconds = seconds.drop(columns=rest)

    shares = seconds.div(seconds.sum(axis=1), axis=0)
    return shares.reset_index().melt(id_vars="period", var_name="genre", value_name="share")
