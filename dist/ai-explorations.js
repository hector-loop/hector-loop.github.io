"use strict";

window.fieldnotesAIArticles = [
  {
    "id": "ai-2026-12-12",
    "tab": "2026-12-12",
    "period": "2026-12-12",
    "title": "把冰球畫面倒著放，AI 還看得懂嗎？",
    "blocks": [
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
      },
      {
        "type": "image",
        "src": "media/ai-explorations/2026-12-12.png",
        "alt": "Qwen3.5-27B 在 VideoDelta 的成對答對率。首末兩格並排 50.3%，分開給兩張圖 49.8%，每秒 8 格影片 34.5%，每秒 16 格影片 36.6%。",
        "caption": "同一模型的四種輸入方式。「成對答對率」要求同一段變化正放、倒放兩題都答對。依 VideoDelta 預印本表 3(c) 重繪。"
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
    ]
  }
]
;

for (const [locale, title] of [["zh-Hant", "與 AI 的探索"], ["en", "Exploring with AI · 繁體中文"]]) {
  window.fieldnotesChapters[locale]["education-research"].groups.unshift({
    title, fields: {}, records: window.fieldnotesAIArticles,
  });
}
