import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://kingspledu.github.io/night-of-the-ninjas-cinema-v2"
PROJ = r'C:\Users\고보민\.gemini\antigravity\scratch\night-of-the-ninjas-cinema-v2'


def check_url(url):
    try:
        req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as r:
            return url, r.status
    except Exception as e:
        return url, str(e)


def main():
    with open(os.path.join(PROJ, 'data', 'scenes.json'), 'r', encoding='utf-8') as f:
        scenes = json.load(f)['scenes']
    urls = [
        f"{BASE}/",
        f"{BASE}/index.html",
        f"{BASE}/consistency.html",
        f"{BASE}/hub.html",
        f"{BASE}/data/reader_bundle.js",
        f"{BASE}/data/illustrations_manifest.js",
    ]
    for sc in scenes:
        urls.append(f"{BASE}/assets/scenes/{sc['scene_id']}.jpg")

    ok, fail = 0, []
    with ThreadPoolExecutor(max_workers=24) as ex:
        for url, st in ex.map(check_url, urls):
            if st == 200:
                ok += 1
            else:
                fail.append((url, st))

    print(f"LIVE HTTP 200 VERIFICATION: {ok}/{len(urls)} OK, {len(fail)} FAIL")
    if fail:
        for u, s in fail[:15]:
            print("  FAIL:", u, s)


if __name__ == '__main__':
    main()
