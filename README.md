# DR3 私服（Render 部署版）

纯标准库 Python HTTP 服务，提供 CarX DR3 私服所需接口（auth / player / car / league / marketplace / duels / freeride / asyncchamp…），数据来自 `state.json`。

## 本地跑
    DR3PRIV_PORT=8899 python3 dr3privsrv.py

## Render 部署
1. 新建 GitHub 仓库，把本目录 4 个文件传上去（state.json 约 5MB）
2. Render → New → Web Service → 选仓库
   - Runtime: Python
   - Build: `true`（无需构建）
   - Start: `python dr3privsrv.py`
   - 免费计划就够
3. 部署完会得到一个 `https://<name>.onrender.com` 地址
4. 把 `gcs.json` 里的 gameServerUrl/authServerUrl 改成这个地址（我会帮你切）
