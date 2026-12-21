"use strict";

// The categories and tags of "Exploring with AI" (ai-explorations.js).
// Each article sits in one category ("category"), the field it belongs to, and is listed under it.
// "formerly" keeps the addresses of earlier categories working (#chapter/<chapter>/ai-category-<key>).
// A category shows once an article is in it.
// scripts/research reads this file too: after each "=", keep it JSON (double quotes, no comments).
window.fieldnotesAICategories = [
  {"key": "ml-foundations", "en": "ML foundations", "zh-Hant": "機器學習基礎", "formerly": ["fundamentals"]},
  {"key": "computer-vision", "en": "Computer vision", "zh-Hant": "電腦視覺", "formerly": ["applications"]},
  {"key": "language-multimodal", "en": "Language & multimodal", "zh-Hant": "語言與多模態"},
  {"key": "scientific-computing", "en": "Scientific computing", "zh-Hant": "科學計算"}
]
;

// An article can also carry tags ("tags"), threads that run across the categories. A topic tag lists its
// articles beside the categories, whatever their category. An experience tag ("record") links to the
// entry of Hector's work or research that the article draws on (#chapter/<record>).
window.fieldnotesAITags = [
  {"key": "metrics", "en": "Evaluation metrics", "zh-Hant": "評估指標"},
  {"key": "training", "en": "Training & optimization", "zh-Hant": "訓練與最佳化"},
  {"key": "eslite", "en": "eslite", "zh-Hant": "誠品", "record": "work/eslite"},
  {"key": "simplylive", "en": "SimplyLive", "zh-Hant": "SimplyLive", "record": "work/simplylive"},
  {"key": "itri", "en": "ITRI", "zh-Hant": "工研院", "record": "work/itri"},
  {"key": "q-chem", "en": "Q-Chem", "zh-Hant": "Q-Chem", "record": "education-research/q-chem-5"},
  {"key": "nogle", "en": "Nogle", "zh-Hant": "Nogle", "record": "work/nogle"},
  {"key": "igs", "en": "IGS", "zh-Hant": "鈊象電子", "record": "work/igs"}
]
;
