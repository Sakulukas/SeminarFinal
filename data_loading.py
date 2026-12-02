from Actual_cleaning import clean_data, load_audio_data, remove_spoken_word
import json
import zipfile
from fnmatch import fnmatch
from pathlib import PurePosixPath
import pandas as pd

# only the audio files from the spotify zip, no video files
AUDIO_PATTERN = "Streaming_History_Audio_*.json"
# 1 gb: protects the website from huge or broken zip files
MAX_UNZIPPED_BYTES = 1_000_000_000


def _parse_json(name, raw_bytes):
    """Turns the bytes of one file into a list of streams, with a message if that fails."""
    try:
        return json.loads(raw_bytes)  # reads the bytes as utf-8 automatically
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ValueError(
            f"{name} could not be read. It may be damaged, try downloading your export again.")


def _read_uploads(files):
    """Returns {file name: list of streams} for all uploaded JSON files and the audio files inside ZIPs."""
    contents = {
        # dictionary, so a file uploaded twice (in the zip and on its own) only counts once. This is bcs a key can only exist once, so dict is perfect
    }
    for f in files:
        if f.name.lower().endswith(".zip"):
            try:
                archive = zipfile.ZipFile(f)
            except zipfile.BadZipFile:
                raise ValueError(f"{f.name} is not a valid ZIP file.")
            with archive:
                members = [m for m in archive.infolist()
                           if not m.is_dir()
                           # hidden extra files that macOS adds
                           and not m.filename.startswith("__MACOSX/")
                           and fnmatch(PurePosixPath(m.filename).name, AUDIO_PATTERN)]
                if sum(m.file_size for m in members) > MAX_UNZIPPED_BYTES:
                    raise ValueError(f"{f.name} is too large to process.")
                for m in members:
                    # drops the folder name inside the ZIP
                    name = PurePosixPath(m.filename).name
                    contents[name] = _parse_json(name, archive.read(m))
        else:
            # getvalue() always reads the whole file, also on reruns
            contents[f.name] = _parse_json(f.name, f.getvalue())
    if not contents:
        raise ValueError("No Streaming_History_Audio files found. Please upload the ZIP file of your "
                         "Extended streaming history from Spotify (not the standard Account data).")
    return contents


# takes uploaded json/zip files and turns them into a cleaned version df_music
def from_uploads(files) -> pd.DataFrame:
    contents = _read_uploads(files)
    # creates rows instead of files for the analysis part
    rows = [row for streams in contents.values() for row in streams]
    df_music, _, _ = clean_data(pd.DataFrame(rows))
    return df_music


def from_example(path) -> pd.DataFrame:
    df = pd.read_csv(path)
    # the current ts is just text so we have to convert it back to actual time
    df["ts"] = pd.to_datetime(
        df["ts"], utc=True).dt.tz_convert("Europe/Zurich")
    return remove_spoken_word(df)


# have to split some functions of for future use in analysis
def split_plays_skips(df_music):
    plays = df_music[df_music["play_type"] == "play"]
    skips = df_music[df_music["play_type"] == "skip"]
    return plays, skips
