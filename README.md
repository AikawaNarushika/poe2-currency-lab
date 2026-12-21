# 通货实验室 · PoE2 国服通货演示台

> 面向新人的交互式通货图鉴与工艺台：左边摆装备，右边摆通货，点一下就能看到效果。
> **纯静态资源**，双击 HTML 即可运行，不用联网、不用装环境、不用起服务。

![输入图片说明](docs/preview.png)

刚入坑《流放之路 2》，最容易被几十种通货搞晕——名字长得像、图标也像，到底哪颗是干嘛的？这个项目就是给新人做的一份「能点着玩」的说明页：每颗通货点下去，装备的词缀、数值、状态会当场变化，比翻攻略直观。

---

## 特性

- **快速检索**：按 `/` 或 `Ctrl+K` 唤起，通货、装备底材、术语分组列出，上下键选择、回车直达
- **术语解释**：页面里带虚线下划线的词都能悬停查看说明（前缀、后缀、品质、基底属性、熔炉印记、灵魂之井等 80 余条），点击可固定，`Esc` 关闭
- **游戏工作台切换**：左侧 6 个工作台——通货工艺台 / 重铸台 / 铸造大师（3→1）/ 分解台 / 灵魂之井 / 自定义编辑，共享同一件演示物品，界面按游戏风格重做
- **通货工艺台**：9 大目标分类、81 种真实底材（含 8 个天赋树珠宝），图标与隐含词缀按游戏内素材制作；稀有度可提前设定（白 / 蓝 / 黄 / 传奇），传奇取该底材对应的真实传奇（64 个），名称、图标、词缀各自独立
- **基底属性**：武器物理伤害 / 暴击 / 攻速 / 范围、护甲 / 闪避 / 护盾 / 格挡 / 移动速度、权杖精魂、药剂回复与需求等级和属性全部来自 poe2db.cn；品质提升时被放大的数值用绿色标出
- **完整做装流程**：蜕变 → 增幅 → 富豪 → 崇高 → 混沌，以及高级 / 完美版本、无效石、神圣石、瓦尔宝珠、机会石、镜子等；黄装上限 3 前缀 + 3 后缀
- **熔炉印记与重铸**：10 种印记材料手动点选要替换的词缀（前缀 / 后缀均可），到重铸台揭示为随机分裂词缀并永久锁定；基础三档限物等 ≤ 64，强效 / 完美保底最低词缀等级 35 / 50
- **灵魂之井**：深渊骨先添加未揭露的亵渎词缀，再到灵魂之井从三个候选里选一个揭示
- **3 换 1 与分解台**：3 件同基底同稀有度合成 1 件新物品；分解带品质 / 带插槽的装备返还品质通货与工匠石碎片
- **明细日志**：每一步加了哪条词、T 几、删了哪条、数值从多少到多少，旧值划掉、新值标红；预兆挂上与消耗也记录在内
- **每步可撤回**：按钮或 `Ctrl+Z`，瓦尔点坏了也能退回来重瓦，另有一键重置
- **状态可视化**：品质光效分级与 `+X%` 角标；腐化红光红标、圣化金标金光、传奇自带橙光、熔炉印记与未揭露亵渎各有标识
- **小彩蛋**：机会石点猎首，白腰带变猎首，名字、图标、词缀同步替换；还有哪些组合留给你自己挖
- **通货图鉴**：94 条通货 / 基础物品、14 个分类，可筛选可搜索，卡片写明用途与变化；「在工艺台试用」一键摆好底材自动演示
- **规则速查**：词缀容量、物等与词缀池、品质提升量、技能宝石专用通货、熔炉印记与重铸限制、预兆、19 种精髓、符文与催化剂等对照表
- **离线可用**：一个 HTML 加本地图标，桌面与手机浏览器都能用

---

## 快速开始

**方式一：直接打开**

双击 `poe2-currency-lab.html` 即可（Chrome / Edge 等现代浏览器）。

**方式二：本地静态服务**

```bash
cd 项目目录
python -m http.server 8000
# 浏览器打开 http://localhost:8000/poe2-currency-lab.html
```

> `icons/` 需与 HTML 保持同级目录关系，页面通过相对路径引用图标。
> 不需要 npm、不需要构建、不需要后端，也不调用任何在线接口。

---

## 常用操作

| 操作 | 方式 |
| --- | --- |
| 唤起检索 | `/` 或 `Ctrl+K`，上下键选择、回车跳转 |
| 查看术语解释 | 鼠标悬停带虚线下划线的词；点击固定，`Esc` 关闭 |
| 撤回一步 | 右上角「撤回」或 `Ctrl+Z` |
| 回到初始状态 | 「重置」按钮 |
| 试用某颗通货 | 图鉴卡片 →「在工艺台试用」 |

---

## 目录结构

```
.
├── poe2-currency-lab.html          # 页面结构、样式与逻辑（数据从 data/bundle.js 读取）
├── data/
│   ├── targets.json                # 目标分类
│   ├── equipment/*.json            # 每件装备一个文件：底材 + 可选传奇
│   └── bundle.js                   # 构建产物：页面加载的合并数据
├── icons/                          # 235 个 WebP 图标：通货 / 底材 / 传奇 / 珠宝 / 熔炉印记
├── tools/
│   ├── validate_data.py            # 校验装备 JSON 与图标
│   └── build_data.py               # 生成 bundle.js；--check / --inline
├── docs/
│   ├── preview.png                 # 页面预览图
│   └── CONTRIBUTING.md             # 贡献指南：提交一件装备的完整步骤
├── .github/                        # PR 模板与 CI 校验
├── poe2-currency-lab.backup.html   # 早期版本备份，可忽略
├── video-helper.js                 # 录制时用于读取窗口尺寸的辅助脚本
├── CHANGELOG.md                    # 版本记录与发行说明
├── LICENSE                         # 木兰宽松许可证，第2版
└── README.md
```

本地工作数据 `.workbuddy/` 与发行包 `*.zip` 由 `.gitignore` 排除；发行包在各平台的 Release 附件中提供。

---

## 数据来源与致谢

游戏内名称、图标及内容版权归 Grinding Gear Games 及对应发行方所有。资料整理自以下公开来源：

- 游侠网《流放之路2》通货一览表（国服译名与基础效果）— https://3g.ali213.net/gl/html/1687585.html
- 17173《流放之路2》国服通货百科：从入门到精通 — https://news.17173.com/content/09122025/141201454.shtml
- PoE2DB · Stackable Currency（1.0 通货效果与堆叠）— https://poe2db.tw/Stackable_Currency
- Mobalytics · PoE 2 Essences Guide（19 种精髓与阶级）— https://mobalytics.gg/poe-2/guides/essences
- poe.ninja · PoE2 Currency（催化剂、情感、预兆等分类）— https://poe.ninja/poe2/economy/runesofaldur/currency
- AllThingsHow · Path of Exile 2 Crafting Guide 1.0 — https://allthings.how/path-of-exile-2-crafting-guide/

---

## 生成说明

本工具（演示页面）、配套视频的录制与剪辑**全部基于 DeepSeek V4.1 Flash 生成**；内容由 AI 联网搜索采集生成，素材取自上述网络公开资料。

---

## 免责声明

- 本项目为非官方的教学演示页面，与 Grinding Gear Games 及国服发行方无关。
- 工艺台中的词缀、数值、腐化结果均为**模拟**，用于直观展示每种通货「做什么、什么时候用、风险在哪」；装备底材、词缀池与部分译名做了简化，**具体机制以游戏内文本为准**。
- 内容由 AI 联网搜索采集生成，**可能会有错误的地方**，欢迎在 Issue 或评论区指正。

---

## 参与贡献

装备数据已经接口化：**一件装备 = `data/equipment/<id>.json` + 一张图标**。改完运行 `python tools/build_data.py` 生成 `data/bundle.js` 即可提 PR，不需要改 HTML / JS。

- 字段说明、图标规范与完整步骤见 [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- 本地自检：`python tools/validate_data.py` 与 `python tools/build_data.py --check`
- 行为逻辑（通货作用、工作台结算）仍在页面 JS 里；纯数据贡献只碰 `data/` 与 `icons/`
- 发版单文件：`python tools/build_data.py --inline` 生成 `dist/poe2-currency-lab.html`

发现译名、数值、词缀或对应关系有误，欢迎提 Issue；也欢迎 PR 补充底材、传奇、术语与图鉴条目。版本记录与发行说明见 [CHANGELOG.md](CHANGELOG.md)。

---

## 开源地址

- GitHub：https://github.com/AikawaNarushika/poe2-currency-lab
- Gitee：https://gitee.com/aikawanaru3hika/poe2-currency-lab

## 许可证

木兰宽松许可证，第2版（MulanPSL-2.0），见 [LICENSE](LICENSE)。
