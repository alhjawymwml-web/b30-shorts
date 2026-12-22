# Visual fixes for the cosmos video. Safe to run again: finished edits are skipped.
# The first set (Jupiter light, stars, view offset, Baghdad pin) is already in engine.js since run 7.


def patch(path, edits):
    s = open(path, encoding="utf-8").read()
    for old, new in edits:
        if new in s:
            continue
        if s.count(old) != 1:
            raise SystemExit(f"patch: expected one match in {path}, found {s.count(old)}: {old[:70]}")
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8").write(s)


patch("cosmos/engine.js", [
    # Start farther from the core, so that the scene does not open on almost empty space.
    ("Math.exp(mix(Math.log(0.03), Math.log(3.9), e))", "Math.exp(mix(Math.log(0.4), Math.log(3.9), e))"),
    ("const k = 0.06 + 0.94 * clamp(", "const k = 0.14 + 0.86 * clamp("),
])
patch("cosmos/index.jsx", [
    # Dark plate behind the pin labels: gold text was lost on the desert.
    ("fontWeight: 800, fontSize: 40, color: \"#FFC24A\",",
     "fontWeight: 800, fontSize: 40, lineHeight: 1.3, padding: \"2px 20px 6px\", borderRadius: 26, background: \"rgba(2,3,14,.78)\", color: \"#FFC24A\","),
])
print("patch ok")
