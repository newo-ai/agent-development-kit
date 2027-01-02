#!/usr/bin/env python3
"""Does anything decide by the WORDING of what was said? The state of the conversation decides, never the words of a line.

  python3 speech_words.py <folder, .zip or .nsl file> [...]     the code of the account's own projects; every hit is a RED, exit code 1

It follows the text of a line (the transcript of a speech event, the memory of the conversation) from value to value, and names each
condition that compares it with words: a regular expression, a word list, "ends with", a prepared line. Not a hit: is there any text at
all, how long is it, who spoke, and digits taken out of it. The template itself (naf) is not for this check: give only the other projects.
It reads .nsl and .nslg. Code in another language, and a text that comes in under another name, are read by a person.

health_check.py (H57), contract_forge.py and samples.py use these checks. Of a layer they read only the conditions: one that hangs on a
quoted phrase is a LOOK, because there the model reads the meaning, and an example is allowed. Standard library only. Python 3.8 or newer.
"""
import pathlib
import re
import sys
import zipfile

SPEECH = (r"""(?:arguments\.get\(\s*["'](?:transcript|utterance)["']|arguments\.(?:transcript|utterance)\b"""
          r"""|GetTriggeredAct\(\s*fields\s*=\s*\[?\s*["'](?:transcript|utterance)["']|\b(?:GetMemory|get_memory|ConversationMessages)\b\(?)""")
SETS = (re.compile(r"{%-?\s*set\s+([\w.]+)\s*=\s*(.*?)-?%}", re.S), re.compile(r"{%-?\s*for\s+(\w+)\s+in\s+(.*?)-?%}", re.S),
        re.compile(r"{{-?\s*Set\(\s*name\s*=\s*[\"'](\w+)[\"']\s*,\s*value\s*=\s*(.*?)\)\s*-?}}", re.S))
LENGTH = re.compile(r"\|\s*length\b|\blen\(")
SPEAKER = re.compile(r"""~\s*["']:\s*["']\s*(?:not\s+)?in\b|\.(?:startswith|count|split)\([^()]*(?:\([^()]*\)[^()]*)*~\s*["']:\s*["']\s*\)""")  # a name and a colon: who spoke
SIGN = r"""(?:["'](?:[^"'\w][^"']*|[^"']*:|\s*)["'])"""  # no spoken word: a sign ("?"), a mark of the platform ("<no speech>"), a speaker ("User:")
MARK = re.compile(r"\.(?:starts|ends)with\(\s*\(?\s*%s(?:\s*,\s*%s)*\s*\)?\s*\)|%s\s+(?:not\s+)?in\b|\.count\(\s*[a-z_]\w*\s*\)" % (SIGN, SIGN, SIGN))
PASSED = re.compile(r"(?<=[(,])\s*\w+\s*=(?!=)\s*(?:\([^()]*\)|[^,()])*")  # given to a skill or a model: what comes back is its answer
NO_WORDS = re.compile(r"""\bre\.\w+\(\s*r?(["'])(?:\\[dDsSbB]|[^A-Za-z\\"']|\\[^A-Za-z])*\1""")  # a pattern of digits and signs takes a value out of the line
FILTERS = r"(?:\s*\|\s*\w+(?:\([^()]*\))?|\.(?:lower|strip|rstrip|lstrip|upper|casefold)\([^()]*\)|\[[^\]]*\]|\s*\))*"
CODE = (".nsl", ".nslg")

CONDITIONS = ("applies_when", "request_when", "when", "says")
PHRASE = re.compile(r"""\b(?:says?|said|answers?|answered|replies|writes?|wrote|uses? the words?|dice|dijo|responde|escribe)\b[^.;:]{0,30}?["“«][^"”»]{2,80}["”»]""", re.I)
EXAMPLE = re.compile(r"for example|such as|\blike\b|e\.g\.|or similar|in any words|in other words|the same meaning|por ejemplo|\bcomo\b|o algo parecido", re.I)


def compared(expression, name):
    """Is this value compared with words here?"""
    value = r"(?<![\w.\"'])%s(?![\w\"'(=])" % re.escape(name)
    text = value + FILTERS
    return any(re.search(p, expression) for p in (
        r"\bre\.(?:search|match|fullmatch|findall|split)\([^%]*?" + value, r"\bIsSimilar\([^%]*?" + value,
        text + r"\.(?:endswith|startswith|find|index|count)\(",
        text + r"\s*(?:==|!=)\s*(?:[\"'][^\"']*[^\W\d_]{2}[^\"']*[\"']|[A-Za-z_]\w*)", r"[\"'][^\"']*[^\W\d_]{2}[^\"']*[\"']\s*(?:==|!=)\s*" + value,
        text + r"\s+(?:not\s+)?in\s+", r"\bin\s+" + value))


def marked(expression):
    """The same with "spoken_line" in the place of each call that brings in what was said."""
    out, at = "", 0
    for found in re.finditer(SPEECH, expression):
        if found.start() < at:
            continue
        end, opened = found.end(), found.group(0).count("(") - found.group(0).count(")")
        while opened > 0 and end < len(expression):
            opened += {"(": 1, ")": -1}.get(expression[end], 0)
            end += 1
        out, at = out + expression[at:found.start()] + " spoken_line", end
    return out + expression[at:]


def in_text(text):
    """[(line, condition)] of one piece of code."""
    text = re.sub(r"{#.*?#}|{{!--.*?--}}", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    names, sets = set(), [found for pattern in SETS for found in pattern.findall(text)]

    def spoken(e):
        e = PASSED.sub("", marked(e))
        return any(re.search(r"(?<![\w.\"'])%s(?![\w\"'(=])" % re.escape(n), e) for n in names | {"spoken_line"})
    for _ in range(len(sets) + 1):  # what is made from a line is the line
        more = {name for name, e in sets if name not in names and not LENGTH.search(e) and spoken(e)}
        if not more:
            break
        names |= more
    out = []
    for found in re.finditer(r"{[%{](.*?)[%}]}", text, re.S):
        e = marked(re.sub(r"^[-\s]*for\s+\w+(?:\s*,\s*\w+)*\s+in\s+", "", found.group(1)))
        for wording in (SPEAKER, MARK, NO_WORDS):
            e = wording.sub(" ", e)
        if any(compared(e, n) for n in names | {"spoken_line"}):
            out.append((text.count("\n", 0, found.start()) + 1, " ".join(found.group(1).split())[:150]))
    return out


def in_code(path):
    """(number of files read, [(file, line, condition)]) of a folder, a ZIP or one file."""
    path, files = pathlib.Path(path), []
    if path.is_dir():
        for inside in sorted(p for p in path.rglob("*") if p.is_file()):
            files += pieces(inside, str(inside.relative_to(path)))
    elif path.is_file():
        files = pieces(path, path.name)
    else:
        sys.exit("There is no %s" % path)
    return len(files), [(name, line, e) for name, text in files for line, e in in_text(text)]


def pieces(path, name):
    if path.suffix in CODE:
        return [(name, path.read_text(encoding="utf-8", errors="replace"))]
    if path.suffix != ".zip":
        return []
    with zipfile.ZipFile(str(path)) as packed:
        return [("%s/%s" % (name, n), packed.read(n).decode("utf-8", "replace")) for n in sorted(packed.namelist()) if n.endswith(CODE)]


def in_layer(layer):
    """[("LOOK", text)]: a condition of the layer that hangs on a quoted phrase."""
    out = []

    def walk(part, path):
        if isinstance(part, dict):
            for key, value in part.items():
                if not str(key).startswith("_"):
                    walk(value, path + [str(key)])
        elif isinstance(part, list):
            for value in part:
                walk(value, path)
        elif isinstance(part, str) and path and path[-1] in CONDITIONS:
            for sentence in re.split(r"(?<=[.!?])\s+", part):
                hit = PHRASE.search(sentence)
                if hit and not EXAMPLE.search(sentence):
                    out.append(("LOOK", "%s hangs on the words %r. Write what the person means; a phrase only as an example" % (".".join(path), " ".join(hit.group(0).split()))))
    walk(layer, [])
    return out


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    read, red = 0, 0
    for path in sys.argv[1:]:
        number, hits = in_code(path)
        read, red = read + number, red + len(hits)
        for name, line, expression in hits:
            print("RED  %s:%d  %s" % (name, line, expression))
    print("%d RED, 0 LOOK, in %d files%s" % (red, read, "" if read else ": nothing was read, so this proves nothing"))
    return int(bool(red) or not read)


if __name__ == "__main__":
    sys.exit(main())
