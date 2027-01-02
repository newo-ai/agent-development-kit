#!/usr/bin/env python3
"""The sound behind the agent's voice, by industry. Every agent has one, quiet, on the phone and on the web.

  python3 sound.py "dental clinic"        the three settings for both voice connectors (update_connector_settings)

A line with no sound behind it is so still that a caller thinks the call was lost. The sound fits the place that is
called: a restaurant sounds like a restaurant, a practice like its reception, everything else like an office with phones.
Only the owner may ask for silence; the wish stands in Requirements. Standard library only. Python 3.8 or newer.
"""
import json
import re
import sys

# The track names are those of the voice connectors. On a tie the upper line wins
TRACKS = {
    "restaurant": re.compile(r"restaurant|\bcaf[eé]\b|coffee|bistro|\bbars?\b|\bpub\b|grill|pizz|steak|sushi|tavern|brasserie|bakery|diner|eatery|catering|food service|ресторан|кафе", re.I),
    "call_center": re.compile(r"\bivr\b|call cent|contact cent|help ?desk|\bbank|insurance|telecom|home service|hvac|plumb|electric(?:al|ian)|roofing|appliance|repair|cleaning|moving|logistics|software|банк", re.I),
    "reception": re.compile(r"dental|dentist|orthodon|clinic|medical|medicine|doctor|physician|hospital|health|therap|veterinar|\bvets?\b|salon|\bspas?\b|beauty|barber|massage|"
                            r"hotel|hospitality|law firm|attorney|lawyer|notary|accountant|fitness|\bgym\b|front desk|reception|стоматолог|клиник|салон|cl[ií]nica", re.I),
}
OFFICE = re.compile(r"support|sales|customer service|поддержк", re.I)  # these words say how the line works, not what the place is
ON, TRACK, VOLUME = "background_sound_enabled", "background_sound_track", "background_sound_volume"


def fitting(*texts):
    """The sounds that fit these words, the best one first; [] when they do not say what the business is."""
    text = " ".join(str(t or "") for t in texts)
    found = {name: len(words.findall(text)) for name, words in TRACKS.items()}
    return sorted((name for name in found if found[name]), key=lambda name: -found[name]) or (["call_center"] if OFFICE.search(text) else [])


def settings(*texts):
    return {ON: "True", TRACK: (fitting(*texts) or ["call_center"])[0], VOLUME: "low"}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if not fitting(sys.argv[1]):
        print("LOOK these words do not name an industry; this is the sound of an office with phones", file=sys.stderr)
    print(json.dumps(settings(sys.argv[1]), indent=1))
