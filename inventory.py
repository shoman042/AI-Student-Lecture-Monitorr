"""جرد سريع لفولدر المشروع (للقراءة بس: بيطبع ومفيش حاجة بتتمسح أو بتتحرك). شغّله من جذر المشروع:
    python inventory.py
وابعت الناتج كله. بعد ما تخلص تقدر تمسح الملف ده.
"""
import os
from datetime import datetime
from pathlib import Path

SKIP = {".venv", ".git", "__pycache__", "node_modules"}
IMG = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
root = Path(".")


def size(p):
    return p.stat().st_size / 1e6


print("=== 1) المجلدات (عمق 2): عدد الملفات وإجمالي الحجم ===")
for d1 in sorted(x for x in root.iterdir() if x.is_dir() and x.name not in SKIP):
    for d in [d1] + sorted(x for x in d1.iterdir() if x.is_dir() and x.name not in SKIP):
        files = [f for f in d.rglob("*") if f.is_file() and not (set(f.parts) & SKIP)]
        imgs = sum(f.suffix.lower() in IMG for f in files)
        mb = sum(size(f) for f in files)
        print(f"{str(d):45s} {len(files):6d} ملف ({imgs} صورة) {mb:9.1f} MB")

print("\n=== 2) الملفات في الجذر ===")
for f in sorted(x for x in root.iterdir() if x.is_file()):
    print(f"{f.name:45s} {size(f):9.2f} MB  {datetime.fromtimestamp(f.stat().st_mtime):%Y-%m-%d}")

print("\n=== 3) كل الملفات غير الصور (من غير .venv و data/webcam و data/yolo_blocks) ===")
n = 0
for f in sorted(root.rglob("*")):
    if not f.is_file() or (set(f.parts) & SKIP) or f.suffix.lower() in IMG:
        continue
    if f.parts[:2] in (("data", "webcam"), ("data", "yolo_blocks")) or f.parent == root:
        continue
    n += 1
    print(f"{str(f):70s} {size(f):8.2f} MB  {datetime.fromtimestamp(f.stat().st_mtime):%Y-%m-%d}")
print(f"\n({n} ملف)")
print("\n=== 4) __pycache__ (خارج .venv) ===")
print(sum(1 for p in root.rglob("__pycache__") if ".venv" not in p.parts), "مجلد")
print("\n=== 5) فيديوهات mp4 (الحجم) ===")
for p in sorted(root.rglob("*.mp4")):
    if ".venv" not in p.parts:
        print(f"{str(p):70s} {size(p):8.1f} MB")
