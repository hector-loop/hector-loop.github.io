"use strict";

window.fieldnotesAIArticles = {
  "zh-Hant": [
    {
      "id": "ai-2026-12-12",
      "tab": "2026-12-12",
      "period": "2026-12-12",
      "title": "把冰球畫面倒著放，AI 還看得懂嗎？",
      "blocks": [
        {
          "type": "text",
          "text": "冰球擦過冰刀的一瞬間，AI 看得出球是靠近還是遠離嗎？VideoDelta 預印本把同一段變化正放、倒放各問一次，兩題都對才得分：Qwen3.5-27B 看首末兩格並排是 50.3%，看每秒 8 格的影片反而只有 34.5%。"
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
      ],
      "share": "ai/2026-12-12/zh-Hant/"
    }
  ],
  "en": [
    {
      "id": "ai-2026-12-12",
      "tab": "2026-12-12",
      "period": "2026-12-12",
      "title": "Can AI follow a hockey replay in reverse?",
      "blocks": [
        {
          "type": "text",
          "text": "Can AI tell whether a puck is moving toward a skate or away from it? The VideoDelta preprint asks about each change forward and in reverse. Qwen3.5-27B got both right 50.3% of the time from two frames side by side, but only 34.5% from 8 fps video."
        },
        {
          "type": "image",
          "src": "media/ai-explorations/2026-12-12-en.png",
          "alt": "Qwen3.5-27B’s paired accuracy on VideoDelta was 50.3% with the first and last frames side by side, 49.8% with separate images, 34.5% with video at 8 fps and 36.6% with video at 16 fps.",
          "caption": "Four input formats for the same model. Paired accuracy counts a trial only when the model answers both the forward and reverse questions correctly. Chart redrawn from Table 3(c) of the VideoDelta preprint."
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
    title, fields: {}, linkTabs: true, collapseLines: 10, records: window.fieldnotesAIArticles[locale],
  });
}
