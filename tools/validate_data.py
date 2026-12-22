#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 data/ 下的装备接口文件（零第三方依赖，Python 3.8+）。

用法：
    python tools/validate_data.py

退出码 0 表示全部通过，1 表示存在错误。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
ICONS = os.path.join(ROOT, "icons")

MAX_ICON_BYTES = 200 * 1024
TARGET_REQUIRED = ["id", "target", "name", "sub", "type", "icon", "ilvl", "order"]

errors = []


def err(rel, msg):
    errors.append("%s: %s" % (rel, msg))


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def load_json(path):
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception as exc:  # noqa: BLE001
        err(rel, "JSON 解析失败：%s" % exc)
        return None


def check_icon(rel, icon, where):
    if not isinstance(icon, str) or not icon.strip():
        err(rel, "%s.icon 必须是非空字符串" % where)
        return
    path = os.path.join(ICONS, icon + ".webp")
    if not os.path.exists(path):
        err(rel, "%s.icon 找不到图标文件 icons/%s.webp" % (where, icon))
        return
    size = os.path.getsize(path)
    if size > MAX_ICON_BYTES:
        err(rel, "icons/%s.webp 过大（%d 字节 > %d）" % (icon, size, MAX_ICON_BYTES))
    with open(path, "rb") as fh:
        head = fh.read(12)
    if head[:4] != b"RIFF" or head[8:12] != b"WEBP":
        err(rel, "icons/%s.webp 不是合法的 WebP 文件" % icon)


def check_stats(rel, stats):
    if not isinstance(stats, list):
        err(rel, "base.stats 必须是数组"); return
    for i, s in enumerate(stats):
        if not (isinstance(s, list) and len(s) == 2 and all(isinstance(x, str) for x in s)):
            err(rel, "base.stats[%d] 必须是 [标签, 数值] 两个字符串" % i)


def check_implicits(rel, impl):
    if not isinstance(impl, list):
        err(rel, "base.implicits 必须是数组"); return
    for i, im in enumerate(impl):
        if not isinstance(im, dict) or not isinstance(im.get("text"), str):
            err(rel, "base.implicits[%d] 必须是含 text 字符串的对象" % i); continue
        for k in ("cur", "min", "max"):
            if k in im and not is_num(im[k]):
                err(rel, "base.implicits[%d].%s 必须是数字" % (i, k))


def check_unique(rel, u, prefix="unique"):
    if not isinstance(u, dict):
        err(rel, "%s 必须是对象" % prefix); return
    for k in ("name", "en", "icon"):
        if not isinstance(u.get(k), str) or not u.get(k).strip():
            err(rel, "%s.%s 必须是非空字符串" % (prefix, k))
    check_icon(rel, u.get("icon"), prefix)
    mods = u.get("mods")
    if not isinstance(mods, list) or not mods:
        err(rel, "%s.mods 必须是非空数组" % prefix); return
    for i, m in enumerate(mods):
        if not isinstance(m, dict) or not isinstance(m.get("tmpl"), str):
            err(rel, "%s.mods[%d] 必须是含 tmpl 字符串的对象" % (prefix, i)); continue
        has_v = "{v}" in m["tmpl"]
        has_min = is_num(m.get("min"))
        has_max = is_num(m.get("max"))
        if has_v and not (has_min and has_max):
            err(rel, "%s.mods[%d] 含 {v} 时必须同时提供数字 min / max" % (prefix, i))
        for k in ("min", "max"):
            if k in m and not is_num(m[k]):
                err(rel, "%s.mods[%d].%s 必须是数字" % (prefix, i, k))
    impl = u.get("implicits")
    if impl is not None:
        if not isinstance(impl, list):
            err(rel, "%s.implicits 必须是数组" % prefix)
        else:
            for i, im in enumerate(impl):
                if not isinstance(im, dict) or not isinstance(im.get("text"), str):
                    err(rel, "%s.implicits[%d] 必须是含 text 字符串的对象" % (prefix, i)); continue
                for k in ("cur", "min", "max"):
                    if k in im and not is_num(im[k]):
                        err(rel, "%s.implicits[%d].%s 必须是数字" % (prefix, i, k))


def check_equipment(path, targets):
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    eq = load_json(path)
    if eq is None:
        return None
    if not isinstance(eq, dict):
        err(rel, "顶层必须是对象"); return None
    if eq.get("schemaVersion") != 1:
        err(rel, "schemaVersion 必须为 1")
    base = eq.get("base")
    if not isinstance(base, dict):
        err(rel, "缺少 base 对象"); return None
    for k in TARGET_REQUIRED:
        if k not in base:
            err(rel, "base.%s 缺失" % k)
    bid = base.get("id")
    stem = os.path.splitext(os.path.basename(path))[0]
    if bid != stem:
        err(rel, "base.id (%r) 必须与文件名 (%r) 一致" % (bid, stem))
    if base.get("target") not in targets:
        err(rel, "base.target=%r 不在 data/targets.json 中" % base.get("target"))
    for k in ("name", "sub", "type"):
        if k in base and (not isinstance(base[k], str) or not base[k].strip()):
            err(rel, "base.%s 必须是非空字符串" % k)
    ilvl = base.get("ilvl")
    if ilvl is not None and not (isinstance(ilvl, int) and 1 <= ilvl <= 100):
        err(rel, "base.ilvl 必须是 null 或 1–100 的整数")
    order = base.get("order")
    if not isinstance(order, int) or isinstance(order, bool):
        err(rel, "base.order 必须是整数（同目标内的排序）")
    if "stats" in base:
        check_stats(rel, base["stats"])
    if "req" in base and not isinstance(base["req"], str):
        err(rel, "base.req 必须是字符串")
    if "implicits" in base:
        check_implicits(rel, base["implicits"])
    check_icon(rel, base.get("icon"), "base")
    if "unique" in eq and eq["unique"] is not None:
        check_unique(rel, eq["unique"], "unique")
    if "uniques" in eq and eq["uniques"] is not None:
        if not isinstance(eq["uniques"], list):
            err(rel, "uniques 必须是数组")
        elif not eq["uniques"]:
            err(rel, "uniques 不能是空数组（没有传奇时应省略该字段）")
        else:
            names = set()
            if isinstance(eq.get("unique"), dict) and isinstance(eq["unique"].get("name"), str):
                names.add(eq["unique"]["name"])
            for i, u in enumerate(eq["uniques"]):
                pre = "uniques[%d]" % i
                check_unique(rel, u, pre)
                if isinstance(u, dict) and isinstance(u.get("name"), str):
                    if u["name"] in names:
                        err(rel, "%s.name 重复：%s" % (pre, u["name"]))
                    names.add(u["name"])
    return base


def main():
    targets_path = os.path.join(DATA, "targets.json")
    targets = load_json(targets_path) if os.path.exists(targets_path) else None
    if not isinstance(targets, dict) or not targets:
        err("data/targets.json", "缺失或不是非空对象")
        targets = {}
    else:
        for k, v in targets.items():
            if not isinstance(v, str) or not v.strip():
                err("data/targets.json", "targets[%r] 必须是非空字符串" % k)

    eq_dir = os.path.join(DATA, "equipment")
    files = sorted(f for f in os.listdir(eq_dir) if f.endswith(".json")) if os.path.isdir(eq_dir) else []
    if not files:
        err("data/equipment", "目录下没有装备 JSON")

    bases, uniques = 0, 0
    seen = {}
    for f in files:
        base = check_equipment(os.path.join(eq_dir, f), targets)
        if base:
            bases += 1
            if isinstance(base.get("id"), str):
                if base["id"] in seen:
                    err("data/equipment/" + f, "base.id 重复：%s" % base["id"])
                seen[base["id"]] = f
            try:
                eq = json.load(open(os.path.join(eq_dir, f), encoding="utf-8"))
                has_u = isinstance(eq.get("unique"), dict) or (isinstance(eq.get("uniques"), list) and len(eq["uniques"]) > 0)
                if has_u:
                    uniques += 1
            except Exception:  # noqa: BLE001
                pass

    if errors:
        print("校验失败，共 %d 个问题：" % len(errors))
        for e in errors:
            print("  - " + e)
        sys.exit(1)
    print("校验通过：%d 件装备（其中 %d 件带传奇）、%d 个目标分类、图标齐全。" % (bases, uniques, len(targets)))


if __name__ == "__main__":
    main()
