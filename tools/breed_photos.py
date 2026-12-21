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
    cats = set(re.findall(r'^\["([^"]+)"', open(os.path.join(ROOT, "docs", "breeds", "cats.js"), encoding="utf-8").read(), re.M))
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
    # дубликаты и пропуски: ищем другое фото на Викискладе, в названии файла должно быть имя породы
    # ручная подстановка: FILES="Порода=Файл.jpg;..."
    for pair in os.environ.get("FILES", "").split(";"):
        if "=" in pair:
            t, fn = [x.strip() for x in pair.split("=", 1)]
            ph = commons(fn)
            if ph: out[t] = ph; print("вручную:", t, "->", fn)
    fixed = {pair.split("=", 1)[0].strip() for pair in os.environ.get("FILES", "").split(";") if "=" in pair}
    redo = [t.strip() for t in os.environ.get("REDO", "").split(",") if t.strip()]
    for t in redo:
        if t not in fixed: out.pop(t, None)
    seen = {}
    for t in titles:
        if t in out: seen.setdefault(out[t]["p"], []).append(t)
    for ts in seen.values(): ts.sort(key=lambda x: x not in fixed)
    dups = [ts[1:] for ts in seen.values() if len(ts) > 1]
    for t in [x for d in dups for x in d] + [t for t in titles if t not in out]:
        out.pop(t, None)
        base = re.sub(r" \((dog|cat|dog breed)\)$| (dog|cat)$", "", t)
        key = re.sub(r"[^a-z]", "", base.split()[0].lower())[:6]
        kind = "cat" if t in cats else "dog"
        used = {v["p"] for v in out.values()}
        bad = old.get(t, {}).get("p")
        for q in (f'"{base}" {kind}', base):
            d = api("commons.wikimedia.org", action="query", list="search", srnamespace=6, srlimit=30, srsearch=q)
            for r in d.get("query", {}).get("search", []):
                fn = r["title"].split(":", 1)[1]
                if not fn.lower().endswith((".jpg", ".jpeg", ".png")): continue
                low = re.sub(r"[^a-z]", "", fn.lower())
                if key not in low or re.search(r"madonna|accademia|painting|stamp|cpa|santi", low): continue
                if kind == "cat" and not re.search(r"cat|kitt|katz|chat|gato", low): continue
                if "Shorthair" in base and "short" not in low: continue
                ph = commons(fn)
                if ph and ph["p"] not in used and ph["p"] != bad:
                    out[t] = ph; break
            if t in out: break
        print("замена:", t, "->", out.get(t, {}).get("p", "нет"))
    open(out_path, "w", encoding="utf-8").write(
        "// Фото пород — Викисклад, свободные лицензии. Собирается скриптом tools/breed_photos.py\n"
        "window.BPHOTOS = " + json.dumps(out, ensure_ascii=False, indent=0) + ";\n")
    print(f"фото: {len(out)} из {len(titles)}")
    print("без фото:", ", ".join(t for t in titles if t not in out))

if __name__ == "__main__": main()
