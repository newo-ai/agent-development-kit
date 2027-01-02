"""What differs between the chat and the call of one agent (voice-and-chat.md, part 2).

health_check.py uses it for the points H52 and H53, book_check.py for the (T) dialogs. It has no command line.
Standard library only. Python 3.8 or newer.
"""
import re

PAIR = {"voice", "chat"}
CALL_WORDS = re.compile(r"\b(calling from|number of (this|the) call|stay on the line|hold the line|on the line|(thank you|thanks) for (calling|your call)|hang up|"
                        r"on the keypad|waits? in silence|out loud|the caller hears|gracias por (llamar|su llamada)|no cuelgue)\b", re.I)
DENIED = re.compile(r"\b(no|not|never|nothing|without|don't|instead of|there is no)\b", re.I)
OF_A_CALL = re.compile(r"\b(call(ing|ed)?|on the line|llama(r|da)|ligar|ligação|anruf\w*|appel\w*|звон\w*)\b", re.I)
TEXTS_YOU = re.compile(r"\b(text(ing)? (you|it to you|the link)|send(ing)? (you )?(a|the) text|by text message|te envío un sms|le envío un sms)\b", re.I)
GENERIC = re.compile(r"(sure|of course|okay|certainly|claro)?\W*((just )?(one|a) (moment|second|minute)|let me (check|see|look)|un momento|(um|só um) momento|einen moment|"
                     r"un instant|секунд\w+|минут\w+)\W*(please|por favor|bitte|пожалуйста)?\W*", re.I)
PHONE_NOUNS = ("phone_ask", "phone_confirm", "phone_read_back")  # the template has words of a chat for them


def words(data, but=()):
    """Every text in a value, without the comments of the contract."""
    if isinstance(data, str):
        return [data]
    parts = [v for k, v in data.items() if not str(k).startswith("_") and k not in but] if isinstance(data, dict) else data if isinstance(data, list) else ()
    return [s for part in parts for s in words(part, but)]


def is_pair(value):
    return isinstance(value, dict) and bool(value) and set(value) <= PAIR


def has_side(data):
    """Does a layer say anywhere what is different in a chat?"""
    if isinstance(data, dict):
        return is_pair(data) or bool({"channels", "chat_when"} & set(data)) or any(has_side(v) for v in data.values())
    return isinstance(data, list) and any(has_side(v) for v in data)


def side(data, channel="chat"):
    """A layer as one channel reads it: the other wording and the parts of the other channel are left out."""
    if is_pair(data):
        return side(data.get(channel), channel)
    if isinstance(data, dict):
        here = data.get("channels")
        return None if isinstance(here, list) and channel not in here else {k: side(v, channel) for k, v in data.items()}
    return [v for v in (side(v, channel) for v in data) if v is not None] if isinstance(data, list) else data


def merged(contract, chat):
    """The contract the chat runs: contract_chat holds only the entries that differ, each of them whole."""
    out = dict(contract)
    for part, entries in chat.items():
        out[part] = {**(contract.get(part) or {}), **entries} if isinstance(entries, dict) else entries
    return out


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n", text) if s.strip()]


def call_words(text):
    """The sentences that speak of a call, without those that forbid it."""
    return [s for s in sentences(text) if CALL_WORDS.search(s) and not forbids(s)]


def forbids(sentence):
    """Never write "stay on the line"; there is no number they are calling from."""
    hit = CALL_WORDS.search(sentence)
    return bool(hit and DENIED.search(sentence[:hit.start()]))


def phrases(tool):
    found = ((tool or {}).get("commit") or {}).get("phrases") or {}
    return [p for p in (found.values() if isinstance(found, dict) else found) if isinstance(p, str)]


def problems(layer, contract, texts, read_backs, greeting="", sms=False, promised=False, native=False, voice_texts=None):
    """[(level, text)] about what the chat reads. contract and texts are those of the chat; read_backs finds the orders to repeat a value."""
    out, mine = [], "\n".join(words(side(layer)))
    if layer and not has_side(layer):
        out.append(("RED", "the layer does not say anywhere what is different in a chat: write the chat sides (voice-and-chat.md, part 2, the list), one for each (T) dialog that differs"))
    for name in sorted(set(voice_texts or {}) - set(texts)):
        if name.endswith("_second"):
            out.append(("RED", "%s is missing in the chat, so a second booking in the same chat is not possible: keep the step with \"tool\" in the chat version of its scenario" % name))
        else:
            out.append(("LOOK", "the scenario %s is missing in the chat. On purpose?" % name))
    platform, tools = contract.get("platform_tools") or {}, contract.get("native_tools") or {}
    live = [(n, t) for n, t in tools.items() if t and (not t.get("target") or (platform.get(t["target"]) or {}).get("enabled") is True)]
    runs = [t for t in platform.values() if t and t.get("enabled") is True]
    told = words([list(texts.values()), [t for _, t in live], runs], ("title",))
    for name, found in (("speak of a call", call_words), ("order to read a value back or out digit by digit", read_backs)):
        wrong = list(dict.fromkeys(s for text in told for s in found(text) if not forbids(s)))
        own = [s for s in wrong if s in mine]
        if own:
            out.append(("RED", "%d sentences of the layer that the chat reads %s, the first: \"%s\"" % (len(own), name, own[0][:120])))
        if len(wrong) > len(own):
            rest = [s for s in wrong if s not in own]
            out.append(("LOOK", "%d sentences of the template that the chat reads %s, the first: \"%s\". Read a (T) chat: does the agent do it?" % (len(rest), name, rest[0][:120])))
    for name, tool in platform.items():
        if "transfer" in name and (tool or {}).get("enabled") is True:
            out.append(("RED", "%s is open in the chat, and nobody can be connected there: \"channels\": [\"voice\"], and a request to the team instead" % name))
    if not sms:
        says = [n for n, t in live + [(n, t) for n, t in platform.items() if t and t.get("enabled") is True] if any(TEXTS_YOU.search(p) for p in phrases(t))]
        if says:
            out.append(("RED", "%s promises a text message in the chat, and the chat may not send one: write the link into the chat, or the business decides that a chat sends texts" % ", ".join(dict.fromkeys(says))))
    vague = [n for n, t in live if t.get("target") and any(GENERIC.fullmatch(p.strip()) for p in phrases(t))]
    if vague:
        out.append(("RED" if promised else "LOOK", "the phrase that starts %s in a chat does not name its action (\"One moment.\"), so any pause starts it: give it words of its own" % ", ".join(vague)))
    for noun in PHONE_NOUNS:
        if isinstance((layer.get("nouns") or {}).get(noun), str):
            out.append(("RED", "nouns.%s of the layer has no side for the chat, and it replaces the template's: a chat then confirms the number as on a call" % noun))
    if greeting and OF_A_CALL.search(greeting):
        out.append(("RED", "the greeting of the chat speaks of a call: \"%s\"" % greeting[:80]))
    if native and not any((t or {}).get("routes") for t in tools.values()):
        rooms = [n for n, s in (contract.get("scenarios") or {}).items() if s is not None and not re.search(r"finish|_second$", n)]
        if len(rooms) > 1:
            out.append(("RED" if any("intent" in n for n, t in tools.items() if t) else "LOOK",
                        "the chat model calls its tools itself (chat_native_tools_enabled), and no tool changes the scenario: the chat stays in the first of %d. Switch it off, or run the chat in one scenario" % len(rooms)))
    return out


# ------------------------------------------------------------ the dialogs of the Flight Book

WEB_CHAT = re.compile(r"\b(web ?-?chat|chat|website widget|text channel)\b", re.I)
NO_CHAT = re.compile(r"\b(no|not|without|later|next stage|second stage)\b[^.;,]{0,25}\bchat\b|\bchat\b[^.;,]{0,12}(:|-|–|=)?\s*(no|none|later|not\b)", re.I)
# What happens in a dialog by voice and goes another way in a chat; True: the contract of a chat always needs it
SITUATIONS = (
    (True, "a phone number or an e-mail address is given", re.compile(r"(?:\d[\s().-]*){7,}|[\w.+-]+@[\w-]+\.\w+", re.I)),
    (True, "the caller proves who they are", re.compile(r"date of birth|last four digits|verif(y|ying|ied)|member (number|id)|student id", re.I)),
    (False, "a link or a text is sent", re.compile(r"\b(link|text message|sms|texting you|text you)\b", re.I)),
    (False, "a person is asked for", re.compile(r"\b(speak|talk) (to|with) (a|an|some|the|your)\b|real person|human|representative|transfer|connect(ing)? you", re.I)),
)


def wants_chat(channels):
    """What the row "Channels" of the Executive Summary says: True, False, or None when it is empty."""
    if not channels.strip():
        return None
    return bool(WEB_CHAT.search(channels)) and not NO_CHAT.search(channels)


def dialog_gaps(dialogs):
    """dialogs: {ID: its text}. ([(needed, situation that no (T) dialog plays)], IDs of the (T) dialogs)"""
    typed = [i for i in dialogs if i.endswith("(T)")]
    calls = "\n".join(t for i, t in dialogs.items() if not i.endswith("(T)"))
    chats = "\n".join(dialogs[i] for i in typed)
    return [(needed, name) for needed, name, sign in SITUATIONS if sign.search(calls) and not sign.search(chats)], typed
