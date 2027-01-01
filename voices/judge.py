"""Which recording sounds most like home? A blind ranking of several recordings of the same lines.   python3 voices/judge.py voices/judge.json DIR
judge.json: {"clips": {"name": ["TAG/FILE", ...one file or the lines in order]}, "video": ["YouTube address", ...films whose voices the owner likes: the same questions, as a measure]}. DIR = the downloaded files. Every free model that still answers votes once, each with another order. Needs ffmpeg and GEMINI_API_KEY."""
import base64, json, random, subprocess, sys
from pathlib import Path
sys.path.insert(0, "radar")
from watch import call, models

J = json.load(open(sys.argv[1], encoding="utf-8")); D = Path(sys.argv[2]); N = list(J["clips"]); B = {}
for n in N:
    f = J["clips"][n]; a = sum([["-i", str(D / x)] for x in f], []); q = "".join(f"[{i}:a]aresample=24000,silenceremove=1:0:-45dB,areverse,silenceremove=1:0:-45dB,areverse,loudnorm=I=-18,aresample=24000,apad=pad_dur=0.35[x{i}];" for i in range(len(f))) + "".join(f"[x{i}]" for i in range(len(f))) + f"concat=n={len(f)}:v=0:a=1"
    B[n] = base64.b64encode(subprocess.run(["ffmpeg", "-v", "error", *a, "-filter_complex", q, "-ac", "1", "-b:a", "96k", "-f", "mp3", "-"], check=True, capture_output=True).stdout).decode()
RANK = """You grew up in Iraq and you know at once whether somebody is from Baghdad, from the south (Amara, Basra), from another Arab country, or a machine that reads Arabic aloud. You hear {n} recordings of the SAME short family scene (a son, his mother, his father), named {names}. Judge only the SOUND, never the words: the melody of the sentences, how چ گ ق and the long vowels sound, whether they talk like people at home or read a text.
Answer only with JSON: {{"clips": [{{"name": "A", "iraqi": 0-10, "sounds_like": "Baghdad | south of Iraq | Gulf | Egypt | Levant | standard Arabic reader | other", "home": 0-10 (10 = people talking at home, 0 = reads aloud), "acting": 0-10, "fault": "the worst thing, at most 10 words"}}], "order": ["best first, all names"]}}"""
ONE = """You grew up in Iraq. Listen to the voices of this short film. Judge only the SOUND, never the story: the melody of the sentences, how چ گ ق and the long vowels sound, whether they talk like people at home or read a text. Answer only with JSON: {"iraqi": 0-10, "sounds_like": "Baghdad | south of Iraq | Gulf | Egypt | Levant | standard Arabic reader | other", "home": 0-10, "acting": 0-10, "what_makes_it_real": "at most 25 words", "fault": "at most 10 words"}"""
P, S, votes = {n: 0 for n in N}, {n: [] for n in N}, 0; M = models()
ask = lambda m, parts: call(f"models/{m}:generateContent", {"contents": [{"parts": parts}], "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}})
text = lambda d: "".join(p.get("text", "") for x in d.get("candidates", []) for p in x.get("content", {}).get("parts", []))
for m in M:
    o = N[:]; random.Random(m).shuffle(o); L = "ABCDEFGHIJKL"[:len(o)]; parts = [{"text": RANK.format(n=len(o), names=", ".join(L))}]
    for l, n in zip(L, o): parts += [{"text": f"Recording {l}:"}, {"inlineData": {"mimeType": "audio/mp3", "data": B[n]}}]
    c, d = ask(m, parts)
    try: r = json.loads(text(d)); who = dict(zip(L, o)); R = [who[x] for x in r["order"] if x in who]; assert len(R) == len(o)
    except Exception as x: print("NO VOTE", m, c, type(x).__name__, str(d.get("error", ""))[:90].replace("\n", " "), flush=True); continue
    votes += 1
    for i, n in enumerate(R): P[n] += i + 1
    for z in r["clips"]: S[who[z["name"]]].append((z["iraqi"], z["home"], z["acting"], z["sounds_like"], z["fault"]))
    print("VOTE", m, " > ".join(R), flush=True)
for n in sorted(N, key=lambda n: P[n]): print("CLIP", n, "place", round(P[n] / max(1, votes), 1), "| iraqi, home, acting", [round(sum(s[i] for s in S[n]) / max(1, len(S[n])), 1) for i in range(3)], "|", [s[3] for s in S[n]], "|", [s[4] for s in S[n]], flush=True)
for v in J.get("video", []):
    for m in M:
        c, d = ask(m, [{"fileData": {"fileUri": v}, "videoMetadata": {"startOffset": "0s", "endOffset": "40s"}}, {"text": ONE}])
        if c == 200 and text(d): print("VIDEO", v[-11:], m, text(d).replace("\n", " ")[:600], flush=True); break
