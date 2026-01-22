import os
import json
import logging
import asyncio
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ================= CONFIG =================
BOT_TOKEN = "8583968877:AAGh-PKkdsj-xGKrn7qogdm7gPr_7E9ZgZ0"
ADMIN_ID = 7624692476

# Channels - BOT MUST BE ADMIN IN THESE CHANNELS!
CHANNELS = [
    {"id": "-1003474958532", "name": "❤️𝐍𝐞𝐰 𝐋𝐞𝐚𝐤𝐞𝐝 𝟏❤️", "link": "https://t.me/+i8H3Jgm2M2o1MDU1"},
    {"id": "-1002427677675", "name": "🩷𝐕𝐢𝐫𝐚𝐥 𝐋𝐞𝐚𝐤𝐞𝐝 𝟐🩷", "link": "https://t.me/+ZUZ9j11Z7vxiMGZl"}
]

# Welcome photo URL (Telegram file_id or direct URL)
# Default photo - change to your own
WELCOME_PHOTO_URL = "https://i.ibb.co/Y78sMz8Q/IMG-20260122-154642-414.jpg"
# ==========================================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ================= VIDEO STORAGE =================
VIDEOS_FILE = "videos_data.txt"
DELETE_AFTER_HOURS = 2  # ✅ 2 hours baad delete

def save_video(file_id, caption=""):
    try:
        with open(VIDEOS_FILE, 'a', encoding='utf-8') as f:
            f.write(f"{file_id}|{caption}|{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        return True
    except Exception as e:
        logger.error(f"Save error: {e}")
        return False

def get_videos():
    videos = []
    try:
        if os.path.exists(VIDEOS_FILE):
            with open(VIDEOS_FILE, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and '|' in line:
                        parts = line.split('|', 2)
                        if len(parts) >= 2:
                            file_id, caption = parts[0], parts[1]
                            videos.append({"file_id": file_id, "caption": caption})
        return videos
    except Exception as e:
        logger.error(f"Load error: {e}")
        return []

# ================= AUTO DELETE FEATURE =================
async def delete_video_after_delay(context):
    """Delete video after 2 hours"""
    job_data = context.job.data
    try:
        await context.bot.delete_message(
            chat_id=job_data["chat_id"],
            message_id=job_data["message_id"]
        )
        logger.info(f"𝐕𝐢𝐝𝐞𝐨𝐬 𝐚𝐮𝐭𝐨-𝐝𝐞𝐥𝐞𝐭𝐞 𝐀𝐟𝐭𝐞𝐫 {DELETE_AFTER_HOURS} 𝐇𝐨𝐮𝐫𝐬⌛")
    except Exception as e:
        logger.error(f"Error deleting video: {e}")

# ================= STRONG VERIFICATION =================
async def check_user_joined(user_id, bot):
    """REAL channel membership check"""
    not_joined_channels = []
    
    for channel in CHANNELS:
        try:
            chat_member = await bot.get_chat_member(chat_id=channel["id"], user_id=user_id)
            
            if chat_member.status in ['member', 'administrator', 'creator']:
                logger.info(f"User {user_id} is member of {channel['name']}")
            else:
                logger.info(f"User {user_id} NOT member of {channel['name']} (status: {chat_member.status})")
                not_joined_channels.append(channel)
                
        except Exception as e:
            logger.error(f"Error checking {channel['name']}: {e}")
            not_joined_channels.append(channel)
    
    return not_joined_channels

# ================= START COMMAND WITH PHOTO =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    # Create buttons
    keyboard = [
        [
            InlineKeyboardButton(CHANNELS[0]["name"], url=CHANNELS[0]["link"]),
            InlineKeyboardButton(CHANNELS[1]["name"], url=CHANNELS[1]["link"])
        ],
        [InlineKeyboardButton("❤‍🔥𝐕𝐞𝐫𝐢𝐟𝐲 & 𝐖𝐚𝐭𝐜𝐡 𝐕𝐢𝐝𝐞𝐨𝐬", callback_data="check_membership")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    # Welcome message text
    welcome_text = f"""
🍂 𝐇𝐞𝐥𝐥𝐨 {user.first_name}! 👋. 

🌟 𝐉𝐨𝐢𝐧 𝐁𝐨𝐭𝐡 𝐂𝐡𝐚𝐧𝐧𝐞𝐥 🌹
🥵 𝟏𝟎𝟎𝟎+ 𝐕𝐢𝐫𝐚𝐥 𝐋𝐞𝐚𝐤𝐞𝐝 𝐌𝐦𝐬 💀
🌼 𝐂𝐥𝐢𝐜𝐤 𝐨𝐧 𝐕𝐞𝐫𝐢𝐟𝐲 & 𝐖𝐚𝐭𝐜𝐡 𝐕𝐢𝐝𝐞𝐨𝐬 ❤‍🔥"""
    
    try:
        # Try to send photo with caption
        await update.message.reply_photo(
            photo=WELCOME_PHOTO_URL,
            caption=welcome_text,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Photo error: {e}. Sending text only...")
        # Fallback to text only
        await update.message.reply_text(
            welcome_text,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

# ================= VERIFICATION CHECK =================
async def check_membership(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    bot = context.bot
    
    # Check if user has joined channels
    not_joined = await check_user_joined(user_id, bot)
    
    if not_joined:
        buttons = []
        for channel in not_joined:
            buttons.append([InlineKeyboardButton(f"Join {channel['name']}", url=channel["link"])])
        buttons.append([InlineKeyboardButton("🔄 Check Again", callback_data="check_membership")])
        
        # Try to edit caption if it's a photo message
        try:
            await query.edit_message_caption(
                caption=f"❌ **MEMBERSHIP REQUIRED**\n\n"
                       f"You need to join {len(not_joined)} channel(s):\n"
                       f"• " + "\n• ".join([ch['name'] for ch in not_joined]) + "\n\n"
                       f"Join then click 'Check Again'",
                reply_markup=InlineKeyboardMarkup(buttons),
                parse_mode='Markdown'
            )
        except:
            # If not photo message, edit text
            await query.edit_message_text(
                text=f"❌ **MEMBERSHIP REQUIRED**\n\n"
                     f"You need to join {len(not_joined)} channel(s):\n"
                     f"• " + "\n• ".join([ch['name'] for ch in not_joined]) + "\n\n"
                     f"Join then click 'Check Again'",
                reply_markup=InlineKeyboardMarkup(buttons),
                parse_mode='Markdown'
            )
        return
    
    # ✅ USER HAS JOINED ALL CHANNELS
    videos = get_videos()
    
    if not videos:
        try:
            await query.edit_message_caption(
                caption="📭 **No videos available yet!**\n\nPlease check back later.",
                parse_mode='Markdown'
            )
        except:
            await query.edit_message_text(
                text="📭 **No videos available yet!**\n\nPlease check back later.",
                parse_mode='Markdown'
            )
        return
    
    # Delete verification message
    await query.delete_message()
    
    # Send confirmation
    confirm_msg = await context.bot.send_message(
        user_id,
        f"✅𝐂𝐡𝐚𝐧𝐧𝐞𝐥 𝐉𝐨𝐢𝐧𝐞𝐝 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥𝐥𝐲.\n\n"
        f"🎬 **Sending {len(videos)} videos...**\n"
        f"⏰𝐕𝐢𝐝𝐞𝐨𝐬 𝐚𝐮𝐭𝐨-𝐝𝐞𝐥𝐞𝐭𝐞 𝐀𝐟𝐭𝐞𝐫 {DELETE_AFTER_HOURS} 𝐇𝐨𝐮𝐫𝐬.\n"
        "𝐏𝐥𝐞𝐚𝐬𝐞 𝐰𝐚𝐢𝐭 𝐒𝐞𝐧𝐝𝐢𝐧𝐠 𝐕𝐢𝐝𝐞𝐨𝐬🎥.",
        parse_mode='Markdown'
    )
    
    # Send all videos WITH AUTO-DELETE
    for i, video in enumerate(videos, 1):
        try:
            msg = await context.bot.send_video(
                chat_id=user_id,
                video=video["file_id"],
                caption=f"📹 **Video {i}/{len(videos)}**\n\n{video['caption']}\n\n"
                       f"⏰ Auto-deletes in {DELETE_AFTER_HOURS} hours",
                parse_mode='Markdown'
            )
            
            # ✅ SCHEDULE AUTO DELETE AFTER 2 HOURS
            context.job_queue.run_once(
                delete_video_after_delay,
                timedelta(hours=DELETE_AFTER_HOURS),
                data={
                    "chat_id": user_id,
                    "message_id": msg.message_id,
                    "video_number": i
                }
            )
            
            logger.info(f"Scheduled deletion for video {i} (message {msg.message_id})")
            await asyncio.sleep(2)  # Wait 2 seconds between videos
            
        except Exception as e:
            logger.error(f"Error sending video {i}: {e}")
            continue
    
    # Delete confirmation message
    try:
        await confirm_msg.delete()
    except:
        pass
    
    # Final message
    await context.bot.send_message(
        user_id,
        "✅𝐂𝐡𝐚𝐧𝐧𝐞𝐥 𝐉𝐨𝐢𝐧𝐞𝐝 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥𝐥𝐲🌺.\n\n"
        f"✅ {len(videos)} videos delivered\n"
        f"⏰𝐕𝐢𝐝𝐞𝐨𝐬 𝐚𝐮𝐭𝐨-𝐝𝐞𝐥𝐞𝐭𝐞 𝐀𝐟𝐭𝐞𝐫 {DELETE_AFTER_HOURS} 𝐇𝐨𝐮𝐫𝐬⌛.\n"
        "🙈𝐒𝐚𝐯𝐞 𝐚𝐥𝐥 𝐕𝐢𝐝𝐞𝐨𝐬🎥.",
        parse_mode='Markdown'
    )

# ================= UPLOAD SYSTEM =================
upload_states = {}

async def upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Upload video - 𝐀𝐝𝐦𝐢𝐧 𝐎𝐧𝐥𝐲 🕊"""
    
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Admin only!")
        return
    
    upload_states[update.effective_user.id] = "waiting_video"
    await update.message.reply_text(
        "📤 **Send video file (MP4, max 1000MB)**\n\n"
        f"⏰ Will auto-delete after {DELETE_AFTER_HOURS} hours for users"
    )

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle video upload"""
    
    user_id = update.effective_user.id
    
    if user_id in upload_states and upload_states[user_id] == "waiting_video":
        if update.message.video:
            # Check size (1000MB limit for Telegram bots)
            MAX_SIZE_MB = 1000
            if update.message.video.file_size > MAX_SIZE_MB * 1024 * 1024:
                size_mb = update.message.video.file_size / (1024 * 1024)
                await update.message.reply_text(
                    f"❌ **Video too large!**\n\n"
                    f"📊 Your video: {size_mb:.1f} MB\n"
                    f"📏 Max allowed: {MAX_SIZE_MB} MB\n\n"
                    "Please compress video and try again!",
                    parse_mode='Markdown'
                )
                return
            
            context.user_data['pending_video'] = update.message.video.file_id
            upload_states[user_id] = "waiting_caption"
            
            size_mb = update.message.video.file_size / (1024 * 1024)
            await update.message.reply_text(
                f"✅𝐕𝐢𝐝𝐞𝐨 𝐑𝐞𝐜𝐞𝐢𝐯𝐞𝐝 📩.\n\n"
                f"📊 Size: {size_mb:.1f} MB\n"
                f"⏱ Duration: {update.message.video.duration} seconds\n"
                f"⏰ Will auto-delete after {DELETE_AFTER_HOURS} hours\n\n"
                "𝐍𝐨𝐰 𝐒𝐞𝐧𝐝 𝐂𝐚𝐩𝐭𝐢𝐨𝐧 (𝐨𝐫 '𝐬𝐤𝐢𝐩'):",
                parse_mode='Markdown'
            )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle caption"""
    
    user_id = update.effective_user.id
    
    if user_id in upload_states and upload_states[user_id] == "waiting_caption":
        if 'pending_video' in context.user_data:
            caption = update.message.text.strip()
            
            if caption.lower() == 'skip':
                caption = f"Video {datetime.now().strftime('%H:%M')}"
            
            if save_video(context.user_data['pending_video'], caption):
                total = len(get_videos())
                await update.message.reply_text(
                    f"✅ 𝐕𝐢𝐝𝐞𝐨𝐬 𝐒𝐚𝐯𝐞𝐝 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥𝐥𝐲❤‍🔥\n\n"
                    f"📝 𝐂𝐚𝐩𝐭𝐢𝐨𝐧: {caption}\n"
                    f"📁 𝐓𝐨𝐭𝐚𝐥 𝐕𝐢𝐝𝐞𝐨𝐬: {total}\n"
                    f"⏰ 𝐕𝐢𝐝𝐞𝐨𝐬 𝐚𝐮𝐭𝐨-𝐝𝐞𝐥𝐞𝐭𝐞 𝐀𝐟𝐭𝐞𝐫: {DELETE_AFTER_HOURS} 𝐇𝐨𝐮𝐫𝐬⌛\n\n"
                    "Users will see this video after verification.",
                    parse_mode='Markdown'
                )
            
            # Cleanup
            del upload_states[user_id]
            del context.user_data['pending_video']

# ================= ADMIN COMMANDS =================
async def videos_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    
    videos = get_videos()
    await update.message.reply_text(
        f"📹 𝐓𝐨𝐭𝐚𝐥 𝐕𝐢𝐝𝐞𝐨𝐬: {len(videos)}\n"
        f"⏰ 𝐕𝐢𝐝𝐞𝐨 𝐚𝐮𝐭𝐨-𝐝𝐞𝐥𝐞𝐭𝐞 𝐀𝐟𝐭𝐞𝐫: {DELETE_AFTER_HOURS} hours",
        parse_mode='Markdown'
    )

async def clear_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    
    try:
        if os.path.exists(VIDEOS_FILE):
            os.remove(VIDEOS_FILE)
            await update.message.reply_text("✅𝐀𝐥𝐥 𝐯𝐢𝐝𝐞𝐨𝐬 𝐜𝐥𝐞𝐚𝐫𝐞𝐝 𝐟𝐫𝐨𝐦 𝐝𝐚𝐭𝐚𝐛𝐚𝐬𝐞!")
        else:
            await update.message.reply_text("📭 No videos to clear!")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

async def test_verification(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Test verification - 𝐀𝐝𝐦𝐢𝐧 𝐎𝐧𝐥𝐲 🕊"""
    if update.effective_user.id != ADMIN_ID:
        return
    
    # Test with admin's own ID
    not_joined = await check_user_joined(ADMIN_ID, context.bot)
    
    if not not_joined:
        await update.message.reply_text("😍𝐘𝐨𝐮 𝐡𝐚𝐯𝐞 𝐣𝐨𝐢𝐧𝐞𝐝 𝐚𝐥𝐥 𝐜𝐡𝐚𝐧𝐧𝐞𝐥𝐬!")
    else:
        await update.message.reply_text(
            f"❤️‍🔥 𝐘𝐨𝐮 𝐍𝐞𝐞𝐝 𝐭𝐨 𝐉𝐨𝐢𝐧:\n" +
            "\n".join([f"• {ch['name']}" for ch in not_joined])
        )

async def delete_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Change delete time - 𝐀𝐝𝐦𝐢𝐧 𝐎𝐧𝐥𝐲 🕊"""
    if update.effective_user.id != ADMIN_ID:
        return
    
    try:
        if context.args:
            hours = int(context.args[0])
            global DELETE_AFTER_HOURS
            DELETE_AFTER_HOURS = hours
            await update.message.reply_text(
                f"✅ 𝐀𝐮𝐭𝐨-𝐝𝐞𝐥𝐞𝐭𝐞 𝐭𝐢𝐦𝐞 𝐜𝐡𝐚𝐧𝐠𝐞𝐝 𝐭𝐨 {hours} hours"
            )
        else:
            await update.message.reply_text(
                f"⏰𝐂𝐮𝐫𝐫𝐞𝐧𝐭 𝐝𝐞𝐥𝐞𝐭𝐞 𝐭𝐢𝐦𝐞: {DELETE_AFTER_HOURS} hours\n\n"
                "Usage: /deletetime <hours>\n"
                "Example: /deletetime 3"
            )
    except:
        await update.message.reply_text("❌ Invalid hours!")

# ================= CHANGE PHOTO =================
async def changephoto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Change welcome photo - ADMIN ONLY"""
    if update.effective_user.id != ADMIN_ID:
        return
    
    global WELCOME_PHOTO_URL
    
    if update.message.photo:
        # Get the largest photo
        photo = update.message.photo[-1]
        WELCOME_PHOTO_URL = photo.file_id  # Store file_id
        await update.message.reply_text("✅𝐖𝐞𝐥𝐜𝐨𝐦𝐞 𝐩𝐡𝐨𝐭𝐨 𝐮𝐩𝐝𝐚𝐭𝐞𝐝!")
    elif update.message.text and context.args:
        # Set URL
        WELCOME_PHOTO_URL = " ".join(context.args)
        await update.message.reply_text(f"✅𝐏𝐡𝐨𝐭𝐨 𝐔𝐑𝐋 𝐮𝐩𝐝𝐚𝐭𝐞𝐝!")
    else:
        await update.message.reply_text(
            f"📷 **Current photo set**\n\n"
            "To change photo:\n"
            "1. Send /changephoto with new photo\n"
            "2. Or /changephoto <image-url>"
        )

# ================= MAIN =================
def main():
    print(f"📸 𝐁𝐨𝐭 𝐒𝐭𝐚𝐫𝐭𝐞𝐝....!")
    print(f"🕊 𝐌𝐚𝐝𝐞 𝐛𝐲 𝐒𝐡𝐢𝐯𝐚𝐦 𝐃𝐚𝐝𝐝𝐲.....!")
    print(f"🗿 𝐅𝐚𝐭𝐡𝐞𝐫 𝐨𝐟 𝐂𝐨𝐝𝐞𝐫𝐬.......!")
    print(f"👑 𝐀𝐝𝐦𝐢𝐧 𝐈𝐝: {ADMIN_ID}")
    print(f"⏰ 𝐕𝐢𝐝𝐞𝐨𝐬 𝐚𝐮𝐭𝐨-𝐝𝐞𝐥𝐞𝐭𝐞 𝐀𝐟𝐭𝐞𝐫: {DELETE_AFTER_HOURS} 𝐇𝐨𝐮𝐫𝐬.")
    print("\n⚠️ 𝐈𝐌𝐏𝐎𝐑𝐓𝐀𝐍𝐓:- 𝐁𝐨𝐭 𝐦𝐮𝐬𝐭 𝐛𝐞 𝐀𝐃𝐌𝐈𝐍 𝐢𝐧 𝐭𝐡𝐞𝐬𝐞 𝐜𝐡𝐚𝐧𝐧𝐞𝐥𝐬:")
    for channel in CHANNELS:
        print(f"• {channel['name']} ({channel['id']})")
    print("=" * 60)
    
    # Create app
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("upload", upload))
    app.add_handler(CommandHandler("videos", videos_cmd))
    app.add_handler(CommandHandler("clear", clear_cmd))
    app.add_handler(CommandHandler("testverify", test_verification))
    app.add_handler(CommandHandler("deletetime", delete_time))
    app.add_handler(CommandHandler("changephoto", changephoto))
    
    # Message handlers
    app.add_handler(MessageHandler(filters.VIDEO, handle_video))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    # Callback handler
    app.add_handler(CallbackQueryHandler(check_membership, pattern="check_membership"))
    
    print("𝐁𝐨𝐭 𝐒𝐭𝐚𝐫𝐭𝐞𝐝🤖....! 𝐌𝐚𝐝𝐞 𝐛𝐲 𝐒𝐡𝐢𝐯𝐚𝐦 𝐃𝐚𝐝𝐝𝐲🕊.....!")
    print("=" * 60)
    
    app.run_polling()

if __name__ == '__main__':
    main()
