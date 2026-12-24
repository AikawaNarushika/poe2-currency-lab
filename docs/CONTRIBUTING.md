# 参与贡献

欢迎补充底材、传奇装备、图标与文案。**装备数据已经接口化**：一件装备 = 一个 JSON 文件 + 一张图标，不需要改 HTML 或 JS。

> 行为逻辑（通货怎么作用、工作台怎么结算）仍然是页面里的 JS，不走 JSON；只提交数据的话，只碰 `data/` 与 `icons/` 就够了。

## 目录

```
data/
  targets.json              # 配方目标分类（一般不需要动）
  equipment/<id>.json       # 一件装备：底材 base（必填）+ 传奇 unique（可选）
  bundle.js                 # 构建产物，页面实际加载的数据（勿手改）
icons/
  base_<id>.webp            # 底材图标
  uniq_<id>.webp            # 传奇图标
tools/
  validate_data.py          # 校验（零第三方依赖）
  build_data.py             # 生成 bundle.js；--check / --inline
poe2-currency-lab.html      # 页面（通过 <script src="data/bundle.js"> 读取数据）
```

## 提交一件装备

1. Fork 本仓库，新建 `data/equipment/<id>.json`（`<id>` 为小写英文 / 下划线，如 `shortsword`）。
2. 放图标：
   - 底材：`icons/base_<底材图标名>.webp`
   - 传奇（可选）：`icons/uniq_<传奇图标名>.webp`
   - 要求：WebP、建议 ≤ 256×256、≤ 200 KB。
3. 运行校验与构建：
   ```bash
   python tools/validate_data.py
   python tools/build_data.py
   ```
4. 提 PR，带上新 JSON、图标和重新生成的 `data/bundle.js`。

> 可对照两个现成示例：`data/equipment/shortsword.json`（底材 + 传奇）与 `data/equipment/vile_robe.json`（邪恶束衣，纯底材、无传奇）。

本地预览：直接双击 `poe2-currency-lab.html`，或 `python -m http.server 8000` 后打开 `http://localhost:8000/poe2-currency-lab.html`。

## 装备 JSON 字段

```json
{
  "schemaVersion": 1,
  "base": {
    "id": "shortsword",
    "target": "martial",
    "name": "短剑",
    "sub": "单手剑",
    "type": "短剑 · 单手剑 · 军用武器",
    "icon": "base_shortsword",
    "ilvl": 82,
    "order": 0,
    "stats": [["物理伤害", "6-9"], ["暴击率", "5%"], ["每秒攻击次数", "1.55"], ["武器范围", "1.3"]],
    "modPool": "One_Hand_Swords",
    "req": "等级 10 · 力量 11 · 敏捷 15",
    "implicits": [{"text": "获得技能：招架"}]
  },
  "unique": {
    "name": "赤红短刃",
    "en": "Redbeak",
    "icon": "uniq_shortsword",
    "mods": [
      {"tmpl": "附加 13–16 至 21–24 物理伤害"},
      {"tmpl": "攻击速度提高 {v}%", "min": 10, "max": 15}
    ]
  },
  "meta": {
    "source": "https://poe2db.tw/cn/Shortsword",
    "contributor": "你的 GitHub id",
    "note": "补充说明（可选）"
  }
}
```

### `base`（必填）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | 字符串 | 必须与文件名一致（`shortsword.json` → `shortsword`） |
| `target` | 字符串 | 必须是 `data/targets.json` 里的键：`martial` 军用武器 / `armour` 护甲 / `caster` 法系武器 / `jewel` 戒指项链 / `treejewel` 珠宝 / `belt` 腰带 / `flask` 药剂 / `gem` 技能宝石 / `waystone` 路径石 |
| `name` | 字符串 | 显示名（国服译名） |
| `sub` | 字符串 | 子类标签，如「单手剑」「胸甲」 |
| `type` | 字符串 | 卡片上的基底类型行，如「短剑 · 单手剑 · 军用武器」 |
| `icon` | 字符串 | 图标名（不含 `.webp`），对应 `icons/<icon>.webp` |
| `ilvl` | 整数或 `null` | 默认物品等级 1–100；不吃物等的底材（技能宝石 / 珠宝）填 `null` |
| `order` | 整数 | 同目标内的排序，越小越靠前；新装备填大一点的数排在后面 |
| `stats` | 数组（可选） | 基底属性，每项 `[标签, 数值字符串]`；区间写 `"6-9"`，百分比写 `"5%"`，带数字的长文本也支持（如药剂回复） |
| `modPool` | 字符串（可选） | 对应 `data/mods.json` 的词缀池键，如 `One_Hand_Swords` / `Body_Armours_str_dex` / `Rings` / `Diamond` / `Life_Flasks` / `Waystones_top_tier`；未填或未收录时回退到按 `target` 的简化池（目前仅 `gem` 仍使用回退池）。`data/mods.json` 还包含 `desecrated`、`corrupted`、`corruption_upgrade`、`bloodmark`、`liquid`、`genesis`、`runePools` 等特殊来源池，由 `modPool` 键对应到底材 |
| `req` | 字符串（可选） | 需求，如 `"等级 10 · 力量 11 · 敏捷 15"` |
| `implicits` | 数组（可选） | 隐含词缀。固定文字写 `{"text": "获得技能：招架"}`；可重 roll 的写 `{"text": "…{v}…", "cur": 8, "min": 8, "max": 12}` |

### `unique`（可选）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `name` / `en` | 字符串 | 中文名 / 英文名 |
| `icon` | 字符串 | 图标名，对应 `icons/<icon>.webp` |
| `mods` | 数组 | 固定词缀 `{"tmpl": "…"}`；带数值范围的用 `{v}` 并同时给 `min` / `max`，如 `{"tmpl": "攻击速度提高 {v}%", "min": 10, "max": 15}` |

### `meta`（建议填写，不参与运行）

`source` 填数据来源链接（poe2db / 游戏内截图说明），`contributor` 填你的署名，方便审核与追溯。

## 校验会查什么

`python tools/validate_data.py` 会检查：

- JSON 能否解析、字段类型是否正确、`base.id` 与文件名一致、`target` 合法
- `order` 为整数、`ilvl` 为 `null` 或 1–100
- `stats` 每项是 `[标签, 数值]` 两个字符串、`implicits` 每项含 `text`
- `unique.mods` 每项含 `tmpl`，带 `{v}` 的必须同时有数字 `min` / `max`
- 图标文件存在、是合法 WebP、不超过 200 KB

`python tools/build_data.py --check` 会检查 `data/bundle.js` 是否与 JSON 同步；忘了重建时 CI 会报错，本地跑一次 `python tools/build_data.py` 即可。

## 发布单文件版

维护者发版时运行：

```bash
python tools/build_data.py --inline
```

会在 `dist/poe2-currency-lab.html` 生成内联数据版（`icons/` 需与 HTML 同级），用于 Release 附件。

## 提交通用约定

- 改译名 / 数值时，请附来源链接或游戏内截图说明；AI 采集内容需人工核对。
- 不要手改 `data/bundle.js`（由构建生成）、不要改 `schemaVersion`。
- 图标请使用游戏素材或可再分发来源，并在 PR 里注明出处。
- 一次 PR 尽量聚焦一批同类内容（例如「补 3 个传奇长杖」），便于审核。
