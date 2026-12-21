#!/usr/bin/env python3
"""Фото пород кошек и собак из Википедии/Викисклада (только свободные лицензии) -> docs/breeds/photos.js"""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from photos import page_image, commons, api, ROOT

def main():
    out_path = os.path.join(ROOT, "docs", "breeds", "photos.js")
    old = {}
    if os.path.exists(out_path):
        m = re.search(r"window\.BPHOTOS = (\{.*\});", open(out_path, encoding="utf-8").read(), re.S)
        if m: old = json.loads(m.group(1))
    titles = []
    for f in ("cats.js", "dogs.js"):
        titles += re.findall(r'^\["([^"]+)"', open(os.path.join(ROOT, "docs", "breeds", f), encoding="utf-8").read(), re.M)
    out, miss = {}, []
    for t in titles:
        if t in old: out[t] = old[t]; continue
        ph = None
        name = page_image(t)
        if name and not name.lower().endswith((".svg", ".gif")): ph = commons(name)
        if not ph:  # запасной вариант: другие картинки статьи
            d = api("en.wikipedia.org", action="query", prop="images", imlimit=40, redirects=1, titles=t)
            for pg in d.get("query", {}).get("pages", []):
                for im in pg.get("images", []):
                    fn = im["title"].split(":", 1)[1]
                    if fn.lower().endswith((".jpg", ".jpeg", ".png")) and not re.search(r"logo|map|flag|icon|commons", fn, re.I):
                        ph = commons(fn)
                        if ph: break
        if ph: out[t] = ph
        else: miss.append(t)
        time.sleep(0.2)
    open(out_path, "w", encoding="utf-8").write(
        "// Фото пород — Викисклад, свободные лицензии. Собирается скриптом tools/breed_photos.py\n"
        "window.BPHOTOS = " + json.dumps(out, ensure_ascii=False, indent=0) + ";\n")
    print(f"фото: {len(out)} из {len(titles)}")
    if miss: print("без фото:", ", ".join(miss))

if __name__ == "__main__": main()
