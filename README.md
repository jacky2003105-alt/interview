# 面試學習筆記

開啟 `index.html`，從課程下拉選單切換台大財金丙組專區、統計、回歸與時間數列、投資、財管、國際金融、衍生性商品、風管、IFRS 17／保險、個體、總體、貨銀、程式設計與近期時事。

- **面試速讀**：144 題可直接口述的完整擬答（含台大財金丙組專區 22 題）。每題先寫「考官想確認」與結論，再列推理步驟。預設顯示回答，可展開推理、數字例與追問，也可選單題或隱藏答案練習。
- **考古題導覽**：`question-bank.html` 按概念合併重複問法，將題型連到對應擬答；歷史題目與當期制度分開。
- **完整筆記**：保留回歸 38 節、衍生性商品 59 節、風險管理 25 節，整合 IFRS 17／ICS 31 節主題。公式使用隨附 KaTeX，不需外部網路。
- 新增科目提供「面試速讀／展開詳解」；原有四科完整筆記繼續保留。銀行經營與賽局為標示的延伸題。
- 相關題目提供跨課程連結，首頁提供保險面試的優先閱讀路徑。
- `pdf/跨課程_面試擬答與解析.pdf` 為 144 題的回答及解析；`insurance/pdf/IFRS17_ICS_整合筆記.pdf` 為更新後的完整 IFRS 筆記。舊版四門課 PDF 與各課既有 PDF 保留作歷史版本；首頁下載連結指向最新版跨課程題庫。

## 推送

這個資料夾就是網站的 Git 工作目錄。檢視變更後，在 GitHub Desktop 填寫摘要、Commit，再按 Push origin。GitHub Pages 若已設為從這個分支根目錄發布，推送後即可沿用原本設定。這次未代為提交或推送。

## 後續編輯

速讀文字來源在 `content/*.md`，IFRS 完整筆記來源在 `content/insurance-notes.md`。改完後執行 `python3 tools/build_interviews.py`（需安裝 `markdown` 套件），產出的 HTML 已可直接發布。建議閱讀順序由 `content/reading-order.json` 決定，題目原始識別碼保留，畫面與 PDF 依閱讀順序排列。共同樣式與操作在 `shared/`。其他三門課的完整筆記目前是既有靜態 HTML，請保留其圖、公式和本機資源。

PDF 建議用 `tools/export_pdf_single.cjs` 一次輸出：每題一頁、頁高依內容，字型只嵌入一次（約 6 MB）。執行前用 `PREVIEW_URL` 指定本網站預覽網址，Linux 另以 `CHROME_PATH` 指定瀏覽器。`shared/pdf-font.ttf` 是依全部頁面用字從 Noto Sans CJK TC 取的子集，新增內容出現新字時要重新取子集。舊工具 `tools/export_pdf.cjs` 以本機 Chromium 列印，各題／節一頁。需 Playwright，使用 `PREVIEW_URL` 指定本網站預覽網址，`PDF_TMP` 指定暫存頁路徑，再用 `tools/merge_pdfs.py` 合併。內容更新後請同步重新輸出 PDF。只更新擬答時，輸出與合併兩步皆設定 `ANSWERS_ONLY=1`，保留未改動的 IFRS 完整筆記 PDF。

內容查核日：2026/11/04。制度與時事附官方或公司原始來源；教學數值範例不代表個人已完成的專案經驗。外部文獻連結需要網路。
