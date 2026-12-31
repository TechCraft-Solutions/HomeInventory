"""Check the HomeInventory authoring dictionaries without contacting a hub."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
TOKEN = re.compile(r"\{\{[^{}]+\}\}|\$\{[^{}]+\}")
ID_FIELD = re.compile(r"(?:^|[._])id$", re.IGNORECASE)


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate source label {key!r}")
        result[key] = value
    return result


def load_locales():
    result = {}
    for lang in ("en", "ru"):
        raw = (ROOT / f"{lang}.json").read_text(encoding="utf-8")
        labels = json.loads(raw, object_pairs_hook=unique)
        if not isinstance(labels, dict) or not labels:
            raise ValueError(f"{lang} needs a dictionary")
        for key, value in labels.items():
            if not key.strip() or not isinstance(value, str) or not value.strip():
                raise ValueError(f"Missing {lang} text for {key!r}")
            if TOKEN.findall(key) != TOKEN.findall(value) or value.lstrip().startswith(("t:", "$store.")):
                raise ValueError(f"Invalid {lang} binding for {key!r}")
            for token in TOKEN.findall(value):
                if ID_FIELD.search(token.strip("${} ")):
                    raise ValueError(f"Use a display name instead of {token} in {lang}")
            if any(x in TOKEN.sub("", value) for x in ("{{", "}}", "${")):
                raise ValueError(f"Malformed {lang} placeholder for {key!r}")
        result[lang] = labels
    missing = result["en"].keys() ^ result["ru"].keys()
    if missing:
        raise ValueError(f"Unpaired labels {sorted(missing)}")
    return result


if __name__ == "__main__":
    print(f"Verified {len(load_locales()['en'])} English/Russian pairs")
