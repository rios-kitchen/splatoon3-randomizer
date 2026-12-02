# 斯普拉遁3 私房抽签

单文件、离线可用的私房随机武器 + 随机任务抽签页。打开 `index.html` 即可使用，不需要服务器或网络。

## 功能
- 2–8 人抽签，自动分 Alpha / Beta 两队；全部重抽 / 只换武器 / 只换任务；单人锁定、单独重抽、重置
- 武器池：全部武器 / 默认武器池 / 自定义勾选（可按类别、搜索批量勾选）
- Ban & Pick：每队给对方指定一定抽不到（Ban）或一定抽到（Pick）的武器 / 任务，上限可调
- 生成结果图（下载 PNG / 复制图片 / 复制文字）
- 任务池管理：增删改、批量导入、恢复默认（只保存在当前浏览器）

## 修改默认数据
1. 默认任务：编辑 `src/tasks.txt`（每行一条）
2. 默认武器池：编辑 `src/default_pool.txt`（每行一个武器名，须与图鉴一致）
3. 运行 `python3 build.py` 重新生成 `index.html`

页面结构和样式在 `src/template.html`。墨汁和滴墨素材在 `src/ink/`（从斯普拉遁官方壁纸中按颜色抠出的白色透明图，使用时上色）；背景涂鸦纹理由 `tools/gen_ink.py` 生成；武器图来自 Inkipedia 的 Splatoon 3 武器平面插画（拼成 `src/weapons_hd.webp`，每格 256px），由 `tools/gen_sticker.py` 加上贴纸白边（需要 Pillow），结果缓存在 `src/weapons_sticker.webp`。

## 署名
由 Rio's Kitchen 制作。武器图片、墨水素材与游戏名称版权归任天堂所有，本项目为非官方的粉丝工具。
