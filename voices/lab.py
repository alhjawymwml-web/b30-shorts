"""Which voice models does our free key really reach?   python3 voices/lab.py OUTDIR
1 lists every model that can speak (speech, live, video with sound). 2 asks each video model for three seconds and the live models for one line. Nothing here can cost money: the key has no billing. Key = GitHub secret GEMINI_API_KEY."""
import json, os, re, sys, time, urllib.error, urllib.request
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta/"; KEY = (os.environ.get("GEMINI_API_KEY") or "").strip() or sys.exit("no key")
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)


def call(path, body=None):
    q = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers={"x-goog-api-key": KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=240) as r: return r.status, json.loads(r.read())
    except urllib.error.HTTPError as x: return x.code, {"error": x.read().decode("utf-8", "replace").replace(KEY, "***")[:1500]}
    except OSError as x: return 0, {"error": type(x).__name__}


M, tok = [], ""
while True:
    c, d = call("models?pageSize=1000" + (f"&pageToken={tok}" if tok else "")); M += d.get("models", []); tok = d.get("nextPageToken")
    if not tok: break
for m in M:
    w = ",".join(m.get("supportedGenerationMethods", []))
    if re.search("tts|live|native|audio|omni|veo|lyria", m["name"]) or "bidi" in w.lower() or "LongRunning" in w: print("MODEL", m["name"][7:], "|", w, flush=True)
ASK = ("A simple flat 2D cartoon with thick black outlines, vertical 9:16, a narrow street in Baghdad in front of a green house door. A stout Iraqi mother in a purple headscarf stands at the door with a ladle, she looks at the hair of her teenage son in a red sleeveless shirt. "
       "She speaks in thick southern Iraqi dialect (Amara), loud, surprised, laughing and scolding at once, and says exactly: «چا شنو محلّق؟ شو شعرك باقي نفسه!» Sound: only her voice and a quiet street. No music, no writing in the picture.")
for m in M:
    n = m["name"][7:]; w = m.get("supportedGenerationMethods", [])
    if "omni" in n and "generateContent" in w:
        c, d = call(f"models/{n}:generateContent", {"contents": [{"role": "user", "parts": [{"text": ASK}]}], "generationConfig": {"responseModalities": ["VIDEO"]}})
        kinds = [list(p) for x in d.get("candidates", []) for p in x.get("content", {}).get("parts", [])]
        print("TRY", n, c, kinds, str(d.get("error") or d.get("promptFeedback") or "")[:900].replace("\n", " "), flush=True)
        for x in d.get("candidates", []):
            for i, p in enumerate(x.get("content", {}).get("parts", [])):
                if "inlineData" in p:
                    import base64; (OUT / f"{n}-{i}.mp4").write_bytes(base64.b64decode(p["inlineData"]["data"])); print("SAVED", n, flush=True)
    elif any("LongRunning" in k for k in w) and re.search("veo|omni", n):
        c, d = call(f"models/{n}:predictLongRunning", {"instances": [{"prompt": ASK}], "parameters": {"aspectRatio": "9:16"}}); print("TRY", n, c, str(d)[:700].replace("\n", " "), flush=True)
    time.sleep(1)

# ---- the live model as an actor: it hears the situation and answers in the role, one session for each line
import asyncio, base64, wave
ACTOR = ("You are a voice actor in an Iraqi cartoon and you only act, you never talk to the person who writes to you. Your role: {who}. You speak Iraqi Arabic exactly as it is spoken at home in Iraq, never Egyptian, never Gulf, never standard Arabic: the letter چ is ch as in cheese, گ is a hard g, ق as Iraqis say it. "
         "Each message gives you the situation and, between « and », your line. Act the line once, word for word, with real feeling and the natural melody of an Iraqi talking to family. Nothing before it, nothing after it.")


async def live(model, voice, who, cue, form):
    import websockets
    url = API.replace("https", "wss").replace("v1beta/", "ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?key=" + KEY); pcm, said = b"", ""
    async with websockets.connect(url, max_size=None, open_timeout=30) as s:
        await s.send(json.dumps({"setup": {"model": "models/" + model, "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}, "systemInstruction": {"parts": [{"text": ACTOR.format(who=who)}]}, "outputAudioTranscription": {}}}))
        await asyncio.wait_for(s.recv(), 30)
        await s.send(json.dumps({"clientContent": {"turns": [{"role": "user", "parts": [{"text": cue}]}], "turnComplete": True}} if form == "turn" else {"realtimeInput": {"text": cue}}))
        while True:
            c = json.loads(await asyncio.wait_for(s.recv(), 30)).get("serverContent", {})
            for p in c.get("modelTurn", {}).get("parts", []):
                if "inlineData" in p: pcm += base64.b64decode(p["inlineData"]["data"])
            said += c.get("outputTranscription", {}).get("text", "")
            if c.get("turnComplete"): return pcm, said


LINES = [["s", "Puck", "Farhan, 17, cheeky, from a simple family in Amara", "You sit down at the barber, the customer everybody waited for. Shout at the old barber, full of joy, like a man giving a big order: «حجي! سويني عريس!»"],
         ["s2", "Puck", "Farhan, 17, cheeky, from a simple family in Amara", "The old barber tickles you under the arms and you cannot stop laughing. Laugh for two seconds, high and helpless, then squeeze the words out between the laughs: «ههههه.. حجي لا تدغدغني!»"],
         ["m", "Gacrux", "Umm Farhan, 50, a village mother from Amara in the south, loud, warm, quick", "Your son comes home after two hours at the barber and his hair is as long as before. You stare at his head with the ladle in your hand and cry out, half shocked, half laughing at him: «چا شنو محلّق؟ شو شعرك باقي نفسه!»"],
         ["s3", "Puck", "Farhan, 17, cheeky, from a simple family in Amara", "Your mother just asked you: what did he cut, your hair is the same! You answer quietly, bored, completely serious, as if it were the most normal thing: «حلقت أباطي.»"],
         ["f", "Charon", "Abu Farhan, 45, a father from Amara with a deep chest voice and a thick moustache, dead serious, drinks tea", "Your son just said that he shaved his armpits, and lifts one arm. You bless him slowly and solemnly like a sheikh, you wait, you look at the other arm and ask short and suspicious: «نعيماً بويه... والثاني؟»"],
         ["s4", "Puck", "Farhan, 17, cheeky, from a simple family in Amara", "Your father asked about the other armpit, which is a jungle. You lift that arm too and explain it flat and without any shame: «ما كفّت الفلوس.»"]]


async def actors():
    for m in M:
        n = m["name"][7:]
        if "bidi" not in ",".join(m.get("supportedGenerationMethods", [])).lower() or re.search("translate|robotics|lyria", n): continue
        for form in ("turn", "text"):
            good = 0
            for k, v, who, cue in LINES:
                try: pcm, said = await asyncio.wait_for(live(n, v, who, cue, form), 70)
                except Exception as x: print("LIVE", n, form, k, type(x).__name__, str(x)[:260].replace(KEY, "***"), flush=True); break
                if not pcm: print("LIVE", n, form, k, "no sound", flush=True); break
                good += 1
                with wave.open(str(OUT / f"live-{n}-{k}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
                print("LIVE", n, form, k, round(len(pcm) / 48000, 1), "s |", said.strip()[:120], flush=True)
            if good: break

asyncio.run(actors())
