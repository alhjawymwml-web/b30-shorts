# Visual fixes for cosmos/engine.js. Safe to run again: finished edits are skipped.
P = "cosmos/engine.js"
s = open(P, encoding="utf-8").read()


def edit(old, new):
    global s
    if new in s:
        return
    if s.count(old) != 1:
        raise SystemExit(f"patch: expected one match, found {s.count(old)}: {old[:70]}")
    s = s.replace(old, new)


# Jupiter: keep detail in the bright bands and turn the red spot to the camera.
edit("c=pow(c,vec3(1.12))*1.2;", "c=pow(c,vec3(1.4))*1.0;")
edit("ball.rotation.y = -0.35 + s * 0.09;", "ball.rotation.y = -0.95 + s * 0.09;")
# Darker space, brighter stars.
edit("new THREE.MeshBasicMaterial({ map: t.nebula,", "new THREE.MeshBasicMaterial({ color: 0x9a9aaa, map: t.nebula,")
edit("s: 1.5 + b * 7,", "s: 2.4 + b * 9,")
edit("}, 800, 12, 0.95);", "}, 800, 14, 1.7);")
# The galaxy was pure white while the camera was close to its core.
edit("update: (s) => { spin.rotation.y = 0.6 + s * 0.05; } };",
     "update: (s, cam) => { spin.rotation.y = 0.6 + s * 0.05; const k = 0.06 + 0.94 * clamp(Math.log(cam.position.length() / 0.06) / Math.log(60)) ** 2; plane.material.color.setScalar(k); cloud.material.uniforms.gain.value = 0.9 * k; } };")
edit("flash: Math.exp(-t * 5),", "flash: 0.7 * Math.exp(-t * 9),")
# Picture 40 px lower, so that the planets stay clear of the title.
edit("const cam = new THREE.PerspectiveCamera(35, W / H, 0.01, 2000);",
     "const cam = new THREE.PerspectiveCamera(35, W / H, 0.01, 2000);\n  cam.setViewOffset(W, H, 0, -40, W, H);")
# TON 618 at 40 billion solar masses is about 242 times as wide as Betelgeuse.
edit("hole: 1 / 200 };", "hole: 1 / 242 };")
# The last scene shows the Middle East, with a pin on Baghdad (33.3 N, 44.4 E).
edit("  tilt.add(ball);\n  g.add(tilt, shell([0.28, 0.58, 1], 3.2, 1.5, 1.09));\n  return { obj: g, update",
     "  tilt.add(ball);\n  const pin = new THREE.Object3D(), pu = ((44.4 + 180) * Math.PI) / 180, pv = ((90 - 33.3) * Math.PI) / 180;\n  pin.position.set(-Math.cos(pu) * Math.sin(pv), Math.cos(pv), Math.sin(pu) * Math.sin(pv));\n  ball.add(pin);\n  g.add(tilt, shell([0.28, 0.58, 1], 3.2, 1.5, 1.09));\n  return { obj: g, pin, update")
edit("      w.bodies.push(main);\n", "      w.bodies.push(main);\n      w.pin = main.pin;\n")
edit("shoot(world(\"earth\"), mix(22, F, q), 0.1 * (1 - q), s);\n      return { flash: Math.exp(-(t - D) * 4.5), shake: 0 };",
     "const he = world(\"earth\");\n      shoot(he, mix(22, F, q), 0.1 * (1 - q), t - D + 2);\n      he.pin.getWorldPosition(v);\n      return { mark: { ...project(v.clone()), r: 22, o: clamp((t - D - 0.7) / 0.35) }, flash: Math.exp(-(t - D) * 4.5), shake: 0 };")
open(P, "w", encoding="utf-8").write(s)
print("patch ok")
