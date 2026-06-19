import os
import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QProgressBar, QComboBox, QFileDialog, QMessageBox)
from PySide6.QtCore import QThread, Signal, Slot, QRunnable, QThreadPool
from PySide6.QtGui import QFont, QPalette, QColor
from yt_dlp import YoutubeDL
import yt_dlp
import yt_dlp.update

# 1. 建立背景下載執行緒，避免 UI 卡死
class DownloadWorker(QThread):
    progress_signal = Signal(float)  # 用來傳遞進度百分比
    status_signal = Signal(str)      # 用來傳遞狀態文字
    finished_signal = Signal(bool, str) # 傳遞成功與否及結果訊息

    def __init__(self, url, output_dir, ffmpeg_dir, quality):
        super().__init__()
        self.url = url
        self.output_dir = output_dir
        self.ffmpeg_dir = ffmpeg_dir
        self.quality = quality

    def run(self):
        # 內部進度鉤子
        def progress_hook(d):
            if d['status'] == 'downloading':
                # 提取進度浮點數 (例如 45.2)
                total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
                downloaded = d.get('downloaded_bytes', 0)
                if total > 0:
                    percent = (downloaded / total) * 100
                    self.progress_signal.emit(percent)
                    self.status_signal.emit(f"下載中... {percent:.1f}%")
            elif d['status'] == 'finished':
                self.progress_signal.emit(95.0) # 下載完成，預留 5% 給轉碼
                self.status_signal.emit("音訊下載完成，正在轉碼 MP3...")

        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': os.path.join(self.output_dir, '%(title)s.%(ext)s'),
            'ffmpeg_location': self.ffmpeg_dir,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': self.quality,
            }],
            'progress_hooks': [progress_hook],
            'quiet': True # 讓終端機安靜，專注於 UI 輸出
        }

        try:
            with YoutubeDL(ydl_opts) as ydl:
                ydl.download([self.url])
            self.progress_signal.emit(100.0)
            self.finished_signal.emit(True, "轉換成功！檔案已儲存。")
        except Exception as e:
            self.finished_signal.emit(False, str(e))

# --- 建立一個專門負責檢查更新的 Worker ---
class UpdateWorker(QRunnable):
    def __init__(self, status_callback):
        super().__init__()
        self.status_callback = status_callback

    def run(self):
        try:
            self.status_callback("正在檢查下載核心更新...")
            
            # 建立一個最陽春的 ytdl 物件來執行更新
            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                # 呼叫 yt-dlp 內建的自我更新機制
                # 它會自動連到 GitHub 檢查有沒有最新版本，有的話會自動下載並替換
                res = yt_dlp.update.update_self(ydl)
                
                if res:
                    self.status_callback("下載核心已成功更新至最新版！")
                else:
                    self.status_callback("準備就緒 (核心已是最新狀態)")
        except Exception as e:
            # 即使更新失敗（例如沒網路），也安靜地跳過，不要跳報錯視窗嚇到長輩
            print(f"自動更新失敗(可能無網路): {e}")
            self.status_callback("準備就緒")

# 2. 主視窗介面設計
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YouTube to MP3 轉換器 Pro")
        self.resize(600, 350)
        self.setup_paths()
        self.init_ui()

        # ✨ 關鍵：介面初始化完後，立刻觸發背景自動更新
        self.check_core_update()

    def check_core_update(self):
        # 利用 Qt 的執行緒池，在背景偷偷執行更新檢查，完全不卡住長輩操作
        worker = UpdateWorker(self.update_status_from_thread)
        QThreadPool.globalInstance().start(worker)

    def update_status_from_thread(self, text):
        # 建立一個安全跨執行緒修改 UI 文字的輔助
        # 這裡會把更新狀態顯示在視窗最下方的狀態欄
        from PySide6.QtCore import QMetaObject, Q_ARG, Qt
        QMetaObject.invokeMethod(self.status_label, "setText", 
                                 Qt.QueuedConnection, 
                                 Q_ARG(str, f"狀態: {text}"))

    def setup_paths(self):
        # 自動偵測路徑
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.ffmpeg_dir = os.path.join(self.current_dir, 'bin')
        # 預設儲存路徑為使用者的「音樂」資料夾
        self.default_output_dir = os.path.join(os.path.expanduser('~'), 'Music')

    def init_ui(self):
        # 設定深色主題風格 (Dark Mode UI)
        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e1e; }
            QLabel { color: #ffffff; font-size: 14px; font-family: 'Microsoft JhengHei'; }
            
            /* ✨ 強迫讓彈出訊息視窗 (QMessageBox) 裡面的文字保持黑色，方便長輩閱讀 */
            QMessageBox QLabel { color: #000000; font-size: 14px; font-family: 'Microsoft JhengHei'; }
            QMessageBox QPushButton { background-color: #e1e1e1; color: #000000; border: 1px solid #ababab; }
            QMessageBox QPushButton:hover { background-color: #d1d1d1; }

            QLineEdit { background-color: #2d2d2d; color: #ffffff; border: 1px solid #555555; border-radius: 4px; padding: 6px; font-size: 13px; }
            QPushButton { background-color: #007acc; color: white; border: none; border-radius: 4px; padding: 8px 15px; font-size: 13px; font-weight: bold; }
            QPushButton:hover { background-color: #0098ff; }
            QPushButton:pressed { background-color: #005999; }
            QPushButton:disabled { background-color: #555555; color: #aaaaaa; }
            QComboBox { background-color: #2d2d2d; color: white; border: 1px solid #555555; border-radius: 4px; padding: 5px; }
            QProgressBar { border: 1px solid #555555; border-radius: 4px; text-align: center; color: white; background-color: #2d2d2d; }
            QProgressBar::chunk { background-color: #4CAF50; width: 10px; }
        """)

        # 主佈局容器
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(25, 25, 25, 25)

        # 標題
        title_label = QLabel("🎵 YouTube 轉 MP3 單機版工具")
        title_label.setFont(QFont("Microsoft JhengHei", 16, QFont.Bold))
        main_layout.addWidget(title_label)

        # 網址輸入區
        url_label = QLabel("請輸入 YouTube 影片網址 :")
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://www.youtube.com/watch?v=...")
        main_layout.addWidget(url_label)
        main_layout.addWidget(self.url_input)

        # 儲存路徑選擇區
        path_label = QLabel("儲存路徑 :")
        path_layout = QHBoxLayout()
        self.path_input = QLineEdit(self.default_output_dir)
        self.btn_browse = QPushButton("📁 瀏覽")
        self.btn_browse.clicked.connect(self.browse_folder)
        path_layout.addWidget(self.path_input)
        path_layout.addWidget(self.btn_browse)
        main_layout.addWidget(path_label)
        main_layout.addLayout(path_layout)

        # 音質與下載按鈕區
        setting_layout = QHBoxLayout()
        quality_label = QLabel("音質設定 :")
        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["320k (高音質)", "192k (標準)", "128k (低容量)"])
        
        self.btn_start = QPushButton("🚀 開始轉換")
        self.btn_start.clicked.connect(self.start_conversion)
        
        setting_layout.addWidget(quality_label)
        setting_layout.addWidget(self.quality_combo)
        setting_layout.addStretch()
        setting_layout.addWidget(self.btn_start)
        main_layout.addLayout(setting_layout)

        # 狀態與進度條
        self.status_label = QLabel("狀態: 準備就緒")
        self.status_label.setStyleSheet("color: #aaaaaa; font-size: 12px;")
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        
        main_layout.addWidget(self.status_label)
        main_layout.addWidget(self.progress_bar)

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "選擇儲存資料夾", self.path_input.text())
        if folder:
            self.path_input.setText(folder)

    def start_conversion(self):
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "提示", "請先輸入 YouTube 網址！")
            return

        # 鎖定 UI 避免重複點擊
        self.btn_start.setEnabled(False)
        self.url_input.setEnabled(False)
        self.btn_browse.setEnabled(False)
        
        # 解析音質參數
        quality_map = {"320k (高音質)": "320", "192k (標準)": "192", "128k (低容量)": "128"}
        selected_quality = quality_map[self.quality_combo.currentText()]

        # 建立並啟動背景執行緒
        self.worker = DownloadWorker(
            url=url,
            output_dir=self.path_input.text(),
            ffmpeg_dir=self.ffmpeg_dir,
            quality=selected_quality
        )
        
        # 連接訊號與槽函數 (Signals & Slots)
        self.worker.progress_signal.connect(self.update_progress)
        self.worker.status_signal.connect(self.update_status)
        self.worker.finished_signal.connect(self.conversion_finished)
        
        self.worker.start()

    @Slot(float)
    def update_progress(self, val):
        self.progress_bar.setValue(int(val))

    @Slot(str)
    def update_status(self, text):
        self.status_label.setText(f"狀態: {text}")

    @Slot(bool, str)
    def conversion_finished(self, success, message):
        # 解鎖 UI
        self.btn_start.setEnabled(True)
        self.url_input.setEnabled(True)
        self.btn_browse.setEnabled(True)
        
        if success:
            self.status_label.setText("狀態: 轉換完成！")
            QMessageBox.information(self, "成功", "MP3 轉換成功！")
            self.url_input.clear()
            self.progress_bar.setValue(0)
        else:
            self.status_label.setText("狀態: 發生錯誤。")
            QMessageBox.critical(self, "錯誤", f"轉換失敗，原因：\n{message}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())