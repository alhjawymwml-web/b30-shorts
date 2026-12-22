# Fixes after ocean-test9. Safe to run again: finished edits are skipped.


def patch(path, edits):
    s = open(path, encoding="utf-8").read()
    for old, new in edits:
        if new in s:
            continue
        if s.count(old) != 1:
            raise SystemExit(f"patch: expected one match in {path}, found {s.count(old)}: {old[:80]}")
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8").write(s)


patch("ocean/engine.js", [
    # Sea floor reaches the camera, so that no cut edge is visible.
    ("grid(130, 130, (a, b) => { const x = (a - 0.5) * 16, z = (0.5 - b) * 16 - 2;",
     "grid(190, 190, (a, b) => { const x = (a - 0.5) * 22, z = (0.5 - b) * 22 - 2;"),
    # Everest: hidden under a normal floor until it rises.
    ("const m = grid(240, 240, (a, b) => { const x = (a - 0.5) * 7, z = (0.5 - b) * 7;",
     "root.add(floor(BASE + 0.02, 0x6f675b, 11));\n  const m = grid(240, 240, (a, b) => { const x = (a - 0.5) * 7, z = (0.5 - b) * 7;"),
    ("g.g.scale.set(1, mix(0.05, 1, k), 1);", "g.g.scale.set(1, Math.max(k, 0.001), 1);\n        g.g.visible = t > T;"),
    ("g.surf.material.opacity = 0.2 * k;", "g.surf.material.opacity = 0.09 * k;"),
    # Whale: smooth outline, shorter beak, flippers with correct shading.
    ("[[0, 0.012], [0.03, 0.06], [0.07, 0.1], [0.12, 0.19], [0.2, 0.27], [0.36, 0.35], [0.52, 0.34], [0.68, 0.24], [0.82, 0.125], [0.92, 0.07], [1, 0.03]]",
     "[[0, 0.01], [0.015, 0.055], [0.05, 0.095], [0.1, 0.155], [0.18, 0.245], [0.34, 0.335], [0.52, 0.325], [0.68, 0.235], [0.82, 0.125], [0.92, 0.065], [1, 0.03]]"),
    ("return mix(prof[i - 1][1], prof[i][1], smooth((q - prof[i - 1][0]) / (prof[i][0] - prof[i - 1][0]))); return 0.03;",
     "{ const a = prof[i - 1], b = prof[i], z = prof[Math.max(0, i - 2)], y = prof[Math.min(prof.length - 1, i + 1)], h = b[0] - a[0], t = (q - a[0]) / h; const ma = ((b[1] - z[1]) / (b[0] - z[0] || 1)) * h, mb = ((y[1] - a[1]) / (y[0] - a[0] || 1)) * h; return Math.max(0.005, (2 * t ** 3 - 3 * t * t + 1) * a[1] + (t ** 3 - 2 * t * t + t) * ma + (3 * t * t - 2 * t ** 3) * b[1] + (t ** 3 - t * t) * mb); } return 0.03;"),
    ("(a < 0.12 ? (0.12 - a) * 0.5 : 0)", "(a < 0.16 ? (0.16 - a) * 0.3 : 0)"),
    ("f.rotateX(s * 0.95 + Math.PI / 2 * (s > 0 ? 0 : 0));\n    f.scale(1, -Math.abs(1), 1);", "f.rotateX(s * (Math.PI - 0.95));"),
    ("g.obj.position.x = mix(0.5, -0.12, smooth(t / dur));", "g.obj.scale.setScalar(0.9); g.obj.position.x = mix(0.42, 0.08, smooth(t / dur));"),
    # Diver a little to the right, away from the depth gauge.
    ("g.position.set(-0.25, -0.2, 0);\n  root.add(g);\n  const rope", "g.position.set(-0.05, -0.2, 0);\n  root.add(g);\n  const rope"),
    # Last scene: 216 x 480 = 103,680 dots, 5 x 4 px apart, brighter when the camera is far.
    ("const nx = 250, ny = 400, dx = 3.72 / nx, dy = 6.6 / ny,", "const px = (20 * Math.tan((17.5 * Math.PI) / 180)) / 1920, nx = 216, ny = 480, dx = 5 * px, dy = 4 * px,"),
    ("gl_PointSize=clamp(2.5*z,2.,46.);", "gl_PointSize=clamp(2.4*z,3.,46.);"),
    ("varying float a; uniform float o; void main()", "varying float a; uniform float o,z; void main()"),
    ("gl_FragColor=vec4(vec3(.09,.36,.62)*a,k*o);", "gl_FragColor=vec4(vec3(.09,.4,.72)*a*mix(1.75,1.,clamp((z-1.)/5.,0.,1.)),k*o);"),
    ("gl_PointSize=clamp(46.*z,64.,240.);", "gl_PointSize=clamp(46.*z,120.,240.);"),
    ("g.obj.position.set(0, -0.1, 0);\n", "g.obj.position.set(0, 0, 0);\n        cam.position.set(0, 0, 10);\n        cam.lookAt(0, 0, 0);\n        cam.updateMatrixWorld();\n"),
    ("new THREE.Vector3(0, -0.1, 0)), text: \"اللي شفناه\"", "new THREE.Vector3(0, 0, 0)), text: \"اللي شفناه\""),
])
patch("ocean/index.jsx", [
    # A caption group never crosses the end of a sentence.
    ("for (let k = 0; k < sc.words.length; k += 3) groups.push(sc.words.slice(k, k + 3));",
     "for (let k = 0; k < sc.words.length;) { const n = k === 0 && sc.first ? sc.first : 3; groups.push(sc.words.slice(k, k + n)); k += n; }"),
])
patch("ocean/script.json", [
    ("\"say\": \"والتايتنك نايمة هنا\"", "\"say\": \"والتايتنك نايمة هنا، من سنة ألف وتسعمية واثنعش\""),
    ("{\"id\": \"everest\", \"big\"", "{\"id\": \"everest\", \"first\": 2, \"big\""),
])
print("ocean patch ok")
