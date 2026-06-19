import os
import sys
from yt_dlp import YoutubeDL

def test_download():
    # 測試下載一首音樂
    target_url = "https://music.youtube.com/watch?v=TX2Erxsw23I" # 可以換成你想測試的網址
    
    # 取得目前檔案的絕對路徑，並指向 bin 資料夾中的 ffmpeg
    current_dir = os.path.dirname(os.path.abspath(__file__))
    ffmpeg_dir = os.path.join(current_dir, 'bin')
    
    # 輸出的 MP3 想要放在哪裡（這裡設在專案目錄下的 output 資料夾）
    output_dir = os.path.join(current_dir, 'output')

    ydl_opts = {
        'format': 'bestaudio/best',                 # 只拿最好的音訊軌
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'), # 輸出路徑與檔名
        'ffmpeg_location': ffmpeg_dir,              # 告訴 yt-dlp 你的 ffmpeg 在哪裡
        'postprocessors': [{                        # 下載後端執行的轉碼動作
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '320',
        }],
    }

    print("開始解析並下載 YouTube 音訊...")
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([target_url])
    print(f"恭喜！轉換完成，請至 {output_dir} 查看 MP3 檔案。")

if __name__ == "__main__":
    test_download()


# import os
# from yt_dlp import YoutubeDL

# # 1. 測試直接印出，確認程式有活著
# print("============== 程式開始執行 ==============")

# target_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# current_dir = os.path.dirname(os.path.abspath(__file__))
# ffmpeg_dir = os.path.join(current_dir, 'bin')
# output_dir = os.path.join(current_dir, 'output')

# # 2. 自動建立 output 資料夾，避免 yt-dlp 因為權限沒建立成功
# if not os.path.exists(output_dir):
#     os.makedirs(output_dir)
#     print(f"已建立輸出資料夾：{output_dir}")

# ydl_opts = {
#     'format': 'bestaudio/best',
#     'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
#     'ffmpeg_location': ffmpeg_dir,
#     'postprocessors': [{
#         'key': 'FFmpegExtractAudio',
#         'preferredcodec': 'mp3',
#         'preferredquality': '320',
#     }],
# }

# print("正在發送請求給 YouTube，請稍候...")

# # 3. 用 try-except 包裹，抓出隱藏的報錯
# try:
#     with YoutubeDL(ydl_opts) as ydl:
#         ydl.download([target_url])
#     print("====== 轉換成功！ ======")
# except Exception as e:
#     print(f"❌ 發生錯誤了！錯誤訊息：{e}")