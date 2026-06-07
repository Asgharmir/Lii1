import os
import yt_dlp

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")

video_cache = {}

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text

    if "youtube.com" not in url and "youtu.be" not in url:
        await update.message.reply_text("لینک یوتیوب معتبر بفرست")
        return

    await update.message.reply_text("در حال دریافت اطلاعات ویدیو...")

    ydl_opts = {
        "quiet": True,
        "skip_download": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        title = info.get("title")
        duration = info.get("duration")
        thumbnail = info.get("thumbnail")

        video_cache[url] = info

        keyboard = [
            [
                InlineKeyboardButton("360p", callback_data=f"360|{url}"),
                InlineKeyboardButton("720p", callback_data=f"720|{url}"),
                InlineKeyboardButton("1080p", callback_data=f"1080|{url}"),
            ],
            [
                InlineKeyboardButton("MP3", callback_data=f"mp3|{url}")
            ]
        ]

        reply_markup = InlineKeyboardMarkup(keyboard)

        text = f"""
🎬 {title}

⏱ Duration: {duration} sec
"""

        await update.message.reply_photo(
            photo=thumbnail,
            caption=text,
            reply_markup=reply_markup
        )

    except Exception as e:
        await update.message.reply_text(f"خطا:\\n{e}")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data.split("|")
    quality = data[0]
    url = data[1]

    await query.message.reply_text("دانلود شروع شد...")

    try:

        if quality == "mp3":

            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': '%(title)s.%(ext)s',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            }

        else:

            ydl_opts = {
                'format': f'bestvideo[height<={quality}]+bestaudio/best',
                'merge_output_format': 'mp4',
                'outtmpl': '%(title)s.%(ext)s',
            }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        if quality == "mp3":
            filename = filename.rsplit(".", 1)[0] + ".mp3"

            await query.message.reply_audio(
                audio=open(filename, "rb")
            )

        else:

            mp4_file = filename.rsplit(".", 1)[0] + ".mp4"

            await query.message.reply_video(
                video=open(mp4_file, "rb")
            )

            filename = mp4_file

        os.remove(filename)

    except Exception as e:
        await query.message.reply_text(f"خطا:\\n{e}")

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link)
)

app.add_handler(
    CallbackQueryHandler(button_handler)
)

print("Bot Running...")
app.run_polling()
