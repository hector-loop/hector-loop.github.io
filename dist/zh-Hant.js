"use strict";

window.fieldnotesEditions["zh-Hant"] = {
  language: "繁體中文", short: "繁中", brand: "Hector’s Loop", siteTitle: "Hector’s Loop｜個人作品集",
  description: "一份關於求學、研究、工作、志願服務與個人生活的個人作品集，用文字、照片和影片記下沿途的經歷。",
  skip: "跳至主要內容", home: "首頁", collection: "主題索引",
  navigation: "主要導覽", languageMenu: "切換語言",
  heroTitle: "繞一圈，", heroEmphasis: "再出發",
  intro: "這裡記下我的學習與工作及與社群夥伴一起參與的活動，也收著日常生活裡想留下的片刻。",
  browse: "瀏覽主題", photoTitle: "傍晚的海岸",
  photoAlt: "傍晚的海邊，一棵椰子樹襯著粉色的雲和淡藍的天空，樹後是平靜的海面，前景是一片低矮的灌木。",
  enlarge: "放大海岸照片", close: "關閉",
  collectionTitle: "主題索引", layout: "主題顯示方式", grid: "以格狀顯示", list: "以清單顯示",
  restart: "回到首頁",
  contacts: [
    { href: "mailto:hectormao1025@gmail.com", label: "寄信到 hectormao1025@gmail.com", icon: "gmail" },
    { href: "https://www.linkedin.com/in/hector-mao/", label: "Hector Mao 的 LinkedIn 個人檔案", icon: "linkedin" },
  ],
};

window.fieldnotesChapterLabels["zh-Hant"] = {
  back: "返回主題索引",
  notebook: "照片與影片", photo: "照片", enlarge: "放大照片", play: "播放影片",
  externalVideo: "在 YouTube 觀看", video: "YouTube 影片", resource: "查看相關資料",
  readMore: "閱讀更多", readLess: "收合", share: "分享這篇文章", shareRecord: "分享這則紀錄", copied: "已複製連結",
  tags: "分類與標籤", tagLists: "標籤", experienceTag: "經歷：{name}", articles: "文章目錄",
  chooseArticle: "選擇文章", allArticles: "全部 {n} 篇",
};

window.fieldnotesChapters["zh-Hant"] = {
  "education-research": {
    title: "學歷與研究", summary: "從修過的課、追問的研究問題，到後來發表的論文。",
    intro: "從課堂上讀過的科目、課堂裡浮現的問題，到後來寫成的論文，回看一路的求學與研究。",
    image: "media/education.jpg", alt: "陽光灑進大學圖書館，照亮閱覽室的長桌與書架。", caption: "閱覽室一景", coverLabel: "圖書館",
    media: [{
      id: "desk", label: "研究桌", type: "image", src: "media/research.jpg",
      alt: "一支筆擱在攤開的研究筆記本上，紙頁間寫滿註記與圖解。", caption: "研究桌上的筆記",
    }, {
      id: "film", label: "影片", type: "youtube", videoId: "v3dO7PhYas4", poster: "media/oceans-video.jpg",
      title: "從太空看海洋", caption: "外部影片｜NASA 戈達德太空飛行中心",
      notes: ["在《Our Oceans from Space》中，NASA 戈達德太空飛行中心帶我們從太空俯瞰海洋，看看科學家如何運用衛星觀測海洋。"],
      source: "https://science.nasa.gov/svs/our-oceans-from-space-101/", sourceLabel: "NASA 影片介紹",
    }],
    showIntro: false, // 暫時隱藏
    showMedia: false, // 暫時隱藏
    showEssay: false, // 暫時隱藏
    essayTitle: "從課綱到論文",
    essay: [
      "課程名稱讓人知道這門課讀了些什麼。至於哪些想法真正留了下來，線索有時在書頁邊的一句註記，有時在期末專題反覆追問的那個問題裡。有時，那個問題後來就成了一篇論文想回答的事。",
      "初讀這裡的論文，可以先找出作者想回答的問題，再挑一張圖、一段文字，或一項改變作者看法的觀察，順著證據讀下去。想再深入一些，可以循著引用資料回到論文原文。"
    ],
    // "tabs"：每組資料以分頁呈現。分頁名稱取自 tab，沒有時依序用 institution、organization、title。
    layout: "tabs",
    // 新的放最前面。學位與學程中，學位排在其他學程之前，讓預設打開的第一個分頁是最近的學位。
    groups: [{
      title: "學位與學程", empty: "就讀學校與學位資料待補。",
      fields: { institution: "學校", degree: "學位", subject: "主修領域", period: "修業期間", location: "地點", project: "學位論文或畢業專題" },
      records: [{
        title: "物理學碩士",
        institution: "國立臺灣大學",
        period: "2009 年 8 月 – 2012 年 2 月",
        location: "臺北",
        points: ["專攻計算物理與模擬。", "共同發表 5 篇論文（以本名 Shan-Ping Mao 發表），累計被引用超過 2,000 次。"],
      }, {
        title: "機械工程學士",
        institution: "國立成功大學",
        period: "2004 年 8 月 – 2009 年 7 月",
        location: "臺南",
      }, {
        id: "uiuc", // 個人生活的「赴美進修英文」連到這裡：#chapter/education-research/uiuc
        tab: "伊利諾大學香檳分校",
        title: "密集英語課程",
        institution: "伊利諾大學香檳分校",
        period: "2017 年 10 月 – 2018 年 9 月",
        location: "美國伊利諾州香檳",
        points: ["在進階程度的班級進修學術英語，包括閱讀、研究論文寫作、聽說和正式簡報。"],
      }],
    }, {
      title: "精選著作", empty: "論文書目與原文連結待補。",
      fields: { authors: "作者", venue: "期刊或研討會", year: "發表年份", publicationType: "發表類型", doi: "DOI" },
      records: [{
        id: "q-chem-5", // 與 AI 的探索的 Q-Chem 標籤連到這裡：#chapter/education-research/q-chem-5
        tab: "Q-Chem 5・2021",
        title: "Software for the frontiers of quantum chemistry: An overview of developments in the Q-Chem 5 package",
        year: "2021",
        summary: "介紹量子化學軟體 Q-Chem 第 5 版新增的計算方法。我以軟體貢獻者的身分列名共同作者。",
        authors: "E. Epifanovsky、A. T. B. Gilbert、X. Feng 等 220 位作者（含 S.-P. Mao）",
        venue: "The Journal of Chemical Physics 155, 084801",
        publicationType: "期刊論文",
        doi: "10.1063/5.0055522",
      }, {
        tab: "Q-Chem 4・2015",
        title: "Advances in molecular quantum chemistry contained in the Q-Chem 4 program package",
        year: "2015",
        summary: "介紹 Q-Chem 第 4 版收錄的計算方法。我以軟體貢獻者的身分列名共同作者。",
        authors: "Y. Shao、Z. Gan、E. Epifanovsky 等 157 位作者（含 S.-P. Mao）",
        venue: "Molecular Physics 113, 184–215",
        publicationType: "期刊論文",
        doi: "10.1080/00268976.2014.952696",
      }, {
        tab: "ωB97X-D3・2013",
        title: "Long-range corrected hybrid density functionals with improved dispersion corrections",
        year: "2013",
        summary: "提出改良色散修正的長程修正混成密度泛函，包括 ωB97X-D3。",
        authors: "Y.-S. Lin、G.-D. Li、S.-P. Mao、J.-D. Chai",
        venue: "Journal of Chemical Theory and Computation 9, 263–272",
        publicationType: "期刊論文",
        doi: "10.1021/ct300715s",
      }, {
        tab: "PBE0-2・2012",
        title: "Seeking for reliable double-hybrid density functionals without fitting parameters: The PBE0-2 functional",
        year: "2012",
        summary: "提出 PBE0-2：一種不需擬合參數的雙混成密度泛函。",
        authors: "J.-D. Chai、S.-P. Mao",
        venue: "Chemical Physics Letters 538, 121–125",
        publicationType: "期刊論文",
        doi: "10.1016/j.cplett.2012.04.045",
      }],
    }],
  },
  work: {
    title: "工作經歷", summary: "透過專案裡的選擇與分工，認識每個職務的實際工作。",
    intro: "從團隊遇到的問題，到推動專案前進的幾個決定，這些細節讓一份工作的面貌更清楚。",
    image: "media/work.jpg", alt: "窗外的自然光照進工作室，灑在書桌和座椅上。", caption: "工作室一角",
    showIntro: false, // 暫時隱藏
    showMedia: false, // 照片只當首頁卡片封面
    showEssay: false, // 暫時隱藏
    essayTitle: "職稱背後的工作",
    essay: [
      "職稱交代了一個人在專案中的位置。一份需求說明、一張初稿，或是資源有限時做的取捨，則能讓人看見工作實際如何進行。",
      "寫下專案的來龍去脈時，也值得交代哪些部分由我負責，哪些成果來自團隊合作，讓每個人的付出都有跡可循。"
    ],
    recordsTitle: "職務與專案", empty: "任職單位、職務與專案資料待補。",
    // "timeline"：經歷排在中央時間軸上，卡片左右交錯。圓點旁的年份取自 year，
    // 沒有 year 時取 period 裡第一個四位數字。
    layout: "timeline",
    fields: { role: "職務", organization: "任職單位", period: "任職期間", location: "地點", team: "團隊", contribution: "負責項目", outcome: "成果", languages: "程式語言" },
    // 新的放最前面。
    // 與 AI 的探索的經歷標籤連到誠品、SimplyLive、工研院、Nogle 與鈊象電子：#chapter/work/<id>。
    records: [{
      id: "eslite",
      title: "資深 AI 工程師",
      organization: "誠品",
      period: "2023 年 11 月 – 至今",
      location: "臺北",
      points: [
        "運用大型視覺語言模型辨識顧客屬性（年齡、性別、穿搭風格），讓優惠券兌換率提升 10%，並以 A/B 測試驗證成效。",
        "整合店內地端追蹤與雲端行人重識別（Re-ID）模型，精準分析顧客的停留時間與感興趣的區域，建立完整的興趣輪廓。",
      ],
      languages: "Python",
    }, {
      id: "simplylive",
      title: "資深 AI 工程師",
      organization: "SimplyLive",
      period: "2019 年 8 月 – 2023 年 11 月",
      location: "臺北",
      points: [
        "主導開發 SimplyLive 第一款 AI 產品 e-Slomo，即時產生流暢的慢動作影片。產品可部署在 Windows、Linux 與 AWS 上，支援轉播產業的即時與離線使用。",
        "打造冰球越位判定輔助系統，以最新的電腦視覺演算法為基礎，再用 Amazon 標註人力標記的資料微調模型，準確率達 90%。",
      ],
      languages: "Python、C++",
      links: [{ href: "https://www.sportsvideo.org/2020/09/25/simplylive-releases-ai-powered-e-slomo-slow-motion-solution/", label: "閱讀 e-Slomo 發表報導（英文）" }],
    }, {
      id: "itri",
      title: "深度學習工程師",
      organization: "工業技術研究院（工研院）",
      period: "2018 年 12 月 – 2019 年 8 月",
      location: "新竹",
      points: [
        "在 OCR 流程中加入自動校正模型，讓路邊停車系統的車牌辨識準確率提升 20%。",
        "與硬體團隊合作，在回收廠架設設備、蒐集 PET 瓶偵測資料；主導資料標註並訓練 YOLOv3 模型，提升作業效率、降低人力成本。",
      ],
      languages: "Python",
      links: [
        { href: "https://www.youtube.com/watch?v=tkdjEgEBgIk", label: "觀看影片：車牌辨識" },
        { href: "https://www.youtube.com/watch?v=wOLxO2dbjRQ", label: "觀看影片：塑膠回收自動化" },
      ],
    }, {
      id: "nogle", // 個人生活的「數學讀書會」連到這裡：#chapter/work/nogle
      title: "軟體工程師",
      organization: "Nogle",
      period: "2015 年 11 月 – 2017 年 10 月",
      location: "臺北",
      points: ["針對 3D 重建的服裝與配件，最佳化網格對應與物體動態演算法，讓虛擬試衣間更逼真。"],
      languages: "C++",
      links: [{ href: "https://style.me/", label: "前往 Style.me" }],
    }, {
      id: "igs", // 個人生活的 IGS「熱舞社」連到這裡：#chapter/work/igs
      title: "遊戲開發工程師",
      organization: "鈊象電子（IGS）",
      period: "2012 年 3 月 – 2015 年 11 月",
      location: "臺北",
      points: ["以 Unity3D 開發客製化物理模擬演算法，應用在手機與大型機台的運動及賽車遊戲。"],
      languages: "C++、C#",
    }],
  },
  volunteering: {
    title: "志願服務", summary: "記下社區關心的事，以及夥伴們一起投入的行動。",
    intro: "一段服務經驗，往往始於在地居民提出的需求，以及願意聚在一起回應這個需求的人。",
    image: "media/volunteering.jpg", alt: "一雙戴著手套的手，在園圃裡捧著一株幼苗。", caption: "園圃裡的一雙手",
    showMedia: false,
    showIntro: false, // 暫時隱藏
    showEssay: false, // 暫時隱藏
    essayTitle: "先聽社區怎麼說",
    essay: [
      "寫下一次服務經驗，可以先聽聽社區最關心什麼。是誰最早注意到這個需求？居民希望得到什麼樣的協助？",
      "了解這些背景，就能看見每件小事在整體行動中的作用。回顧時，也值得記下參與者從中學到什麼，以及社區決定繼續做哪些事。"
    ],
    recordsTitle: "服務參與", empty: "志願服務經歷與社區合作紀錄待補。",
    layout: "gallery", // 方形照片格，點開才是完整內容
    shareRecords: true, // 有 id 的每一筆都有分享頁（scripts/share-pages.mjs）
    fields: { initiative: "服務計畫", organization: "社區合作夥伴", role: "擔任角色", period: "服務期間", contribution: "服務內容", reflection: "心得與反思" },
    // 新的放最前面。要新增一筆就複製一筆修改；用不到的欄位可以省略。
    // 每一筆的格式都一樣：id、時間、標題、單位、說明、服務計畫與角色，接著影片或照片，最後一個連結。
    // id 兩種語言要相同，是這一筆的網址與分享頁；新增或修改後執行 node scripts/share-pages.mjs。
    records: [{
      id: "icrt-radio",
      title: "媽！我上廣播了！",
      organization: "罕見疾病基金會",
      period: "2026 年 12 月 2 日",
      summary: "帶著老婆一起為「罕見疾病基金會」來上 ICRT，一個從小哀嚎學習英文的電台，今天竟然來個處女秀🤣，實在太榮幸啦！",
      blocks: [{
        type: "image", src: "media/icrt-photo.jpg",
        alt: "ICRT 錄音室裡，紅色的 ON AIR 燈號和橘色的 ICRT FM 看板下，一位戴耳機、穿卡其色外套的來賓對著麥克風說話。右邊戴耳機、穿灰色連帽外套的主持人坐在橘色麥克風前，旁邊的螢幕顯示著聲波；畫面左邊有人雙手交握抵著下巴，笑著聆聽。",
        caption: "在 ICRT 錄音室",
      }, {
        type: "audio", src: "media/icrt-radio.m4a",
        caption: "收聽 ICRT 節目錄音",
      }],
    }, {
      id: "night-market-exhibition",
      title: "相揪迺夜市：2026 罕見疾病文創成果展",
      organization: "罕見疾病基金會",
      period: "2026 年 10 月 17 日",
      summary: "罕見疾病基金會 2026 年的文創成果展，展出病友用畫筆畫下、心中嚮往的熱鬧夜市。10 月 15 日至 11 月 26 日在中正紀念堂展出。",
      initiative: "罕見翻譯社",
      role: "開幕式英文導覽",
      blocks: [{
        type: "image", src: "media/night-market-exhibition.jpg",
        alt: "我拿著麥克風，站在兩幅色彩繽紛的夜市畫作之間，向觀眾講解。左邊那幅畫著月光下擠滿人潮的街道，紅色布條寫著「打狗夜市」。",
        caption: "開幕當天用英文導覽",
      }],
      links: [{ href: "https://www.tfrd.org.tw/tfrd/news/content/id/3804", label: "到罕病基金會網站看展覽公告" }],
    }, {
      id: "welfare-center-video",
      title: "罕見家園英文簡介",
      organization: "罕見疾病基金會",
      period: "2025 年 12 月",
      summary: "罕見疾病基金會的英文導覽影片，介紹罕見家園的設備設施，以及各區的設計理念。",
      initiative: "罕見翻譯社",
      role: "出鏡講解",
      blocks: [{
        type: "youtube", videoId: "eRb6HS6_7lc", start: 428, poster: "media/volunteering-video.jpg",
        title: "罕見家園 TFRD Welfare Center 英文簡介", caption: "長版｜影片從 7:08 開始播放",
        showCaption: false, // 改由影片下方的連結前往 YouTube
      }],
      links: [{ href: "https://www.youtube.com/watch?v=eRb6HS6_7lc&t=428s", label: "到 YouTube 觀看（我的段落從 7:08 開始）" }],
    }, {
      id: "nana-dreamland",
      title: "《螢火蟲故事島 I》第 2 冊：Nana’s Dreamland 英文版",
      organization: "罕見疾病基金會",
      period: "2024 年 10 月",
      summary: "罕見疾病基金會《螢火蟲故事島》系列的英文版繪本與有聲書，用故事帶孩子認識罕見疾病。",
      initiative: "罕見翻譯社",
      role: "英文版錄音",
      blocks: [{
        type: "image", src: "media/nana-dreamland.jpg",
        alt: "綠幕攝影棚裡，我戴著深藍色棒球帽坐在木桌後，轉頭看向左邊，面前架著麥克風懸臂。左邊一位長髮女生彎著腰，前方一位戴耳機的人背對鏡頭，右邊抱著玩偶的人臉上蓋著 😊 表情符號。",
        caption: "在錄音室錄製英文版",
      }, {
        type: "audio", src: "media/nana-dreamland.m4a",
        caption: "收聽英文版有聲書",
      }],
      links: [{ href: "https://www.tfrd2.org.tw/tfrd_eng/index.php/tfrd3/content/id/25", label: "到罕病基金會網站看書籍介紹（英文）" }],
    }],
  },
  "personal-life": {
    title: "個人生活", summary: "日常的片刻、路過的風景，還有那些想記住的小事。",
    intro: "從山腳下的草地，到傍晚的海邊，這裡收著課業與工作之外的生活筆記。",
    image: "media/evening-mountains.jpg", alt: "藍天白雲下，青山腳邊有一棟帶戶外座位的平房和幾棵椰子樹，前方是一片剛割過的草地。",
    caption: "望山", coverLabel: "山",
    showIntro: false, // 簡介改放在封面照片下方
    showMedia: false, // 暫時隱藏
    showMediaLabel: false, // 暫時隱藏
    coverNotes: ["從山腳下的草地，到傍晚的海邊，這裡收著課業與工作之外的生活筆記。"],
    media: [{
      id: "coast", label: "海", type: "image", src: "media/evening-sea.jpg",
      alt: "傍晚的海邊，一棵椰子樹襯著粉色的雲和淡藍的天空，樹後是平靜的海面，前景是一片低矮的灌木。",
      caption: "望海",
      notes: ["十分鐘後，轉身面向海。"],
    }],
    showEssay: false, // 暫時隱藏
    essayTitle: "把片刻留下來",
    essay: ["照片能留住落在桌面上的光，或遠處山稜的輪廓。在旁邊寫幾句，就能把畫面外的事也留下來，像是當時聽到的聲音、閃過的念頭，或第一眼吸引自己停下來看的細節。"],
    recordsTitle: "日常手記", empty: "個人故事與生活照片待補。",
    layout: "gallery", // 方形照片格，點開才是完整內容
    fields: { place: "地點", subject: "主題", reflection: "隨筆" },
    // 新的放最前面。
    records: [{
      title: "確診多發性硬化症",
      organization: "臺北榮民總醫院",
      period: "2021 年 12 月 30 日",
      summary: "萬分之一的 MS 確診，生活被迫轉了個彎。但也因此加入了「罕見疾病基金會」，一起參與了許多志願服務，看見了世界另一個美好的一面。",
      summaryLinks: [{ text: "志願服務", href: "#chapter/volunteering" }],
      blocks: [{
        type: "image", src: "media/brain-mri.jpg",
        alt: "2021 年 12 月 30 日我的腦部 MRI 橫切面影像。中間左右兩側各有一個小亮點，用青色圓圈標出 A、B。下方註記寫著「AI 參考圈選　畫面左為病人右側」。",
      }],
    }, {
      title: "赴美進修英文",
      organization: "伊利諾大學香檳分校",
      organizationLink: { href: "#chapter/education-research/uiuc", label: "到學歷與研究看密集英語課程" },
      period: "2017 年 10 月 – 2018 年 9 月",
      summary: "利用 between jobs 期間至美國加強英文，並享受不同國家之間的文化交流。",
      blocks: [{
        type: "image", src: "media/brooklyn-bridge.jpg",
        alt: "晴朗的日子裡，我們四個人在布魯克林大橋下的河濱步道上跳起來、擺動作，欄杆上掛著許多鎖頭，後方是東河。左邊數來第二位、戴棕色毛帽、穿黑色連帽外套、笑得很開心的是我，其他三人臉上都蓋著 🤩 表情符號。",
      }],
    }, {
      title: "數學讀書會",
      organization: "Nogle",
      organizationLink: { href: "#chapter/work/nogle", label: "到工作經歷看在 Nogle 的工作" },
      period: "2015 年 11 月 – 2017 年 10 月",
      summary: "在 Nogle 任職期間，和同事一起籌組數學讀書會，促進同事之間的技術交流，也彼此分享學習心得。",
      blocks: [{
        type: "image", src: "media/math-study-group.jpg",
        alt: "小會議室的白板上寫滿張量分析的算式，右側列著 Tensor Def.、Tensor Product、Basis、Contraction、Tensor Field 等主題。白板前有五個人：右邊數來第二位是我，穿著深藍色針織連帽衫，手上拿著正在播放課程影片的平板；其他四人臉上都蓋著 🥸 表情符號，左邊數來第二位比了個讚。",
      }],
    }, {
      title: "熱舞社",
      organization: "Nogle",
      organizationLink: { href: "#chapter/work/nogle", label: "到工作經歷看在 Nogle 的工作" },
      period: "2015 年 11 月 – 2017 年 10 月",
      summary: "在 Nogle 期間也成立了熱舞社，聯絡不同部門同事之間的感情，並讓大家在久坐一天後動動筋骨、紓解壓力。",
      blocks: [{
        type: "image", src: "media/pop-dance-club.jpg", position: "70% 50%", // 方形格裁切時保留我
        alt: "社課影片的一個畫面：一群人在鋪著藍色地毯的房間裡跳舞，牆邊堆著紙箱和雜物。前方穿黑色 T 恤、卡其褲的是我，其他人臉上都蓋著 😄 表情符號。",
      }],
    }, {
      title: "熱舞社",
      organization: "鈊象電子（IGS）",
      organizationLink: { href: "#chapter/work/igs", label: "到工作經歷看在鈊象電子（IGS）的工作" },
      period: "2012 年 3 月 – 2015 年 11 月",
      summary: "在 IGS 期間同樣成立了熱舞社，並舉辦過兩次成果發表會，讓平時少有交集的各個單位，有了難得的互動機會。",
      blocks: [{
        type: "image", src: "media/igs-pop-dance-club.jpg", position: "75% 50%", // 方形格裁切時保留我
        alt: "室內籃球場上，一群人穿著印有 POP DANCE 的白色 T 恤、腰間綁著格子襯衫，在籃球架下一起跳舞。右邊數來第二位、穿紅白球鞋的是我，其他人臉上都蓋著 😎 表情符號。",
      }],
    }],
  },
};
