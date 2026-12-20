# 斯普拉遁3 私人对战随机武器、任务抽签 · Splatoon 3 Private Battle Random Weapons & Tasks · スプラトゥーン3 プライベートマッチ ランダムブキ＆お題

[中文](#中文) · [English](#english) · [日本語](#日本語)

在线使用 / Live / 公開ページ：https://rios-kitchen.github.io/splatoon3-randomizer/

---

## 中文

单文件、离线可用的私房随机武器、随机任务、随机地图抽签页。打开 `index.html` 即可使用，不需要服务器或网络。页面右上角可切换 简体中文 / English / 日本語。

### 功能
- 2–8 人抽签，自动分 Alpha / Bravo 两队；全部重抽 / 只换武器 / 只换任务；单人锁定、单独重抽、重置
- 武器池：全部武器 / 默认武器池 / 自定义勾选（可按类别、搜索批量勾选）
- 防重复：前几次任何人抽到过的武器、任务、地图、模式、技能，这次所有人抽到的概率都会降低（详见下方「抽取规则与概率」）
- 对位镜像：对位的两人抽到相同的武器或任务
- Ban & Pick：Ban / Pick 的作用对象可自定义（本队 / 对方 / 两队），上限可调；还可由一队选地图、另一队选模式
- 装备技能抽取：每人抽帽子、衣服、鞋子的主技能各一个（专属技能只出现在对应部位），可在技能库里勾选范围
- 地图和模式抽取（默认关闭）：本局两队共用一张地图和一个模式，可自定义抽取范围
- 复制抽取结果：生成结果图（下载 PNG / 复制图片 / 复制文字），跟随深色 / 浅色模式和当前语言
- 任务库按类型分类显示；任务池管理：增删改、批量导入、恢复默认（只保存在当前浏览器）

### 抽取规则与概率
每次抽取都从候选里按权重随机：**某一项被抽到的概率 = 它的权重 ÷ 所有候选的权重之和**。没有冷却的项目权重都是 100%。

**防重复（冷却）**
- 武器、任务、地图、模式、技能各有一份抽取记录，所有玩家共用：前几次抽取里**任何人**抽到过的内容，这次**所有人**抽到的概率都会降低。技能不分帽子、衣服、鞋子，在任何位置抽到过都算。
- 被抽到之后权重降到 2%，之后每次抽取恢复一点，K 次之后恢复为 100%：**权重 = 2% + 98% × ((n − 1) / K)³**，n 为抽到之后的第几次抽取。

  ![冷却曲线](docs/cooldown_zh.svg)

- 冷却次数 K 按情况自动算：**K = 候选数 ÷ 每次抽几个 × 0.75**，四舍五入，最少 1、最多 10。候选多时冷却长，最近几把抽到的很少再出现；候选刚够一次用时冷却短，否则几乎所有内容都在冷却中，等于没有冷却。0.75 和 10 是模拟各种候选数后选出的最优值。
  - 每次抽几个：武器、任务 = 人数（对位镜像时减半）；技能 = 人数 × 3（「三个相同」时 × 1，对位镜像「武器相同」时人数减半）；地图、模式 = 1。
  - 候选数：当前武器池、任务库、技能库（「三个相同」时只算通用技能）、勾选的地图和模式。
  - 8 人时的例子：

| 项目 | 候选数 | 每次抽几个 | K |
|---|---|---|---|
| 武器（全部） | 160 | 8 | 10 |
| 武器（默认池） | 11 | 8 | 1 |
| 任务 | 62 | 8 | 6 |
| 地图 | 25 | 1 | 10 |
| 模式 | 5 | 1 | 4 |
| 技能 | 25 | 24 | 1 |

![冷却次数怎么算](docs/cooldown_k_zh.svg)

  例：上一把抽到的任务权重是 2%，从没抽过的任务是 100%，所以前者被抽到的概率约为后者的 1/50。
- 「全部重抽」和「只换武器 / 只换任务 / 只换技能」各算对应项目的一次抽取；单独重抽某个人的一项、地图和模式的「换一个」不算新的一次，但抽到的内容同样会记录。
- 记录只保存在当前浏览器。

**其他规则**
- 同一把里武器、任务不会有两个人相同（候选不够时才允许重复）；技能同一个人的三个位置可以相同，不同的人之间也可以相同。
- 技能：帽子、衣服、鞋子各抽一个主技能，专属技能只出现在对应部位；「三个相同」只从三个部位都能出现的通用技能里抽；「追加装备能力增倍」默认不在抽取范围内。
- 地图和模式：两队共用，不会和当前这把相同（抽取范围只有一个时除外）。
- 对位镜像：对位的两人拿到同一个结果；「武器相同」时技能也相同。对位一方锁定时，另一方跟随锁定方。
- Ban & Pick：被 Ban 的不会被抽到（全部候选都被 Ban 时才放开）；Pick 的先分给目标队伍里未锁定的队员；对方 Pick 的本队一定抽不到（Pick 作用于两队时除外）。
- 锁定的玩家在「全部重抽」「只换 xx」时保持不变；锁定后点技能图标也不会重抽。

**模拟结果**（8 人、打开地图 / 模式 / 技能，各 4000 把的平均值）。每格是 **和上一把重复 / 和最近 3 把重复** 的个数，地图和模式是概率：

| 项目 | 完全随机 | 固定冷却 10 次 | 自动（现在） |
|---|---|---|---|
| 武器（全部） | 0.40 / 1.14 | 0.011 / 0.042 | 0.011 / 0.046 |
| 武器（默认池） | 5.8 / 7.8 | 5.7 / 7.9 | 5.0 / 8.0 |
| 任务 | 1.04 / 2.71 | 0.15 / 0.50 | 0.057 / 0.28 |
| 地图 | 0% / 8.0% | 0% / 0.2% | 0% / 0.2% |
| 模式 | 0% / 44% | 0% / 20% | 0% / 11% |
| 技能 | 9.53 / 13.5 | 8.89 / 13.6 | 0.44 / 10.2 |

地图和模式不会和当前这把相同，所以和上一把重复一直是 0。默认武器池 11 把、每把抽 8 把，至少 5 把和上一把重复，已经是最少；技能同理，每把要从 25 个里抽 24 个，最近 3 把里难免出现过。

### 修改默认数据
1. 默认任务：编辑 `src/tasks.txt`（每行一条，`# 中文 | English | 日本語` 开头的行是分类标题），英文和日文译文分别在 `src/tasks_en.txt`、`src/tasks_ja.txt`，逐行对应
2. 默认武器池：编辑 `src/default_pool.txt`（每行一个武器名，须与图鉴一致）
3. 运行 `python3 build.py` 重新生成 `index.html`

页面结构、样式和界面文字（三种语言）在 `src/template.html`。武器、地图、模式的英文和日文名使用游戏官方译名，存放在 `src/i18n_names.json`；装备技能的名称和可出现的部位在 `src/abilities.json`，图标来自 Inkipedia（`src/abilities/`）。墨汁和滴墨素材在 `src/ink/`；背景涂鸦纹理由 `tools/gen_ink.py` 生成；武器图来自 Inkipedia 的 Splatoon 3 武器平面插画，由 `tools/gen_sticker.py` 加上贴纸白边（需要 Pillow）。

---

## English

A single-file, offline random draw page for Splatoon 3 private battles: random weapons, fun challenge tasks, stages and modes. Just open `index.html`; no server or internet connection needed. Switch between 简体中文 / English / 日本語 from the top-right corner.

### Features
- Draws for 2–8 players, split into Team Alpha and Team Bravo; reroll everything, weapons only or tasks only; lock, reroll or reset single players
- Weapon pool: all weapons, a default pool, or your own custom selection (filter by type, search, bulk select)
- Fewer repeats: weapons, tasks, stages, modes and abilities anyone drew recently are less likely for everyone (see "Draw rules & probabilities" below)
- Mirror mode: paired players on each team get the same weapon or task
- Ban & Pick: choose who bans and picks apply to (own team, opponent or both), with adjustable limits; one team can pick the stage and the other the mode
- Gear ability draws: each player gets one main ability each for headgear, clothing and shoes (gear-exclusive abilities only on their own gear), with a customizable pool
- Stage and mode draws (off by default): one stage and one mode shared by both teams, with customizable pools
- Copy results: a shareable result image (download PNG, copy image or copy text) that follows dark/light mode and the current language
- Tasks grouped by type; task manager: add, edit, delete, bulk import and restore defaults (saved only in your browser)

### Draw rules & probabilities
Every draw is a weighted random pick: **the chance of an item = its weight ÷ the total weight of all candidates**. Items not on cooldown have a weight of 100%.

**Avoiding repeats (cooldown)**
- Weapons, tasks, stages, modes and abilities each keep one shared history for all players: anything **anyone** drew in recent draws is less likely for **everyone** this time. Abilities count across headgear, clothing and shoes.
- After an item is drawn its weight drops to 2%, then recovers a little each draw and is back to 100% after K draws: **weight = 2% + 98% × ((n − 1) / K)³**, where n is the draw number after it was drawn.

  ![Cooldown curve](docs/cooldown_en.svg)

- The cooldown length K is set automatically: **K = pool size ÷ items per draw × 0.75**, rounded, at least 1 and at most 10. A large pool gets a long cooldown, so recent items rarely come back; a pool that barely covers one draw gets a short one, because otherwise almost everything is on cooldown and it has no effect. 0.75 and 10 are the best values found by simulating many pool sizes.
  - Items per draw: weapons and tasks = player count (halved with mirror mode); abilities = players × 3 (× 1 with "All 3 same", players halved with mirrored "Same weapon"); stage and mode = 1.
  - Pool size: the current weapon pool, task list, ability pool (only all-slot abilities with "All 3 same"), and the selected stages and modes.
  - Examples for 8 players:

| Item | Pool | Per draw | K |
|---|---|---|---|
| Weapons (all) | 160 | 8 | 10 |
| Weapons (default pool) | 11 | 8 | 1 |
| Tasks | 62 | 8 | 6 |
| Stages | 25 | 1 | 10 |
| Modes | 5 | 1 | 4 |
| Abilities | 25 | 24 | 1 |

![How the cooldown length is set](docs/cooldown_k_en.svg)

  Example: a task drawn last round has 2% weight vs 100% for a never-drawn task, so it is about 1/50 as likely.
- "Reroll all" and "Weapons / Tasks / Abilities only" each count as one draw for those items. Rerolling one item for one player, or "Change" on the stage or mode, doesn't start a new draw, but the result is still recorded.
- The history is saved only in your browser.

**Other rules**
- Within one round no two players get the same weapon or task (only allowed when there aren't enough candidates). Abilities may repeat, both across one player's three slots and between players.
- Abilities: one main ability each for headgear, clothing and shoes; gear-exclusive abilities only appear on their own gear. "All 3 same" only uses abilities that fit every slot. Ability Doubler is excluded by default.
- Stage and mode are shared by both teams and never the same as the current one (unless the pool has only one).
- Mirror mode: paired players get the same result; with "Same weapon" they also share abilities. If one of the pair is locked, the other follows them.
- Ban & Pick: banned items are never drawn (unless every candidate is banned); picks go to unlocked players on the target team first; your team never draws what the other team picked (unless picks apply to both teams).
- Locked players keep everything on "Reroll all" and "… only", and clicking their ability icons does nothing.

**Simulation** (8 players, stages / modes / abilities on, average over 4000 rounds). Each cell is **repeats from the last round / from the last 3 rounds**; stage and mode are probabilities:

| Item | Pure random | Fixed 10 | Automatic (now) |
|---|---|---|---|
| Weapons (all) | 0.40 / 1.14 | 0.011 / 0.042 | 0.011 / 0.046 |
| Weapons (default pool) | 5.8 / 7.8 | 5.7 / 7.9 | 5.0 / 8.0 |
| Tasks | 1.04 / 2.71 | 0.15 / 0.50 | 0.057 / 0.28 |
| Stage | 0% / 8.0% | 0% / 0.2% | 0% / 0.2% |
| Mode | 0% / 44% | 0% / 20% | 0% / 11% |
| Abilities | 9.53 / 13.5 | 8.89 / 13.6 | 0.44 / 10.2 |

Stage and mode never match the current one, so repeats from the last round are always 0. The default pool has 11 weapons and 8 are drawn each round, so at least 5 must repeat; abilities are similar, with 24 of 25 drawn each round.

### Changing the defaults
1. Default tasks: edit `src/tasks.txt` (one per line; lines like `# 中文 | English | 日本語` start a category); English and Japanese translations are in `src/tasks_en.txt` and `src/tasks_ja.txt`, line by line
2. Default weapon pool: edit `src/default_pool.txt` (one weapon name per line)
3. Run `python3 build.py` to regenerate `index.html`

Weapon, stage and mode names use the official in-game English and Japanese names (`src/i18n_names.json`).

---

## 日本語

スプラトゥーン3のプライベートマッチ用、ランダム抽選ページです（1ファイル・オフライン対応）。ブキ・お題（縛りルール）・ステージ・ルールをランダムに決められます。`index.html` を開くだけで使え、サーバーやネット接続は不要です。右上から 简体中文 / English / 日本語 を切り替えられます。

### 機能
- 2〜8人で抽選、アルファ／ブラボーの2チームに自動で分けます。全部引き直し・ブキだけ・お題だけ、1人ずつのロック・引き直し・リセット
- ブキの範囲：すべて／デフォルト／カスタム（種類・検索でまとめて選択）
- かぶり防止：直近で誰かが引いたブキ・お題・ステージ・ルール・ギアパワーは全員が引きにくくなります（下の「抽選のルールと確率」参照）
- ミラー：両チームのペアに同じブキやお題
- Ban & Pick：対象（自チーム／相手／両チーム）と上限を自由に設定。片方のチームがステージ、もう片方がルールを指定することも可能
- ギアパワーの抽選：1人につきアタマ・フク・クツのメインギアパワーを1つずつ（専用ギアパワーはその部位のみ）。抽選範囲もカスタマイズ可能
- ステージとルールの抽選（初期設定はオフ）：両チーム共通で1つずつ、抽選範囲もカスタマイズ可能
- 結果をコピー：結果画像（PNG保存・画像コピー・テキストコピー）。ダーク／ライトモードと表示言語に対応
- お題を種類別に表示。お題の管理：追加・編集・削除・一括追加・デフォルトに戻す（このブラウザにのみ保存）

### 抽選のルールと確率
抽選はすべて重み付きのランダムです：**ある項目が選ばれる確率 = その重み ÷ 候補全体の重みの合計**。クールダウン中でない項目の重みは 100% です。

**かぶり防止（クールダウン）**
- ブキ・お題・ステージ・ルール・ギアパワーはそれぞれ全員共通の履歴を持ちます。直近の抽選で**誰か**が引いたものは、今回**全員**が引きにくくなります。ギアパワーはアタマ・フク・クツの区別なく数えます。
- 引かれた後、重みは 2% に下がり、抽選のたびに少しずつ回復して K 回後に 100% に戻ります：**重み = 2% + 98% × ((n − 1) / K)³**（n は引かれてから何回目の抽選か）。

  ![クールダウン曲線](docs/cooldown_ja.svg)

- クールダウン回数 K は自動で決まります：**K = 候補数 ÷ 1回に引く数 × 0.75**、四捨五入、最小 1・最大 10。候補が多いほど長く、直近で引かれたものはほとんど出ません。候補が 1 回分ぎりぎりなら短くします。長いとほぼ全部がクールダウン中になり、効果がなくなるためです。0.75 と 10 はさまざまな候補数でシミュレーションして選んだ最適値です。
  - 1回に引く数：ブキ・お題 = 人数（ミラー時は半分）、ギアパワー = 人数 × 3（「3つ同じ」は × 1、ミラー「同じブキ」では人数が半分）、ステージ・ルール = 1。
  - 候補数：現在のブキ・お題・ギアパワーの範囲（「3つ同じ」は全部位共通のみ）、選択中のステージ・ルール。
  - 8 人の場合の例：

| 項目 | 候補数 | 1回に引く数 | K |
|---|---|---|---|
| ブキ（すべて） | 160 | 8 | 10 |
| ブキ（デフォルト） | 11 | 8 | 1 |
| お題 | 62 | 8 | 6 |
| ステージ | 25 | 1 | 10 |
| ルール | 5 | 1 | 4 |
| ギアパワー | 25 | 24 | 1 |

![クールダウン回数の決め方](docs/cooldown_k_ja.svg)

  例：前回引かれたお題の重みは 2%、一度も引かれていないお題は 100% なので、引かれる確率は約 1/50 です。
- 「全部引き直す」と「ブキだけ／お題だけ／ギアパワーだけ」はそれぞれ対象の 1 回の抽選として数えます。1 人の 1 項目だけの引き直しや、ステージ・ルールの「変更」は新しい回になりませんが、結果は記録されます。
- 履歴はこのブラウザにのみ保存されます。

**その他のルール**
- 同じ回でブキ・お題が 2 人かぶることはありません（候補が足りない場合のみ）。ギアパワーは 1 人の 3 部位の間でも、別の人との間でもかぶることがあります。
- ギアパワー：アタマ・フク・クツのメインを 1 つずつ。専用ギアパワーはその部位のみ。「3つ同じ」はすべての部位に付くギアパワーからのみ。追加ギアパワー倍化は初期設定で対象外です。
- ステージとルールは両チーム共通で、今のものと同じにはなりません（範囲が 1 つだけの場合を除く）。
- ミラー：ペアの 2 人は同じ結果になり、「同じブキ」ではギアパワーも同じになります。片方がロック中ならもう片方が合わせます。
- Ban & Pick：Ban されたものは引かれません（全候補が Ban の場合を除く）。Pick は対象チームのロックされていないメンバーに先に割り当てます。相手が Pick したものは自チームでは引かれません（Pick が両チーム対象の場合を除く）。
- ロック中のプレイヤーは「全部引き直す」「〜だけ」でも変わらず、ギアパワーのアイコンを押しても引き直しません。

**シミュレーション**（8 人・ステージ／ルール／ギアパワーあり、4000 回の平均）。各欄は **前回とかぶった数 / 直近 3 回とかぶった数**、ステージ・ルールは確率です：

| 項目 | 完全ランダム | 固定 10 回 | 自動（現在） |
|---|---|---|---|
| ブキ（すべて） | 0.40 / 1.14 | 0.011 / 0.042 | 0.011 / 0.046 |
| ブキ（デフォルト） | 5.8 / 7.8 | 5.7 / 7.9 | 5.0 / 8.0 |
| お題 | 1.04 / 2.71 | 0.15 / 0.50 | 0.057 / 0.28 |
| ステージ | 0% / 8.0% | 0% / 0.2% | 0% / 0.2% |
| ルール | 0% / 44% | 0% / 20% | 0% / 11% |
| ギアパワー | 9.53 / 13.5 | 8.89 / 13.6 | 0.44 / 10.2 |

ステージ・ルールは今のものと同じにならないため、前回とのかぶりは常に 0 です。デフォルトのブキは 11 種から毎回 8 つ引くので、最低 5 つは前回とかぶります。ギアパワーも 25 個中 24 個を毎回引くため同様です。

### デフォルトの変更
1. デフォルトのお題：`src/tasks.txt` を編集（1行に1件。`# 中文 | English | 日本語` の行はカテゴリ見出し）。英語・日本語訳は `src/tasks_en.txt`、`src/tasks_ja.txt` に行ごとに対応
2. デフォルトのブキ：`src/default_pool.txt` を編集（1行に1つ）
3. `python3 build.py` を実行して `index.html` を再生成

ブキ・ステージ・ルール名はゲーム内の公式名称を使用しています（`src/i18n_names.json`）。

---

## 署名 · Credits · クレジット

由 Rio's Kitchen 制作。武器图片、墨水素材与游戏名称版权归任天堂所有，本项目为非官方的粉丝工具。

Made by Rio's Kitchen. Weapon images, ink artwork and game names are © Nintendo. This is an unofficial fan tool.

Rio's Kitchen 制作。ブキ画像・インク素材・ゲーム名の著作権は任天堂に帰属します。本プロジェクトは非公式のファンツールです。
