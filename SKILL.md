# KPMG BD 提案組裝器 — SKILL 規範

> **此文件為 KPMG BD 武器庫提案系統的完整技術規範。**
> 任何新增模板、修改匯出邏輯、或調整樣式時，必須先讀取此 SKILL 並嚴格遵守。
>
> **最近更新：2026-05-15** — 初版建立

---

## 1. 系統架構

```
01_標準提案模板/
├── ProposalBuilder.html     ← 組裝器主程式（拖拉組合 + 匯出）
├── SKILL.md                 ← 本文件
├── html_to_pdf.py           ← Playwright 向量 PDF 轉換
├── 轉PDF.bat                ← 一鍵轉 PDF 腳本
├── 網頁素材/                 ← 模板素材庫（W0～W7 系列）
│   ├── W0_封面與目次.html
│   ├── W2_Cortex_因果模型.html
│   ├── W3.1_服務模組總覽.html
│   ├── W3a_進攻_M1.html
│   ├── W3b_防守_M2M3.html
│   ├── W3c_效率_M4M5M6.html
│   ├── W3d_貫穿_M7M8.html
│   ├── W4_為什麼選KPMG.html
│   ├── W5_敏捷執行路徑.html
│   ├── W6_案例與商務結語.html
│   └── W7_結尾頁.html
├── MD設計稿/                 ← Markdown 設計原稿
└── 其他BD需求暫放/           ← 客製化提案 & 匯出成品
```

### 1.1 運作流程

```
網頁素材/*.html  ──fetch──►  ProposalBuilder  ──拖拉排序──►  buildExportHTML()
                              (解析 .slide)                     │
                              (提取 CSS + HTML)                 ▼
                                                         匯出單一 HTML
                                                        (自帶編輯引擎)
                                                              │
                                                    ┌─────────┼─────────┐
                                                    ▼         ▼         ▼
                                              瀏覽器開啟   Ctrl+P     html_to_pdf.py
                                              簡報模式     列印PDF    向量PDF
```

---

## 2. 檔案命名規範

### 2.1 模板檔案（網頁素材/）

| 前綴 | 分類 | 說明 |
|------|------|------|
| `W0` | 封面與目次 | Cover + TOC |
| `W1` | 客戶痛點 | 依客戶產業客製 |
| `W2` | Cortex 因果模型 | 11 條因果路徑 |
| `W3.N` | 服務模組總覽 | N=數字序號 |
| `W3x` | 服務模組明細 | x=小寫字母 (a/b/c/d) |
| `W4` | 為什麼選 KPMG | 差異化比較 |
| `W5` | 敏捷執行 | Sprint 路徑 |
| `W6` | 案例與結語 | 客戶案例 |
| `W7` | 結尾頁 | Thank You + 免責聲明 |
| `W8` | 附錄 | 補充資料 |
| `W9` | 其他 | 未分類 |
| `W-xxx` | 客製化提案 | 特定客戶專用 |

**排序規則**：W0 → W1 → ... → W7 → W8 → W9 → W- → AI → 其他

### 2.2 匯出檔案

格式：`KPMG_提案_YYYYMMDD.html`

---

## 3. CSS Design Tokens

### 3.1 色彩系統（:root）

```css
:root {
  /* KPMG 品牌色 */
  --blue:    #00338D;   /* 主品牌深藍 */
  --light:   #005EB8;   /* 次要藍 */
  --cyan:    #009FDA;   /* 強調色 / 章節邊線 */
  --dark:    #1B1F3B;   /* 最深色 / 封面漸層 */
  --gray:    #58595B;   /* 正文灰 */
  --gold:    #C4922A;   /* 品牌金 / 分隔線 */

  /* AI 專屬色 */
  --purple:  #764ba2;

  /* 功能色 */
  --green:   #27ae60;   /* 成功 / 進攻端 */
  --red:     #e74c3c;   /* 警告 / 防守端 */

  /* 背景 */
  --bg:      #f4f6f9;
  --white:   #ffffff;
}
```

> ⚠️ 部分模板使用 `--kpmg-blue` / `--kpmg-cyan` / `--ai-purple` 等別名。
> 匯出時 baseCss 只定義 `--blue` / `--cyan` / `--purple`，模板專屬 CSS 中的別名需自行定義。

### 3.2 字體

```css
body { font-family: 'Noto Sans TC', sans-serif; line-height: 1.7; color: #333; }
```

Google Fonts 引入：
```html
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@300;400;500;700;900&display=swap" rel="stylesheet">
```

---

## 4. 版面規格

### 4.1 Slide 容器

```
寬度: 1200px（固定）
高度: 675px（固定，16:9 近似比例）
overflow: hidden
position: relative
page-break-after: always
```

### 4.2 高度預算（每頁必須核算）

| 區域 | 高度 | 說明 |
|------|------|------|
| slide-hd | ~58px | Header（KPMG 藍底 + 白字標題） |
| slide-bd padding | ~34px | 上 20px + 下 14px |
| **可用內容區** | **≈ 575px** | h3 + 卡片 + 表格等 |
| slide-footer | ~20px | 底部聲明（absolute） |
| sn | ~14px | 頁碼（absolute） |

**常見元件高度估算：**
- h3 標題：~30px（含 margin + border）
- .card（單行）：~70px ｜（多行）：~100-120px
- .hl 高亮框：~45px
- 表格每行：~30px（含 header ~35px）
- **合計超過 575px → 必須拆頁**

### 4.3 拆頁規則

- 使用相同章節編號 + `（續）` 標記
- 範例：`04 M5：流程改善 / BPR（續）`

---

## 5. 共用元件 CSS 速查

### 5.1 基礎元件

| 類別 | Class | 用途 |
|------|-------|------|
| 章節標題 | `h3` | 22-24px, 藍色, cyan 底線 |
| 副標題 | `h4` | 15-16px, light 藍 |
| 高亮框 | `.hl` / `.hl.ai` / `.hl.gold` | 左邊框色塊 |
| 卡片 | `.card` / `.card.ai` | hover 上浮效果 |
| 標籤 | `.tag.cyan` / `.tag.purple` / `.tag.blue` / `.tag.gold` / `.tag.green` | 圓角標籤 |
| Grid | `.grid2` / `.grid3` | 2/3 欄網格 |
| 表格 | `table` | 藍色表頭, 斑馬紋 |
| 流程箭頭 | `.flow` + `.flow-box` + `.flow-arr` | 水平流程圖 |
| 小字 | `.sm` | 11px 灰色 |

### 5.2 SVG 圖標系統

```css
.ki  { display:inline-block; vertical-align:middle; width:1em; height:1em; }
.kn  { /* 編號圓圈 */ border-radius:50%; background:var(--blue); color:#fff; }
```

用法：
```html
<!-- 行內圖標 -->
<svg class="ki" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
  <polyline points="20 6 9 17 4 12"/>
</svg>

<!-- 編號圓圈 -->
<span class="kn">1</span>
```

規範：
- Lucide / Feather 風格（stroke-based）
- 統一 `viewBox="0 0 24 24"` + `stroke-width="2"`
- 顏色用 `currentColor`，不可 hardcode
- ⚠️ **模板 HTML 中禁止使用 emoji 字元**（匯出編輯器中的 emoji picker 除外）

---

## 6. 模板 HTML 骨架

每個模板檔案的基本結構：

```html
<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<title>KPMG | [武器名稱]</title>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@300;400;500;700;900&display=swap" rel="stylesheet">
<style>
/* ========== 基礎 Reset + Design Tokens ========== */
*{margin:0;padding:0;box-sizing:border-box}
:root{--blue:#00338D;--light:#005EB8;--cyan:#009FDA;--dark:#1B1F3B;...}
body{font-family:'Noto Sans TC',sans-serif;background:var(--bg);color:#333;line-height:1.7}

/* ========== KPMG Icon System ========== */
.ki{display:inline-block;vertical-align:middle;width:1em;height:1em;flex-shrink:0}
.kn{...}

/* ========== Slide 基礎 ========== */
.slide{width:1200px;height:675px;...}
.slide-hd{...}
.slide-bd{...}

/* ========== 共用元件 ========== */
h3{...} .hl{...} .card{...} .grid2{...} table{...}

/* ========== 本頁專屬 CSS ========== */
/* 僅此模板需要的樣式 */

/* ========== 列印（素材獨立預覽用） ========== */
@media print{.slide{box-shadow:none;margin:0}}
</style>
</head>
<body>

<!-- Slide 1 -->
<div class="slide">
  <div class="slide-hd">
    <h2>[章節編號] [章節標題]</h2>
    <div class="logo">KPMG</div>
  </div>
  <div class="slide-bd">
    <!-- 內容（⚠️ 總高度 ≤ 575px） -->
  </div>
  <div class="slide-footer">
    <span class="doc-class">Document Classification: KPMG Confidential</span> |
    © 2026 KPMG, a Taiwan partnership and a member firm of the KPMG global organization.
  </div>
  <div class="sn">1</div>
</div>

<!-- Slide 2（可選） -->
<div class="slide">...</div>

</body>
</html>
```

### 6.1 封面頁特殊結構

```html
<div class="slide cover">
  <div class="conf">CONFIDENTIAL</div>
  <div class="logo-big">KPMG</div>
  <h1>[提案標題]</h1>
  <div class="sub">[副標題]</div>
  <div class="divider"></div>
  <p class="slogan">[口號]</p>
  <div class="meta">
    KPMG 安侯建業聯合會計師事務所<br>
    顧問服務部門 ｜ 製造業營運轉型團隊<br>
    [客戶公司名稱]<br>
    [日期] ｜ V1.0
  </div>
</div>
```

### 6.2 結尾頁特殊結構

```html
<div class="slide closing">
  <div class="logo-big">KPMG</div>
  <h1>Thank You</h1>
  <div class="sub">[副標題]</div>
  <div class="divider"></div>
  <div class="contact">[聯絡人資訊]</div>
  <!-- 免責聲明 + 獨立性聲明 -->
</div>
```

> ⚠️ 封面 (`cover`) 和結尾 (`closing`) 頁匯出時 **不注入 slide-footer**，只注入頁碼。

---

## 7. ProposalBuilder 匯出管線

### 7.1 CSS 處理流程

```
各模板 CSS  ──剝離──►  cssSet (Set 去重)  ──合併──►  mergedCSS
                │                                      │
                │ 剝離項目：                             ▼
                │  ✦ @media print{...}              baseCss (統一版)
                │  ✦ *{margin:0;...}                    +
                │  ✦ :root{...}                     mergedCSS
                │  ✦ body{font-family:...}              +
                │  ✦ KPMG Icon System 區塊          exportCSS (簡報引擎)
                │                                      │
                └──────────────────────────────────────►  <style>
```

### 7.2 HTML 處理流程

```
各模板 .slide  ──►  移除所有 slide-footer
               ──►  移除所有 sn（頁碼）
               ──►  注入統一 footer + 連續頁碼
               ──►  包裝 <div class="slide-page">
```

### 7.3 ⚠️ CSS 剝離 Regex（關鍵）

```javascript
// @media print 剝離 — 必須處理巢狀大括號
css = css.replace(/@media\s+print\s*\{[^{}]*(?:\{[^}]*\}[^{}]*)*\}/g, '');

// ❌ 錯誤寫法（會遺留孤立 `}`，破壞整份 CSS）：
// css = css.replace(/@media\s+print\s*\{[^}]*\}/g, '');
```

### 7.4 Footer 注入邏輯

```javascript
const skipFooter = html.includes('closing') || html.includes('cover');
// cover / closing → 只注入頁碼，不注入 footer
// 其他頁面 → 注入 footer + 頁碼
```

### 7.5 匯出產物結構

```html
<!DOCTYPE html>
<html lang="zh-TW">
<head>
  <style>
    /* baseCss — 統一 Design Tokens + Icon System */
    /* mergedCSS — 各模板專屬樣式 */
    /* exportCSS — 簡報引擎 CSS（slide-page, slide-nav, edit-mode, print...） */
  </style>
</head>
<body>
  <!-- 編輯工具 -->
  <div class="edit-hint">...</div>
  <div class="fmt-bar">...</div>
  <div class="thumb-panel">...</div>

  <!-- 投影片 -->
  <div class="slide-page" id="slide-0"><div class="slide cover">...</div></div>
  <div class="slide-page" id="slide-1"><div class="slide">...</div></div>
  ...

  <!-- 導航列 -->
  <div class="slide-nav">...</div>

  <!-- 簡報引擎 JS -->
  <script>
    // 換頁、編輯模式、格式工具、文字框拖曳、
    // 圖片插入、形狀繪製、Emoji 選擇器、
    // 表格欄寬調整、縮圖面板、投影片管理、
    // 儲存（File System Access API）、列印 PDF
  </script>
</body>
</html>
```

---

## 8. 匯出簡報功能清單

### 8.1 簡報模式
| 功能 | 觸發 | 說明 |
|------|------|------|
| 翻頁 | `← →` / `Space` | 上/下一頁 |
| 首末頁 | `Home` / `End` | 跳轉 |
| 全螢幕 | `F11` | 瀏覽器原生 |
| 自動縮放 | 自動 | `Math.min(vw/1200, vh/675, 1.5)` |

### 8.2 編輯模式（按 `E` 切換）
| 功能 | 說明 |
|------|------|
| 文字編輯 | `contenteditable` 直接修改 |
| 格式工具列 | B/I/U、字級（7級）、字色、底色 |
| 新增文字框 | 可拖曳、可刪除 |
| 插入圖片 | Base64 嵌入、可拖曳、可縮放 |
| 插入形狀 | 矩形、圓角矩形、圓形、箭頭、直線、菱形 |
| Emoji 選擇器 | 商業/AI/工廠/表情 4 類 |
| 表格欄寬 | 拖曳調整 |
| 元素選取 | 點擊選取 → 8方向縮放 handles |
| 對齊輔助線 | 拖曳時自動吸附 |
| 圖層管理 | 右鍵選單：最上層/上移/下移/最下層 |
| 投影片管理 | 新增/複製/刪除頁面 |
| 縮圖面板 | 左側縮圖導航 |
| Undo / Redo | `Ctrl+Z` / `Ctrl+Shift+Z` |
| 儲存 | `Ctrl+S`（File System Access API） |
| 列印 PDF | `Ctrl+P`（@media print 自動適配） |

---

## 9. ProposalBuilder 組裝器功能

### 9.1 模板載入

| 模式 | 觸發條件 | 方式 |
|------|---------|------|
| HTTP 自動掃描 | `http://` / `https://` | fetch `網頁素材/` 目錄列表 |
| 離線模式 | `file://` | 資料夾選擇器 / 拖放 HTML 檔案 |
| 快取 | 任何模式 | `localStorage` 快取模板，重新整理即用 |

### 9.2 畫布操作

- **拖拉加入** — 左側模塊拖入右側畫布
- **點擊加入** — 模塊右方 `+` 按鈕
- **批次加入** — 勾選 + 全部加入
- **整分類加入** — 分類標題 hover 顯示「全選」
- **排序** — 畫布中拖拉交換位置 / ↑↓ 按鈕
- **移除** — ✕ 按鈕
- **預覽** — 新分頁開啟完整簡報
- **匯出** — 下載單一 HTML 檔案

---

## 10. 模板製作規則

### 10.1 必須遵守

1. **每個 HTML 自帶完整 CSS** — 不依賴外部檔案
2. **Slide 嚴格 16:9** — 1200px × 675px，`height` 非 `min-height`
3. **內容不可超出** — 超過 575px 必須拆頁
4. **🚫 禁止 Emoji** — 模板中所有圖示使用 inline SVG `.ki`
5. **每頁必有 slide-footer + sn** — 供獨立預覽使用（匯出時會被替換）
6. **CSS 變數一致** — 使用 `:root` 定義的 Design Tokens
7. **AI 元素用紫色** — `--purple` + `.ai` class
8. **hover 動畫** — 卡片 hover 上浮

### 10.2 CSS 注意事項

1. **`@media print` 只放簡單規則** — `@media print{.slide{box-shadow:none;margin:0}}`
   - 匯出時會被完整剝離（含巢狀規則）
   - 匯出 CSS 有自己的 `@media print` 定義

2. **不要使用未定義的 CSS 變數** — 例如 `--kpmg-blue` 在匯出的 baseCss 中未定義
   - 匯出 baseCss 使用 `--blue`、`--cyan`、`--purple` 等短名
   - 模板專屬 CSS 若用別名，需在模板 CSS 中自行定義

3. **避免重複定義基礎樣式** — 以下會被自動剝離：
   - `*{margin:0;padding:0;box-sizing:border-box}`
   - `:root{...}`
   - `body{font-family:...}`

---

## 11. PDF 轉換

### 11.1 瀏覽器列印
1. 匯出的 HTML 開啟後按 `Ctrl+P`
2. 選擇「另存為 PDF」
3. 紙張大小：自訂 1200×675px（或 @page 已設定）
4. `print-color-adjust: exact` 保留背景色

### 11.2 Playwright 向量轉換
```bash
# 安裝
pip install playwright
playwright install chromium

# 使用
python html_to_pdf.py KPMG_提案_20260515.html

# 或一鍵
轉PDF.bat
```

---

## 12. KPMG 法務聲明（強制）

### 12.1 每頁頁尾
```
Document Classification: KPMG Confidential
© 2026 KPMG, a Taiwan partnership and a member firm of the KPMG global organization.
```

### 12.2 獨立性聲明（結尾頁）
```
本文所提及之一部分或全部服務，依相關獨立性規範，
可能無法對KPMG之審計客戶及其關係企業提供服務。
```

### 12.3 免責聲明（結尾頁）
```
The information contained herein is of a general nature and is not intended to address
the circumstances of any particular individual or entity...
```

---

## 13. 已知問題與修復記錄

### 13.1 [已修復] @media print Regex 破壞匯出 CSS

**日期**：2026-05-15

**問題**：匯出 HTML 的 CSS 全面崩壞，預覽正常但匯出後樣式錯誤。

**根因**：`buildExportHTML()` 中剝離 `@media print` 的 regex 無法處理巢狀大括號：
```javascript
// ❌ 舊（只匹配到第一個 }，遺留外層 }）
css = css.replace(/@media\s+print\s*\{[^}]*\}/g, '');

// ✅ 新（正確處理巢狀）
css = css.replace(/@media\s+print\s*\{[^{}]*(?:\{[^}]*\}[^{}]*)*\}/g, '');
```

10 個模板各遺留 1 個孤立 `}`，共 10 個 stray braces 破壞整份 CSS。

---

## 14. 開發指引

### 14.1 新增模板
1. 在 `網頁素材/` 下建立 `WN_名稱.html`
2. 遵循 §6 骨架結構
3. 遵循 §10 製作規則
4. 重新整理 ProposalBuilder 即自動出現

### 14.2 修改匯出邏輯
1. 修改 `buildExportHTML()` 函式
2. 特別注意 CSS 剝離 regex（§7.3）
3. 測試：匯出 → 開啟 → 確認所有頁面樣式正確

### 14.3 本地開發
```bash
# 推薦使用 HTTP 伺服器（自動掃描模式）
npx serve .

# 或 Python
python -m http.server 8080

# file:// 直接開啟也可（離線模式，需手動選擇資料夾）
```
