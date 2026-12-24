#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 data/ 下的装备 JSON 合并为 data/bundle.js（页面用 <script src> 加载）。

用法：
    python tools/build_data.py              # 生成 data/bundle.js
    python tools/build_data.py --check      # 只检查 bundle.js 是否最新（CI 用）
    python tools/build_data.py --inline     # 同时生成 dist/poe2-currency-lab.html 单文件版
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "bundle.js")
HTML = os.path.join(ROOT, "poe2-currency-lab.html")
TAG = '<script src="data/bundle.js"></script>'


def build_bundle():
    with open(os.path.join(DATA, "targets.json"), encoding="utf-8") as fh:
        targets = json.load(fh)
    equipment = {}
    for path in sorted(glob.glob(os.path.join(DATA, "equipment", "*.json"))):
        with open(path, encoding="utf-8") as fh:
            eq = json.load(fh)
        equipment[eq["base"]["id"]] = eq
    mods = {}
    mods_path = os.path.join(DATA, "mods.json")
    if os.path.exists(mods_path):
        with open(mods_path, encoding="utf-8") as fh:
            mods = json.load(fh)
    runes = []
    runes_path = os.path.join(DATA, "runes.json")
    if os.path.exists(runes_path):
        with open(runes_path, encoding="utf-8") as fh:
            runes = json.load(fh)
    return {"schemaVersion": 1, "targets": targets, "equipment": equipment, "mods": mods, "runes": runes}


def bundle_js(bundle):
    payload = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    return ("/* 自动生成，请勿手改：改 data/ 下的 JSON 后运行 python tools/build_data.py */\n"
            "window.POE2_DATA = " + payload + ";\n")


def main():
    check = "--check" in sys.argv
    inline = "--inline" in sys.argv
    js = bundle_js(build_bundle())

    if check:
        old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if old != js:
            print("data/bundle.js 不是最新，请运行：python tools/build_data.py")
            sys.exit(1)
        print("data/bundle.js 已是最新。")
        return

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(js)
    print("已生成 data/bundle.js（%d 字节）" % len(js.encode("utf-8")))

    if inline:
        with open(HTML, encoding="utf-8") as fh:
            html = fh.read()
        if TAG not in html:
            print("未在 poe2-currency-lab.html 中找到 %s，无法内联。" % TAG)
            sys.exit(1)
        out_dir = os.path.join(ROOT, "dist")
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "poe2-currency-lab.html")
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(html.replace(TAG, "<script>\n" + js + "</script>", 1))
        print("已生成单文件版：%s（icons/ 需与 HTML 同级，发行包中一并分发）" % os.path.relpath(out_path, ROOT))


if __name__ == "__main__":
    main()
