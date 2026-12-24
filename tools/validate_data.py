#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 data/ 下的装备接口文件（零第三方依赖，Python 3.8+）。

用法：
    python tools/validate_data.py

退出码 0 表示全部通过，1 表示存在错误。
"""
import json
import os
import re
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


def check_mods():
    """校验 data/mods.json 的词缀池结构与 data/runes.json 的基本字段。"""
    path = os.path.join(DATA, "mods.json")
    if not os.path.exists(path):
        return 0
    try:
        mods = json.load(open(path, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        err("data/mods.json", "JSON 解析失败：%s" % e)
        return 0
    vph = re.compile(r"\{v\d+\}")

    def check_defs(rel, pool_obj):
        for key, pool in (pool_obj or {}).items():
            if not isinstance(pool, dict):
                err(rel, "%s 必须是对象" % key); continue
            for pos in ("prefix", "suffix"):
                for i, d in enumerate(pool.get(pos) or []):
                    pre = "%s.%s[%d]" % (key, pos, i)
                    if not isinstance(d, dict): err(rel, pre + " 必须是对象"); continue
                    t = d.get("t")
                    if not isinstance(t, str) or not t.strip():
                        err(rel, pre + " 缺少非空模板 t"); continue
                    if not isinstance(d.get("g"), str) or not d.get("g"):
                        err(rel, pre + " 缺少词缀组 g")
                    tiers = d.get("tiers")
                    if not isinstance(tiers, list) or not tiers:
                        err(rel, pre + " 缺少 tiers"); continue
                    nv = len(vph.findall(t))
                    seen_lv, seen_tier = set(), set()
                    for tr in tiers:
                        if not isinstance(tr, list) or len(tr) != 4:
                            err(rel, pre + " 的 tier 必须是 [lv, tier, w, ranges]"); continue
                        lv, tier, w, ranges = tr
                        if not isinstance(lv, int) or isinstance(lv, bool) or not 1 <= lv <= 100:
                            err(rel, pre + " 的 lv 必须是 1–100 的整数")
                        if not isinstance(tier, int) or isinstance(tier, bool) or tier < 1:
                            err(rel, pre + " 的 tier 必须 >= 1")
                        if not isinstance(w, (int, float)) or isinstance(w, bool) or w < 0:
                            err(rel, pre + " 的权重 w 必须是非负数字")
                        if lv in seen_lv: err(rel, pre + " 存在重复 lv %s" % lv)
                        if tier in seen_tier: err(rel, pre + " 存在重复 tier T%s" % tier)
                        seen_lv.add(lv); seen_tier.add(tier)
                        if not isinstance(ranges, list) or len(ranges) != nv:
                            err(rel, pre + " 的数值区间个数与模板变量不匹配（%d 个变量）" % nv); continue
                        for rg in ranges:
                            if (not isinstance(rg, list) or len(rg) != 2 or
                                any(not isinstance(x, (int, float)) or isinstance(x, bool) for x in rg) or rg[0] > rg[1]):
                                err(rel, pre + " 的数值区间非法：%r" % (rg,))

    pools = mods.get("pools") or {}
    for name in ("pools", "desecrated", "liquid", "bloodmark", "genesis"):
        check_defs("data/mods.json:" + name, mods.get(name) or {})
    for cat, obj in (mods.get("runePools") or {}).items():
        check_defs("data/mods.json:runePools." + cat, obj or {})
    flat = 0
    for name in ("corrupted", "essences", "corruption_upgrade"):
        for key, lst in (mods.get(name) or {}).items():
            if not isinstance(lst, list):
                err("data/mods.json:%s.%s" % (name, key), "必须是数组"); continue
            for i, d in enumerate(lst):
                flat += 1
                if not isinstance(d, dict) or not isinstance(d.get("t"), str) or not d.get("t").strip():
                    err("data/mods.json:%s.%s[%d]" % (name, key, i), "缺少非空模板 t"); continue
                nv = len(vph.findall(d["t"]))
                r = d.get("r")
                if not isinstance(r, list) or len(r) != nv:
                    err("data/mods.json:%s.%s[%d]" % (name, key, i), "区间个数与模板变量不匹配")
                if name in ("corrupted", "corruption_upgrade") and (not isinstance(d.get("g"), str) or not d.get("g")):
                    err("data/mods.json:%s.%s[%d]" % (name, key, i), "缺少词缀组 g")
    pool_keys = set(pools.keys())
    for name in ("liquid", "bloodmark", "genesis", "corruption_upgrade"):
        for k in (mods.get(name) or {}):
            if k not in pool_keys:
                err("data/mods.json:" + name, "词缀池键 %s 不在 pools 中" % k)
    for cat, obj in (mods.get("runePools") or {}).items():
        for k in (obj or {}):
            if k not in pool_keys:
                err("data/mods.json:runePools." + cat, "词缀池键 %s 不在 pools 中" % k)

    # 装备 modPool 必须能在 pools 中找到（gem 走简化回退池，允许例外）
    eq_dir = os.path.join(DATA, "equipment")
    if os.path.isdir(eq_dir):
        for f in sorted(os.listdir(eq_dir)):
            if not f.endswith(".json"): continue
            try:
                b = json.load(open(os.path.join(eq_dir, f), encoding="utf-8")).get("base") or {}
            except Exception:  # noqa: BLE001
                continue
            mp = b.get("modPool")
            if mp and mp not in pool_keys and mp != "gem":
                err("data/equipment/" + f, "base.modPool=%r 不在 data/mods.json 的 pools 中" % mp)

    # 符文数据基本字段
    rpath = os.path.join(DATA, "runes.json")
    runes_n = 0
    if os.path.exists(rpath):
        try:
            runes = json.load(open(rpath, encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            err("data/runes.json", "JSON 解析失败：%s" % e); runes = []
        if not isinstance(runes, list):
            err("data/runes.json", "必须是数组"); runes = []
        seen = set()
        for i, r in enumerate(runes):
            runes_n += 1
            if not isinstance(r, dict) or not isinstance(r.get("id"), str) or not r.get("id"):
                err("data/runes.json[%d]" % i, "缺少 id"); continue
            if r["id"] in seen: err("data/runes.json", "id 重复：%s" % r["id"])
            seen.add(r["id"])
            for k in ("name", "icon"):
                if not isinstance(r.get(k), str) or not r.get(k).strip():
                    err("data/runes.json[%s]" % r["id"], "%s 必须是非空字符串" % k)
            if not isinstance(r.get("rules"), list):
                err("data/runes.json[%s]" % r["id"], "rules 必须是数组")
    return len(pools), flat, runes_n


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

    mod_stats = check_mods()

    if errors:
        print("校验失败，共 %d 个问题：" % len(errors))
        for e in errors:
            print("  - " + e)
        sys.exit(1)
    extra = ""
    if mod_stats:
        extra = "、词缀池 %d 套（含路径石）、腐化/升级/精髓附魔 %d 条、符文 %d 颗" % mod_stats
    print("校验通过：%d 件装备（其中 %d 件带传奇）、%d 个目标分类、图标齐全%s。" % (bases, uniques, len(targets), extra))


if __name__ == "__main__":
    main()
