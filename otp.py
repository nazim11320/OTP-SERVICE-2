import asyncio
import requests
import re
import html
import time
from datetime import datetime
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup

# ==================== কনফিগারেশন (আপনার দেওয়া তথ্য) ====================
BOT_TOKEN = "8633084572:AAFgQzb1aZNDWiO5DPTm2gIoWgEzIFKB5CQ"
GROUP_CHAT_ID = "-1003984807350"
CHANNEL_LINK = "https://t.me/OtpService2C"

# API ও কুকি (প্যানেলের)
API_URL = "http://139.99.9.4/ints/agent/res/data_smscdr.php"
COOKIE = "PHPSESSID=4c843bf14b395ca1778537b12c436917"

HEADERS = {
    "Cookie": COOKIE,
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "X-Requested-With": "XMLHttpRequest",
    "Referer": "http://139.99.9.4/ints/agent/index.php"
}

# ==================== সম্পূর্ণ কান্ট্রি ডাটাবেস (সব দেশ) ====================
country_db = {
    "1": ("USA/Canada", "🇺🇸"), "93": ("Afghanistan", "🇦🇫"), "355": ("Albania", "🇦🇱"), "213": ("Algeria", "🇩🇿"),
    "376": ("Andorra", "🇦🇩"), "244": ("Angola", "🇦🇴"), "1264": ("Anguilla", "🇦🇮"), "1268": ("Antigua", "🇦🇬"),
    "54": ("Argentina", "🇦🇷"), "374": ("Armenia", "🇦🇲"), "297": ("Aruba", "🇦🇼"), "61": ("Australia", "🇦🇺"),
    "43": ("Austria", "🇦🇹"), "994": ("Azerbaijan", "🇦🇿"), "1242": ("Bahamas", "🇧🇸"), "973": ("Bahrain", "🇧🇭"),
    "880": ("Bangladesh", "🇧🇩"), "1246": ("Barbados", "🇧🇧"), "375": ("Belarus", "🇧🇾"), "32": ("Belgium", "🇧🇪"),
    "501": ("Belize", "🇧🇿"), "229": ("Benin", "🇧🇯"), "1441": ("Bermuda", "🇧🇲"), "975": ("Bhutan", "🇧🇹"),
    "591": ("Bolivia", "🇧🇴"), "387": ("Bosnia", "🇧🇦"), "267": ("Botswana", "🇧🇼"), "55": ("Brazil", "🇧🇷"),
    "673": ("Brunei", "🇧🇳"), "359": ("Bulgaria", "🇧🇬"), "226": ("Burkina", "🇧🇫"), "257": ("Burundi", "🇧🇮"),
    "855": ("Cambodia", "🇰🇭"), "237": ("Cameroon", "🇨🇲"), "238": ("Cape Verde", "🇨🇻"), "1345": ("Cayman", "🇰🇾"),
    "236": ("CAR", "🇨🇫"), "235": ("Chad", "🇹🇩"), "56": ("Chile", "🇨🇱"), "86": ("China", "🇨🇳"),
    "57": ("Colombia", "🇨🇴"), "269": ("Comoros", "🇰🇲"), "242": ("Congo", "🇨🇬"), "243": ("DRC", "🇨🇩"),
    "506": ("Costa Rica", "🇨🇷"), "385": ("Croatia", "🇭🇷"), "53": ("Cuba", "🇨🇺"), "357": ("Cyprus", "🇨🇾"),
    "420": ("Czech", "🇨🇿"), "45": ("Denmark", "🇩🇰"), "253": ("Djibouti", "🇩🇯"), "1767": ("Dominica", "🇩🇲"),
    "1849": ("Dominican", "🇩🇴"), "593": ("Ecuador", "🇪🇨"), "20": ("Egypt", "🇪🇬"), "503": ("El Salvador", "🇸🇻"),
    "240": ("Equatorial", "🇬🇶"), "291": ("Eritrea", "🇪🇷"), "372": ("Estonia", "🇪🇪"), "251": ("Ethiopia", "🇪🇹"),
    "679": ("Fiji", "🇫🇯"), "358": ("Finland", "🇫🇮"), "33": ("France", "🇫🇷"), "594": ("French Guiana", "🇬🇫"),
    "689": ("French Poly", "🇵🇫"), "241": ("Gabon", "🇬🇦"), "220": ("Gambia", "🇬🇲"), "995": ("Georgia", "🇬🇪"),
    "49": ("Germany", "🇩🇪"), "233": ("Ghana", "🇬🇭"), "350": ("Gibraltar", "🇬🇮"), "30": ("Greece", "🇬🇷"),
    "299": ("Greenland", "🇬🇱"), "1473": ("Grenada", "🇬🇩"), "590": ("Guadeloupe", "🇬🇵"), "1671": ("Guam", "🇬🇺"),
    "502": ("Guatemala", "🇬🇹"), "224": ("Guinea", "🇬🇳"), "245": ("Guinea-Bissau", "🇬🇼"), "592": ("Guyana", "🇬🇾"),
    "509": ("Haiti", "🇭🇹"), "504": ("Honduras", "🇭🇳"), "852": ("Hong Kong", "🇭🇰"), "36": ("Hungary", "🇭🇺"),
    "354": ("Iceland", "🇮🇸"), "91": ("India", "🇮🇳"), "62": ("Indonesia", "🇮🇩"), "98": ("Iran", "🇮🇷"),
    "964": ("Iraq", "🇮🇶"), "353": ("Ireland", "🇮🇪"), "972": ("Israel", "🇮🇱"), "39": ("Italy", "🇮🇹"),
    "1876": ("Jamaica", "🇯🇲"), "81": ("Japan", "🇯🇵"), "962": ("Jordan", "🇯🇴"), "7": ("Kazakhstan", "🇰🇿"),
    "254": ("Kenya", "🇰🇪"), "686": ("Kiribati", "🇰🇮"), "383": ("Kosovo", "🇽🇰"), "965": ("Kuwait", "🇰🇼"),
    "996": ("Kyrgyzstan", "🇰🇬"), "856": ("Laos", "🇱🇦"), "371": ("Latvia", "🇱🇻"), "961": ("Lebanon", "🇱🇧"),
    "266": ("Lesotho", "🇱🇸"), "231": ("Liberia", "🇱🇷"), "218": ("Libya", "🇱🇾"), "423": ("Liechtenstein", "🇱🇮"),
    "370": ("Lithuania", "🇱🇹"), "352": ("Luxembourg", "🇱🇺"), "853": ("Macau", "🇲🇴"), "389": ("Macedonia", "🇲🇰"),
    "261": ("Madagascar", "🇲🇬"), "265": ("Malawi", "🇲🇼"), "60": ("Malaysia", "🇲🇾"), "960": ("Maldives", "🇲🇻"),
    "223": ("Mali", "🇲🇱"), "356": ("Malta", "🇲🇹"), "692": ("Marshall", "🇲🇭"), "596": ("Martinique", "🇲🇶"),
    "222": ("Mauritania", "🇲🇷"), "230": ("Mauritius", "🇲🇺"), "262": ("Mayotte", "🇾🇹"), "52": ("Mexico", "🇲🇽"),
    "691": ("Micronesia", "🇫🇲"), "373": ("Moldova", "🇲🇩"), "377": ("Monaco", "🇲🇨"), "976": ("Mongolia", "🇲🇳"),
    "382": ("Montenegro", "🇲🇪"), "1664": ("Montserrat", "🇲🇸"), "212": ("Morocco", "🇲🇦"), "258": ("Mozambique", "🇲🇿"),
    "95": ("Myanmar", "🇲🇲"), "264": ("Namibia", "🇳🇦"), "674": ("Nauru", "🇳🇷"), "977": ("Nepal", "🇳🇵"),
    "31": ("Netherlands", "🇳🇱"), "687": ("New Caledonia", "🇳🇨"), "64": ("New Zealand", "🇳🇿"), "505": ("Nicaragua", "🇳🇮"),
    "227": ("Niger", "🇳🇪"), "234": ("Nigeria", "🇳🇬"), "683": ("Niue", "🇳🇺"), "850": ("North Korea", "🇰🇵"),
    "47": ("Norway", "🇳🇴"), "968": ("Oman", "🇴🇲"), "92": ("Pakistan", "🇵🇰"), "680": ("Palau", "🇵🇼"),
    "970": ("Palestine", "🇵🇸"), "507": ("Panama", "🇵🇦"), "675": ("PNG", "🇵🇬"), "595": ("Paraguay", "🇵🇾"),
    "51": ("Peru", "🇵🇪"), "63": ("Philippines", "🇵🇭"), "48": ("Poland", "🇵🇱"), "351": ("Portugal", "🇵🇹"),
    "1787": ("Puerto Rico", "🇵🇷"), "974": ("Qatar", "🇶🇦"), "40": ("Romania", "🇷🇴"), "250": ("Rwanda", "🇷🇼"),
    "685": ("Samoa", "🇼🇸"), "378": ("San Marino", "🇸🇲"), "239": ("Sao Tome", "🇸🇹"), "966": ("Saudi Arabia", "🇸🇦"),
    "221": ("Senegal", "🇸🇳"), "381": ("Serbia", "🇷🇸"), "248": ("Seychelles", "🇸🇨"), "232": ("Sierra Leone", "🇸🇱"),
    "65": ("Singapore", "🇸🇬"), "421": ("Slovakia", "🇸🇰"), "386": ("Slovenia", "🇸🇮"), "677": ("Solomon", "🇸🇧"),
    "252": ("Somalia", "🇸🇴"), "27": ("South Africa", "🇿🇦"), "82": ("South Korea", "🇰🇷"), "211": ("South Sudan", "🇸🇸"),
    "34": ("Spain", "🇪🇸"), "94": ("Sri Lanka", "🇱🇰"), "249": ("Sudan", "🇸🇩"), "597": ("Suriname", "🇸🇷"),
    "268": ("Swaziland", "🇸🇿"), "46": ("Sweden", "🇸🇪"), "41": ("Switzerland", "🇨🇭"), "963": ("Syria", "🇸🇾"),
    "886": ("Taiwan", "🇹🇼"), "992": ("Tajikistan", "🇹🇯"), "255": ("Tanzania", "🇹🇿"), "66": ("Thailand", "🇹🇭"),
    "670": ("Timor-Leste", "🇹🇱"), "228": ("Togo", "🇹🇬"), "690": ("Tokelau", "🇹🇰"), "676": ("Tonga", "🇹🇴"),
    "1868": ("Trinidad", "🇹🇹"), "216": ("Tunisia", "🇹🇳"), "90": ("Turkey", "🇹🇷"), "993": ("Turkmenistan", "🇹🇲"),
    "1649": ("Turks", "🇹🇨"), "688": ("Tuvalu", "🇹🇻"), "256": ("Uganda", "🇺🇬"), "380": ("Ukraine", "🇺🇦"),
    "971": ("UAE", "🇦🇪"), "44": ("UK", "🇬🇧"), "598": ("Uruguay", "🇺🇾"), "998": ("Uzbekistan", "🇺🇿"),
    "678": ("Vanuatu", "🇻🇺"), "379": ("Vatican", "🇻🇦"), "58": ("Venezuela", "🇻🇪"), "84": ("Vietnam", "🇻🇳"),
    "1284": ("Virgin (British)", "🇻🇬"), "1340": ("Virgin (US)", "🇻🇮"), "967": ("Yemen", "🇾🇪"), "260": ("Zambia", "🇿🇲"), "263": ("Zimbabwe", "🇿🇼")
}

# ==================== হেল্পার ফাংশন ====================

def get_country_from_number(phone):
    """নম্বর থেকে দেশ ও ফ্ল্যাগ বের করে"""
    raw = str(phone).lstrip("+")
    for length in range(4, 0, -1):
        if raw[:length] in country_db:
            return country_db[raw[:length]]
    return ("Global", "🌍")

def mask_number(phone):
    """
    মাস্কিং নিয়ম: শেষ ৩ ডিজিট দৃশ্যমান, তার আগের ৩ ডিজিট ***
    উদাহরণ: 8801712345678 → 88017***678
    """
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
    """মেসেজ থেকে OTP বের করবে – ৪,৫,৬,৭,৮ ডিজিট সব ধরনের"""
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

def fetch_all_otps():
    """
    API থেকে সব OTP ডাটা আনে (সর্বশেষ ২০টি রেকর্ড)
    রিটার্ন করে list of tuples (timestamp, number, service, message)
    """
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        params = {
            "fdate1": f"{today} 00:00:00",
            "fdate2": f"{today} 23:59:59",
            "frange": "", "fclient": "", "fnum": "", "fcli": "",
            "iDisplayStart": 0,
            "iDisplayLength": 20,   # একবারে ২০টি আনা হচ্ছে, যাতে কোনো নতুন মিস না হয়
            "sSortDir_0": "desc",
            "iSortCol_0": 0,
            "sEcho": 1,
            "_": int(time.time() * 1000)
        }
        resp = requests.get(API_URL, params=params, headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("data"):
                # ডাটা ফরম্যাট: [timestamp, range, number, service, cli, message, payout, ...]
                return [(row[0], row[2], row[3], row[5]) for row in data["data"]]
    except Exception as e:
        print(f"API fetch error: {e}")
    return []

# ==================== টেলিগ্রাম মেসেজ ফাংশন ====================

async def send_otp_to_group(service, phone, message, timestamp, code, country, flag):
    """শুধু গ্রুপে OTP পাঠায়, নম্বর মাস্ক করা, বাটন থাকবে 'JOIN CHANNEL'"""
    masked = mask_number(phone)
    caption = (
        f"💐 <b>『 NEW OTP RECEIVED 』</b> ✨\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"<b>⌚ TIME:</b> <code>{html.escape(timestamp)}</code>\n"
        f"<b>🌍 COUNTRY:</b> {html.escape(country)} {flag}\n"
        f"<b>📱 NUMBER:</b> <code>{html.escape(masked)}</code>\n"
        f"<b>🛠 SERVICE:</b> <code>{html.escape(service)}</code>\n"
        f"<b>🔑 CODE:</b> <code>{html.escape(code)}</code>\n\n"
        f"<b>💬 MESSAGE:</b>\n<pre>{html.escape(message)}</pre>\n\n"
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
        print(f"Telegram send error: {e}")
        return False

# ==================== মেইন মনিটর (প্রতি ২ সেকেন্ডে চেক) ====================

async def monitor_loop():
    """
    প্রতি ২ সেকেন্ডে API চেক করে, নতুন যত OTP আছে সব গ্রুপে পাঠায়।
    """
    print("🚀 OTP Monitor Started!")
    print(f"📡 API: {API_URL}")
    print(f"👥 Group ID: {GROUP_CHAT_ID}")
    print(f"🔗 Channel: {CHANNEL_LINK}")
    print("⏱️  Checking every 2 seconds...")
    print("-" * 50)

    seen_ids = set()   # ট্র্যাক রাখবে কোন OTP আগে পাঠানো হয়েছে
    # unique id তৈরি: নম্বর + টাইমস্ট্যাম্প (সেকেন্ড পর্যন্ত)

    while True:
        try:
            current_otps = fetch_all_otps()   # [(timestamp, number, service, message), ...]
            if not current_otps:
                await asyncio.sleep(2)
                continue

            new_ones = []
            for ts, num, srv, msg in current_otps:
                uid = f"{num}_{ts}"
                if uid not in seen_ids:
                    new_ones.append((ts, num, srv, msg))
                    seen_ids.add(uid)

            # নতুন OTP গুলোকে সময় অনুযায়ী সাজানো (পুরাতন প্রথমে, তারপর নতুন)
            new_ones.sort(key=lambda x: x[0])   # timestamp ascending

            # প্রতিটি নতুন OTP গ্রুপে পাঠাও
            for ts, num, srv, msg in new_ones:
                code = extract_otp(msg)
                country, flag = get_country_from_number(num)
                success = await send_otp_to_group(srv, num, msg, ts, code, country, flag)
                if success:
                    print(f"✅ Sent: {code} | {srv} | {mask_number(num)} @ {ts}")
                else:
                    print(f"❌ Failed to send: {code} | {srv}")
                # ছোট বিরতি, যাতে টেলিগ্রাম রেট লিমিট না লাগে
                await asyncio.sleep(0.5)

            # মেমরি বাঁচাতে পুরাতন আইডি মুছে ফেলা (সর্বোচ্চ ৫০০টি রাখা)
            if len(seen_ids) > 500:
                # সবচেয়ে পুরাতন ২০০টি মুছে ফেলা
                to_remove = list(seen_ids)[:200]
                for rid in to_remove:
                    seen_ids.discard(rid)

            await asyncio.sleep(2)   # ২ সেকেন্ড অপেক্ষা

        except Exception as e:
            print(f"Monitor loop error: {e}")
            await asyncio.sleep(5)

# ==================== এন্ট্রি পয়েন্ট ====================

if __name__ == "__main__":
    bot = Bot(token=BOT_TOKEN)
    asyncio.run(monitor_loop())
