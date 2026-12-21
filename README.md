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

## Share Volunteering entries

Each Volunteering entry has an `id`, the same in both languages. When you open an entry, the address changes to `#chapter/volunteering/<id>`. The entry has a “Share this entry” (分享這則紀錄) button. On a phone, the button opens the share sheet. On a computer, it copies the link. The link points to the entry's share page at `volunteering/<id>/<language>/`. Link previews there show the entry's title, summary and photo, or the poster for a video. Opening the page shows the entry on the site. After adding or editing an entry, run:

```sh
node scripts/share-pages.mjs
```

The script writes the share pages and removes pages for entries that no longer exist. Commit the pages with the change. Run `node scripts/share-pages.mjs --check` to confirm the pages are up to date.

## Home page card

The card beside the title on the home page shows one entry: its first photo, its chapter, its date and its title. Clicking the card opens the entry. To choose the entry, set `homeRecord` in `dist/app.js` to the entry's chapter and `id`. It is now the ICRT radio entry in Volunteering. New articles in 與 AI 的探索 do not change the card. If the entry or its photo is missing, the home page shows the coastal photograph.

## Publish

Pushing to `main` deploys `dist/` to GitHub Pages through `.github/workflows/pages.yml`.
In the repository's Settings → Pages, set Source to "GitHub Actions" once.

## 與 AI 的探索

「Research articles」在台灣時間每天 09:00 排程撰稿。文章以基礎、核心概念為主，最新研究、經典電腦視覺論文或討論為輔：每篇用約 250 到 350 字、分三段的短文說明一個概念（例如 precision 與 recall、AP 與 mAP），配上這個概念的插圖，延伸閱讀列出一篇近期的 arXiv 預印本或經典電腦視覺論文，以及它在 Hugging Face Daily Papers 的讀者討論。網頁上預設只顯示插圖和開頭三行，按「閱讀更多」才展開全文；第一段是生動的開場（中文 100 字、英文 250 個字元以內），後兩段說明概念並用一個數字例子算一次。撰稿程式會檢查每段的長度與數字：開場超過三行、後兩段太短或太長，或用了 facts 裡沒有的數字（百分比和它代表的小數算同一個數字，例如 56.7% 與 0.567），就請撰稿模型改寫；英文段落太長時，會告訴模型超出多少，並請它縮到比上限再短一些。每種語言最多寫四次；仍寫不出可用的稿時，同一次執行改寫下一個概念，最多試三個概念。寫不出的概念不算寫過，之後輪到時會再試一次。Actions 紀錄會寫出每次沒通過的原因。概念列在 `scripts/research/concepts.py`，每個概念只寫一次：寄過審稿信的概念不會再選。每個概念只歸一個類別（`category`），依它用在哪種資料：「機器學習基礎」（不分資料都通用，例如評估指標、訓練與一般模型）、「電腦視覺」（影像與影片）、「語言與多模態」（文字，或圖文並用）與「科學計算」（模擬與數值方法，例如密度泛函理論、蒙地卡羅方法、FFT）。另外可以有最多兩個標籤（`tags`），串起跨類別的主題：主題標籤「評估指標」與「訓練與最佳化」，以及經歷標籤，例如「工研院」「SimplyLive」「誠品」「Q-Chem」「鈊象電子」「Nogle」；經歷標籤只給和 Hector 經歷高度相關的概念（`experience`，對照見 `concepts.py` 的 `EXPERIENCE_TAGS`）。類別與標籤列在 `dist/ai-categories.js`，網站和撰稿程式都讀這個檔案。選題時只看類別，不看標籤：過去一週寫過的類別盡量避開，先選最久沒寫（或從沒寫過）的類別，同一類別裡依 `concepts.py` 的順序；四個類別過去一週都寫過時，仍先選最久沒寫的那個。概念另標有主題（`topics`），和過去一週寫過的概念共用主題的，也往後排。還沒寫過的概念剩七個以內時，審稿信會寫出剩幾個；全部寫完後就不再寄審稿信，Actions 紀錄會說要補充新的概念。補充的預印本優先選標題就是這個概念、半年內的一篇，沒有時選摘要提到它、一個月內的一篇，並避開審稿信用過的論文。電腦視覺的概念另在 `concepts.py` 列有查證過的經典論文（例如 U-Net、Soft-NMS、Eigenfaces），和近期預印本輪流當延伸閱讀：審稿信引用過的經典論文比預印本少時，先選這個概念還沒用過的經典論文，否則先找預印本；選定的那一種沒有可用的論文時，改用另一種。只有和 Hector 公開經歷關聯很強的概念才會提到他的經歷，其他寫成基礎文章。接著撰寫繁體中文稿、譯成英文，再將兩版全文、來源與各自語言的配圖合寄到 Hector 的個人 Gmail。

撰寫方向寫在 [`scripts/research/writing_guide.md`](scripts/research/writing_guide.md)（撰寫文章注意事項），撰稿模型會原文讀入；要調整文章方向，改這個檔案即可。新增概念時，在 `concepts.py` 寫下要回答的問題、查證過的重點與數字例子、一份基礎參考資料、找近期預印本的關鍵字、電腦視覺概念的經典論文（`classics`，標題、作者、會議或期刊與連結都要查證）、相關主題、類別與標籤，以及插圖的替代文字與圖說；插圖畫在 `scripts/research/illustrations/src/<概念>.svg`（中英文字寫在同一個檔案），再執行 `node scripts/research/illustrations/render.mjs <概念>` 產生兩種語言的 PNG 並一起 commit。11:37 的備援排程只在當天還沒寄出中英文審稿信時補寄；只有中文的舊格式信不算。寄出後會確認審稿信以未讀狀態出現在收件匣。

直接回覆原信，只寫「同意發佈」，即可一併核准同封信內的中英文版本。每小時第 23 分的排程會在 Hector 的寄件備份中核對回覆與原稿，將兩版刊登在「學歷與研究」最上方的「與 AI 的探索」。這一區一次只顯示一篇文章。左側是文章目錄：先依類別排列，下方「標籤」再依主題標籤排列。點類別或標籤名稱可展開或收合，名稱旁是篇數；開啟頁面時只展開目前文章所在的類別，之後由讀者自行開關，可同時展開多個。展開的類別或標籤由新到舊列出文章標題與日期，先列最新五篇，其餘收在「全部 N 篇」；有主題標籤的文章也列在標籤下，打開時各處一起標示。點目錄的標題，右側就換成那篇文章。手機等窄螢幕沒有目錄，改用同樣分組的下拉選單選文章。文章標題下方是日期，旁邊依序是類別、主題標籤（前面加 #）與經歷標籤（例如「經歷：工研院」）：點類別或主題標籤會展開目錄中的那一組並帶到那裡，窄螢幕上則打開那一組最新的一篇；點經歷標籤會前往工作經歷或精選著作中的那一筆（例如 `#chapter/work/itri`）。審稿信會寫出文章的類別與標籤，核准後依審稿信記下的概念歸類。打開這一區時先顯示最新一篇；文章的連結會打開那篇文章並展開它的類別，類別的連結（`#chapter/education-research/ai-category-<類別>`）與主題標籤的連結（`ai-tag-<標籤>`）會打開那一組最新的一篇。改名前的類別連結仍然有效：`ai-category-fundamentals` 打開「機器學習基礎」，`ai-category-applications` 打開「電腦視覺」。刊登的文章不會出現在首頁，首頁的卡片見上方〈Home page card〉。Gmail 自動折行的引用標頭、手機預設簽名，以及「-- 」之後的簽名檔都不影響判斷；回覆裡有其他文字就不會刊登。Actions 紀錄會寫出每封回覆的判斷，只記錄版面結構，不含內容。切換網站語言會開啟同一篇文章的另一個版本。每篇文章下方有「分享這篇文章」：在手機上開啟分享選單，在電腦上複製連結。連結指向 `ai/<日期>/<語言>/` 的分享頁，社群預覽會顯示這篇文章的標題、內文與插圖，點開後再轉到網站上的文章。

每篇文章另有中英文各一集 podcast。撰稿後，`scripts/research/podcast.py` 用 NotebookLM（專用的 Google 帳號，登入資料在 `NOTEBOOKLM_MASTER_TOKEN_JSON` secret）以該語言的文章和延伸閱讀的每個連結為來源，做一集簡短的深入對談（deep dive）；指示要以文章的概念為主，論文只當背景。兩集壓縮成 32 kbps 單聲道後附在審稿信裡，回覆「同意發佈」就連同 podcast 一起刊登，播放器在文章最上方。NotebookLM 一天只能做三集，所以只有審稿信、修訂稿和要求 podcast 的測試信會做；任一集做不出來時，審稿信照常寄出並註明這次沒有 podcast，刊登時只有文字。每集做完就刪掉它的 NotebookLM 筆記本。音檔不進 git：核准後上傳到 repository 的「podcasts」release，部署時才放進網站。網站只播放 60 天內的 podcast，較舊的文章只留文字；release 仍保留所有音檔。

審稿信的文字需要修正時，在 `scripts/research/revisions/<日期>.json` 寫下要換掉的段落：`find` 是中文段落裡的一段文字，以及英文同一段裡的一段文字；`text` 是兩種語言的新段落。推送後，排程會從寄件備份取出撰稿模型當天寄出的原稿，換掉這些段落，寄出主旨標有「修訂稿」的審稿信。每個修訂檔只寄一次，當天的文章已刊登就不再寄。同一天寄出多封審稿信時，只有回覆最新的那封才會刊登。修訂稿會依修正後的文字重新製作 podcast。有修訂檔時，每次推送都會先安裝 NotebookLM，所以文章刊登後就刪掉它的修訂檔。

可在 GitHub Actions 手動執行 `preview` 驗證選題、撰稿、配圖與郵件格式，`test` 寄一封內容完整、但主旨為「[HL-AI 測試]」且回覆不會刊登的測試信，`draft` 寄出當日稿件，`late` 補寄前一天（台北時間）沒寄出的審稿信，或 `approvals` 處理核准信。補寄的稿件以前一天為日期選題、核對與刊登，不占當天的審稿信；那天已寄出時就不再寄，也會做兩集 podcast。推送的 commit 訊息含 `[late review]` 時，同樣會補寄前一天的審稿信。推送的 commit 訊息含 `[test email]` 時，也會寄出測試信。含 `[test podcasts]` 時，測試信也會附上新做的兩集 podcast，會用掉 NotebookLM 當天三集中的兩集。每封測試信會避開之前測試信用過的論文，並依正式審稿信與測試信寫過的概念，選下一個概念；測試信不影響正式審稿信的選題。排程沿用現有的 `GMAIL_USER` 與 `GMAIL_APP_PASSWORD`。
