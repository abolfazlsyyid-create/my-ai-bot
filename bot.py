import os
import telebot
import requests
import base64

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ACCOUNT_ID = os.environ.get("ACCOUNT_ID")
CLOUDFLARE_API_TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN")
ADMIN_ID = os.environ.get("ADMIN_ID", "8629998484")  
GROUP_ID = os.environ.get("GROUP_ID", "-1003977646700")

bot = telebot.TeleBot(BOT_TOKEN)
SYSTEM = "تو یک دستیار هوش مصنوعی فارسی‌زبان، باهوش، صمیمی و خوش‌برخورد هستی. اگر کاربر گفت سلام، تو هم با خوش‌رویی جواب سلام بده. هرگز داستان الکی نساز. جواب‌ها کوتاه و مفید باشند."
is_active = True 

@bot.message_handler(commands=['off'])
def turn_off_bot(message):
    global is_active
    if str(message.from_user.id) == str(ADMIN_ID):
        is_active = False
        msg_text = "ابوالفضل من رو غیر فعال کردن کمکم کنید😭🖕🏿😭🖕🏿😴"
        bot.reply_to(message, msg_text)
        try: bot.send_message(GROUP_ID, msg_text)
        except: pass

@bot.message_handler(commands=['on'])
def turn_on_bot(message):
    global is_active
    if str(message.from_user.id) == str(ADMIN_ID):
        is_active = True
        msg_text = "من برگشتم! 😎😂"
        bot.reply_to(message, msg_text)
        try: bot.send_message(GROUP_ID, msg_text)
        except: pass

@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    global is_active
    if not is_active: return
    if message.chat.type in ['group', 'supergroup']:
        me = bot.get_me()
        caption = message.caption or ""
        if not (f"@{me.username}" in caption or (message.reply_to_message and message.reply_to_message.from_user.id == me.id)):
            return
    bot.reply_to(message, "👁️ دارم عکس رو بررسی می‌کنم...")
    try:
        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/@cf/meta/llama-3.2-11b-vision-instruct"
        payload = {"messages": [{"role": "user", "content": [{"type": "text", "text": message.caption if message.caption else "این عکس را به فارسی توصیف کن."}, {"type": "image", "image": list(downloaded_file)}]}]}
        data = requests.post(url, headers={"Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}", "Content-Type": "application/json"}, json=payload, timeout=30).json()
        bot.reply_to(message, data.get('result', {}).get('response', "خطا در تحلیل")[:4000])
    except Exception as e:
        bot.reply_to(message, f"خطا در تحلیل عکس: {str(e)[:150]}")

@bot.message_handler(func=lambda message: any(word in (message.text or "") for word in ["عکس", "تصویر", "بکش", "بساز"]))
def handle_image(message):
    global is_active
    if not is_active: return
    text = message.text or ""
    if message.chat.type in ['group', 'supergroup']:
        me = bot.get_me()
        if not (f"@{me.username}" in text or (message.reply_to_message and message.reply_to_message.from_user.id == me.id)):
            return
        text = text.replace(f"@{me.username}", "").strip()
    bot.reply_to(message, "⏳ دارم عکس رو می‌سازم... 🎨")
    trans_url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/@cf/meta/llama-3.1-8b-instruct"
    try:
        prompt_en = requests.post(trans_url, headers={"Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}", "Content-Type": "application/json"}, json={"messages": [{"role": "system", "content": "Translate to English prompt for image generation. Output ONLY English."}, {"role": "user", "content": text}]}, timeout=15).json().get('result', {}).get('response', text)
    except: prompt_en = text
    url_img = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    try:
        data = requests.post(url_img, headers={"Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}", "Content-Type": "application/json"}, json={"prompt": prompt_en, "steps": 4}, timeout=60).json()
        if 'result' in data and 'image' in data['result']:
            bot.send_photo(message.chat.id, base64.b64decode(data['result']['image']), reply_to_message_id=message.message_id, caption="🎨 اینم عکسِت! حال کردی؟")
        else:
            bot.reply_to(message, f"خطای تصویرساز: {str(data)[:150]}")
    except Exception as e:
        bot.reply_to(message, f"خطا در ساخت عکس: {str(e)[:150]}")

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    global is_active
    if not is_active: return
    text = message.text or ""
    if message.chat.type in ['group', 'supergroup']:
        me = bot.get_me()
        if not (f"@{me.username}" in text or (message.reply_to_message and message.reply_to_message.from_user.id == me.id)):
            return
        text = text.replace(f"@{me.username}", "").strip()
    url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/@cf/meta/llama-3.1-8b-instruct"
    payload = {"messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]}
    try:
        data = requests.post(url, headers={"Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}", "Content-Type": "application/json"}, json=payload, timeout=30).json()
        if 'result' in data and 'response' in data['result']:
            bot.reply_to(message, data['result']['response'][:4000])
        else:
            bot.reply_to(message, f"⚠️ خطای کلودفلر: {str(data)[:200]}")
    except Exception as e:
        bot.reply_to(message, f"⚠️ خطای شبکه: {str(e)[:200]}")

if __name__ == "__main__":
    print("ربات روشن شد...")
    bot.infinity_polling()
