"""What does a stranger understand? Whisper writes down the trial recordings and compares them with the script.   python3 voices/hear.py DIR voices/open.json   (names ENGINE-PERSON.wav; needs faster-whisper)"""
import difflib, json, re, sys
from pathlib import Path
from faster_whisper import WhisperModel
M = WhisperModel("small", device="cpu", compute_type="int8"); J = {p["id"]: p for p in json.load(open(sys.argv[2], encoding="utf-8"))}
flat = lambda s: re.sub(r"[^a-z0-9ء-ي ]", "", re.sub("[أإآ]", "ا", s.lower().replace("گ", "ك").replace("چ", "ج").replace("ة", "ه").replace("ى", "ي"))).split()
for f in sorted(Path(sys.argv[1]).rglob("*.wav")):
    p = J.get(f.stem.split("-")[-1])
    if not p: continue
    t = " ".join(s.text.strip() for s in M.transcribe(str(f), language=p["lang"], beam_size=5, condition_on_previous_text=False)[0]); a = " ".join(l["say"] for l in p["lines"])
    print("HEARD", f.stem, round(100 * difflib.SequenceMatcher(None, flat(a), flat(t)).ratio()), "% of the words |", t, flush=True)
