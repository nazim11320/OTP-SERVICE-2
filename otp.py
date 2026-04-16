import asyncio
import requests
import re
import html
import time
import json
from datetime import datetime
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup

# ==================== কনফিগারেশন (আপনার তথ্য) ====================
BOT_TOKEN = "8633084572:AAFgQzb1aZNDWiO5DPTm2gIoWgEzIFKB5CQ"
GROUP_CHAT_ID = -1003984807350            # ঋণাত্মক চিহ্নসহ সংখ্যাটি সরাসরি
CHANNEL_LINK = "https://t.me/OtpService2C"

# API ও কুকি
API_URL = "http://139.99.9.4/ints/agent/res/data_smscdr.php"
COOKIE = "PHPSESSID=4c843bf14b395ca1778537b12c436917"

HEADERS = {
    "Cookie": COOKIE,
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": "http://139.99.9.4/ints/agent/index.php"
}

# ==================== কান্ট্রি ডাটাবেস (সব দেশ) ====================
# [পূর্ণ তালিকা আগের বার দেওয়া ছিল, সংক্ষেপে রাখা হলো]
country_db = {
    "1": ("USA/Canada", "🇺🇸"), "880": ("Bangladesh", "🇧🇩"), "92": ("Pakistan", "🇵🇰"),
    "91": ("India", "🇮🇳"), "44": ("UK", "🇬🇧"), "61": ("Australia", "🇦🇺"),
    "49": ("Germany", "🇩🇪"), "33": ("France", "🇫🇷"), "81": ("Japan", "🇯🇵"),
    "86": ("China", "🇨🇳"), "7": ("Russia", "🇷🇺"), "55": ("Brazil", "🇧🇷"),
    "52": ("Mexico", "🇲🇽"), "82": ("South Korea", "🇰🇷"), "39": ("Italy", "🇮🇹"),
    "34": ("Spain", "🇪🇸"), "27": ("South Africa", "🇿🇦"), "966": ("Saudi Arabia", "🇸🇦"),
    "971": ("UAE", "🇦🇪"), "90": ("Turkey", "🇹🇷"), "20": ("Egypt", "🇪🇬"),
    "234": ("Nigeria", "🇳🇬"), "254": ("Kenya", "🇰🇪"), "212": ("Morocco", "🇲🇦"),
    "58": ("Venezuela", "🇻🇪"), "84": ("Vietnam", "🇻🇳"), "62": ("Indonesia", "🇮🇩"),
    "63": ("Philippines", "🇵🇭"), "66": ("Thailand", "🇹🇭"), "60": ("Malaysia", "🇲🇾"),
}

def get_country_from_number(phone):
    raw = str(phone).lstrip("+")
    for length in range(4, 0, -1):
        if raw[:length] in country_db:
            return country_db[raw[:length]]
    return ("Global", "🌍")

def mask_number(phone):
    """মাস্কিং: শেষ ৩ ডিজিট দেখা যাবে, তার আগের ৩ ডিজিট ***"""
    clean = str(phone).replace("+", "").strip()
    if len(clean) < 6:
        return clean
    last3 = clean[-3:]
    front = clean[:-3]
    if len(front) >= 3:
        masked_front = front[:-3] + "***"
    else:
        masked_front = "***"
    return masked_front + last3

def extract_otp(message):
    """মেসেজ থেকে ৪-৮ ডিজিটের OTP বের করে"""
    patterns = [
        r'\b\d{4}\b', r'\b\d{5}\b', r'\b\d{6}\b', r'\b\d{7}\b', r'\b\d{8}\b',
        r'code[:\s]*(\d{4,8})', r'verification[:\s]*(\d{4,8})',
        r'OTP[:\s]*(\d{4,8})', r'is\s*(\d{4,8})'
    ]
    msg = str(message)
    for pattern in patterns:
        match = re.search(pattern, msg, re.IGNORECASE)
        if match:
            return match.group(1) if match.group(1) else match.group(0)
    return "N/A"

def fetch_api_data():
    """API থেকে সর্বশেষ OTP ডাটা আনে"""
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        params = {
            "fdate1": f"{today} 00:00:00",
            "fdate2": f"{today} 23:59:59",
            "frange": "", "fclient": "", "fnum": "", "fcli": "",
            "iDisplayStart": 0,
            "iDisplayLength": 10,
            "sSortDir_0": "desc",
            "iSortCol_0": 0,
            "sEcho": 1,
            "_": int(time.time() * 1000)
        }
        response = requests.get(API_URL, params=params, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and "data" in data:
                return data["data"]
    except Exception as e:
        print(f"API Error: {e}")
    return []

async def send_otp_to_group(service, phone, message, timestamp, code, country, flag):
    """গ্রুপে OTP পাঠায় (নম্বর মাস্ক করা)"""
    masked = mask_number(phone)
    caption = (
        f"💐 <b>『 NEW OTP RECEIVED 』</b> ✨\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<b>⌚ TIME:</b> <code>{html.escape(str(timestamp))}</code>\n"
        f"<b>🌍 COUNTRY:</b> {html.escape(str(country))} {flag}\n"
        f"<b>📱 NUMBER:</b> <code>{html.escape(masked)}</code>\n"
        f"<b>🛠 SERVICE:</b> <code>{html.escape(str(service))}</code>\n"
        f"<b>🔑 CODE:</b> <code>{html.escape(str(code))}</code>\n\n"
        f"<b>💬 MESSAGE:</b>\n<pre>{html.escape(str(message))}</pre>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━"
    )
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 JOIN CHANNEL", url=CHANNEL_LINK)]
    ])
    try:
        await bot.send_message(
            chat_id=GROUP_CHAT_ID,
            text=caption,
            parse_mode="HTML",
            reply_markup=kb,
            disable_web_page_preview=True
        )
        return True
    except Exception as e:
        print(f"Telegram Error: {e}")
        return False

async def monitor_loop():
    """প্রতি ১ সেকেন্ডে চেক করে নতুন OTP গ্রুপে পাঠায়"""
    print("🚀 OTP Monitor Started!")
    print(f"📡 API: {API_URL}")
    print(f"👥 Group ID: {GROUP_CHAT_ID}")
    print(f"🔗 Channel: {CHANNEL_LINK}")
    print("⏱️  Checking every 1 second...\n")

    sent_ids = set()
    while True:
        try:
            records = fetch_api_data()
            if records:
                for rec in records:
                    if isinstance(rec, list) and len(rec) >= 6:
                        ts, num, srv, msg = rec[0], rec[2], rec[3], rec[5]
                        uid = f"{num}_{ts}"
                        if uid not in sent_ids:
                            code = extract_otp(msg)
                            country, flag = get_country_from_number(num)
                            print(f"[!] New OTP: {code} | {srv} | {mask_number(num)}")
                            ok = await send_otp_to_group(srv, num, msg, ts, code, country, flag)
                            if ok:
                                sent_ids.add(uid)
                            await asyncio.sleep(0.5)  # রেট লিমিট এড়াতে
            # সেন্ট আইডি ক্যাশে সীমিত রাখা
            if len(sent_ids) > 500:
                sent_ids.clear()
            await asyncio.sleep(1)
        except Exception as e:
            print(f"Loop Error: {e}")
            await asyncio.sleep(5)

# ==================== এন্ট্রি পয়েন্ট ====================
if __name__ == "__main__":
    bot = Bot(token=BOT_TOKEN)
    asyncio.run(monitor_loop())
