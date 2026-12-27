"""The same Hamni in different drawing styles, for the owner to choose from -> draw/jobs.json"""
import json
WHO = "Hamni, a lazy but clever young Iraqi man of about 23: thick curly black hair, sleepy half-closed eyes, thick black eyebrows, short thin black moustache, calm crooked smile, orange tracksuit jacket with a zip and two white stripes on the sleeves, plain black tracksuit trousers, green plastic slippers. He stands relaxed, one hand in his pocket, in the other hand a small glass of dark red tea on a white saucer. Full figure from head to feet, from the front, he looks at the viewer, alone, centred, much empty space around him."
END = "No writing, no letters, no logos, no flags."
S = {"3d": ("Modern 3D animated family film character, soft rounded shapes, big expressive head, smooth skin, soft studio light, gentle shadows, plain warm yellow background.",),
"clay": ("Stop-motion plasticine figure, handmade clay with visible fingerprints and small dents, simple chunky shapes, big round head, real miniature set light, plain light blue background.",),
"felt": ("Handmade hand puppet of wool felt and knitted yarn, curly black yarn hair, button-like eyes with felt eyelids, visible stitches, photographed on a small stage, plain mint green background.",),
"paper": ("Layered cut-paper collage, every part cut from coloured paper with slightly uneven scissor edges, small real shadows between the layers, visible paper grain, plain pink paper background.",),
"pop": ("Bold comic book panel, thick black ink lines of uneven width, strong flat colours, printed halftone dots in the shadows, dramatic graphic shapes, bright turquoise background with halftone dots.",),
"pen": ("Funny doodle of a bored pupil in blue ballpoint pen on a white lined page of a school exercise book with a red margin line, wobbly hand-drawn lines, scribbled shading, only the jacket coloured in with an orange felt pen and the slippers with a green one.",),
"flat": ("Simple modern 2D television cartoon, even clean dark outline, flat colours with one soft shadow tone, very big round head and very small body, very few details, plain warm orange background.",),
"pixel": ("Retro 16-bit video game character, clean large pixels, limited palette, strong dark outline, big head, simple shading, plain dark blue background with a few pixel stars.",)}
if __name__ == "__main__":
    json.dump([{"id": f"hs-{k}", "model": "klein4", "prompt": f"{v[0]} {WHO} {END}", "w": 640, "h": 896, "seeds": [7, 11]} for k, v in S.items()], open("draw/jobs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(S))
