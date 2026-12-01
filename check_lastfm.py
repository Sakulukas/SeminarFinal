"""
AI-generated checking tool: created, because API call stopped working on December 1st. Couldnt figure out the problem on our own, neither could this tool, but terminal still spat out the correct error. Fix was getting lastfm pro.
Checks the Last.fm setup step by step, without Streamlit.

Run it from the project folder (the one containing Mainpage.py):
    python check_lastfm.py

It never prints your key, only whether it was found and how long it is.
"""

import re
from pathlib import Path

import requests

from genres import map_tags_to_genre

SECRETS_FILE = Path.cwd() / ".streamlit" / "secrets.toml"
TEST_ARTISTS = ["Daft Punk", "Taylor Swift", "Kendrick Lamar"]

print("1) Where Streamlit looks for the key")
print(f"   current folder: {Path.cwd()}")
if not (Path.cwd() / "Mainpage.py").exists():
    print("   PROBLEM: Mainpage.py is not in this folder. Streamlit looks for .streamlit/secrets.toml in the")
    print("   folder you start it from, so start it (and this check) from the folder containing Mainpage.py.")

print("\n2) The secrets file")
if not SECRETS_FILE.exists():
    print(f"   PROBLEM: {SECRETS_FILE} does not exist.")
    others = [p.name for p in (Path.cwd() / ".streamlit").glob("*")] if (Path.cwd() / ".streamlit").exists() else []
    print(f"   files in .streamlit: {others or 'folder missing'}")
    print("   (On Windows, check that Notepad did not save it as secrets.toml.txt.)")
    raise SystemExit
text = SECRETS_FILE.read_text(encoding="utf-8-sig")
print(f"   found: {SECRETS_FILE}")

print("\n3) The key inside the file")
match = re.search(r'^\s*LASTFM_API_KEY\s*=\s*["\'](.*?)["\']\s*$', text, re.MULTILINE)
if not match:
    names = re.findall(r"^\s*([A-Za-z_][\w]*)\s*=", text, re.MULTILINE)
    print("   PROBLEM: no line of the form  LASTFM_API_KEY = \"...\"  found.")
    print(f"   names found in the file instead: {names or 'none'}")
    if "“" in text or "”" in text:
        print("   The file contains curly quotes (“ ”). Replace them with straight quotes (\").")
    raise SystemExit
api_key = match.group(1).strip()
print(f"   found, {len(api_key)} characters long (Last.fm keys have 32)")
if len(api_key) != 32:
    print("   PROBLEM: the key has the wrong length. Copy it again from your Last.fm API account.")

print("\n4) Asking Last.fm")
for artist in TEST_ARTISTS:
    params = {"method": "artist.gettoptags", "artist": artist, "api_key": api_key,
              "format": "json", "autocorrect": 1}
    try:
        response = requests.get("https://ws.audioscrobbler.com/2.0/", params=params, timeout=10)
        data = response.json()
    except requests.RequestException as error:
        print(f"   {artist}: PROBLEM: no connection to Last.fm ({error})")
        continue
    except ValueError:
        print(f"   {artist}: PROBLEM: Last.fm sent something that is not JSON (status {response.status_code})")
        continue
    if "error" in data:
        print(f"   {artist}: PROBLEM: Last.fm error {data['error']}: {data.get('message')}")
        continue
    tags = [tag["name"].lower() for tag in data["toptags"]["tag"][:5]]
    print(f"   {artist}: tags {tags} -> genre {map_tags_to_genre(tags)}")
