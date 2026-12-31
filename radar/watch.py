"""Watches public YouTube Shorts with the free Gemini API and writes down how they are built (hook, cuts, sound, ending).
Input: radar/watch.txt, one line for each video: ID note (a note that starts with "long" = a long video, story questions; "words" = the exact words of a public talk show, "poem" = how a poem is recited, "comic" = how a comedy character is funny). Output: one JSON line for each video in the log and radar/watched.jsonl.
We learn how a video is built. We never copy its pictures, words or sound. The key is the GitHub secret GEMINI_API_KEY."""
import json, os, re, sys, time, urllib.error, urllib.request
from pathlib import Path

API, HERE = "https://generativelanguage.googleapis.com/v1beta/", Path(__file__).resolve().parent
KEY = (os.environ.get("GEMINI_API_KEY") or "").strip()
ASK = """You are a strict editor of short vertical videos. Watch this video with its sound and describe how it is BUILT. Times in seconds with one decimal.
Answer only with JSON with these keys:
first_frame: what is on the screen at 0.0 (objects, faces, size, text word for word);
first_3s: list of [time, what happens or is said];
voice: null or {language_or_dialect, man_or_woman, tone, words_per_second, first_sentence, sounds_like_ai};
music: style, energy, does it follow the pictures;
sound_effects: list of the main ones and when;
text_on_screen: how much, where, size, colours, word-by-word captions or titles;
cuts: number of scenes or camera changes, and the longest time without a change;
story: list of [time, step] with at most 9 steps;
twist_or_payoff: {time, what};
ending: what happens in the last 2 seconds and whether it loops back to the start;
characters: how faces and feelings are shown;
picture_style: 2D, 3D, AI video, real footage, detail level;
why_people_stay: at most 3 short reasons, based on what you saw;
why_people_comment: at most 2 short reasons;
weak_points: at most 3."""

LONG = """You are a strict story editor. Watch this whole long YouTube video (countryballs, 8 to 15 minutes, made by a small new channel) with its sound and describe how it is BUILT, so that a writer can learn the craft (never copy the story). Times as m:ss.
Answer only with JSON, in English, with these keys:
first_15s: list of [time, what is seen, the words said];
promise: what question or promise keeps people watching, and when it is given;
narrator: null or {tone, how often against the balls talking};
voices: do the balls speak with voices or only text, how many voices, natural or robotic, humour of the accents;
story: list of [time, step, the feeling] with at most 16 steps;
rules_or_repeats: what repeats in every part and how each part gets bigger or different;
gags_per_minute: number and the 4 best gags with time;
facts: real facts that are used, at most 6, with time;
scene_length: middle length of a picture before it changes, in seconds, and the longest;
picture: how good is the drawing 0-10, background, camera moves, how much really moves, cheap or rich, text on the screen;
music_and_effects: what kind, where it changes, silence;
emotional_peak: {time, what, why it works};
ending: last 30 s, what happens, call to action, next video;
retention_tricks: list of [time, trick], at most 8;
weak_points: at most 4, what we could do better;
why_it_got_views: at most 4 reasons based on what you saw."""


WORDS = """This is a clip of an Iraqi television talk show (a man, a woman and a host who all speak Iraqi Arabic). Write down exactly what is said, word for word in Iraqi dialect with Arabic letters, nothing corrected, nothing left out, nothing added. If you cannot hear a word, write [?].
Answer only with JSON with these keys:
lines: list of {t: start in seconds, e: end in seconds, who: "man" or "woman" or "host", say: the exact words, how: the feeling and the way it is said, hands_and_face: what the speaker does};
look: what the man, the woman and the host look like and wear, the studio, in simple words for somebody who draws a cartoon;
funniest: list of {t, e, why} for at most 4 moments at which people laugh, the best first;
talks_about_religion_or_party: list of {t, e} of moments that speak about faith, holy persons, a religious leader or a party;
accuses: list of {t, e} of moments in which somebody is accused of a crime, a lie or a false paper."""


POEM = """Somebody recites Iraqi folk poetry (spoken, not sung) in this clip. Listen to HOW it is recited, like a voice coach who must teach this way of speaking to an actor. Use your ears, not what you know of the poem. If you cannot hear something surely, write "?".
Answer only with JSON, in English, only the poem itself in Arabic letters:
before: what is said before the poem, word for word;
halves: list, one for each half line in the order you hear them (also when it is said twice), of {t: start in seconds, e: end in seconds, say: the exact words you hear with the vowel signs as they are pronounced in Iraq, stretched: list of [word, syllable, how long in seconds], strong: the words he leans on, pitch: how the voice moves from the first to the last word (rise, stay, fall), loud: how the loudness moves, last_word: how the last word is said (long, short, falling, held), pause_after: silence in seconds};
rhythm: is it an even beat, how many beats in a half line, words per second compared with his normal speech;
voice: chest or throat, breath, smile, trembling, what makes it sound like poetry and not like a sentence;
hands_and_face: what he does while he recites;
people_around: do they repeat a word, call out, clap, and exactly when;
after: what is said or happens after it;
coach: six short commands to an actor so that he recites a new line in exactly this manner."""


COMIC = """This is an Iraqi comedy sketch in a southern Iraqi dialect, made of acted scenes. A writer must learn HOW the main character is funny, to invent another character with other words (never to copy). Use only what you see and hear; if you cannot hear something, write "?".
Answer only with JSON, in English, only spoken words in Arabic letters:
character: {wants: what this person wants in every scene, belief: what the person thinks of herself or himself, flaw: the bad habit, how_speaks: speed, loudness, melody, favourite kinds of words, body: hands, face, way of sitting and walking};
scenes: list of at most 10 {t: m:ss, situation, joke: what exactly makes it funny, words: the funniest short line as you hear it, who_reacts: how the others react};
engine: in two sentences the pattern that repeats in all scenes;
runs: what comes back again and grows;
others: the other people and what each one is there for;
best3: the three funniest moments with time and why;
ending: how it ends;
religion_or_insults: list of {t, what} that a careful channel must leave out."""


def cut(note):  # "words 31:26-34:40 ..." = only this part of a long video
    m = re.search(r"\b([\d:]+)-([\d:]+)\b", " ".join(note)); sec = lambda v: sum(int(q) * 60 ** i for i, q in enumerate(reversed(v.split(":"))))
    return {"videoMetadata": {"startOffset": f"{sec(m[1])}s", "endOffset": f"{sec(m[2])}s"}} if m and ":" in m[1] else {}


def call(path, body=None):
    q = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers={"x-goog-api-key": KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=int(os.environ.get("CALL_S", 300))) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, {"error": e.read().decode("utf-8", "replace").replace(KEY, "***")[:3000]}
    except OSError as e:
        return 0, {"error": type(e).__name__}


def models():
    c, d = call("models?pageSize=1000")
    if c != 200:
        sys.exit(f"Gemini refused the key: HTTP {c}")
    ok = [m["name"].split("/")[-1] for m in d["models"] if "generateContent" in m.get("supportedGenerationMethods", [])]
    ok = [n for n in ok if re.fullmatch(r"gemini-[\d.]+-flash(-lite)?(-preview.*)?", n)]
    ok.sort(key=lambda n: ("lite" in n, -float(re.search(r"[\d.]+", n)[0]), "preview" in n))
    print("models:", ", ".join(ok))
    return ok


def main():
    if not KEY:
        sys.exit("The secret GEMINI_API_KEY is missing")
    names, out = models(), HERE / "watched.jsonl"
    rows = [l.split(None, 1) for l in (HERE / "watch.txt").read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith(("#", "viewer "))]
    for vid, *note in rows:
        body = {"contents": [{"parts": [{"fileData": {"fileUri": "https://www.youtube.com/watch?v=" + vid, "mimeType": "video/mp4"}, **cut(note)}, {"text": LONG if note and note[0].startswith("long") else WORDS if note and note[0].startswith("words") else COMIC if note and note[0].startswith("comic") else POEM if note and note[0].startswith("poem") else ASK}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2, **({"mediaResolution": "MEDIA_RESOLUTION_LOW"} if note and note[0].startswith("long") else {})}}
        for k in range(8):
            if not names:
                return print("No model left for today")
            c, d = call(f"models/{names[0]}:generateContent", body)
            text = "".join(p.get("text", "") for x in d.get("candidates", []) for p in x.get("content", {}).get("parts", []))
            if c == 200 and text:
                try:
                    a = json.loads(text)
                except ValueError:
                    a = {"raw": text[:3000]}
                line = json.dumps({"id": vid, "note": " ".join(note), "model": names[0], "a": a}, ensure_ascii=False)
                print("WATCHED " + line, flush=True)
                with out.open("a", encoding="utf-8") as f:
                    f.write(line + "\n")
                break
            print("HTTP", c, names[0], str(d.get("error") or d)[:260], flush=True)
            if c in (404, 400, 403) or "PerDay" in str(d.get("error")) or k in (3, 5):
                names.append(names.pop(0)) if c not in (404,) and "PerDay" not in str(d.get("error")) else names.pop(0)
            time.sleep(20 if c in (429, 503, 500, 0) else 3)
        time.sleep(5)


if __name__ == "__main__":
    main()
