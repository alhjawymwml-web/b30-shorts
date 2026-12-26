"""A first viewer for our own film before it is posted: python3 radar/viewer.py film.mp4 [drama]
The free Gemini API sees and hears a small copy of the film and says what it understood and what is weak. Two different viewers, no script given to them.
Prints lines "VIEWER {json}". The key is the GitHub secret GEMINI_API_KEY."""
import base64, json, subprocess, sys
from pathlib import Path
from watch import KEY, call, models

ASK = """You are watching this vertical short film (Iraqi Arabic, made for Iraqi and Arab adults on YouTube Shorts, TikTok and Instagram) for the first time. Nobody explained it to you. Be a strict, honest viewer and sound engineer, not polite. Listen carefully to the sound.
Answer only with JSON, in English, with these keys:
story: what you understood, in at most 4 sentences;
number_meaning: what the number over the heads means, and at which second you understood it;
unclear: list of [second, what a normal viewer does not understand];
boring: list of [from second, to second, why] where a viewer would swipe away;
strongest: list of [second, why] at most 3;
emotion: did it touch you, at which second, 0-10;
voice: {narrator: natural or robotic 0-10, dialect: is it Iraqi 0-10, too fast or slow, old_man, mother, words that are hard to hear or wrongly pronounced: list of [second, word, what you heard]};
sound: {music: what kind, does it fit, too loud or too quiet against the voice, effects: which are annoying or missing, any click, noise, cut or silence: list of [second, what]};
picture: list of [second, mistake that you see: things going through each other, strange hands or faces, empty picture, wrong text];
captions: {readable 0-10, spelling mistakes, do they cover something important};
ending: is it complete, does the last teaser make you want the next film 0-10;
score: 0-10 for the chance that a stranger watches to the end;
change_three_things: the three changes that would help most, concrete."""

DRAMA = """You are watching this vertical short animation (countryballs: balls with flags talk; English; made for teens and adults all over the world on YouTube Shorts) for the first time. Nobody explained it to you. Be a strict, honest viewer and sound engineer, not polite. Listen carefully to every word.
Answer only with JSON, in English, with these keys:
story: what you understood, in at most 4 sentences;
joke: the running joke, and at which second you understood it;
funny: {score 0-10, best: list of [second, why] at most 3};
heard: list of [second, which ball speaks, the exact words that you HEAR, not the caption]; write down also cut, doubled, mumbled or wrong words;
voices: {natural or robotic 0-10, accents easy to understand 0-10, a ball with the wrong or the same voice as another, too fast or slow};
unclear: list of [second, what a normal viewer does not understand];
boring: list of [from second, to second, why] where a viewer would swipe away;
first_two_seconds: would you stay, 0-10, why;
sound: {music: what kind, does it fit, too loud or too quiet against the voices; effects: which are good, annoying or missing, any click, noise, cut or silence: list of [second, what]};
picture: list of [second, mistake that you see: things going through each other, wrong flag, cropped things, empty picture];
captions: {readable 0-10, spelling mistakes, do they cover something important};
offensive: could people of one of these countries feel insulted, and why;
ending: is it complete, does it make you want the next film 0-10, does it loop well;
comments: three comments that real viewers would write;
score: 0-10 for the chance that a stranger watches to the end;
change_three_things: the three changes that would help most, concrete."""


def main():
    if not KEY:
        sys.exit("The secret GEMINI_API_KEY is missing")
    small = "/tmp/small.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-vf", "scale=480:-2", "-r", "12", "-c:v", "libx264", "-crf", "29", "-preset", "slow", "-c:a", "aac", "-b:a", "128k", "-ac", "1", small], check=True)
    data = base64.b64encode(Path(small).read_bytes()).decode(); print(f"small copy {len(data) / 1e6:.1f} MB"); names, seen = models(), 0
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "video/mp4", "data": data}}, {"text": DRAMA if sys.argv[2:] == ["drama"] else ASK}]}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3}}
    for n in names[:9]:
        for k in range(2):
            c, d = call(f"models/{n}:generateContent", body)
            text = "".join(p.get("text", "") for x in d.get("candidates", []) for p in x.get("content", {}).get("parts", []))
            if c == 200 and text:
                try: a = json.loads(text)
                except ValueError: a = {"raw": text[:4000]}
                print("VIEWER " + json.dumps({"model": n, "a": a}, ensure_ascii=False), flush=True); seen += 1; break
            print("HTTP", c, n, str(d.get("error", ""))[:120].replace("\n", " "), flush=True)
            if c != 503: break
        if seen == 2: return
    print("viewers:", seen)


main()
