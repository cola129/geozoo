#!/usr/bin/env python3
"""Подбирает фото каждого животного из Википедии/Викисклада (только свободные лицензии).

Ищет статью по латинскому названию (en, потом ru), берёт её главную картинку,
проверяет лицензию на Викискладе и пишет docs/photos.js:
  window.PHOTOS = {ключ: {u: ссылка на превью, a: автор, l: лицензия, p: страница файла}}
Запуск: python tools/photos.py   (нужен интернет; в GitHub Actions — workflow «Фото животных»)
"""
import json, os, re, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "GeoZoo/1.0 (https://github.com/cola129/geozoo)"}
FREE = re.compile(r"^(cc[ -]by|cc[ -]by[ -]sa|cc0|public domain|pd|gfdl|attribution|no restrictions)", re.I)


def api(host, **params):
    params.update(format="json", formatversion="2")
    url = f"https://{host}/w/api.php?" + urllib.parse.urlencode(params)
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read())
        except Exception as e:
            time.sleep(2 + i * 3); err = e
    print("  ошибка", host, err); return {}


def clean(html):
    t = re.sub(r"<[^>]+>", "", html or "")
    return re.sub(r"\s+", " ", t).strip()[:80]


def page_image(title):
    for host in ("en.wikipedia.org", "ru.wikipedia.org"):
        d = api(host, action="query", prop="pageimages", piprop="name", redirects=1, titles=title)
        for p in d.get("query", {}).get("pages", []):
            if p.get("pageimage"): return p["pageimage"]
    return None


def commons(name):
    d = api("commons.wikimedia.org", action="query", prop="imageinfo", titles="File:" + name,
            iiprop="url|extmetadata", iiurlwidth=480)
    for p in d.get("query", {}).get("pages", []):
        ii = (p.get("imageinfo") or [None])[0]
        if not ii or p.get("missing"): return None
        md = ii.get("extmetadata", {})
        lic = clean(md.get("LicenseShortName", {}).get("value"))
        if not FREE.match(lic): return None
        return {"u": ii.get("thumburl") or ii.get("url"), "a": clean(md.get("Artist", {}).get("value")) or "автор не указан",
                "l": lic, "p": ii.get("descriptionurl")}
    return None


def main():
    src = open(os.path.join(ROOT, "docs", "animals.js"), encoding="utf-8").read()
    animals = re.findall(r'^\s*(\w+):\["([^"]*)","([^"]*)"', src, re.M)
    out_path = os.path.join(ROOT, "docs", "photos.js")
    old = {}
    if os.path.exists(out_path):
        m = re.search(r"window\.PHOTOS = (\{.*\});", open(out_path, encoding="utf-8").read(), re.S)
        if m: old = json.loads(m.group(1))
    out, miss = {}, []
    for key, ru, lat in animals:
        if key in old and os.environ.get("FORCE") != "1":
            out[key] = old[key]; continue
        ph = None
        for title in (lat, ru):
            name = page_image(title)
            if name and not name.lower().endswith((".svg", ".gif")):
                ph = commons(name)
            if ph: break
        if ph: out[key] = ph
        else: miss.append(f"{key} ({lat})")
        time.sleep(0.2)
    open(out_path, "w", encoding="utf-8").write(
        "// Фото животных — Викисклад, свободные лицензии. Собирается скриптом tools/photos.py\n"
        "window.PHOTOS = " + json.dumps(out, ensure_ascii=False, indent=0) + ";\n")
    print(f"фото: {len(out)} из {len(animals)}")
    if miss: print("без фото:", ", ".join(miss))


if __name__ == "__main__":
    main()
