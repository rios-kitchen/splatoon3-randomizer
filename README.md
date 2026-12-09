# 斯普拉遁3 私人对战随机武器、任务抽签 · Splatoon 3 Private Battle Random Weapons & Tasks · スプラトゥーン3 プライベートマッチ ランダムブキ＆お題

[中文](#中文) · [English](#english) · [日本語](#日本語)

在线使用 / Live / 公開ページ：https://rios-kitchen.github.io/splatoon3-randomizer/

---

## 中文

单文件、离线可用的私房随机武器、随机任务、随机地图抽签页。打开 `index.html` 即可使用，不需要服务器或网络。页面右上角可切换 简体中文 / English / 日本語。

### 功能
- 2–8 人抽签，自动分 Alpha / Bravo 两队；全部重抽 / 只换武器 / 只换任务；单人锁定、单独重抽、重置
- 武器池：全部武器 / 默认武器池 / 自定义勾选（可按类别、搜索批量勾选）
- 对位镜像：对位的两人抽到相同的武器或任务
- Ban & Pick：Ban / Pick 的作用对象可自定义（本队 / 对方 / 两队），上限可调；还可由一队选地图、另一队选模式
- 装备技能抽取：每人抽帽子、衣服、鞋子的主技能各一个（专属技能只出现在对应部位），可在技能库里勾选范围
- 地图和模式抽取（默认关闭）：本局两队共用一张地图和一个模式，可自定义抽取范围
- 复制抽取结果：生成结果图（下载 PNG / 复制图片 / 复制文字），跟随深色 / 浅色模式和当前语言
- 任务库按类型分类显示；任务池管理：增删改、批量导入、恢复默认（只保存在当前浏览器）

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
- Mirror mode: paired players on each team get the same weapon or task
- Ban & Pick: choose who bans and picks apply to (own team, opponent or both), with adjustable limits; one team can pick the stage and the other the mode
- Gear ability draws: each player gets one main ability each for headgear, clothing and shoes (gear-exclusive abilities only on their own gear), with a customizable pool
- Stage and mode draws (off by default): one stage and one mode shared by both teams, with customizable pools
- Copy results: a shareable result image (download PNG, copy image or copy text) that follows dark/light mode and the current language
- Tasks grouped by type; task manager: add, edit, delete, bulk import and restore defaults (saved only in your browser)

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
- ミラー：両チームのペアに同じブキやお題
- Ban & Pick：対象（自チーム／相手／両チーム）と上限を自由に設定。片方のチームがステージ、もう片方がルールを指定することも可能
- ギアパワーの抽選：1人につきアタマ・フク・クツのメインギアパワーを1つずつ（専用ギアパワーはその部位のみ）。抽選範囲もカスタマイズ可能
- ステージとルールの抽選（初期設定はオフ）：両チーム共通で1つずつ、抽選範囲もカスタマイズ可能
- 結果をコピー：結果画像（PNG保存・画像コピー・テキストコピー）。ダーク／ライトモードと表示言語に対応
- お題を種類別に表示。お題の管理：追加・編集・削除・一括追加・デフォルトに戻す（このブラウザにのみ保存）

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
