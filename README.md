# 🎵 YouTube to MP3 Converter Pro (單機版)

這是一個專為長輩優化、具備現代感深色主題（Dark Mode）介面的 YouTube 轉 MP3 單機應用程式。採用 Python 的 `PySide6` (Qt) 刻劃流暢的 GUI 介面，並結合 `yt-dlp` 與 `FFmpeg` 實現高效、穩定的影音解析與轉碼。

### ✨ 核心特色
* **多執行緒技術：** 下載與轉碼在背景獨立執行，UI 介面流暢不卡死、不顯示「沒有回應」。
* **自動防呆機制：** 點擊下載後自動鎖定按鈕，防止長輩重複點擊導致系統崩潰。
* **長輩友善 UI：** 彈出視窗文字強制最佳化為高對比黑色，按鈕加大，轉換成功後自動清空輸入框。
* **免干擾自動更新：** 每次軟體啟動時，會自動在背景檢查並更新 `yt-dlp` 下載核心，永久對抗 YouTube 演算法改版。

---

## 📁 專案目錄結構

在開始執行或打包前，請確保你的專案目錄結構如下（`bin/` 資料夾需手動建立並放入 FFmpeg）：

```text
yt_to_mp3_app/
├── bin/
│   └── ffmpeg.exe       # Windows 環境必備 (Mac 請放對應的 ffmpeg 執行檔)
├── app-gui.py           # GUI 介面與主程式原始碼
├── requirements.txt     # 專案依賴套件清單
└── .gitignore           # Git 上傳忽略設定
```

---

## 🚀 開發者指南：本地端安裝與執行步驟

如果你想在本地端執行原始碼或進行二次開發，請依照以下步驟操作：

### 1. 建立並啟動虛擬環境 (venv)
打開終端機（Terminal）並切換至專案根目錄：
* **Mac / Linux:**
    ```bash
    source venv/Scripts/activate
    ```

### 2. 安裝依賴套件
確保終端機最左方出現 `(venv)` 字樣後，執行：
```bash
pip install -r requirements.txt
```

### 3. 置放 FFmpeg 執行檔
1. 前往 [FFmpeg 官網](https://ffmpeg.org/download.html) 下載適用於您作業系統的壓縮檔。
2. 解壓縮後，將 `bin` 目錄底下的 `ffmpeg.exe`（Windows）或 `ffmpeg`（Mac）複製到本專案的 `bin/` 資料夾中。

### 4. 啟動應用程式
```bash
python app-gui.py
```

### 5. 退出虛擬環境 (不開發時)
```bash
deactivate
```

---

## 📦 生產線指南：打包輸出為獨立單機軟體

如果要將程式提供給沒有安裝 Python 環境的長輩使用，請透過 `PyInstaller` 將專案封裝。

### 1. 安裝打包工具
確保在 `(venv)` 虛擬環境中，安裝 PyInstaller：
```bash
pip install pyinstaller
```

### 2. 執行打包指令
請根據你的作業系統複製對應的指令，在專案根目錄下執行：

* **🔹 Windows 系統 (輸出為 .exe)：**
    ```bash
    pyinstaller --noconfirm --onedir --windowed --add-data "bin;bin" --collect-data yt_dlp --name "YT_to_MP3_Converter" app-gui.py
    ```
* **🔹 Mac 系統 (輸出為 .app)：**
    ```bash
    pyinstaller --noconfirm --onedir --windowed --add-data "bin:bin" --collect-data yt_dlp --name "YT_to_MP3_Converter" app-gui.py
    ```

> **💡 打包參數核心解析：**
> * `--onedir`：將程式打包成一個內含依賴項的資料夾（極力推薦，方便後續手動維護核心）。
> * `--windowed`：執行軟體時自動隱藏黑色的 CMD 終端機視窗，只顯示 GUI。
> * `--add-data`：強迫將外部的 `bin/ffmpeg` 影音核心封裝進軟體包中。
> * `--collect-data yt_dlp`：完整收集 `yt-dlp` 內部子模組（含 update 機制），確保打包後自動更新不崩潰。

### 3. 取得成品
打包完成後（約需 1-2 分鐘），前往專案目錄下的 **`dist/YT_to_MP3_Converter/`** 資料夾：
* **Windows：** 在該資料夾內找到 `YT_to_MP3_Converter.exe`。
* **Mac：** 在該資料夾內找到 `YT_to_MP3_Converter.app`。

**將整個 `YT_to_MP3_Converter` 資料夾壓縮成 .zip 檔**，即可直接發送給長輩雙擊使用！

---

## ⚠️ 法律與免責聲明 (Disclaimer)

本工具僅供技術交流、學術研究及個人合理使用（Fair Use）範圍。使用者下載影音內容時，請務必遵守 YouTube 服務條款（ToS）並尊重原創作者之智慧財產權。請勿將本工具用於任何商業盈利行為，因使用本工具衍生之任何法律責任，皆由使用者自行承擔。