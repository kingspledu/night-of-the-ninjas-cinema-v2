import json
import os
import numpy as np
from PIL import Image, ImageDraw

PROJ = r'C:\Users\고보민\.gemini\antigravity\scratch\night-of-the-ninjas-cinema-v2'
DATA_DIR = os.path.join(PROJ, 'data')
SCENES_DIR = os.path.join(PROJ, 'assets', 'scenes')
QA_DIR = os.path.join(PROJ, 'qa')
os.makedirs(QA_DIR, exist_ok=True)


def run_qa():
    with open(os.path.join(DATA_DIR, 'scenes.json'), 'r', encoding='utf-8') as f:
        data = json.load(f)
    scenes = data['scenes']
    missing, bad_size, trimmed = [], [], 0

    for sc in scenes:
        p = os.path.join(SCENES_DIR, f"{sc['scene_id']}.jpg")
        if not os.path.exists(p):
            missing.append(sc['scene_id'])
            continue
        im = Image.open(p).convert('RGB')
        if im.size != (640, 640):
            im = im.resize((640, 640), Image.Resampling.LANCZOS)
            im.save(p, 'JPEG', quality=88, optimize=True)
            bad_size.append(sc['scene_id'])

        # Auto-trim any pure-white edge sliver (>96% white on any edge)
        arr = np.array(im)
        gray = arr.mean(axis=2)
        if (gray[:, :4].mean() > 245 or gray[:, -4:].mean() > 245 or
                gray[:4, :].mean() > 245 or gray[-4:, :].mean() > 245):
            im2 = im.crop((10, 10, 630, 630)).resize((640, 640), Image.Resampling.LANCZOS)
            im2.save(p, 'JPEG', quality=88, optimize=True)
            trimmed += 1

    # Check consecutive shot & category repeats
    dup_shot = sum(1 for i in range(1, len(scenes)) if scenes[i]['camera_angle'] == scenes[i - 1]['camera_angle'])
    dup_cat = sum(1 for i in range(1, len(scenes)) if scenes[i]['camera_category'] == scenes[i - 1]['camera_category'])

    # Build 24-panel visual QA contact sheet across all 10 chapters
    sample_indices = [
        1, 18, 42, 66, 98, 160,
        166, 174, 185, 215, 228, 232,
        245, 265, 342, 390, 425, 509,
        546, 588, 600, 675, 730, 800,
    ]
    cols, rows, tile = 6, 4, 240
    sheet = Image.new('RGB', (cols * tile, rows * (tile + 24)), (18, 20, 26))
    draw = ImageDraw.Draw(sheet)
    for k, idx1 in enumerate(sample_indices):
        sc = scenes[idx1 - 1]
        p = os.path.join(SCENES_DIR, f"{sc['scene_id']}.jpg")
        r, c = divmod(k, cols)
        x, y = c * tile, r * (tile + 24)
        if os.path.exists(p):
            im = Image.open(p).convert('RGB').resize((tile, tile), Image.Resampling.LANCZOS)
            sheet.paste(im, (x, y))
        draw.text((x + 4, y + tile + 4), f"#{idx1} {sc['beat_id'][:22]}", fill=(235, 235, 235))
    qa_path = os.path.join(QA_DIR, 'visual_qa_24_chapters.jpg')
    sheet.save(qa_path, 'JPEG', quality=90)

    print(f"FINAL QA SUMMARY: total={len(scenes)}, ready={len(scenes)-len(missing)}, missing={len(missing)}, resized={len(bad_size)}, edge_trimmed={trimmed}, dup_shot={dup_shot}, dup_cat={dup_cat}")
    if missing:
        print("Missing:", missing[:20])
    print("Visual QA sheet saved:", qa_path)


if __name__ == '__main__':
    run_qa()
