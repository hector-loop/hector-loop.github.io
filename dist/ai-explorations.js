"use strict";

window.fieldnotesAIArticles = {
  "zh-Hant": [
    {
      "id": "ai-2027-01-02",
      "period": "2027-01-02",
      "title": "從亂碼畫出畫面：AI 如何畫圖？",
      "category": "computer-vision",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2027-01-02-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2027-01-02.png",
          "alt": "五格像素畫從一片彩色純雜訊開始，一步步去掉雜訊，最後變成有房子和山的風景；DDPM 共 T = 1000 步。下方：512 × 512 × 3 的圖片有 786,432 個數值，經自編碼器壓成 Stable Diffusion v1 的 64 × 64 × 4 潛在表示，只有 16,384 個數值，少了 48 倍。",
          "caption": "圖片從雜訊中一步步浮現；潛在擴散要處理的數值少了 48 倍。"
        },
        {
          "type": "text",
          "text": "你會相信嗎？一張圖，原來是從純亂碼一步步「去雜訊」長出來的。就像把一團亂麻，一點一點理順，最後變成一幅畫。"
        },
        {
          "type": "text",
          "text": "擴散模型學會的，是怎麼從雜訊一步步變回圖片。它先學會把圖片一點點加雜訊，變成純亂碼；然後反過來，學著預測每一步加了什麼雜訊，並把它去掉。這過程像倒著走，每一步都更接近真實影象。"
        },
        {
          "type": "text",
          "text": "Stable Diffusion v1 的自編碼器把圖片從 512×512×3 壓縮到 64×64×4，原本有 786,432 個數值，壓縮後只剩 16,384 個數值，少了 48 倍。這就像把一整本書壓成一張紙，再在紙上畫圖，既快又省空間。當圖片細節變少時，生成速度會加快，但要特別注意，細節可能不夠精確。"
        }
      ],
      "links": [
        {
          "label": "Ho 等人｜Denoising Diffusion Probabilistic Models（NeurIPS 2020）",
          "href": "https://arxiv.org/abs/2006.11239"
        },
        {
          "label": "經典電腦視覺論文｜High-Resolution Image Synthesis with Latent Diffusion Models（Rombach 等人，CVPR 2022）",
          "href": "https://arxiv.org/abs/2112.10752"
        },
        {
          "label": "Hugging Face Daily Papers｜研究社群討論頁",
          "href": "https://huggingface.co/papers/2112.10752"
        }
      ],
      "share": "ai/2027-01-02/zh-Hant/"
    },
    {
      "id": "ai-2027-01-01",
      "period": "2027-01-01",
      "title": "牛頓法：怎麼用切線一秒逼近答案？",
      "category": "scientific-computing",
      "tags": [
        "training"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2027-01-01-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2027-01-01.png",
          "alt": "f(x) = x² − 2 的曲線：從 x = 1 畫切線，交 x 軸於 1.5；再從 1.5 畫切線，交於約 1.4167，很快靠近 √2。右邊列出每一步：1、1.5、1.416667、1.4142157、1.41421356237，正確的位數以藍色標出，依序是 1、3、6、12 位，大約每步翻倍；二分法要約 40 步才有同樣的精度。",
          "caption": "從 x = 1 出發，牛頓法 4 步就算出 √2 的前 12 位。"
        },
        {
          "type": "text",
          "text": "你有沒試過用一把尺，畫一條線，再沿著線走到數字的根？牛頓法就是這樣——用切線，一秒跳到答案附近，誤差每步翻倍，像慢動作重播的火箭升空。"
        },
        {
          "type": "text",
          "text": "牛頓法不靠猜，而是用當前點畫出函式的切線，再找這條線與x軸的交點，當下一個點。這就像在山頭看坡度，立刻往坡下走，一步就接近谷底。因為切線貼得極近，所以每次逼近都比前一次快很多，收斂速度幾乎是翻倍的。"
        },
        {
          "type": "text",
          "text": "從 x = 1 開始，得到 1.5、1.416667、1.4142157、1.41421356237，而 √2 = 1.41421356237…。誤差從 0.086 到 0.0000000000016，正確位數從 1 位到 12 位，每步幾乎翻倍。當誤差要小到 10 的 −12 次方以下時，必須注意起點是否太遠或導數接近零，否則可能無限迴圈。"
        }
      ],
      "links": [
        {
          "label": "Wikipedia｜Newton's method（牛頓法）",
          "href": "https://en.wikipedia.org/wiki/Newton%27s_method"
        },
        {
          "label": "最新研究｜A semismooth Newton method with spectral correction for sparse nonlinear semidefinite programming（arXiv 預印本，2026-12-30）",
          "href": "https://arxiv.org/abs/2612.48822"
        }
      ],
      "share": "ai/2027-01-01/zh-Hant/"
    },
    {
      "id": "ai-2026-12-31",
      "period": "2026-12-31",
      "title": "溫度調到幾，才不會亂說話？",
      "category": "language-multimodal",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-31-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-31.png",
          "alt": "三個候選詞 A、B、C 的 logits 是 2、1、0，三組長條圖比較不同溫度下的機率：T = 0.5 時是 0.87、0.12、0.02，最尖銳；T = 1 時是 0.67、0.24、0.09；T = 2 時是 0.51、0.31、0.19，最平坦。公式寫著每個 logit 先除以 T，再做 softmax。",
          "caption": "同樣的 logits 2、1、0：溫度越低越集中在最高分的詞，越高越平均。"
        },
        {
          "type": "text",
          "text": "你寫完一句話，AI 突然蹦出一句荒謬的句子——是模型太蠢，還是設定太亂？當 AI 面對一堆可能的詞，它怎麼決定該選哪個？"
        },
        {
          "type": "text",
          "text": "語言模型會為每個詞計算一個分數，再轉成機率。溫度就像調節這些機率的「平滑度」：調低，選詞更穩；調高，更隨意。它不改變模型知道什麼，隻影響輸出的隨機程度。"
        },
        {
          "type": "text",
          "text": "假設三個詞的分數是 2、1、0。當溫度 T=1，機率是 67%、24%、9%；當 T=0.5，機率變成 87%、12%、2%——選高分詞更確定。若 T=2，機率則是 51%、31%、19%——選詞更分散。當溫度太低，像在寫程式碼，必須穩定；太高，像在創作，但容易跑偏。"
        }
      ],
      "links": [
        {
          "label": "Hugging Face 部落格｜How to generate text：語言生成的解碼方法",
          "href": "https://huggingface.co/blog/how-to-generate"
        },
        {
          "label": "最新研究｜One Free Knob: Sampling Temperature as an Untested Axis in Speech Deepfake Detection（arXiv 預印本，2026-12-21）",
          "href": "https://arxiv.org/abs/2612.35993"
        }
      ],
      "share": "ai/2026-12-31/zh-Hant/"
    },
    {
      "id": "ai-2026-12-30",
      "period": "2026-12-30",
      "title": "為什麼前五名的結果，比最後十名更重要？",
      "category": "computer-vision",
      "tags": [
        "metrics"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-30-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-30.png",
          "alt": "前 5 名結果依序是對、錯、對、錯、對，每找到一個正例時的 precision 分別是 1/1、2/3、3/5；三者平均 (1 + 0.667 + 0.6) ÷ 3，得到 AP ≈ 0.756。mAP 則是對多個類別或查詢的 AP 再取平均。",
          "caption": "AP 把排序中每找到一個正例時的 precision 取平均。"
        },
        {
          "type": "text",
          "text": "你會不會在搜尋時，看到前幾名都是錯的，卻還繼續往下翻？在物件偵測或商品推薦裡，前幾名的結果決定一切——這就是為什麼「前幾名」的正確率，比「總體正確率」更關鍵。"
        },
        {
          "type": "text",
          "text": "AP（平均精確率）是把一個系統輸出的結果，從最可信到最不可信排序後，計算出每一個正確結果出現時的精確率，再平均。它不靠設定門檻，而是看整條結果曲線。mAP則是把多個類別或多個查詢的AP平均，讓我們能比較不同系統的整體表現。"
        },
        {
          "type": "text",
          "text": "假設三種垃圾類別，每類有3個正例。系統前5名是：對、錯、對、錯、對。三個正確出現時的精確率分別是1/1、2/3、3/5。平均後得(1 + 0.667 + 0.6) ÷ 3 ≈ 0.756。當系統要決選時，若前幾名錯誤，這數值會明顯偏低，必須特別注意。"
        }
      ],
      "links": [
        {
          "label": "COCO 資料集｜物件偵測評估指標說明",
          "href": "https://cocodataset.org/#detection-eval"
        },
        {
          "label": "經典電腦視覺論文｜The PASCAL Visual Object Classes (VOC) Challenge（Everingham 等人，IJCV 2010）",
          "href": "https://doi.org/10.1007/s11263-009-0275-4"
        }
      ],
      "share": "ai/2026-12-30/zh-Hant/"
    },
    {
      "id": "ai-2026-12-29",
      "period": "2026-12-29",
      "title": "學習率太猛，會飛走嗎？",
      "category": "ml-foundations",
      "tags": [
        "training"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-29-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-29.png",
          "alt": "兩個 f(x) = x² 的山谷。學習率 0.1 時，小球沿坡往下走，x 從 10 → 8 → 6.4 → 5.12（每步 ×0.8），靠近最低點 0；學習率 1.1 時，小球在谷間來回跳，x 從 10 → −12 → 14.4（每步 ×(−1.2)），越跳越遠而發散。下方註記學習率 0.001 時每步只縮小 0.2%，要很多步才收斂。",
          "caption": "在 f(x) = x² 上，學習率 0.1 穩穩走向最低點，1.1 卻越跳越遠。"
        },
        {
          "type": "text",
          "text": "當模型像在走鋼索，學習率就是步伐大小。太大，會一跳跳離目標；太小，要走幾萬步才到頭。你會不會也見過模型突然失控，損失值爆掉？"
        },
        {
          "type": "text",
          "text": "梯度下降就像在山路上找最低點，每一步都看坡度——梯度指出上升最快方向，所以反方向走就能往下。學習率決定步長：太大會跳過谷底，太小則進步緩慢。模型靠這條路一步步逼近正確答案。"
        },
        {
          "type": "text",
          "text": "以 f(x)=x² 為例，從 x=10 開始，若學習率是 1.1，第一步會變成 −12（10×(−1.2)），第二步跳到 14.4，越走越遠。當學習率降到 0.001，每步只縮小 0.2%，需上萬步才接近零點。這種情況在訓練初期最危險。"
        }
      ],
      "links": [
        {
          "label": "Google 機器學習速成課程｜梯度下降",
          "href": "https://developers.google.com/machine-learning/crash-course/linear-regression/gradient-descent"
        },
        {
          "label": "最新研究｜Optimal Last-Iterate Rates for Strongly Convex Stochastic Gradient Descent（arXiv 預印本，2026-12-24）",
          "href": "https://arxiv.org/abs/2612.41420"
        }
      ],
      "share": "ai/2026-12-29/zh-Hant/"
    },
    {
      "id": "ai-2026-12-28",
      "period": "2026-12-28",
      "title": "遊戲裡的布料為什麼會「黏」？",
      "category": "scientific-computing",
      "tags": [
        "igs",
        "nogle"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-28-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-28.png",
          "alt": "左邊是由質量 m 與很硬的彈簧 k 組成的布料，旁邊寫著顯式方法能穩定使用的 Δt 約與 √(m/k) 成正比，彈簧越硬 Δt 越小。右邊用同樣的 Δt 模擬同一個彈簧：顯式歐拉法（用目前的受力）振幅越來越大而爆開，半隱式歐拉法（先更新 v，再更新 x）穩定擺動，隱式歐拉法（用下一步的受力）穩定但因數值阻尼逐漸停下。",
          "caption": "同樣的 Δt 下，顯式歐拉法爆開，半隱式歐拉法穩定擺動，隱式歐拉法穩定但有數值阻尼。"
        },
        {
          "type": "text",
          "text": "一塊布在風裡晃動，明明該飄得輕盈，卻突然像被膠水黏住——這是物理模擬的陷阱。為什麼布料會這樣？關鍵在於，它怎麼一步步算出下一秒的動作。"
        },
        {
          "type": "text",
          "text": "物理模擬就像走路，每一步都靠計算當前的力與速度。顯式積分直接用現在的力算下一步，簡單但容易失控，尤其當布料很硬時。隱式積分則用未來的力來調整，雖然計算更複雜，卻能穩穩撐住大步長，讓布料不會突然爆炸或飛走。"
        },
        {
          "type": "text",
          "text": "遊戲每秒60幀，一幀16.7毫秒。若布料彈簧常數調高100倍，顯式方法需把一幀切成10小步，計算量變成10倍。而隱式方法仍可一幀算一步，但每步要解一個方程組，速度慢卻穩定。當布料變硬，這種差異就特別明顯，遊戲必須在真實感與執行速度間找平衡。"
        }
      ],
      "links": [
        {
          "label": "Baraff 與 Witkin｜Large Steps in Cloth Simulation（SIGGRAPH 1998）",
          "href": "https://www.cs.cmu.edu/~baraff/papers/sig98.pdf"
        },
        {
          "label": "最新研究｜Physics-based Simulation and Patient-specific Modeling for Assessment of Candidacy and Device Selection in Transcatheter Closure of Sinus Venosus Defects（arXiv 預印本，2026-12-23）",
          "href": "https://arxiv.org/abs/2612.39731"
        }
      ],
      "share": "ai/2026-12-28/zh-Hant/"
    },
    {
      "id": "ai-2026-12-27",
      "period": "2026-12-27",
      "title": "翻譯得像人嗎？BLEU 分數怎麼看",
      "category": "language-multimodal",
      "tags": [
        "metrics"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-27-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-27.png",
          "alt": "上方是參考譯文「The cat is on the mat.」，下方是由 7 個 the 組成的機器譯文；只有 2 個 the 連到參考譯文裡的 2 個 the，其餘 5 個被劃掉、截斷不計分。單詞精確率是 2 ÷ 7，而不是 7 ÷ 7。",
          "caption": "BLEU 的截斷：7 個 the 只算 2 個對。"
        },
        {
          "type": "text",
          "text": "如果機器翻譯出的句子，像個機器人重複說『the the the』，會不會被當成好翻譯？BLEU 分數正試圖回答這個問題。"
        },
        {
          "type": "text",
          "text": "BLEU 分數是用來比對機器翻譯和人工譯文之間，有多少連續的片語重疊。它看的是 1 到 4 個連續詞的重複程度，但不會讓機器只靠重複單詞來騙分。每個詞最多隻算它在參考譯文中出現的次數，避免機器只輸出一樣的詞。"
        },
        {
          "type": "text",
          "text": "參考譯文有 2 個 'the'，機器輸出 7 個，實際重疊只有 2 個，精確率是 2÷7。BLEU 會以此計算，最終分數會比 2÷7 低。這種情況在翻譯長句或語境複雜時特別要注意。"
        }
      ],
      "links": [
        {
          "label": "Papineni 等人｜BLEU: a Method for Automatic Evaluation of Machine Translation（ACL 2002）",
          "href": "https://aclanthology.org/P02-1040/"
        },
        {
          "label": "最新研究｜Soft Metrics: Continuous Relaxations of ChrF, BLEU, and ROUGE（arXiv 預印本，2026-12-21）",
          "href": "https://arxiv.org/abs/2612.34587"
        }
      ],
      "share": "ai/2026-12-27/zh-Hant/"
    },
    {
      "id": "ai-2026-12-26",
      "period": "2026-12-26",
      "title": "病灶怎麼被「數」出來？",
      "category": "computer-vision",
      "tags": [
        "metrics"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-26-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-26.png",
          "alt": "示意的 MRI 切面上有幾個亮點，其中一個病灶放大成體素格：正確病灶 100 個體素、模型標出 80 個、兩者重疊 60 個。Dice = 2 × 60 ÷ (80 + 100) ≈ 0.667，IoU = 60 ÷ (80 + 100 − 60) = 0.5。",
          "caption": "逐個體素比對一個病灶，分別算出 Dice 與 IoU。"
        },
        {
          "type": "text",
          "text": "MRI 上一個亮點，可能就是多發性硬化症的病灶。它只有幾十個體素，卻要被準確找出。怎麼知道模型真的看對了？"
        },
        {
          "type": "text",
          "text": "影像分割是把每個畫素判斷為病灶或正常組織，不像物件偵測只畫個方框。Dice 係數用兩個區域的重疊程度來評估：模型標出的區域和正確答案。重疊越多，分數越高，完全吻合時是 1，完全錯時是 0。"
        },
        {
          "type": "text",
          "text": "模型標出 80 個體素，正確病灶有 100 個，重疊 60 個。Dice 係數是 2×60÷(80+100)=0.667。這表示模型抓對了約三分之二的病灶。當病灶只有幾十個體素時，差幾個體素就會大幅影響結果，所以小目標時尤其要小心。"
        }
      ],
      "links": [
        {
          "label": "Wikipedia｜Dice-Sørensen coefficient（Dice 係數）",
          "href": "https://en.wikipedia.org/wiki/Dice-S%C3%B8rensen_coefficient"
        },
        {
          "label": "最新研究｜Shape-and-Boundary-Aware Mamba with Multi-Phase Dynamic Scanning for Diffuse Chorioretinal Atrophy Lesion Segmentation（arXiv 預印本，2026-12-24）",
          "href": "https://arxiv.org/abs/2612.40491"
        }
      ],
      "share": "ai/2026-12-26/zh-Hant/"
    },
    {
      "id": "ai-2026-12-25",
      "period": "2026-12-25",
      "title": "怎麼用一條線，說清楚所有資料？",
      "category": "ml-foundations",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-25-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-25.png",
          "alt": "兩個特徵的散布圖：藍色長箭頭是第一主成分（特徵值 4），沿著資料延伸；紅色短箭頭是第二主成分（特徵值 1），每個點都投影到第一主成分上。右側寫著 4 ÷ (4 + 1) = 80%，只靠第一主成分就保留 80% 的變異，下方是 4 比 1 的長條，以及沿第一主成分從 2 維降成 1 維的點。",
          "caption": "特徵值是 4 與 1 時，只留第一主成分就保有 80% 的變異。"
        },
        {
          "type": "text",
          "text": "一堆點亂亂地散在圖上，怎麼只用一條線，就說出它們的樣子？這條線，就是主成分分析的關鍵。"
        },
        {
          "type": "text",
          "text": "PCA 找出資料變動最明顯的方向，把所有點投影到這些方向上。它不改變資料本質，只是換個角度看，讓資訊集中在少數幾個方向。這些方向叫主成分，對應的數字表示資料在那裡的變動程度，變動越大，越重要。"
        },
        {
          "type": "text",
          "text": "兩個特徵的共變異數矩陣，特徵值是 4 與 1。第一主成分解釋 4 ÷ (4 + 1) = 80% 的變異。只保留它，就從 2 維降成 1 維，仍保有 80% 的資訊。當累積解釋變異比例達到 80% 時，就該考慮只用這一個主成分了。"
        }
      ],
      "links": [
        {
          "label": "scikit-learn 說明文件｜矩陣分解與主成分分析（PCA）",
          "href": "https://scikit-learn.org/stable/modules/decomposition.html"
        },
        {
          "label": "經典電腦視覺論文｜Eigenfaces for Recognition（Turk 與 Pentland，Journal of Cognitive Neuroscience 1991）",
          "href": "https://doi.org/10.1162/jocn.1991.3.1.71"
        }
      ],
      "share": "ai/2026-12-25/zh-Hant/"
    },
    {
      "id": "ai-2026-12-24",
      "period": "2026-12-24",
      "title": "聲音裡藏著什麼頻率？",
      "category": "scientific-computing",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-24-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-24.png",
          "alt": "左邊一段由兩個頻率疊成的波形，經傅立葉轉換變成頻譜上的兩根長條。右邊比較 N = 1,024 時的運算量：直接計算 1,024 × 1,024 = 1,048,576 次是一條長長條，FFT 的 1,024 × 10 = 10,240 次只有一小段，少了約 100 倍；下方示意 FFT 把 1,024 個取樣一層層對半拆，共 10 層。",
          "caption": "N = 1,024 時，FFT 的運算量只有直接計算的約百分之一。"
        },
        {
          "type": "text",
          "text": "你聽見的音樂，其實是上千個正弦波的合奏。當一段聲音被拆開，會發現哪些頻率強、哪些弱？這不是猜，而是用數學把聲音「譜」出來。"
        },
        {
          "type": "text",
          "text": "傅立葉轉換把一段訊號，拆成不同頻率的正弦波，看每個頻率強度多高。就像把一陣風的聲音，分解成低音、中音、高音各佔多少。這種轉換，讓我們能「聽見」原本聽不到的細節。"
        },
        {
          "type": "text",
          "text": "當取樣數為 1,024 時，直接計算需約 1,024 × 1,024 = 1,048,576 次運算，FFT 只需約 10,240 次，差了約 102.4 倍。這表示，當資料量增加，FFT 的速度優勢會越來越明顯，是音訊與影像處理中關鍵的加速技術。"
        }
      ],
      "links": [
        {
          "label": "Wikipedia｜Fast Fourier transform（快速傅立葉轉換）",
          "href": "https://en.wikipedia.org/wiki/Fast_Fourier_transform"
        },
        {
          "label": "最新研究｜Fast Fourier Transform-Based Denoising and Unsupervised Geological Interpretation of Well Logs: Stratigraphic and Facies Characterisation in Well C, Offshore Keta Basin（arXiv 預印本，2026-12-11）",
          "href": "https://arxiv.org/abs/2612.19302"
        }
      ],
      "share": "ai/2026-12-24/zh-Hant/"
    },
    {
      "id": "ai-2026-12-23",
      "period": "2026-12-23",
      "title": "一個人，怎麼被正確找到？",
      "category": "computer-vision",
      "tags": [
        "metrics",
        "eslite"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-23-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-23.png",
          "alt": "查詢影像中的人與依相似度排序的影像庫比對，同一個人的 3 張影像排在第 1、5、10 名。Rank-1 算命中，但這個查詢的 AP = (1/1 + 2/5 + 3/10) ÷ 3 ≈ 0.567。",
          "caption": "同一個查詢，Rank-1 命中，AP 卻只有約 0.567。"
        },
        {
          "type": "text",
          "text": "你站在街角，手機拍下你的臉，系統卻只看到「可能」是你的照片？行人重識別要怎麼判斷，誰才是真正的你？"
        },
        {
          "type": "text",
          "text": "行人重識別靠的是比對照片相似度。Rank-1 看第一名是不是對的人，簡單直接；但若一個人在資料庫裡有好幾張照片，只看第一張就錯過了。mAP 則看所有正確照片是否都排在前面，評估更完整，尤其當要追蹤一個人在不同鏡頭下的行進路線時，它才真正反映系統能力。"
        },
        {
          "type": "text",
          "text": "假設查詢一個人，資料庫裡有3張正確照片，分別排在第1、5、10名。Rank-1 算對，因為第一名正確。但mAP是(1/1 + 2/5 + 3/10) ÷ 等於0.567，顯示後面兩張正確照片都排得不靠前。當系統要計算顧客在各攝影機間的停留時間時，這種誤判會導致分析結果嚴重偏差。"
        }
      ],
      "links": [
        {
          "label": "Zheng 等人｜Scalable Person Re-identification: A Benchmark（ICCV 2015，Market-1501）",
          "href": "https://openaccess.thecvf.com/content_iccv_2015/html/Zheng_Scalable_Person_Re-Identification_ICCV_2015_paper.html"
        },
        {
          "label": "經典電腦視覺論文｜Re-ranking Person Re-identification with k-reciprocal Encoding（Zhong 等人，CVPR 2017）",
          "href": "https://arxiv.org/abs/1701.08398"
        }
      ],
      "share": "ai/2026-12-23/zh-Hant/"
    },
    {
      "id": "ai-2026-12-22",
      "period": "2026-12-22",
      "title": "為什麼模型會「很有把握卻錯」？",
      "category": "ml-foundations",
      "tags": [
        "training"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-22-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-22.png",
          "alt": "softmax 把 logits 轉成總和為 1 的機率，交叉熵損失是正確類別機率 p 的 −ln(p)。曲線標出 p = 0.9 時損失 0.105、p = 0.5 時 0.693、p = 0.01 時 4.61：很有把握卻答錯，懲罰急遽變大。",
          "caption": "正確類別的機率越低，交叉熵損失 −ln(p) 越急遽變大。"
        },
        {
          "type": "text",
          "text": "當模型自信滿滿卻答錯時，它會被狠狠打一記。這不是誤差，是系統性的錯誤——模型太確定，卻完全錯了。這背後，是什麼機制在懲罰它？"
        },
        {
          "type": "text",
          "text": "分類模型用交叉熵當損失，是因為它能直接評估模型對正確答案的「信心」。模型先用 softmax 把數字轉成機率，再看正確類別的機率。如果機率很高，損失就小；如果機率很低，損失就大。尤其當模型非常自信卻答錯時，損失會暴增，讓模型學到該調整判斷。"
        },
        {
          "type": "text",
          "text": "正確機率是 0.9 時，損失約 0.105；機率是 0.01 時，損失約 4.61。這差異就是 4.61 倍。訓練初期，模型常過度自信，此時特別要注意這種錯誤，否則會學錯樣本的模式。"
        }
      ],
      "links": [
        {
          "label": "PyTorch 文件｜CrossEntropyLoss",
          "href": "https://pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html"
        },
        {
          "label": "經典電腦視覺論文｜Focal Loss for Dense Object Detection（Lin 等人，ICCV 2017）",
          "href": "https://arxiv.org/abs/1708.02002"
        }
      ],
      "share": "ai/2026-12-22/zh-Hant/"
    },
    {
      "id": "ai-2026-12-21",
      "period": "2026-12-21",
      "title": "亂數能算出圓周率嗎？",
      "category": "scientific-computing",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-21-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-21.png",
          "alt": "邊長 1 的正方形裡隨機撒點，落在四分之一圓內的點是藍色，圓外是紅色。旁邊寫著：撒 10,000 個點、7,850 個落在圓內，π ≈ 4 × 7,850 ÷ 10,000 = 3.14。下方的長條比較誤差：10,000 個點約 0.016，1,000,000 個點約 0.0016，點數變 100 倍，誤差只縮小成 1/10，而且與維度無關。",
          "caption": "撒 10,000 個點估出 π ≈ 3.14；點數變 100 倍，誤差才縮小成 1/10。"
        },
        {
          "type": "text",
          "text": "在 1×1 的正方形裡亂撒點，有幾點會落在四分之一圓內？這不是猜，而是用數學算出 π 的秘密。點越多，結果越準，甚至能算出高維空間裡的積分。"
        },
        {
          "type": "text",
          "text": "蒙地卡羅方法就是用大量亂數點來估算一個數值。比如在正方形裡撒點，落在四分之一圓內的點數比例，乘以 4，就接近 π。點越多，結果越穩定，誤差會慢慢變小，就像慢動作重播一樣，一點一點清晰。"
        },
        {
          "type": "text",
          "text": "假設撒了 10,000 個點，有 7,850 個落在圓內，計算 π ≈ 4 × 7,850 ÷ 再除以 10,000，結果是 3.14。如果點數變成 1,000,000 個，誤差會從 0.016 縮到 0.0016，只縮小成 1/10。這表示要更準確，點數必須增加 100 倍，高維度問題尤其需要這種方法。"
        }
      ],
      "links": [
        {
          "label": "Wikipedia｜Monte Carlo integration（蒙地卡羅積分）",
          "href": "https://en.wikipedia.org/wiki/Monte_Carlo_integration"
        },
        {
          "label": "最新研究｜Quantitative Analysis of ESG Micro-Investment Strategies Using Monte Carlo Simulation（arXiv 預印本，2026-12-15）",
          "href": "https://arxiv.org/abs/2612.25560"
        }
      ],
      "share": "ai/2026-12-21/zh-Hant/"
    },
    {
      "id": "ai-2026-12-20",
      "period": "2026-12-20",
      "title": "一句話，怎麼看懂所有字？",
      "category": "language-multimodal",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-20-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-20.png",
          "alt": "句子「小貓坐在墊子上，因為牠累了」，從「牠」拉出弧線連到每個詞，最粗的一條連到「小貓」。下方是公式：權重 = softmax(Q·K ÷ √d)，再用權重對 V 加權平均；旁邊兩個方格顯示長度變 2 倍，注意力矩陣變 4 倍。",
          "caption": "「牠」參考句中每個詞，最關注「小貓」；長度變 2 倍，注意力矩陣就變 4 倍。"
        },
        {
          "type": "text",
          "text": "你讀一句話時，腦中是怎麼同時記得每個字的？比如「貓追鴨」，你不會只看最後一個字，而是會把每個字都對照起來。自注意力，就是讓每個字直接「看」其他字，再決定哪個更重要。"
        },
        {
          "type": "text",
          "text": "自注意力讓每個位置（像一個字）產生三個向量：查詢（Q）、鍵（取K）、值（V）。它會計算每個字與其他字的關聯，用數學方式決定權重，再把這些權重套在值上，加總出最相關的資訊。這樣每個字都能直接參考整個句子，不靠順序一個一個看。"
        },
        {
          "type": "text",
          "text": "一個4個詞的句子，注意力要算4×4=16個權重；句子變成8個詞，就要算8×8=64個權重，是原本的4倍。當句子長度變2倍時，計算量就變成4倍，這在長句子或影片內容分析時特別要注意。"
        }
      ],
      "links": [
        {
          "label": "Vaswani 等人｜Attention Is All You Need（2017）",
          "href": "https://arxiv.org/abs/1706.03762"
        },
        {
          "label": "最新研究｜Injecting Flashback-Style Spatio-Temporal Signals into Self-Attention for POI Recommendation（arXiv 預印本，2026-12-17）",
          "href": "https://arxiv.org/abs/2612.28530"
        }
      ],
      "share": "ai/2026-12-20/zh-Hant/"
    },
    {
      "id": "ai-2026-12-19",
      "period": "2026-12-19",
      "title": "慢動作多出來的畫面，是怎麼來的？",
      "category": "computer-vision",
      "tags": [
        "simplylive"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-19-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-19.png",
          "alt": "一段足球射門的底片：兩端是原始畫面，中間沿著虛線光流箭頭補出 3 張新畫面，球一格格飛向球門。下方寫著每秒 30 格、每兩格補 3 格，約成為每秒 120 格，以每秒 30 格播放就是 4 倍慢動作。",
          "caption": "沿著光流在每兩格之間補出 3 格，每秒 30 格變成約 120 格，就是 4 倍慢動作。"
        },
        {
          "type": "text",
          "text": "當你看到慢動作影片裡多出的畫面，其實是電腦在兩張畫之間「插」出的新畫面。這些畫面不是真的存在，而是用數學方式猜出來的——就像在兩個點之間畫一條路，路的樣子，就是新畫面。"
        },
        {
          "type": "text",
          "text": "影格插補是把兩張相鄰畫面之間補上中間畫面，讓影片看起來更慢。最簡單的方法是直接混合兩張畫，但會出現兩個殘影。光流技術則能計算每個畫素移動的方向與距離，把畫素「搬」到正確位置，再合成新畫面，讓畫面更自然。"
        },
        {
          "type": "text",
          "text": "假設影片每秒 30 格，兩格之間補 3 格，總共變成每秒 120 格。當以每秒 30 格播放時，視覺上就變成 4 倍慢動作。若移動距離大或物體被遮擋，光流難以準確對齊，就會出現錯位或殘影，這時特別要注意畫面品質。"
        }
      ],
      "links": [
        {
          "label": "Jiang 等人｜Super SloMo（CVPR 2018）",
          "href": "https://arxiv.org/abs/1712.00080"
        },
        {
          "label": "經典電腦視覺論文｜Determining Optical Flow（Horn 與 Schunck，Artificial Intelligence 1981）",
          "href": "https://doi.org/10.1016/0004-3702(81)90024-2"
        }
      ],
      "share": "ai/2026-12-19/zh-Hant/"
    },
    {
      "id": "ai-2026-12-18",
      "period": "2026-12-18",
      "title": "為什麼電子這麼多，還能算得出來？",
      "category": "scientific-computing",
      "tags": [
        "q-chem"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-18-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-18.png",
          "alt": "左邊的多電子波函數 Ψ 需要每個電子的 (x, y, z) 三個座標，共 3N 個變數；箭頭指向右邊的電子密度 ρ(x, y, z)，以包住分子的電子雲表示，不論有多少電子都只有 3 個變數（Hohenberg–Kohn，1964）。下方是 Kohn–Sham 方法（1965）的交換相關泛函，由 LDA、GGA（PBE）到混成泛函（B3LYP）逐級往上，旁邊的獎牌代表 Kohn 的 1998 年諾貝爾化學獎。",
          "caption": "DFT 用只有三個變數的電子密度，取代 3N 個變數的波函數。"
        },
        {
          "type": "text",
          "text": "水分子有10個電子，直接算要處理30個空間變數；苯分子則是126個。如果每個電子都像一顆小球在空間中亂跑，怎麼辦？答案是：我們不看電子的「位置」，只看它們的「密度」。"
        },
        {
          "type": "text",
          "text": "密度泛函理論（DFT）的關鍵是，電子的全部行為其實只由「密度」決定——也就是單位空間內有多少電子。不用解複雜的多電子方程式，改用一個三維函式來描述密度，計算量從爆炸性增長變成線性增長。這讓我們能處理從水到金屬的分子結構，而不會讓電腦直接崩潰。"
        },
        {
          "type": "text",
          "text": "水分子有10個電子，直接解波函式需處理30個空間變數；改用電子密度後，只須3個空間變數。這項轉換讓計算效率提升數百倍，尤其在處理大分子時，差異會直接影響結果的穩定性與準確性，因此研究必須說明所用泛函與基底函式組。"
        }
      ],
      "links": [
        {
          "label": "Wikipedia｜Density functional theory（密度泛函理論）",
          "href": "https://en.wikipedia.org/wiki/Density_functional_theory"
        },
        {
          "label": "最新研究｜A convex universal functional for Gross--Oliveira--Kohn ensemble density functional theory: duality, lower semicontinuity and Kohn--Sham scheme（arXiv 預印本，2026-12-17）",
          "href": "https://arxiv.org/abs/2612.28695"
        }
      ],
      "share": "ai/2026-12-18/zh-Hant/"
    },
    {
      "id": "ai-2026-12-17",
      "period": "2026-12-17",
      "title": "車牌辨識錯一個字，還能用嗎？",
      "category": "computer-vision",
      "tags": [
        "metrics",
        "itri"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-17-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-17.png",
          "alt": "8 個字元的車牌 ABC-1234 被辨識成 A8C-123：B 被替換成 8（S），最後的 4 被刪除（D）。CER = (1 + 1 + 0) ÷ 8 = 25%；旁邊提醒，只錯一個字元時 CER 是 12.5%，這筆辨識卻完全不能用。",
          "caption": "OCR 讀錯一張車牌，用字元錯誤率計分。"
        },
        {
          "type": "text",
          "text": "車牌上一個字寫錯，整張證件就失效。但我們怎麼知道，辨識結果真的正確？一個字錯，是 12.5% 的錯誤率，還是完全無效？"
        },
        {
          "type": "text",
          "text": "編輯距離計算把錯誤變成操作步驟：替換、刪除、插入。字元錯誤率（CER）就是這些操作總數除以正確字元數。例如，把 ABC-1234 變成 A8C-123，要改一個字（B→8），刪一個字（4），CER 是 2÷8=25%。但若只錯一個字，整串仍可能無效，尤其在車牌這種關鍵場景。"
        },
        {
          "type": "text",
          "text": "正確車牌是 ABC-1234（8 字元），辨識成 A8C-123，需一次替換（B→8）和一次刪除（4），總共 2 次操作。CER = 2 ÷ 8 = 25%。但這筆結果仍無法使用，因為車牌號碼缺了最後一個數字。在車牌、條碼等關鍵任務中，即使 CER 低，只要序列不完整，就必須拒絕使用。"
        }
      ],
      "links": [
        {
          "label": "Wikipedia｜Word error rate（錯誤率的定義與計算）",
          "href": "https://en.wikipedia.org/wiki/Word_error_rate"
        },
        {
          "label": "經典電腦視覺論文｜An End-to-End Trainable Neural Network for Image-based Sequence Recognition and Its Application to Scene Text Recognition（Shi 等人，TPAMI 2017）",
          "href": "https://arxiv.org/abs/1507.05717"
        }
      ],
      "share": "ai/2026-12-17/zh-Hant/"
    },
    {
      "id": "ai-2026-12-16",
      "period": "2026-12-16",
      "title": "圖片與文字怎麼「對上」？",
      "category": "language-multimodal",
      "tags": [
        "eslite"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-16-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-16.png",
          "alt": "4 × 4 的格子把四張圖片（狗、貓、汽車、樹）和四段文字兩兩比對：對角線上 4 個正確配對打綠勾，其餘 12 個錯誤配對打紅叉。右側寫著正確配對 N 個、相似度拉高；錯誤配對 N² − N 個、相似度壓低；CLIP 用約 4 億組網路圖文訓練。",
          "caption": "一個批次有 N = 4 組圖文時，對比學習拉高 4 個正確配對的相似度，壓低 12 個錯誤配對的相似度。"
        },
        {
          "type": "text",
          "text": "你會不會也遇到過：搜尋「一隻狗」卻出現貓的圖？CLIP 的秘密，是讓圖片和文字在數字世界裡「對上」。"
        },
        {
          "type": "text",
          "text": "CLIP 把圖片和文字都轉成一串數字向量，就像把聲音轉成波形。它用大量網路上的圖文對（如「一隻狗」配圖）同時訓練兩個模型：一個看圖，一個看字。訓練時，系統會讓配對的圖文向量越接近越好，不配對的則越遠。這樣，影象和文字就「長在一個空間」裡，能互相理解。"
        },
        {
          "type": "text",
          "text": "CLIP 用約 4 億組圖文對訓練，讓圖片與文字向量方向一致。若提示寫成「a photo of a dog」，系統會選最相似的圖片。若提示是「a photo of a small animal」，模型可能誤選貓，顯示在細節如種類或樣貌時，特別容易失準，需謹慎設計提示語。"
        }
      ],
      "links": [
        {
          "label": "Radford 等人｜CLIP：Learning Transferable Visual Models From Natural Language Supervision（2021）",
          "href": "https://arxiv.org/abs/2103.00020"
        },
        {
          "label": "經典電腦視覺論文｜A Simple Framework for Contrastive Learning of Visual Representations（Chen 等人，ICML 2020）",
          "href": "https://arxiv.org/abs/2002.05709"
        },
        {
          "label": "Hugging Face Daily Papers｜研究社群討論頁",
          "href": "https://huggingface.co/papers/2002.05709"
        }
      ],
      "share": "ai/2026-12-16/zh-Hant/"
    },
    {
      "id": "ai-2026-12-15",
      "period": "2026-12-15",
      "title": "模型學會了什麼？學的太細了嗎？",
      "category": "ml-foundations",
      "tags": [
        "training"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-15-zh-Hant.m4a",
          "caption": "Podcast｜NotebookLM 依本文與延伸閱讀生成的 AI 對談"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-15.png",
          "alt": "誤差對訓練時間的圖：訓練誤差持續下降，驗證誤差先降後升，兩條曲線分岔處標示「開始過擬合」。旁邊三張卡片：訓練集用來學參數，驗證集用來挑模型、調超參數、決定何時停止，測試集只在最後用一次。",
          "caption": "訓練誤差持續下降、驗證誤差卻回升的地方就是過擬合的開始，三份資料各有分工。"
        },
        {
          "type": "text",
          "text": "訓練時表現完美，但一遇到新資料就失敗——這不是模型笨，是它學了太多細節，甚至雜訊。當訓練誤差持續下降，驗證誤差卻開始上升，模型已經開始「過擬合」了。"
        },
        {
          "type": "text",
          "text": "過擬合是模型把訓練資料的細節與雜訊都記下來，只會在訓練資料上表現好，面對新資料就崩潰。我們用訓練和驗證資料比較來判斷：如果訓練誤差下降，但驗證誤差反而上升，就代表模型開始過擬合，該停下來調整。"
        },
        {
          "type": "text",
          "text": "訓練20輪時，訓練誤差8%，驗證誤差12%；訓練到50輪，訓練誤差降到1%，驗證誤不降反升到19%。兩者差距從4個百分點擴大到18個百分點，明顯過擬合。此時若停止訓練，選第20輪的模型，就能在新資料上穩定表現。"
        }
      ],
      "links": [
        {
          "label": "scikit-learn 說明文件｜常見陷阱與資料洩漏",
          "href": "https://scikit-learn.org/stable/common_pitfalls.html"
        },
        {
          "label": "經典電腦視覺論文｜ImageNet Classification with Deep Convolutional Neural Networks（Krizhevsky 等人，NeurIPS 2012）",
          "href": "https://papers.nips.cc/paper_files/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html"
        }
      ],
      "share": "ai/2026-12-15/zh-Hant/"
    },
    {
      "id": "ai-2026-12-14",
      "period": "2026-12-14",
      "title": "兩個框重疊，算一個還是算兩個？",
      "category": "computer-vision",
      "tags": [
        "metrics",
        "itri"
      ],
      "blocks": [
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-14.png",
          "alt": "藍色預測框與綠色真實框面積都是 100，重疊的橘色區域是 50；IoU = 50 ÷ (100 + 100 − 50) = 50 ÷ 150 ≈ 0.33，門檻是 0.5 時這個預測算錯。右邊是 NMS：在一個寶特瓶上保留信心分數最高的框，刪掉另外兩個與它 IoU 超過門檻（常設在 0.5 左右）的框。",
          "caption": "兩個重疊框的 IoU，以及 NMS 為每個物件只留下一個框。"
        },
        {
          "type": "text",
          "text": "輸送帶上，兩個瓶子緊挨著，模型卻只看到一個。它怎麼分辨這兩個是獨立物件，還是隻是重疊的同一個？當偵測框重疊時，是該算一個還是兩個？這關係到是否漏掉關鍵物件。"
        },
        {
          "type": "text",
          "text": "IoU（交集除以聯集）判斷兩個偵測框是否重疊。如果重疊程度高，就視為對同一個物件。NMS 則是把所有預測框按信心分數排序，先保留最可信的框，再刪掉與它重疊超過門檻的其他框，避免一個物件被偵測成多個。"
        },
        {
          "type": "text",
          "text": "假設兩個預測框面積都是 100，重疊 50，IoU = 50 ÷ 150 ≈ 0.33。若 NMS 門檻是 0.5，0.33 沒有超過，兩個框都會保留；若門檻降到 0.3，就會被視為重複，只留下分數較高的那個。門檻設得太低，緊鄰的兩個物件可能被當成一個，導致漏偵測；設得太高，同一個物件會留下多個框，增加誤報。"
        }
      ],
      "links": [
        {
          "label": "PyTorch torchvision 文件｜NMS 函式說明",
          "href": "https://pytorch.org/vision/stable/generated/torchvision.ops.nms.html"
        },
        {
          "label": "最新研究｜Monolithic Graph Optimization and Co-Design for FPGA Vision Inference（arXiv 預印本，2026-12-10）",
          "href": "https://arxiv.org/abs/2612.17629"
        }
      ],
      "share": "ai/2026-12-14/zh-Hant/"
    },
    {
      "id": "ai-2026-12-13",
      "period": "2026-12-13",
      "title": "垃圾信過濾：精確率 vs 召回率",
      "category": "ml-foundations",
      "tags": [
        "metrics"
      ],
      "blocks": [
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-13.png",
          "alt": "垃圾信過濾器的示意圖：過濾器標出 40 封信，其中 30 封是垃圾信、10 封是正常信，另有 20 封垃圾信沒被標出；precision 是 75%，recall 是 60%。",
          "caption": "標出的信有多少真的是垃圾信（precision），全部的垃圾信又找回了多少（recall）。"
        },
        {
          "type": "text",
          "text": "1,000 封信裡有 50 封是垃圾，過濾器誤判了 10 封正常信當垃圾，會錯過 20 封真垃圾。該怎麼判斷，是太嚴還是太寬？"
        },
        {
          "type": "text",
          "text": "精確率問：模型說是的，幾成是真的？就像過濾器標出的信裡，有多少真的是垃圾。召回率問：所有真正的垃圾，有多少被找出來？就像所有真垃圾裡，有多少被系統抓到。兩者衝突，要根據任務決定誰更重要。"
        },
        {
          "type": "text",
          "text": "假設有 1,000 封信，50 封是垃圾。過濾器標出 40 封，其中 30 封是真的垃圾。精確率是 30÷40=75%，召回率是 30÷50=60%。若誤把正常信當垃圾，會讓使用者煩惱；若漏掉真垃圾，可能造成風險。當系統要推薦內容時，重視精確率；若在產線檢查瑕疵，則必須重視召回率。"
        }
      ],
      "links": [
        {
          "label": "scikit-learn 說明文件｜Precision-Recall 範例與名詞定義",
          "href": "https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html"
        },
        {
          "label": "最新研究｜Precision--Recall Trade-off on the Inference Level for LLMs in Grammatical Error Correction（arXiv 預印本，2026-10-30）",
          "href": "https://arxiv.org/abs/2610.41698"
        }
      ],
      "share": "ai/2026-12-13/zh-Hant/"
    },
    {
      "id": "ai-2026-12-12",
      "period": "2026-12-12",
      "title": "把冰球畫面倒著放，AI 還看得懂嗎？",
      "category": "computer-vision",
      "tags": [
        "simplylive"
      ],
      "blocks": [
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-12.png",
          "alt": "同一段 0.25 秒、小球從左移到右的影片，用四種方式交給 Qwen3.5-27B：首末兩格左右拼成一張圖，正反兩題都答對的比例是 50.3%；同一題分開附兩張圖是 49.8%；每秒取 8 格的影片（0、125、250 毫秒）是 34.5%；每秒取 16 格的影片（每 62.5 毫秒一格）是 36.6%。",
          "caption": "同一段影片在四種輸入方式下，模型實際看到的畫面，以及正向、反向兩題都答對的比例。依 VideoDelta 預印本表 3(c) 繪製。",
          "width": 600
        },
        {
          "type": "text",
          "text": "冰球擦過球員的冰刀。把重播放慢，很容易認出這是一場冰球比賽。難的是說清楚，在剛才那一瞬間，球和冰刀是越來越近，還是越來越遠。Hector 在 SimplyLive 做過即時慢動作與冰球越位判讀。這兩項工作背後都碰到同一個問題。一套影像系統怎麼證明自己看懂了動作的先後？"
        },
        {
          "type": "text",
          "text": "去年在 CVPR 發表的 MotionBench 已經把細微動作拆成六類問題來考模型。12 月 6 日，Kuniaki Saito、Risa Shinoda 與 Yoichi Sato 在 arXiv 公開 VideoDelta 預印本。他們讓視覺語言模型看同一段通常不到一秒的變化，先問正向發生了什麼，再顛倒順序問一次。兩題都答對才得分。這個設計能抓出一種平常不容易察覺的錯誤。模型如果總愛猜「靠近」，即使碰巧猜中正向，也會在反向失分。"
        },
        {
          "type": "text",
          "text": "論文表 3(c) 比較了同一個模型 Qwen3.5-27B 的四種輸入。把首、末兩格左右並排，正反都答對的比率是 50.3%，分開給兩張圖是 49.8%。給影片時，每秒取 8 格為 34.5%，提高到 16 格則為 36.6%。在這組題目裡，並排的兩張圖比每秒 8 格的短片高出 15.8 個百分點。這個比較只測畫面變化的問答能力，沒有測冰球越位判定的準確率。"
        },
        {
          "type": "text",
          "text": "若把這個方法帶回轉播現場，可以從一個小實驗開始。保留高速攝影的原始畫面，挑出球與冰刀接近、分離的片段，請兩位標註者各自看正放和倒放的版本。再把同一批片段交給模型，單獨記下人看得出方向、模型卻在反向答錯的那些球。工程團隊便有一份具體的回放清單，可以逐格查看問題出在取樣、遮擋，還是模型對方向詞的偏好。"
        }
      ],
      "links": [
        {
          "label": "Saito、Shinoda、Sato｜VideoDelta 預印本與提交日期",
          "href": "https://arxiv.org/abs/2612.10121"
        },
        {
          "label": "VideoDelta 全文｜表 3(c) 的輸入方式比較",
          "href": "https://arxiv.org/html/2612.10121v1"
        },
        {
          "label": "MotionBench｜CVPR 2025 對細微動作理解的早期評測",
          "href": "https://openaccess.thecvf.com/content/CVPR2025/papers/Hong_MotionBench_Benchmarking_and_Improving_Fine-grained_Video_Motion_Understanding_for_Vision_CVPR_2025_paper.pdf"
        }
      ],
      "share": "ai/2026-12-12/zh-Hant/"
    }
  ],
  "en": [
    {
      "id": "ai-2027-01-02",
      "period": "2027-01-02",
      "title": "From Noise to Image: How AI Draws Pictures",
      "category": "computer-vision",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2027-01-02-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2027-01-02-en.png",
          "alt": "Five pixel panels go from pure colored noise to a small landscape with a house and mountains, with a little less noise at each step; DDPM uses T = 1000 steps. Below, a 512 × 512 × 3 image (786,432 values) is encoded into a Stable Diffusion v1 latent of 64 × 64 × 4 (16,384 values), 48× fewer.",
          "caption": "A picture emerges from noise step by step, and latent diffusion works on 48× fewer values."
        },
        {
          "type": "text",
          "text": "Can you believe it? A single image starts from pure noise—like untangling a mess of string—step by step, turning chaos into a picture."
        },
        {
          "type": "text",
          "text": "Diffusion models learn how to turn noise into images by first adding noise to pictures, then reversing that process. They predict and remove each step of noise, gradually reconstructing a realistic image from randomness."
        },
        {
          "type": "text",
          "text": "Stable Diffusion v1's autoencoder compresses a 512×512×3 image to 64×64×4, reducing 786,432 numbers to just 16,384—48 times fewer. It's like shrinking a whole book to one sheet of paper, speeding up drawing but risking detail loss."
        }
      ],
      "links": [
        {
          "label": "Ho et al.: Denoising Diffusion Probabilistic Models (NeurIPS 2020)",
          "href": "https://arxiv.org/abs/2006.11239"
        },
        {
          "label": "Classic computer vision paper: High-Resolution Image Synthesis with Latent Diffusion Models (Rombach et al., CVPR 2022)",
          "href": "https://arxiv.org/abs/2112.10752"
        },
        {
          "label": "Community discussion on Hugging Face Daily Papers",
          "href": "https://huggingface.co/papers/2112.10752"
        }
      ],
      "share": "ai/2027-01-02/en/"
    },
    {
      "id": "ai-2027-01-01",
      "period": "2027-01-01",
      "title": "Newton's Method: How to Hit the Answer in One Tangent Step?",
      "category": "scientific-computing",
      "tags": [
        "training"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2027-01-01-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2027-01-01-en.png",
          "alt": "The curve f(x) = x² − 2: a tangent at x = 1 meets the x-axis at 1.5, and a tangent there meets it at about 1.4167, already close to √2. At right, the steps 1, 1.5, 1.416667, 1.4142157 and 1.41421356237, with the correct digits in blue: 1, 3, 6 and 12 of them, roughly doubling each step, while bisection needs about 40 steps for the same precision.",
          "caption": "From x = 1, Newton's method finds the first 12 digits of √2 in 4 steps."
        },
        {
          "type": "text",
          "text": "Have you ever drawn a line with a ruler and walked along it to reach a number's root? Newton's method does just that—using tangents to jump to near-the-answer in one step, with error halving each time, like a slow-mo rocket launch."
        },
        {
          "type": "text",
          "text": "Newton's method doesn't guess—it draws the function's tangent at the current point, finds where it crosses the x-axis, and uses that as the next point. It's like seeing the slope from a hilltop and stepping downhill instantly. The tangent is extremely close, so each step nearly doubles correct digits per iteration."
        },
        {
          "type": "text",
          "text": "Starting at x = 1, it reaches 1.5, then 1.416667, 1.4142157, 1.41421356237—matching √2 = 1.41421356237… The error drops from 0.086 to 0.0000000000016, correct digits grow from 1 to 12, nearly doubling each step. When error falls below 10⁻¹², watch out: a bad starting point or near-zero derivative may cause infinite looping."
        }
      ],
      "links": [
        {
          "label": "Wikipedia: Newton's method",
          "href": "https://en.wikipedia.org/wiki/Newton%27s_method"
        },
        {
          "label": "Recent research: A semismooth Newton method with spectral correction for sparse nonlinear semidefinite programming (arXiv preprint, 2026-12-30)",
          "href": "https://arxiv.org/abs/2612.48822"
        }
      ],
      "share": "ai/2027-01-01/en/"
    },
    {
      "id": "ai-2026-12-31",
      "period": "2026-12-31",
      "title": "What temperature should you set to avoid AI going off-script?",
      "category": "language-multimodal",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-31-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-31-en.png",
          "alt": "Three candidate words A, B and C have logits 2, 1 and 0. Three bar charts compare their probabilities: at T = 0.5 they are 0.87, 0.12 and 0.02, the sharpest; at T = 1, 0.67, 0.24 and 0.09; at T = 2, 0.51, 0.31 and 0.19, the flattest. The formula divides each logit by T before the softmax.",
          "caption": "The same logits 2, 1 and 0: a lower temperature favors the top word, a higher one evens them out."
        },
        {
          "type": "text",
          "text": "You finish a sentence, then AI suddenly spits out nonsense. Is it dumb, or just poorly tuned? How does AI pick among possible words?"
        },
        {
          "type": "text",
          "text": "Language models assign a score to each word, then convert it to probability. Temperature controls how smooth those probabilities are: lower = more stable choices; higher = more randomness. It doesn't change what the model knows, just how random its output becomes."
        },
        {
          "type": "text",
          "text": "Suppose three words have scores 2, 1, 0. At T=1, probabilities are 67%, 24%, 9%. At T=0.5, they become 87%, 12%, 2% — higher score wins more. At T=2, probabilities are 51%, 31%, 19% — choices spread out. Low temp is like coding; high temp is like creative writing, but risks drifting."
        }
      ],
      "links": [
        {
          "label": "Hugging Face blog: How to generate text, decoding methods for language generation",
          "href": "https://huggingface.co/blog/how-to-generate"
        },
        {
          "label": "Recent research: One Free Knob: Sampling Temperature as an Untested Axis in Speech Deepfake Detection (arXiv preprint, 2026-12-21)",
          "href": "https://arxiv.org/abs/2612.35993"
        }
      ],
      "share": "ai/2026-12-31/en/"
    },
    {
      "id": "ai-2026-12-30",
      "period": "2026-12-30",
      "title": "Why the Top 5 Matter More Than the Bottom 10",
      "category": "computer-vision",
      "tags": [
        "metrics"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-30-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-30-en.png",
          "alt": "A ranked list of the top 5 results reads right, wrong, right, wrong, right; at each right answer the precision is 1/1, 2/3 and 3/5. Averaging them, (1 + 0.667 + 0.6) ÷ 3, gives AP ≈ 0.756, and mAP is the mean of the APs over classes or queries.",
          "caption": "AP averages the precision at each right answer in a ranked list."
        },
        {
          "type": "text",
          "text": "Do you keep scrolling when the first few results are wrong? In object detection or product recommendations, the top results decide everything—hence, top-5 accuracy beats overall accuracy."
        },
        {
          "type": "text",
          "text": "AP (Average Precision) measures precision at each correct result, ranked from most to least likely, without thresholds. mAP averages AP across multiple classes or queries, enabling fair comparison between systems."
        },
        {
          "type": "text",
          "text": "With 3 categories, each having 3 positive examples, a system ranks: correct, wrong, correct, wrong, correct. Precisions at correct hits are 1/1, 2/3, 3/5. Average: (1 + 0.667 + 0.6) ÷ 3 ≈ 0.756. If top results are wrong, this drops sharply—critical for final decisions."
        }
      ],
      "links": [
        {
          "label": "COCO dataset: Detection evaluation metrics",
          "href": "https://cocodataset.org/#detection-eval"
        },
        {
          "label": "Classic computer vision paper: The PASCAL Visual Object Classes (VOC) Challenge (Everingham et al., IJCV 2010)",
          "href": "https://doi.org/10.1007/s11263-009-0275-4"
        }
      ],
      "share": "ai/2026-12-30/en/"
    },
    {
      "id": "ai-2026-12-29",
      "period": "2026-12-29",
      "title": "Is a High Learning Rate Dangerous?",
      "category": "ml-foundations",
      "tags": [
        "training"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-29-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-29-en.png",
          "alt": "Two valleys of f(x) = x². With learning rate 0.1 a ball steps down the slope as x goes 10 → 8 → 6.4 → 5.12 (×0.8 per step) toward the minimum at 0; with learning rate 1.1 it jumps across the valley as x goes 10 → −12 → 14.4 (×(−1.2) per step) and diverges. A note adds that learning rate 0.001 shrinks x by only 0.2% a step.",
          "caption": "On f(x) = x², learning rate 0.1 walks down to the minimum while 1.1 jumps out of the valley."
        },
        {
          "type": "text",
          "text": "When a model walks a tightrope, the learning rate is its step size. Too big, and it leaps off course; too small, and it takes tens of thousands of steps to reach the goal. Have you seen a model suddenly crash with loss exploding?"
        },
        {
          "type": "text",
          "text": "Gradient descent finds the lowest point on a mountain path by measuring slope—gradient points in the steepest ascent direction, so moving opposite to it descends. The learning rate controls step size: too large skips the valley, too small progresses slowly. The model advances step by step toward the correct solution."
        },
        {
          "type": "text",
          "text": "Take f(x)=x², starting at x=10. With a learning rate of 1.1, the first step becomes −12 (10×(−1.2)), then jumps to 14.4. It diverges. At 0.001, each step shrinks by 0.2%, requiring tens of thousands of steps to reach zero. This is most dangerous early in training."
        }
      ],
      "links": [
        {
          "label": "Google Machine Learning Crash Course: Gradient descent",
          "href": "https://developers.google.com/machine-learning/crash-course/linear-regression/gradient-descent"
        },
        {
          "label": "Recent research: Optimal Last-Iterate Rates for Strongly Convex Stochastic Gradient Descent (arXiv preprint, 2026-12-24)",
          "href": "https://arxiv.org/abs/2612.41420"
        }
      ],
      "share": "ai/2026-12-29/en/"
    },
    {
      "id": "ai-2026-12-28",
      "period": "2026-12-28",
      "title": "Why Does Fabric in Games Feel Stuck?",
      "category": "scientific-computing",
      "tags": [
        "igs",
        "nogle"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-28-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-28-en.png",
          "alt": "A piece of cloth drawn as masses m joined by stiff springs k, with the rule that explicit integration's stable Δt is proportional to √(m/k), so a stiffer spring needs a smaller step. Beside it, the same spring is stepped with the same Δt by three methods: explicit Euler (current force) swings wider until it blows up, symplectic Euler (new v, then x) keeps a steady swing, and implicit Euler (next step's force) stays stable but damps out.",
          "caption": "With the same Δt, explicit Euler blows up, symplectic Euler stays steady, and implicit Euler stays stable but damped."
        },
        {
          "type": "text",
          "text": "A cloth should float gently in wind—but suddenly feels glued. This is a physics simulation flaw. The secret? How it calculates the next second of motion step by step."
        },
        {
          "type": "text",
          "text": "Physics simulation works like walking—each step uses current force and speed. Explicit integration uses today's forces to predict tomorrow, simple but unstable, especially with stiff fabric. Implicit integration uses future forces to adjust, more complex but stable, allowing larger steps without collapse or explosion."
        },
        {
          "type": "text",
          "text": "Games run at 60 FPS—16.7ms per frame. Stiffness 100x increase? Explicit splits frame into 10 steps, 10x more compute. Implicit still solves one step per frame, but must solve a system of equations—slower, yet stable. When fabric gets stiff, gap grows. Games must balance realism and speed."
        }
      ],
      "links": [
        {
          "label": "Baraff and Witkin: Large Steps in Cloth Simulation (SIGGRAPH 1998)",
          "href": "https://www.cs.cmu.edu/~baraff/papers/sig98.pdf"
        },
        {
          "label": "Recent research: Physics-based Simulation and Patient-specific Modeling for Assessment of Candidacy and Device Selection in Transcatheter Closure of Sinus Venosus Defects (arXiv preprint, 2026-12-23)",
          "href": "https://arxiv.org/abs/2612.39731"
        }
      ],
      "share": "ai/2026-12-28/en/"
    },
    {
      "id": "ai-2026-12-27",
      "period": "2026-12-27",
      "title": "Can Machine Translation Sound Human? How to Read BLEU Scores",
      "category": "language-multimodal",
      "tags": [
        "metrics"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-27-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-27-en.png",
          "alt": "The reference \"The cat is on the mat.\" sits above a machine output of seven \"the\" words; only two link to the two \"the\" in the reference, and the other five are crossed out as clipped. The clipped unigram precision is 2 ÷ 7, not 7 ÷ 7.",
          "caption": "BLEU's clipping: seven \"the\" earn only two matches."
        },
        {
          "type": "text",
          "text": "If a machine translates 'the the the', does it count as good? BLEU scores try to answer that."
        },
        {
          "type": "text",
          "text": "BLEU measures how many consecutive word sequences match between machine and human translations. It checks 1- to 4-word phrases, but limits repetition—each word counts only as many times as it appears in the reference. This stops machines from just repeating words."
        },
        {
          "type": "text",
          "text": "If the reference has 2 'the's and the machine outputs 7, only 2 match. The precision is 2÷7. BLEU will score lower than that, especially in long or complex sentences."
        }
      ],
      "links": [
        {
          "label": "Papineni et al.: BLEU: a Method for Automatic Evaluation of Machine Translation (ACL 2002)",
          "href": "https://aclanthology.org/P02-1040/"
        },
        {
          "label": "Recent research: Soft Metrics: Continuous Relaxations of ChrF, BLEU, and ROUGE (arXiv preprint, 2026-12-21)",
          "href": "https://arxiv.org/abs/2612.34587"
        }
      ],
      "share": "ai/2026-12-27/en/"
    },
    {
      "id": "ai-2026-12-26",
      "period": "2026-12-26",
      "title": "How Are Lesions 'Counted'?",
      "category": "computer-vision",
      "tags": [
        "metrics"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-26-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-26-en.png",
          "alt": "A schematic MRI slice with a few bright spots; one lesion is zoomed into a voxel grid where the true lesion has 100 voxels, the model marks 80, and 60 overlap. Dice = 2 × 60 ÷ (80 + 100) ≈ 0.667, while IoU = 60 ÷ (80 + 100 − 60) = 0.5.",
          "caption": "One lesion compared voxel by voxel, scored with Dice and IoU."
        },
        {
          "type": "text",
          "text": "A single bright spot on an MRI might be a multiple sclerosis lesion. With just tens of voxels, pinpointing it accurately is tough. How do we know the model actually sees it right?"
        },
        {
          "type": "text",
          "text": "Image segmentation assigns each pixel to either lesion or normal tissue—unlike object detection that just draws a box. The Dice coefficient measures overlap between the model's output and the ground truth. Higher overlap means a higher score: 1 for perfect match, 0 for no match."
        },
        {
          "type": "text",
          "text": "The model identifies 80 voxels, while true lesions total 100. With 60 voxels overlapping, the Dice coefficient is 2×60÷(80+100)=0.667. This means the model correctly captures about two-thirds of the lesions. With only tens of voxels, a few missed voxels can drastically alter the result—so precision is critical."
        }
      ],
      "links": [
        {
          "label": "Wikipedia: Dice-Sørensen coefficient",
          "href": "https://en.wikipedia.org/wiki/Dice-S%C3%B8rensen_coefficient"
        },
        {
          "label": "Recent research: Shape-and-Boundary-Aware Mamba with Multi-Phase Dynamic Scanning for Diffuse Chorioretinal Atrophy Lesion Segmentation (arXiv preprint, 2026-12-24)",
          "href": "https://arxiv.org/abs/2612.40491"
        }
      ],
      "share": "ai/2026-12-26/en/"
    },
    {
      "id": "ai-2026-12-25",
      "period": "2026-12-25",
      "title": "How to Explain All Data with One Line?",
      "category": "ml-foundations",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-25-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-25-en.png",
          "alt": "A scatter plot of two features with a long blue arrow (PC1, eigenvalue 4) along the point cloud and a short coral arrow (PC2, eigenvalue 1) across it, with each point projected onto PC1. At right, 4 ÷ (4 + 1) = 80% of the variance is kept by PC1 alone, shown as a 4-to-1 bar, and the points are reduced from 2-D to 1-D along PC1.",
          "caption": "With eigenvalues 4 and 1, the first principal component alone keeps 80% of the variance."
        },
        {
          "type": "text",
          "text": "A scatter of points on a graph—how can one line capture their essence? That line is the heart of principal component analysis."
        },
        {
          "type": "text",
          "text": "PCA identifies the direction of maximum variation, projecting all points onto these axes. It preserves data integrity, just changing the view to concentrate information in a few key directions. These directions are called principal components, with values indicating variation magnitude—higher values mean greater importance."
        },
        {
          "type": "text",
          "text": "With a covariance matrix having eigenvalues 4 and 1, the first principal component explains 4 ÷ (4 + 1) = 80% of variance. Retaining only it reduces data from 2D to 1D while keeping 80% of information. When cumulative variance reaches 80%, one component is sufficient."
        }
      ],
      "links": [
        {
          "label": "scikit-learn documentation: Decomposing signals in components (PCA)",
          "href": "https://scikit-learn.org/stable/modules/decomposition.html"
        },
        {
          "label": "Classic computer vision paper: Eigenfaces for Recognition (Turk and Pentland, Journal of Cognitive Neuroscience 1991)",
          "href": "https://doi.org/10.1162/jocn.1991.3.1.71"
        }
      ],
      "share": "ai/2026-12-25/en/"
    },
    {
      "id": "ai-2026-12-24",
      "period": "2026-12-24",
      "title": "What Frequencies Hide in Sound?",
      "category": "scientific-computing",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-24-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-24-en.png",
          "alt": "On the left, a wave made of two frequencies becomes two bars in a spectrum after a Fourier transform. On the right, the work for N = 1,024: computing directly takes 1,024 × 1,024 = 1,048,576 operations, a long bar, while the FFT takes 1,024 × 10 = 10,240, a sliver about 100 times shorter. Below, the FFT halves 1,024 samples level by level, 10 levels in all.",
          "caption": "For N = 1,024, the FFT does about a hundredth of the work of computing directly."
        },
        {
          "type": "text",
          "text": "The music you hear is actually thousands of sine waves playing together. Breaking down a sound reveals which frequencies are strong and which are weak—no guesswork, just math turning sound into a spectrum."
        },
        {
          "type": "text",
          "text": "The Fourier transform breaks a signal into sine waves of different frequencies, showing how strong each one is. It's like splitting wind noise into low, mid, and high tones—revealing details invisible to the ear."
        },
        {
          "type": "text",
          "text": "With 1,024 samples, direct calculation requires about 1,048,576 operations, while FFT needs only about 10,240—roughly 102.4 times faster. As data grows, FFT's speed advantage becomes critical in audio and image processing."
        }
      ],
      "links": [
        {
          "label": "Wikipedia: Fast Fourier transform",
          "href": "https://en.wikipedia.org/wiki/Fast_Fourier_transform"
        },
        {
          "label": "Recent research: Fast Fourier Transform-Based Denoising and Unsupervised Geological Interpretation of Well Logs: Stratigraphic and Facies Characterisation in Well C, Offshore Keta Basin (arXiv preprint, 2026-12-11)",
          "href": "https://arxiv.org/abs/2612.19302"
        }
      ],
      "share": "ai/2026-12-24/en/"
    },
    {
      "id": "ai-2026-12-23",
      "period": "2026-12-23",
      "title": "How to Find One Person Correctly?",
      "category": "computer-vision",
      "tags": [
        "metrics",
        "eslite"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-23-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-23-en.png",
          "alt": "A query person is matched against a gallery of 10 images ranked by similarity, where the same person appears at ranks 1, 5 and 10. Rank-1 counts as a hit, but the query's AP is (1/1 + 2/5 + 3/10) ÷ 3 ≈ 0.567.",
          "caption": "A query can score a Rank-1 hit while its AP is only about 0.567."
        },
        {
          "type": "text",
          "text": "Your face is captured by a camera, but the system only sees 'maybe' you? How does person re-identification know who is truly you?"
        },
        {
          "type": "text",
          "text": "Person re-identification relies on matching photo similarity. Rank-1 checks if the top result is correct—simple but flawed when a person appears in multiple images. mAP evaluates all correct matches, assessing performance more fully—especially when tracking a person across different camera views."
        },
        {
          "type": "text",
          "text": "Suppose a query finds 3 correct photos ranked 1st, 5th, and 10th. Rank-1 passes because the first is correct. But mAP is (1/1 + 2/5 + 3/10) ÷ 3 = 0.567, showing the last two correct images are too far down. This error distorts analysis of customer dwell times across cameras."
        }
      ],
      "links": [
        {
          "label": "Zheng et al.: Scalable Person Re-identification: A Benchmark (ICCV 2015, Market-1501)",
          "href": "https://openaccess.thecvf.com/content_iccv_2015/html/Zheng_Scalable_Person_Re-Identification_ICCV_2015_paper.html"
        },
        {
          "label": "Classic computer vision paper: Re-ranking Person Re-identification with k-reciprocal Encoding (Zhong et al., CVPR 2017)",
          "href": "https://arxiv.org/abs/1701.08398"
        }
      ],
      "share": "ai/2026-12-23/en/"
    },
    {
      "id": "ai-2026-12-22",
      "period": "2026-12-22",
      "title": "Why do models get confident and still get it wrong?",
      "category": "ml-foundations",
      "tags": [
        "training"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-22-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-22-en.png",
          "alt": "Softmax turns logits into probabilities that sum to 1, and cross-entropy loss is −ln(p), where p is the correct class's probability. The curve marks p = 0.9 → 0.105, p = 0.5 → 0.693 and p = 0.01 → 4.61: confident but wrong answers are penalized sharply.",
          "caption": "Cross-entropy loss −ln(p) soars as the correct class's probability falls."
        },
        {
          "type": "text",
          "text": "Models can be wildly confident yet completely wrong. This isn't noise—it's a systemic flaw. What mechanism punishes such overconfidence?"
        },
        {
          "type": "text",
          "text": "Classification models use cross-entropy loss because it directly measures how confident a model is in its correct answer. After softmax converts outputs to probabilities, the loss is computed on the true class's probability. High confidence with wrong answers causes massive loss spikes, forcing the model to adjust."
        },
        {
          "type": "text",
          "text": "At 0.9 confidence, loss is ~0.105; at 0.01, loss is ~4.61. That's a 4.61x difference. Early training often sees overconfidence, making this error especially dangerous—without correction, models learn wrong patterns."
        }
      ],
      "links": [
        {
          "label": "PyTorch documentation: CrossEntropyLoss",
          "href": "https://pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html"
        },
        {
          "label": "Classic computer vision paper: Focal Loss for Dense Object Detection (Lin et al., ICCV 2017)",
          "href": "https://arxiv.org/abs/1708.02002"
        }
      ],
      "share": "ai/2026-12-22/en/"
    },
    {
      "id": "ai-2026-12-21",
      "period": "2026-12-21",
      "title": "Can Random Numbers Calculate Pi?",
      "category": "scientific-computing",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-21-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-21-en.png",
          "alt": "Random points fill a unit square: blue inside a quarter circle of radius 1, coral outside. Beside it: of 10,000 points, 7,850 land inside, so π ≈ 4 × 7,850 ÷ 10,000 = 3.14. Bars below compare the error: about 0.016 with 10,000 points and about 0.0016 with 1,000,000, so 100 times the points cut the error to 1/10, whatever the number of dimensions.",
          "caption": "10,000 random points estimate π ≈ 3.14; 100 times the points cut the error only to 1/10."
        },
        {
          "type": "text",
          "text": "Throw random points into a 1×1 square. How many land inside a quarter circle? It's not guesswork—math shows this reveals π. More points mean better accuracy, even in high dimensions."
        },
        {
          "type": "text",
          "text": "Monte Carlo methods use random points to estimate values. In a square, the ratio of points inside a quarter circle, multiplied by 4, approximates π. More points mean smaller error, like slow-mo playback—clearer, step by step."
        },
        {
          "type": "text",
          "text": "With 10,000 points, 7,850 land inside. π ≈ 4 × 7,850 ÷ 10,000 = 3.14. With 1 million points, error drops from 0.016 to 0.0016—just 1/10. Accuracy grows 100x, making it vital for high-dimensional problems."
        }
      ],
      "links": [
        {
          "label": "Wikipedia: Monte Carlo integration",
          "href": "https://en.wikipedia.org/wiki/Monte_Carlo_integration"
        },
        {
          "label": "Recent research: Quantitative Analysis of ESG Micro-Investment Strategies Using Monte Carlo Simulation (arXiv preprint, 2026-12-15)",
          "href": "https://arxiv.org/abs/2612.25560"
        }
      ],
      "share": "ai/2026-12-21/en/"
    },
    {
      "id": "ai-2026-12-20",
      "period": "2026-12-20",
      "title": "One sentence, how to understand all characters?",
      "category": "language-multimodal",
      "tags": [],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-20-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-20-en.png",
          "alt": "The sentence “The cat sat on the mat because it was tired” with arcs from “it” to every other word; the thickest arc goes to “cat”. Below, the formula weights = softmax(Q·K ÷ √d), then a weighted average of V, and two grids showing that doubling the length makes the attention matrix 4× larger.",
          "caption": "“It” attends to every word, most of all to “cat”; doubling the length makes the attention matrix 4× larger."
        },
        {
          "type": "text",
          "text": "When you read 'cat chases duck', your brain doesn't just remember the last word. Each character 'sees' all others, and self-attention lets them decide what's most important."
        },
        {
          "type": "text",
          "text": "Self-attention creates three vectors per position: query (Q), key (K), and value (V). It computes relationships between each word and all others, assigns weights mathematically, then combines the values with those weights to produce the most relevant output. Each word directly accesses the whole sentence, not one by one."
        },
        {
          "type": "text",
          "text": "A 4-word sentence needs 4×4=16 weights; 8 words require 8×8=64 weights—four times more. When sentence length doubles, computation grows fourfold. This matters greatly in long sentences or video content analysis."
        }
      ],
      "links": [
        {
          "label": "Vaswani et al.: Attention Is All You Need (2017)",
          "href": "https://arxiv.org/abs/1706.03762"
        },
        {
          "label": "Recent research: Injecting Flashback-Style Spatio-Temporal Signals into Self-Attention for POI Recommendation (arXiv preprint, 2026-12-17)",
          "href": "https://arxiv.org/abs/2612.28530"
        }
      ],
      "share": "ai/2026-12-20/en/"
    },
    {
      "id": "ai-2026-12-19",
      "period": "2026-12-19",
      "title": "What Creates the Extra Frames in Slow Motion?",
      "category": "computer-vision",
      "tags": [
        "simplylive"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-19-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-19-en.png",
          "alt": "A film strip of a soccer shot flying into the goal: two original frames at the ends and three new frames in between, with the ball placed along a dashed optical-flow arrow. Below, 30 fps plus 3 frames in each gap gives about 120 fps, which played back at 30 fps is 4× slow motion.",
          "caption": "Three frames synthesized along the optical flow turn 30 fps into about 120 fps, or 4× slow motion."
        },
        {
          "type": "text",
          "text": "The extra frames in slow motion are mathematically generated, not real. Computers 'interpolate' frames between two shots—like drawing a path between two points—making motion appear smoother and slower."
        },
        {
          "type": "text",
          "text": "Frame interpolation adds middle frames between adjacent ones to slow down motion. Simple blending causes double images. Optical flow calculates pixel movement, relocating each pixel to its correct spot before combining, creating more natural results."
        },
        {
          "type": "text",
          "text": "If a 30-frame-per-second video inserts 3 frames between each pair, it becomes 120 frames per second. Playing it at 30 fps gives a 4x slow motion effect. Large movements or occlusions cause optical flow errors, leading to misalignment or ghosting—quality drops then."
        }
      ],
      "links": [
        {
          "label": "Jiang et al.: Super SloMo (CVPR 2018)",
          "href": "https://arxiv.org/abs/1712.00080"
        },
        {
          "label": "Classic computer vision paper: Determining Optical Flow (Horn and Schunck, Artificial Intelligence 1981)",
          "href": "https://doi.org/10.1016/0004-3702(81)90024-2"
        }
      ],
      "share": "ai/2026-12-19/en/"
    },
    {
      "id": "ai-2026-12-18",
      "period": "2026-12-18",
      "title": "Why so many electrons, and yet we can calculate them?",
      "category": "scientific-computing",
      "tags": [
        "q-chem"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-18-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-18-en.png",
          "alt": "On the left, the many-electron wavefunction Ψ needs three coordinates (x, y, z) for every electron, 3N variables in all. An arrow leads to the electron density ρ(x, y, z), drawn as a cloud around a molecule, with just 3 variables however many electrons there are (Hohenberg–Kohn, 1964). Below, Kohn–Sham (1965) exchange-correlation functionals climb from LDA to GGA (PBE) to hybrid (B3LYP), beside a medal for Kohn's 1998 Nobel Prize in Chemistry.",
          "caption": "DFT trades the 3N-variable wavefunction for an electron density of just three variables."
        },
        {
          "type": "text",
          "text": "A water molecule has 10 electrons—directly solving would require 30 spatial variables. Benzene would need 126. If each electron moves randomly, how do we handle it? The answer: we don’t track position. We track electron density."
        },
        {
          "type": "text",
          "text": "DFT shows electron behavior is fully determined by density—electrons per unit volume. Instead of solving complex multi-electron equations, DFT uses a 3D density function. This reduces computation from explosive to linear growth, enabling simulations from water to metals without computer crash."
        },
        {
          "type": "text",
          "text": "Water’s 10 electrons need 30 spatial variables in full wavefunction calculations. With density, only 3 are needed. This boost—hundreds of times faster—matters most for large molecules, directly affecting stability and accuracy. Studies must specify the functional and basis set."
        }
      ],
      "links": [
        {
          "label": "Wikipedia: Density functional theory",
          "href": "https://en.wikipedia.org/wiki/Density_functional_theory"
        },
        {
          "label": "Recent research: A convex universal functional for Gross--Oliveira--Kohn ensemble density functional theory: duality, lower semicontinuity and Kohn--Sham scheme (arXiv preprint, 2026-12-17)",
          "href": "https://arxiv.org/abs/2612.28695"
        }
      ],
      "share": "ai/2026-12-18/en/"
    },
    {
      "id": "ai-2026-12-17",
      "period": "2026-12-17",
      "title": "Can a Wrong Character on a License Plate Still Make It Valid?",
      "category": "computer-vision",
      "tags": [
        "metrics",
        "itri"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-17-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-17-en.png",
          "alt": "The license plate ABC-1234, 8 characters, is read by OCR as A8C-123: B is substituted by 8 (S) and the last 4 is deleted (D). CER = (1 + 1 + 0) ÷ 8 = 25%; a note adds that even one wrong character, a CER of 12.5%, makes the plate read unusable.",
          "caption": "A license plate misread by OCR, scored with the character error rate."
        },
        {
          "type": "text",
          "text": "One wrong character on a license plate makes the whole document invalid. But how do we know the result is truly correct? A single error is 12.5% CER—still wrong—or completely invalid?"
        },
        {
          "type": "text",
          "text": "Edit distance turns errors into operations: replace, delete, insert. Character Error Rate (CER) is total operations divided by correct characters. For ABC-1234 to A8C-123, one replace (B→8) and one delete (4) give 2 operations. CER = 2÷8 = 25%. Yet one wrong character can still break validity in critical cases."
        },
        {
          "type": "text",
          "text": "Correct plate: ABC-1234 (8 chars). Recognized as A8C-123: one replace (B→8), one delete (4). CER = 2÷8 = 25%. But the result is invalid—last digit missing. In license plates or barcodes, low CER doesn't mean valid if the sequence is broken."
        }
      ],
      "links": [
        {
          "label": "Wikipedia: Word error rate",
          "href": "https://en.wikipedia.org/wiki/Word_error_rate"
        },
        {
          "label": "Classic computer vision paper: An End-to-End Trainable Neural Network for Image-based Sequence Recognition and Its Application to Scene Text Recognition (Shi et al., TPAMI 2017)",
          "href": "https://arxiv.org/abs/1507.05717"
        }
      ],
      "share": "ai/2026-12-17/en/"
    },
    {
      "id": "ai-2026-12-16",
      "period": "2026-12-16",
      "title": "How Do Images and Text 'Match'?",
      "category": "language-multimodal",
      "tags": [
        "eslite"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-16-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-16-en.png",
          "alt": "A 4 × 4 grid scores four images (dog, cat, car, tree) against four captions; the 4 matching pairs on the diagonal are green checks and the 12 mismatches are red crosses. Cards read: N matching pairs, raise similarity; N² − N mismatches, lower similarity; CLIP was trained on about 400 million web image–text pairs.",
          "caption": "In a batch of N = 4 image–text pairs, contrastive learning raises similarity for 4 matches and lowers it for 12 mismatches."
        },
        {
          "type": "text",
          "text": "Have you ever searched for 'a dog' and got a cat image? CLIP's secret: aligning images and text in the digital world."
        },
        {
          "type": "text",
          "text": "CLIP converts both images and text into numerical vectors. It trains two models—one for images, one for text—using a large number of online image-text pairs. Paired vectors get closer, unpaired ones get farther. This puts images and text in the same space, enabling mutual understanding."
        },
        {
          "type": "text",
          "text": "CLIP trains on about 400 million image-text pairs, aligning image and text vectors. If prompted with 'a photo of a dog', it picks the most similar image. If prompted with 'a photo of a small animal', it might pick a cat—showing it struggles with fine details like species, requiring careful prompt design."
        }
      ],
      "links": [
        {
          "label": "Radford et al.: Learning Transferable Visual Models From Natural Language Supervision (CLIP, 2021)",
          "href": "https://arxiv.org/abs/2103.00020"
        },
        {
          "label": "Classic computer vision paper: A Simple Framework for Contrastive Learning of Visual Representations (Chen et al., ICML 2020)",
          "href": "https://arxiv.org/abs/2002.05709"
        },
        {
          "label": "Community discussion on Hugging Face Daily Papers",
          "href": "https://huggingface.co/papers/2002.05709"
        }
      ],
      "share": "ai/2026-12-16/en/"
    },
    {
      "id": "ai-2026-12-15",
      "period": "2026-12-15",
      "title": "What Did the Model Learn? Too Much Detail?",
      "category": "ml-foundations",
      "tags": [
        "training"
      ],
      "blocks": [
        {
          "type": "audio",
          "src": "media/podcasts/2026-12-15-en.m4a",
          "caption": "Podcast · An AI conversation about this article and its further reading, made with NotebookLM"
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-15-en.png",
          "alt": "A chart of error against training time: training error keeps falling while validation error falls and then rises, and the point where the two curves part is marked 'overfitting begins'. Beside it, three cards say the training set learns the parameters, the validation set picks the model and when to stop, and the test set is used once, at the very end.",
          "caption": "Training error keeps falling while validation error turns back up where overfitting begins, and each data split has its own job."
        },
        {
          "type": "text",
          "text": "It performs perfectly on training data but fails on new data—not because it's dumb, but because it memorized noise and details. When training error drops but validation error rises, overfitting has occurred."
        },
        {
          "type": "text",
          "text": "Overfitting happens when a model memorizes training details and noise, performing well only on training data and collapsing on new data. Compare training and validation errors: if training error decreases but validation error increases, overfitting has started—training should stop and adjust."
        },
        {
          "type": "text",
          "text": "After 20 rounds: training error 8%, validation error 12%. After 50 rounds: training error 1%, validation error jumps to 19%. The gap grows from 4 to 18 percentage points—clear overfitting. Stopping at round 20 and selecting that model ensures stable performance on new data."
        }
      ],
      "links": [
        {
          "label": "scikit-learn documentation: Common pitfalls and data leakage",
          "href": "https://scikit-learn.org/stable/common_pitfalls.html"
        },
        {
          "label": "Classic computer vision paper: ImageNet Classification with Deep Convolutional Neural Networks (Krizhevsky et al., NeurIPS 2012)",
          "href": "https://papers.nips.cc/paper_files/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html"
        }
      ],
      "share": "ai/2026-12-15/en/"
    },
    {
      "id": "ai-2026-12-14",
      "period": "2026-12-14",
      "title": "Two boxes overlap—count as one or two?",
      "category": "computer-vision",
      "tags": [
        "metrics",
        "itri"
      ],
      "blocks": [
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-14-en.png",
          "alt": "A blue prediction box and a green ground-truth box, each of area 100, overlap in an amber area of 50; IoU = 50 ÷ (100 + 100 − 50) = 50 ÷ 150 ≈ 0.33, below the 0.5 threshold, so the prediction counts as wrong. Beside it, NMS keeps the top-scoring box around a plastic bottle and drops two overlapping boxes whose IoU with it is over the threshold, often about 0.5.",
          "caption": "IoU of two overlapping boxes, and NMS keeping one box per object."
        },
        {
          "type": "text",
          "text": "On a conveyor belt, two bottles touch—but the model sees only one. How does it tell if they're separate objects or just overlapping? When detection boxes overlap, should they count as one or two? This affects whether key objects are missed."
        },
        {
          "type": "text",
          "text": "IoU (intersection over union) measures overlap between boxes. High IoU means the model treats them as one object. NMS sorts boxes by confidence, keeps the highest-scoring one, and removes others overlapping beyond a threshold, preventing one object from being detected multiple times."
        },
        {
          "type": "text",
          "text": "Two predicted boxes of area 100 overlap by 50: IoU = 50 ÷ 150 ≈ 0.33. At an NMS threshold of 0.5, both stay; at 0.3, they count as duplicates and only the higher-scoring one is kept. Too low, and two neighboring objects can merge into one, a missed detection; too high, and one object keeps several boxes, adding false positives."
        }
      ],
      "links": [
        {
          "label": "PyTorch torchvision documentation: the nms operator",
          "href": "https://pytorch.org/vision/stable/generated/torchvision.ops.nms.html"
        },
        {
          "label": "Recent research: Monolithic Graph Optimization and Co-Design for FPGA Vision Inference (arXiv preprint, 2026-12-10)",
          "href": "https://arxiv.org/abs/2612.17629"
        }
      ],
      "share": "ai/2026-12-14/en/"
    },
    {
      "id": "ai-2026-12-13",
      "period": "2026-12-13",
      "title": "Spam Filtering: Precision vs Recall",
      "category": "ml-foundations",
      "tags": [
        "metrics"
      ],
      "blocks": [
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-13-en.png",
          "alt": "A spam filter flags 40 emails: 30 are spam and 10 are normal, while 20 spam emails slip past. Precision is 75% and recall is 60%.",
          "caption": "How many flagged emails really are spam (precision), and how much of all the spam was caught (recall)."
        },
        {
          "type": "text",
          "text": "In 1,000 emails, 50 are spam. Filter mislabels 10 normal ones as spam and misses 20 real spam. Is the filter too strict or too loose?"
        },
        {
          "type": "text",
          "text": "Precision asks: How many of the flagged emails are actually spam? Recall asks: What fraction of real spam is caught? These trade off—choose based on the goal."
        },
        {
          "type": "text",
          "text": "With 1,000 emails and 50 spam, filter flags 40. Of those, 30 are real spam. Precision: 30÷40=75%. Recall: 30÷50=60%. False positives annoy users; missed spam creates risk. Recommend content? Prioritize precision. Quality control? Prioritize recall."
        }
      ],
      "links": [
        {
          "label": "scikit-learn documentation: Precision-Recall example and definitions",
          "href": "https://scikit-learn.org/stable/auto_examples/model_selection/plot_precision_recall.html"
        },
        {
          "label": "Recent research: Precision--Recall Trade-off on the Inference Level for LLMs in Grammatical Error Correction (arXiv preprint, 2026-10-30)",
          "href": "https://arxiv.org/abs/2610.41698"
        }
      ],
      "share": "ai/2026-12-13/en/"
    },
    {
      "id": "ai-2026-12-12",
      "period": "2026-12-12",
      "title": "Can AI follow a hockey replay in reverse?",
      "category": "computer-vision",
      "tags": [
        "simplylive"
      ],
      "blocks": [
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-12-en.png",
          "alt": "A ball moves from left to right across a court in 0.25 seconds, shown to Qwen3.5-27B in four ways: the first and last frames joined side by side (both directions correct 50.3% of the time), the two frames as separate images (49.8%), video at 8 frames per second, with frames at 0, 125 and 250 ms (34.5%), and video at 16 frames per second, with a frame every 62.5 ms (36.6%).",
          "caption": "What the model sees of the same clip in each input format, and how often it answered both the forward and reverse questions correctly. Drawn from Table 3(c) of the VideoDelta preprint.",
          "width": 600
        },
        {
          "type": "text",
          "text": "A puck skims past a player’s skate. Slow the replay down and it’s easy to recognize a hockey game. The harder question is whether, in that instant, the puck and the skate were getting closer together or farther apart. At SimplyLive, Hector worked on real-time slow motion and tools for reviewing offside plays in hockey. Both projects raise the same question. How can we tell whether a vision system understands the order in which things happen?"
        },
        {
          "type": "text",
          "text": "At CVPR in 2025, MotionBench grouped questions about fine-grained motion into six categories. On December 6, 2026, Kuniaki Saito, Risa Shinoda and Yoichi Sato posted their VideoDelta preprint on arXiv. They showed vision-language models changes that typically unfold in less than a second. For each change, they asked what happened, reversed the sequence and asked again. A model earned credit only if it answered both questions correctly. A model that tends to guess “closer” might get the forward question right by chance. The reverse question exposes that habit."
        },
        {
          "type": "text",
          "text": "Table 3(c) compares four ways to show Qwen3.5-27B the same visual change. With the first and last frames placed side by side, the model answered both questions correctly 50.3% of the time. With the two frames supplied as separate images, it scored 49.8%. Video sampled at 8 frames per second scored 34.5%, rising to 36.6% at 16 frames per second. On these questions, the model scored 15.8 percentage points higher with two frames side by side than with the 8 fps clip. The benchmark measures how well the model answers questions about visual change. Its accuracy on hockey offside calls would need a separate test."
        },
        {
          "type": "text",
          "text": "A broadcast team could try a small version of this experiment. Keep the original high-speed footage and select clips in which the puck and a skate move toward or away from each other. Ask two annotators to review each clip independently, both forward and backward. Then give the model the same clips and flag the plays where people can tell the direction but the model gets the reverse question wrong. The engineers would have a concrete set of replays to examine frame by frame for gaps in sampling, an obstructed view or a preference for particular words describing direction."
        }
      ],
      "links": [
        {
          "label": "Saito, Shinoda and Sato · VideoDelta preprint and submission history",
          "href": "https://arxiv.org/abs/2612.10121"
        },
        {
          "label": "VideoDelta full text · Input formats in Table 3(c)",
          "href": "https://arxiv.org/html/2612.10121v1"
        },
        {
          "label": "MotionBench · An earlier benchmark for fine-grained motion understanding (CVPR 2025)",
          "href": "https://openaccess.thecvf.com/content/CVPR2025/papers/Hong_MotionBench_Benchmarking_and_Improving_Fine-grained_Video_Motion_Understanding_for_Vision_CVPR_2025_paper.pdf"
        }
      ],
      "share": "ai/2026-12-12/en/"
    }
  ]
}
;

for (const [locale, title] of [["zh-Hant", "與 AI 的探索"], ["en", "Exploring with AI"]]) {
  window.fieldnotesChapters[locale]["education-research"].groups.unshift({
    title, fields: {}, linkTabs: true, collapseLines: 3, records: window.fieldnotesAIArticles[locale],
    categories: window.fieldnotesAICategories, tags: window.fieldnotesAITags,
  });
}
