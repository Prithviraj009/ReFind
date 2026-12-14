import os
import re
from functools import lru_cache

from PIL import Image, ImageOps
from rapidfuzz import process, fuzz
from sentence_transformers import SentenceTransformer, util

image_model = SentenceTransformer("clip-ViT-B-32")
text_model = SentenceTransformer("all-MiniLM-L6-v2")

PHOTO_WEIGHT = 0.6
COLOURS = ["black", "white", "blue", "red", "green", "yellow",
           "brown", "pink", "purple", "orange", "grey", "gray", "silver"]
PLACES = ["classroom", "class", "room", "library", "canteen", "parking", "gym"]
VOCAB = COLOURS + PLACES + ["bag", "bottle", "wallet", "keys", "phone",
                            "umbrella", "college", "found", "lost"]
IGNORE = {"back", "block", "write", "crown", "glass"}


def closest(word, options):
    if word in options:
        return word
    if len(word) < 4 or word in IGNORE:
        return None
    match = process.extractOne(word, options, scorer=fuzz.ratio, score_cutoff=80)
    return match[0] if match else None


def clean(text):
    words = re.findall(r"[a-z]+|\d+", text.lower())
    return " ".join(closest(word, VOCAB) or word for word in words)


def extract(text):
    words = clean(text).split()
    colours = {"grey" if w == "gray" else w for w in words if w in COLOURS}
    place = None
    for i, word in enumerate(words):
        if word in ("classroom", "class", "room"):
            if i + 1 < len(words) and words[i + 1].isdigit():
                place = "room " + words[i + 1]
        elif word in PLACES:
            place = word
    return colours, place


# cache: each text and photo is processed only once
@lru_cache(maxsize=1000)
def embed_text(text):
    return text_model.encode(clean(text))


@lru_cache(maxsize=1000)
def embed_photo(path):
    image = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    return image_model.encode(image)


def scores(lost, found):
    """Returns (text score, photo score or None, final score)."""
    text = util.cos_sim(embed_text(lost["text"]), embed_text(found["text"])).item()
    photo = None
    final = text

    paths = (lost.get("photo"), found.get("photo"))
    if all(paths):
        missing = [p for p in paths if not os.path.exists(p)]
        if missing:
            print("Warning: photo not found:", ", ".join(missing))
        else:
            photo = util.cos_sim(embed_photo(paths[0]), embed_photo(paths[1])).item()
            final = PHOTO_WEIGHT * photo + (1 - PHOTO_WEIGHT) * text

    lost_colours, lost_place = extract(lost["text"])
    found_colours, found_place = extract(found["text"])
    if lost_colours and found_colours and not (lost_colours & found_colours):
        final *= 0.8
    if lost_place and found_place and lost_place != found_place:
        final *= 0.85

    return text, photo, final


def match_score(lost, found):
    return scores(lost, found)[2]


if __name__ == "__main__":
    lost = {"text": "gren safari colege bag in clasroom 26", "photo": "lost.jpg"}

    found_items = [
        {"text": "Found a green bag in classroom 26", "photo": "found1.jpg"},
        {"text": "Found a safari red bag in classroom 26", "photo": "found2.jpg"},
        {"text": "a blak plastic botle was found in canten", "photo": "found3.jpg"},
        {"text": "Found a bag in classroom 26"},  # no photo
    ]

    results = [(scores(lost, item), item["text"]) for item in found_items]
    results.sort(key=lambda r: r[0][2], reverse=True)

    print("FINAL  TEXT   PHOTO  ITEM")
    for (text, photo, final), name in results:
        shown = "  -  " if photo is None else f"{photo:.3f}"
        print(f"{final:.3f}  {text:.3f}  {shown}  {name}")