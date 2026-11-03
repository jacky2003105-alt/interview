# 衍生性金融商品整合筆記

直接開啟 index.html 可離線閱讀。公式、字型與圖形均已打包，外部參考文獻連結需要網路。

## GitHub Pages

1. 將本資料夾內的 index.html、assets、pdf、README.md 與 .nojekyll 上傳至儲存庫根目錄。
2. 在 GitHub Settings → Pages 選擇由分支部署，選 main 與根目錄，再儲存。
3. 等待部署完成後開啟 Pages 網址。不要只上傳 HTML，否則字型與下載檔案會缺失。

若使用 docs 目錄部署，將上述完整內容放入 docs 並選該目錄。所有網站路徑均為相對路徑。

## 教學程式

下載 assets/code 整個資料夾。在 Python 虛擬環境中執行 `python -m pip install -r requirements.txt`，再以 Jupyter 開啟 derivatives.ipynb。模組亦可直接執行 `python derivatives.py`。公式採年為時間單位、連續利率及年化波動率，圖形與樣本是教學模型，沒有即時市場資料依賴。

## 閱讀

目錄跳轉至同一長頁的指定節；「隱藏答案」同時隱藏參考解答及解析。PDF 為各節完整單頁、可選取文字的整合版本。程式與公式為教學用途；契約條款與模型假設見正文。
