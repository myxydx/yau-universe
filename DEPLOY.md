# 丘成桐宇宙 · 部署指南

## 架構說明

```
用戶瀏覽器
    │  發送文字（不含任何 key）
    ▼
Vercel Serverless Function  ← ANTHROPIC_API_KEY（只存在這裡）
    │  驗證訪問碼 → 調用 Claude API
    ▼
返回丘化結果
```

**API Key 永遠不會出現在前端代碼或網絡請求中。**

---

## 一鍵部署到 Vercel

### 第一步：推送到 GitHub

```bash
cd /Users/wen/Claude/yau-universe
git init
git add .
git commit -m "init: 丘成桐宇宙知識庫"
# 在 GitHub 創建新 repo，然後：
git remote add origin https://github.com/你的用戶名/yau-universe.git
git push -u origin main
```

### 第二步：連接 Vercel

1. 前往 [vercel.com](https://vercel.com) → 用 GitHub 登錄
2. 點「Add New Project」→ 選你的 `yau-universe` repo
3. **Root Directory** 設為 `yau-universe`（如果 repo 根就是該目錄則留空）
4. 點「Deploy」

### 第三步：設置環境變量（關鍵！）

部署成功後，進入 Vercel 項目 → **Settings → Environment Variables**，添加：

| 變量名 | 值 | 說明 |
|--------|-----|------|
| `ANTHROPIC_API_KEY` | `sk-ant-...` | 你的 Claude API Key，**絕對機密** |
| `YAU_ACCESS_CODE` | 任意字符串，如 `qsy2024` | 分享給朋友的訪問碼，**不是** API Key |

設置後 **Redeploy** 一次讓環境變量生效。

### 第四步：分享給朋友

把以下兩個東西發給朋友：
- **網址**：`https://你的項目.vercel.app`
- **訪問碼**：你設置的 `YAU_ACCESS_CODE`（如 `qsy2024`）

朋友第一次打開網站，輸入訪問碼保存即可，**之後永久不用再輸入**。

---

## 本地開發

```bash
# 啟動本地代理服務（使用 claude CLI，無需 API Key 配置）
python3 server.py

# 打開瀏覽器
open http://localhost:5500/yau-universe/index.html
```

本地模式自動跳過訪問碼驗證。

---

## 費用估算

| 場景 | 每次丘化費用 | 月費（100次/天） |
|------|-------------|-----------------|
| claude-sonnet-4-5 | ~$0.01–0.03 | ~$30–90 |

如果只是幾個朋友使用，費用完全可控。
若要嚴格控制，可在 Vercel 控制台看到 Function 調用次數。

---

## 安全說明

- `ANTHROPIC_API_KEY` 只存在 Vercel 服務器環境，**前端代碼、網絡請求中均看不到**
- `YAU_ACCESS_CODE` 是輕量訪問控制，防止陌生人消耗你的額度
- 如需更嚴格的控制，可將 `YAU_ACCESS_CODE` 改為較長的隨機字符串
