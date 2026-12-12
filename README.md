# Hector’s Loop

A personal portfolio, in English and Traditional Chinese (繁體中文).

The site is plain static files in `dist/`, with no build step.

## Preview locally

```sh
python3 -m http.server 8000 -d dist
```

Then open http://localhost:8000.

## Edit content

- English chapters: `dist/chapters-en.js`
- Chinese chapters and interface text: `dist/zh-Hant.js`
- English interface text: `dist/content.js`
- Styles: `dist/styles.css`

## Publish

Pushing to `main` deploys `dist/` to GitHub Pages through `.github/workflows/pages.yml`.
In the repository's Settings → Pages, set Source to "GitHub Actions" once.

## 與 AI 的探索

「Research articles」在台灣時間每天 09:00 排程選題，從 arXiv 與 Hugging Face Daily Papers 找近期研究，撰寫繁體中文稿、譯成英文，再將兩版全文、來源與各自語言的配圖合寄到 Hector 的個人 Gmail。11:37 的備援排程只補寄當天缺少的審稿信。

直接回覆原信，只寫「同意發佈」，即可一併核准同封信內的中英文版本。每小時第 23 分的排程會在 Hector 的寄件備份中核對回覆與原稿，將兩版刊登在「學歷與研究」最上方的「與 AI 的探索」。切換網站語言會開啟同一篇文章的另一個版本。

可在 GitHub Actions 手動執行 `preview` 驗證選題、撰稿、配圖與郵件格式，`draft` 寄出當日稿件，或 `approvals` 處理核准信。排程沿用現有的 `GMAIL_USER` 與 `GMAIL_APP_PASSWORD`。
