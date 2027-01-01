"""Google's live models as actors: every line is acted in its own small scene instead of being read.   python3 voices/live.py hero/f15.json OUTDIR TAKES
Take 1 = the first model for all lines, take 2 = the second, and so on. Words and "act" of the episode stay as they are (voices/talk.py reads the same file). A line is asked again when the words that came back are not the words of the script.
A ball story: python3 voices/live.py drama/d10.json OUTDIR act -> one file for every ball with the name and the release tag that drama/build.py looks for (tags.txt), so the daily limit of the reading models is not needed for them either. One more word, "in,pc" = only these balls.
Each take is one file with 0.8 s of silence between the lines, so studio/make.py uses it like any other take. Does not touch the daily limit of the reading models, but has its own: three lines at a time are fine, nine at once were refused (1-1). Needs websockets, numpy; key = GitHub secret GEMINI_API_KEY."""
import subprocess, asyncio, base64, difflib, hashlib, json, os, re, sys, wave
from pathlib import Path
import numpy as np

MODELS = ["gemini-2.5-flash-native-audio-latest", "gemini-4-live", "gemini-3.8-live"]  # order of the blind ranking of 1-1-2027 (voices/judge.py)
KEY = (os.environ.get("GEMINI_API_KEY") or "").strip() or sys.exit("no key"); SR = 24000
URL = "wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?key=" + KEY
ROLE = ("You are a voice actor in an Iraqi cartoon and you only act, you never talk to the person who writes to you. Your role: {who} You speak Iraqi Arabic exactly as it is spoken at home in Iraq, never Egyptian, never Gulf, never standard Arabic: the letter چ is ch as in cheese, گ is a hard g, ق as Iraqis say it. {base}"
        "Each message gives you the situation and, between « and », your line. Act the line once, word for word, with real feeling and the natural melody of an Iraqi talking to family. Nothing before it, nothing after it.")
BALL = ("You are a voice actor in a very funny English cartoon with talking country balls for people all over the world. You only act, you never talk to the person who writes to you. Your role and way of speaking: {how} Keep this voice and accent in every line. "
        "Each message gives you the situation and, between « and », your line. Act it once, word for word, with big clear feeling and good timing. Nothing before it, nothing after it, no other sound.")
flat = lambda s: re.sub(r"[^ء-يa-z]", "", re.sub("[أإآ]", "ا", s.lower().replace("گ", "ق").replace("چ", "ج").replace("ة", "ه").replace("ى", "ي")))


SHORT = lambda n: 0.045 * n + 0.15  # seconds: shorter than this, n letters cannot have been said (1-1: "Here. COOKIES." came back in 0.47 s, the end was cut)
DOOR = asyncio.Semaphore(3)  # 1-1: nine lines at once -> "You exceeded your current quota", and a film was lost; three at a time, and after such an answer a pause


async def act(*q):
    async with DOOR: a, said = await play(*q)
    if not len(a): raise ValueError("no sound came")
    return a, said


async def play(model, voice, role, cue):
    import websockets
    pcm, said = b"", ""
    async with websockets.connect(URL, max_size=None, open_timeout=30) as s:
        await s.send(json.dumps({"setup": {"model": "models/" + model, "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}, "systemInstruction": {"parts": [{"text": role}]}, "outputAudioTranscription": {}}}))
        await asyncio.wait_for(s.recv(), 30); await s.send(json.dumps({"clientContent": {"turns": [{"role": "user", "parts": [{"text": cue}]}], "turnComplete": True}}))
        while True:
            c = json.loads(await asyncio.wait_for(s.recv(), 30)).get("serverContent", {})
            for p in c.get("modelTurn", {}).get("parts", []):
                if "inlineData" in p: pcm += base64.b64decode(p["inlineData"]["data"])
            said += c.get("outputTranscription", {}).get("text", "")
            if c.get("turnComplete"): return np.frombuffer(pcm, np.int16) / 32768, said


def trim(a):
    e = np.convolve(np.abs(a), np.ones(480) / 480, "same"); on = np.flatnonzero(e > 0.008)
    return a[max(0, on[0] - 1200):on[-1] + 2400] if len(on) else a[:0]


async def line(ep, k, model, tries=6):
    l = ep["lines"][k]; best = None; before = ep["lines"][k - 1] if k else None
    cue = (f"Before you, {ep['acts'][before['who']].split(',')[0]} has said: «{before['say']}». " if before and before["who"] != l["who"] else "") + f"Now you: {l['act']}. Your line: «{l['say']}»"
    for t in range(tries):
        try: a, said = await asyncio.wait_for(act(model, ep["voices"][l["who"]][0], ROLE.format(who=ep["acts"][l["who"]], base=ep.get("base", "")), cue), 400)
        except Exception as x: print("FAIL", model, k, type(x).__name__, str(x)[:160].replace(KEY, "***"), flush=True); await asyncio.sleep(20 + 15 * t if "quota" in str(x) else 4); continue
        a = trim(a); n = len(flat(l["say"])); fit = difflib.SequenceMatcher(None, flat(l["say"]), flat(said), autojunk=False).ratio() if said else 0.5; s = len(a) / SR
        q = fit - 0.25 * max(0, s - 0.16 * n - 1.2) - 0.5 * (s < SHORT(n)); print("LINE", model, k, l["who"], round(s, 2), "s fit", round(fit, 2), "|", said.strip()[:90], flush=True)
        if len(a) and (best is None or q > best[0]): best = (q, a)
        if q > 0.93: break
    return best[1] if best else None


def kept(old, d="old"):
    """A line that was good before: "old": "talk-f19-34/f19-take1.wav#4" = piece 4 (from 0) of that take. The pieces are parted by 0.8 s of exact silence."""
    name, _, k = old.partition("#"); tag, _, file = name.partition("/"); p = Path(d) / tag / file
    if not p.exists(): p.parent.mkdir(parents=True, exist_ok=True); subprocess.run(["gh", "release", "download", tag, "-p", file, "-O", str(p)], check=True, stdin=subprocess.DEVNULL)
    with wave.open(str(p)) as w: assert w.getframerate() == SR; a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    on = np.flatnonzero(a); gap = np.flatnonzero(np.diff(on) > 0.7 * SR); return a[on[np.r_[0, gap + 1][int(k)]]:on[np.r_[gap, len(on) - 1][int(k)]] + 1]


async def main(f, out, takes):
    ep = json.load(open(f, encoding="utf-8")); out.mkdir(parents=True, exist_ok=True); done = 0
    async def one(k, m): return kept(ep["lines"][k]["old"]) if ep["lines"][k].get("old") else await line(ep, k, m)
    for m in ([MODELS[0]] * takes if ep.get("same") else MODELS[:takes]):  # "same" = every take by the first actor
        L = await asyncio.gather(*[one(k, m) for k in range(len(ep["lines"]))]); miss = [k for k, a in enumerate(L) if a is None]
        if miss: print("NO_TAKE", m, "lines", miss, flush=True); continue
        T = []; done += 1
        for a, l in zip(L, ep["lines"]):  # a shout may be louder than a whisper, but three times less than the models make it
            if l.get("old"): T += [a, np.zeros(int(0.8 * SR))]; continue  # it has its loudness already
            r = 20 * np.log10(np.sqrt(np.mean(a[np.abs(a) > 0.02] ** 2)) + 1e-9); T += [np.clip(a * 10 ** ((-17 + 0.35 * (r + 17) - r) / 20), -0.97, 0.97), np.zeros(int(0.8 * SR))]
        with wave.open(str(out / f"{ep['id']}-take{done}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.concatenate(T[:-1]) * 32767).astype(np.int16).tobytes())
        print("TAKE", f"{ep['id']}-take{done}.wav", m, round(sum(len(a) for a in T) / SR, 1), "s", flush=True)
    if not done: sys.exit("NO_TAKE")


async def ball(ep, who, out, model):
    voice, how = ep["voices"][who][:2]; L = [(k, l) for k, l in enumerate(ep["lines"]) if l["who"] == who]; say = [l["say"] for _, l in L]; name = ep["id"] + who
    role = BALL.format(how=re.sub(r"\s*(Read only the lines|Lines:).*$", "", how, flags=re.S).strip().rstrip(":") + "."); W = []

    async def one(k, l):
        b = ep["lines"][k - 1] if k else None; best = None
        cue = (f"Just before you, another ball said: «{b['say']}». " if b and b["who"] != who else "You start. " if not k else "You go on. ") + (l["act"] + ". " if l.get("act") else "") + f"Your line: «{l['say']}»"
        for t in range(6):
            ask, m = (cue, model) if t < 2 else (f"Say this out loud now, in your voice and with feeling, only this: «{l['say']}»", model if t < 3 else MODELS[t % 2 + 1])  # 1-1: "Mild." and "WHAT?!" came back without a sound six times
            try: a, said = await asyncio.wait_for(act(m, voice, role, ask), 400)
            except Exception as x: print("FAIL", name, k, type(x).__name__, str(x)[:160].replace(KEY, "***"), flush=True); await asyncio.sleep(20 + 15 * t if "quota" in str(x) else 4); continue
            a = trim(a); n = len(flat(l["say"])); fit = difflib.SequenceMatcher(None, flat(l["say"]), flat(said), autojunk=False).ratio() if said else 0.5; s = len(a) / SR
            q = fit - 0.25 * max(0, s - 0.13 * n - 1.4) - 0.5 * (s < SHORT(n)); print("LINE", name, k, round(s, 2), "s fit", round(fit, 2), "|", said.strip()[:80], flush=True)
            if len(a) and (best is None or q > best[0]): best = (q, a)
            if q > 0.95: break
        return best[1] if best and best[0] > 0.45 else None  # 1-1: Mexico said "¿Qué?" in place of "WHAT?!"

    for a in await asyncio.gather(*[one(k, l) for k, l in L]):
        if a is None: return print("NO_TAKE", name, flush=True)
        r = 20 * np.log10(np.sqrt(np.mean(a[np.abs(a) > 0.02] ** 2)) + 1e-9); W += [np.clip(a * 10 ** ((-18 - r) / 20), -0.97, 0.97), np.zeros(int(0.9 * SR))]
    with wave.open(str(out / f"voice-{name}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.concatenate(W[:-1]) * 32767).astype(np.int16).tobytes())
    with open(out / "tags.txt", "a") as f: f.write(f"voice-{name}-" + hashlib.sha256(("gemini-3.8-flash-tts" + voice + how + "\n\n".join(say)).encode()).hexdigest()[:8] + f" voice-{name}.wav\n")  # the same tag as drama/build.py
    print("BALL", name, voice, len(say), "lines", flush=True)


async def balls(f, out, only="", model=MODELS[0]):
    ep = json.load(open(f, encoding="utf-8")); out.mkdir(parents=True, exist_ok=True)
    for who in ep["voices"]:
        if any(l["who"] == who for l in ep["lines"]) and (not only or who in only.split(",")): await ball(ep, who, out, model)


if __name__ == "__main__": asyncio.run(balls(sys.argv[1], Path(sys.argv[2]), *sys.argv[4:5]) if sys.argv[3] == "act" else main(sys.argv[1], Path(sys.argv[2]), int(sys.argv[3])))
