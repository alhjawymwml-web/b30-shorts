"""Adds the last line of senses/morals.json to the Hamni films (the owner, 28-12: a lesson and a strong result): the result is seen, Hamni says one line close to us, back to the result with the question. python3 stick/hamni/moral.py h01 h02 ..."""
import copy, json, sys
M = json.load(open("senses/morals.json", encoding="utf-8"))["moral"]
for k in sys.argv[1:]:
    p = f"stick/hamni/{k}.json"; d = json.load(open(p, encoding="utf-8"))
    if d["lines"][-1]["scene"] == "moral": d["lines"][-1]["say"] = M[k]
    else:
        L = d["lines"][-1]; L["after"] = max(1.0, min(L["after"], 1.3)); d["lines"].append({"scene": "moral", "who": "f", "say": M[k], "after": 2.2, "act": "quiet and warm, straight to the listener, like an old proverb that he has just understood himself; every word clear, a small smile at the end", "vol": 0})
        s = ([x for x in d["stage"] if x.get("ask")] or d["stage"])[-1]; d["stage"] = d["stage"][:d["stage"].index(s) + 1]; s.pop("ask", 0); x, y, a, b = s["cam"]; m = a + (b - a) * .4; s["cam"] = [x, y, a, m]; v = [x for x in d["stage"] if any(w.get("talk") and w["p"] in ("eye", "tea", "hammer", "show", "pot", "sum", "samoon", "falafel", "sip", "gift", "tray", "type") for w in x["who"])]; q = copy.deepcopy(v[-1]); q.pop("shake", None); q.update({"at": "moral-0.05", "cam": [540, 800, 1.18, 1.32]}); r = copy.deepcopy(s); r.pop("shake", None); r.update({"at": "moral.end+0.1", "cam": [x, y, m, b], "ask": 1}); d["stage"] += [q, r]
    open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); print(k, [x["at"] for x in d["stage"]][-4:])
