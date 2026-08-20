import asyncio
import aiohttp
import sqlite3
import logging
import secrets
import os
import threading
import time
import re
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# ================= DISABLE ALL LOGGING =================
logging.getLogger().setLevel(logging.CRITICAL)
logging.basicConfig(level=logging.CRITICAL)

# ================= CONFIG =================
BOT_TOKEN = "8257092830:AAFAXHSaPPp9QCb9p1zC0NCtkY9Yt_c_EeI"
ADMIN_IDS = [8744359777]

# ================= API CONFIG =================
API_URL = "http://147.135.212.197/crapi/had/viewstats"
API_TOKEN = "QlFSRUFBUzRoZpN7YIGGRFNwakl3mGB0V4CVQ0ZubYpkT1NWYIdXYA=="

# ================= FOLDER =================
DATA_FOLDER = "HADI_SMS_DATA"
os.makedirs(DATA_FOLDER, exist_ok=True)
DB_FILE = os.path.join(DATA_FOLDER, "otp.db")

# ================= API PORT =================
API_PORT = 8976
API_HOST = "127.0.0.1"
REFRESH_INTERVAL = 3

# ================= COMPLETE COUNTRY CODE MAP =================
COUNTRY_CODE_MAP = {
    "1": ("US", "🇺🇸", "USA"), "7": ("RU", "🇷🇺", "RUSSIA"),
    "20": ("EG", "🇪🇬", "EGYPT"), "27": ("ZA", "🇿🇦", "SOUTH AFRICA"),
    "30": ("GR", "🇬🇷", "GREECE"), "31": ("NL", "🇳🇱", "NETHERLANDS"),
    "32": ("BE", "🇧🇪", "BELGIUM"), "33": ("FR", "🇫🇷", "FRANCE"),
    "34": ("ES", "🇪🇸", "SPAIN"), "36": ("HU", "🇭🇺", "HUNGARY"),
    "39": ("IT", "🇮🇹", "ITALY"), "40": ("RO", "🇷🇴", "ROMANIA"),
    "41": ("CH", "🇨🇭", "SWITZERLAND"), "43": ("AT", "🇦🇹", "AUSTRIA"),
    "44": ("GB", "🇬🇧", "UNITED KINGDOM"), "45": ("DK", "🇩🇰", "DENMARK"),
    "46": ("SE", "🇸🇪", "SWEDEN"), "47": ("NO", "🇳🇴", "NORWAY"),
    "48": ("PL", "🇵🇱", "POLAND"), "49": ("DE", "🇩🇪", "GERMANY"),
    "51": ("PE", "🇵🇪", "PERU"), "52": ("MX", "🇲🇽", "MEXICO"),
    "53": ("CU", "🇨🇺", "CUBA"), "54": ("AR", "🇦🇷", "ARGENTINA"),
    "55": ("BR", "🇧🇷", "BRAZIL"), "56": ("CL", "🇨🇱", "CHILE"),
    "57": ("CO", "🇨🇴", "COLOMBIA"), "58": ("VE", "🇻🇪", "VENEZUELA"),
    "60": ("MY", "🇲🇾", "MALAYSIA"), "61": ("AU", "🇦🇺", "AUSTRALIA"),
    "62": ("ID", "🇮🇩", "INDONESIA"), "63": ("PH", "🇵🇭", "PHILIPPINES"),
    "64": ("NZ", "🇳🇿", "NEW ZEALAND"), "65": ("SG", "🇸🇬", "SINGAPORE"),
    "66": ("TH", "🇹🇭", "THAILAND"), "81": ("JP", "🇯🇵", "JAPAN"),
    "82": ("KR", "🇰🇷", "SOUTH KOREA"), "84": ("VN", "🇻🇳", "VIETNAM"),
    "86": ("CN", "🇨🇳", "CHINA"), "90": ("TR", "🇹🇷", "TURKEY"),
    "91": ("IN", "🇮🇳", "INDIA"), "92": ("PK", "🇵🇰", "PAKISTAN"),
    "93": ("AF", "🇦🇫", "AFGHANISTAN"), "94": ("LK", "🇱🇰", "SRI LANKA"),
    "95": ("MM", "🇲🇲", "MYANMAR"), "98": ("IR", "🇮🇷", "IRAN"),
    "211": ("SS", "🇸🇸", "SOUTH SUDAN"), "212": ("MA", "🇲🇦", "MOROCCO"),
    "213": ("DZ", "🇩🇿", "ALGERIA"), "216": ("TN", "🇹🇳", "TUNISIA"),
    "218": ("LY", "🇱🇾", "LIBYA"), "220": ("GM", "🇬🇲", "GAMBIA"),
    "221": ("SN", "🇸🇳", "SENEGAL"), "222": ("MR", "🇲🇷", "MAURITANIA"),
    "223": ("ML", "🇲🇱", "MALI"), "224": ("GN", "🇬🇳", "GUINEA"),
    "225": ("CI", "🇨🇮", "IVORY COAST"), "226": ("BF", "🇧🇫", "BURKINA FASO"),
    "227": ("NE", "🇳🇪", "NIGER"), "228": ("TG", "🇹🇬", "TOGO"),
    "229": ("BJ", "🇧🇯", "BENIN"), "230": ("MU", "🇲🇺", "MAURITIUS"),
    "231": ("LR", "🇱🇷", "LIBERIA"), "232": ("SL", "🇸🇱", "SIERRA LEONE"),
    "233": ("GH", "🇬🇭", "GHANA"), "234": ("NG", "🇳🇬", "NIGERIA"),
    "235": ("TD", "🇹🇩", "CHAD"), "236": ("CF", "🇨🇫", "CENTRAL AFRICAN REPUBLIC"),
    "237": ("CM", "🇨🇲", "CAMEROON"), "238": ("CV", "🇨🇻", "CAPE VERDE"),
    "239": ("ST", "🇸🇹", "SAO TOME AND PRINCIPE"), "240": ("GQ", "🇬🇶", "EQUATORIAL GUINEA"),
    "241": ("GA", "🇬🇦", "GABON"), "242": ("CG", "🇨🇬", "CONGO"),
    "243": ("CD", "🇨🇩", "DR CONGO"), "244": ("AO", "🇦🇴", "ANGOLA"),
    "245": ("GW", "🇬🇼", "GUINEA-BISSAU"), "248": ("SC", "🇸🇨", "SEYCHELLES"),
    "249": ("SD", "🇸🇩", "SUDAN"), "250": ("RW", "🇷🇼", "RWANDA"),
    "251": ("ET", "🇪🇹", "ETHIOPIA"), "252": ("SO", "🇸🇴", "SOMALIA"),
    "253": ("DJ", "🇩🇯", "DJIBOUTI"), "254": ("KE", "🇰🇪", "KENYA"),
    "255": ("TZ", "🇹🇿", "TANZANIA"), "256": ("UG", "🇺🇬", "UGANDA"),
    "257": ("BI", "🇧🇮", "BURUNDI"), "258": ("MZ", "🇲🇿", "MOZAMBIQUE"),
    "260": ("ZM", "🇿🇲", "ZAMBIA"), "261": ("MG", "🇲🇬", "MADAGASCAR"),
    "262": ("RE", "🇷🇪", "REUNION"), "263": ("ZW", "🇿🇼", "ZIMBABWE"),
    "264": ("NA", "🇳🇦", "NAMIBIA"), "265": ("MW", "🇲🇼", "MALAWI"),
    "266": ("LS", "🇱🇸", "LESOTHO"), "267": ("BW", "🇧🇼", "BOTSWANA"),
    "268": ("SZ", "🇸🇿", "ESWATINI"), "269": ("KM", "🇰🇲", "COMOROS"),
    "290": ("SH", "🇸🇭", "SAINT HELENA"), "291": ("ER", "🇪🇷", "ERITREA"),
    "297": ("AW", "🇦🇼", "ARUBA"), "298": ("FO", "🇫🇴", "FAROE ISLANDS"),
    "299": ("GL", "🇬🇱", "GREENLAND"), "350": ("GI", "🇬🇮", "GIBRALTAR"),
    "351": ("PT", "🇵🇹", "PORTUGAL"), "352": ("LU", "🇱🇺", "LUXEMBOURG"),
    "353": ("IE", "🇮🇪", "IRELAND"), "354": ("IS", "🇮🇸", "ICELAND"),
    "355": ("AL", "🇦🇱", "ALBANIA"), "356": ("MT", "🇲🇹", "MALTA"),
    "357": ("CY", "🇨🇾", "CYPRUS"), "358": ("FI", "🇫🇮", "FINLAND"),
    "359": ("BG", "🇧🇬", "BULGARIA"), "370": ("LT", "🇱🇹", "LITHUANIA"),
    "371": ("LV", "🇱🇻", "LATVIA"), "372": ("EE", "🇪🇪", "ESTONIA"),
    "373": ("MD", "🇲🇩", "MOLDOVA"), "374": ("AM", "🇦🇲", "ARMENIA"),
    "375": ("BY", "🇧🇾", "BELARUS"), "376": ("AD", "🇦🇩", "ANDORRA"),
    "377": ("MC", "🇲🇨", "MONACO"), "378": ("SM", "🇸🇲", "SAN MARINO"),
    "380": ("UA", "🇺🇦", "UKRAINE"), "381": ("RS", "🇷🇸", "SERBIA"),
    "382": ("ME", "🇲🇪", "MONTENEGRO"), "383": ("XK", "🇽🇰", "KOSOVO"),
    "385": ("HR", "🇭🇷", "CROATIA"), "386": ("SI", "🇸🇮", "SLOVENIA"),
    "387": ("BA", "🇧🇦", "BOSNIA AND HERZEGOVINA"), "389": ("MK", "🇲🇰", "NORTH MACEDONIA"),
    "420": ("CZ", "🇨🇿", "CZECH REPUBLIC"), "421": ("SK", "🇸🇰", "SLOVAKIA"),
    "423": ("LI", "🇱🇮", "LIECHTENSTEIN"), "500": ("FK", "🇫🇰", "FALKLAND ISLANDS"),
    "501": ("BZ", "🇧🇿", "BELIZE"), "502": ("GT", "🇬🇹", "GUATEMALA"),
    "503": ("SV", "🇸🇻", "EL SALVADOR"), "504": ("HN", "🇭🇳", "HONDURAS"),
    "505": ("NI", "🇳🇮", "NICARAGUA"), "506": ("CR", "🇨🇷", "COSTA RICA"),
    "507": ("PA", "🇵🇦", "PANAMA"), "509": ("HT", "🇭🇹", "HAITI"),
    "590": ("GP", "🇬🇵", "GUADELOUPE"), "591": ("BO", "🇧🇴", "BOLIVIA"),
    "592": ("GY", "🇬🇾", "GUYANA"), "593": ("EC", "🇪🇨", "ECUADOR"),
    "594": ("GF", "🇬🇫", "FRENCH GUIANA"), "595": ("PY", "🇵🇾", "PARAGUAY"),
    "596": ("MQ", "🇲🇶", "MARTINIQUE"), "597": ("SR", "🇸🇷", "SURINAME"),
    "598": ("UY", "🇺🇾", "URUGUAY"), "599": ("BQ", "🇧🇶", "CARIBBEAN NETHERLANDS"),
    "670": ("TL", "🇹🇱", "TIMOR-LESTE"), "672": ("NF", "🇳🇫", "NORFOLK ISLAND"),
    "673": ("BN", "🇧🇳", "BRUNEI"), "674": ("NR", "🇳🇷", "NAURU"),
    "675": ("PG", "🇵🇬", "PAPUA NEW GUINEA"), "676": ("TO", "🇹🇴", "TONGA"),
    "677": ("SB", "🇸🇧", "SOLOMON ISLANDS"), "678": ("VU", "🇻🇺", "VANUATU"),
    "679": ("FJ", "🇫🇯", "FIJI"), "680": ("PW", "🇵🇼", "PALAU"),
    "681": ("WF", "🇼🇫", "WALLIS AND FUTUNA"), "682": ("CK", "🇨🇰", "COOK ISLANDS"),
    "683": ("NU", "🇳🇺", "NIUE"), "685": ("WS", "🇼🇸", "SAMOA"),
    "686": ("KI", "🇰🇮", "KIRIBATI"), "687": ("NC", "🇳🇨", "NEW CALEDONIA"),
    "688": ("TV", "🇹🇻", "TUVALU"), "689": ("PF", "🇵🇫", "FRENCH POLYNESIA"),
    "690": ("TK", "🇹🇰", "TOKELAU"), "691": ("FM", "🇫🇲", "MICRONESIA"),
    "692": ("MH", "🇲🇭", "MARSHALL ISLANDS"), "850": ("KP", "🇰🇵", "NORTH KOREA"),
    "852": ("HK", "🇭🇰", "HONG KONG"), "853": ("MO", "🇲🇴", "MACAO"),
    "855": ("KH", "🇰🇭", "CAMBODIA"), "856": ("LA", "🇱🇦", "LAOS"),
    "880": ("BD", "🇧🇩", "BANGLADESH"), "886": ("TW", "🇹🇼", "TAIWAN"),
    "960": ("MV", "🇲🇻", "MALDIVES"), "961": ("LB", "🇱🇧", "LEBANON"),
    "962": ("JO", "🇯🇴", "JORDAN"), "963": ("SY", "🇸🇾", "SYRIA"),
    "964": ("IQ", "🇮🇶", "IRAQ"), "965": ("KW", "🇰🇼", "KUWAIT"),
    "966": ("SA", "🇸🇦", "SAUDI ARABIA"), "967": ("YE", "🇾🇪", "YEMEN"),
    "968": ("OM", "🇴🇲", "OMAN"), "970": ("PS", "🇵🇸", "PALESTINE"),
    "971": ("AE", "🇦🇪", "UAE"), "972": ("IL", "🇮🇱", "ISRAEL"),
    "973": ("BH", "🇧🇭", "BAHRAIN"), "974": ("QA", "🇶🇦", "QATAR"),
    "975": ("BT", "🇧🇹", "BHUTAN"), "976": ("MN", "🇲🇳", "MONGOLIA"),
    "977": ("NP", "🇳🇵", "NEPAL"), "992": ("TJ", "🇹🇯", "TAJIKISTAN"),
    "993": ("TM", "🇹🇲", "TURKMENISTAN"), "994": ("AZ", "🇦🇿", "AZERBAIJAN"),
    "995": ("GE", "🇬🇪", "GEORGIA"), "996": ("KG", "🇰🇬", "KYRGYZSTAN"),
    "998": ("UZ", "🇺🇿", "UZBEKISTAN"),
}

def get_country_from_number(number):
    if not number:
        return "Unknown", ""
    clean_number = re.sub(r'^\+|^00', '', number)
    for code in sorted(COUNTRY_CODE_MAP.keys(), key=len, reverse=True):
        if clean_number.startswith(code):
            iso, flag, name = COUNTRY_CODE_MAP[code]
            return name, iso
    return "Unknown", ""

# ================= DATABASE =================
def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS messages (
        id TEXT PRIMARY KEY,
        number TEXT,
        otp TEXT,
        service TEXT,
        country TEXT,
        country_code TEXT,
        timestamp TEXT,
        full_message TEXT,
        payout TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS api_tokens (
        token TEXT PRIMARY KEY,
        name TEXT,
        created_by INTEGER,
        created_at TEXT,
        expires_at TEXT,
        is_active INTEGER DEFAULT 1
    )''')
    conn.commit()
    c.execute("SELECT token FROM api_tokens WHERE token='test_token_123'")
    if not c.fetchone():
        expiry = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
        c.execute(
            "INSERT INTO api_tokens (token, name, created_by, created_at, expires_at, is_active) VALUES (?,?,?,?,?,1)",
            ("test_token_123", "TestToken", ADMIN_IDS[0], datetime.now().strftime("%Y-%m-%d %H:%M:%S"), expiry)
        )
    conn.commit()
    conn.close()

def is_duplicate(number, otp, timestamp):
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT 1 FROM messages 
        WHERE number=? AND otp=? 
        AND ABS(strftime('%s', timestamp) - strftime('%s', ?)) < 1
        LIMIT 1
    """, (number, otp, timestamp))
    exists = c.fetchone() is not None
    conn.close()
    return exists

def save_message(msg_id, number, otp, service, country, country_code, timestamp, full_message, payout=""):
    conn = get_db()
    c = conn.cursor()
    c.execute(
        """INSERT OR IGNORE INTO messages 
           (id, number, otp, service, country, country_code, timestamp, full_message, payout) 
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (msg_id, number, otp, service, country, country_code, timestamp, full_message, payout)
    )
    conn.commit()
    conn.close()

def get_all_otps(limit=50):
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "SELECT number, otp, service, country, country_code, timestamp, full_message, payout FROM messages ORDER BY timestamp DESC LIMIT ?",
        (limit,)
    )
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_otp_count():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM messages")
    return c.fetchone()[0]

# ================= TOKEN FUNCTIONS =================
def get_token_info(token):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM api_tokens WHERE token=?", (token,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def create_token(name, days=30):
    token = secrets.token_hex(16)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    expires_at = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO api_tokens (token, name, created_by, created_at, expires_at, is_active) VALUES (?,?,?,?,?,1)",
        (token, name, ADMIN_IDS[0], created_at, expires_at)
    )
    conn.commit()
    conn.close()
    return token, created_at, expires_at

def deactivate_token(token):
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE api_tokens SET is_active=0 WHERE token=?", (token,))
    conn.commit()
    conn.close()

def activate_token(token):
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE api_tokens SET is_active=1 WHERE token=?", (token,))
    conn.commit()
    conn.close()

def get_all_tokens():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM api_tokens ORDER BY created_at DESC")
    return [dict(row) for row in c.fetchall()]

def get_token_count():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM api_tokens")
    return c.fetchone()[0]

def get_active_count():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM api_tokens WHERE is_active=1 AND expires_at > datetime('now')")
    return c.fetchone()[0]

def get_inactive_count():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM api_tokens WHERE is_active=0 OR expires_at <= datetime('now')")
    return c.fetchone()[0]

# ================= OTP EXTRACTION (FULLY UPDATED) =================
def extract_otp_from_sms(sms_text):
    if not sms_text:
        return None
    
    text = ' '.join(sms_text.split())
    
    # ১. স্পেস-সহ ডিজিট OTP (হ্যাশট্যাগের পর)
    match = re.search(r'#\s*(\d{3})\s+(\d{3})', text)
    if match:
        return match.group(1) + match.group(2)
    
    match = re.search(r'#\s*(\d{2})\s+(\d{3})', text)
    if match:
        return match.group(1) + match.group(2)
    
    match = re.search(r'#\s*(\d{3})\s+(\d{2})', text)
    if match:
        return match.group(1) + match.group(2)
    
    match = re.search(r'#\s*(\d{4})\s+(\d{4})', text)
    if match:
        return match.group(1) + match.group(2)
    
    # ২. আলফানিউমেরিক OTP (হ্যাশট্যাগের পর)
    match = re.search(r'#\s*([A-Z0-9]{4,10})\b', text, re.I)
    if match:
        return match.group(1)
    
    # ৩. ডিজিট OTP (হ্যাশট্যাগের পর, স্পেস ছাড়া)
    match = re.search(r'#\s*(\d{4,8})\b', text)
    if match:
        return match.group(1)
    
    # ৪. "code/otp" ইত্যাদির পর
    match = re.search(r'(?:code|otp|pin|verification|auth|security code|one[- ]time|password)\s*(?:is\s*)?[:;.]?\s*#?\s*(\d{4,8})', text, re.I)
    if match:
        return match.group(1)
    
    # ৫. সরাসরি ডিজিট (শব্দের মধ্যে)
    match = re.search(r'\b(\d{4,8})\b', text)
    if match:
        return match.group(1)
    
    # ৬. আলফানিউমেরিক (সরাসরি)
    match = re.search(r'\b([A-Z0-9]{4,10})\b', text, re.I)
    if match:
        return match.group(1)
    
    # ৭. ড্যাশ বা স্পেস-সহ ডিজিট (বিভিন্ন ফরম্যাট)
    match = re.search(r'(\d{3})[-—\s](\d{3})', text)
    if match:
        return match.group(1) + match.group(2)
    
    match = re.search(r'(\d{2})[-—\s](\d{3})', text)
    if match:
        return match.group(1) + match.group(2)
    
    match = re.search(r'(\d{3})[-—\s](\d{2})', text)
    if match:
        return match.group(1) + match.group(2)
    
    match = re.search(r'(\d{4})[-—\s](\d{4})', text)
    if match:
        return match.group(1) + match.group(2)
    
    match = re.search(r'[\(\[]\s*(\d{4,8})\s*[\)\]]', text)
    if match:
        return match.group(1)
    
    return None

def detect_service_from_sms(msg, cli=""):
    if not msg:
        return "UNKNOWN"
    if cli:
        cli_lower = cli.lower().strip()
        if cli_lower in ["facebook", "fb"]:
            return "Instagram"
        if cli_lower in ["whatsapp", "wa"]:
            return "WhatsApp"
        if cli_lower in ["telegram", "tg"]:
            return "Telegram"
        if cli_lower in ["instagram", "ig"]:
            return "Instagram"
        if cli_lower in ["google", "gmail"]:
            return "Google"
        if cli_lower in ["amazon"]:
            return "Amazon"
        if cli_lower in ["msverify"]:
            return "msverify"
        if cli_lower in ["uber"]:
            return "Uber"
        if cli_lower in ["binance"]:
            return "Binance"
        if cli_lower in ["netflix"]:
            return "Netflix"
    msg_l = msg.lower()
    patterns = {
        "WhatsApp": [r'whatsapp'],
        "Telegram": [r'telegram'],
        "Instagram": [r'instagram', r'ig'],
        "Google": [r'google', r'gmail'],
        "Amazon": [r'amazon'],
        "Uber": [r'uber'],
        "Binance": [r'binance'],
        "Netflix": [r'netflix'],
        "msverify": [r'msverify'],
    }
    for srv, pats in patterns.items():
        for p in pats:
            if re.search(p, msg_l):
                return srv
    return "UNKNOWN"

# ================= API CALL =================
async def fetch_otp_from_api():
    params = {"token": API_TOKEN, "records": 100}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(API_URL, params=params, timeout=30) as response:
                if response.status == 200:
                    data = await response.json()
                    if data and data.get("status") == "success":
                        return data.get("data", [])
                return []
    except:
        return []

# ================= MONITOR LOOP =================
async def monitor_loop():
    while True:
        try:
            records = await fetch_otp_from_api()
            if records:
                new_count = 0
                for item in records:
                    try:
                        timestamp = item.get("dt", "")
                        number = item.get("num", "")
                        cli = item.get("cli", "")
                        message = item.get("message", "")
                        payout = item.get("payout", "")
                        
                        if not number or not message:
                            continue
                        
                        otp = extract_otp_from_sms(message)
                        if not otp:
                            otp = "N/A"
                        
                        service = detect_service_from_sms(message, cli)
                        country, country_code = get_country_from_number(number)
                        
                        if is_duplicate(number, otp, timestamp):
                            continue
                        
                        msg_id = f"{timestamp}_{number}_{otp}"
                        save_message(msg_id, number, otp, service, country, country_code, timestamp, message, payout)
                        new_count += 1
                        print(f"💾 NEW OTP: {otp} | {service} | {number}")
                    except:
                        continue
                if new_count:
                    print(f"📤 Stored {new_count} new OTPs")
            await asyncio.sleep(REFRESH_INTERVAL)
        except:
            await asyncio.sleep(REFRESH_INTERVAL)

# ================= LOCAL API SERVER =================
api_app = Flask(__name__)

@api_app.route('/ping', methods=['GET'])
def ping():
    return jsonify({"status": "ok", "message": "API is running!"})

@api_app.route('/all_otp', methods=['GET'])
def all_otp_api():
    token = request.args.get('token')
    if not token:
        return jsonify({"status": "error", "error": "missing_token"}), 400
    info = get_token_info(token)
    if not info or info["is_active"] != 1 or info["expires_at"] < datetime.now().strftime("%Y-%m-%d %H:%M:%S"):
        return jsonify({"status": "error", "error": "invalid_token"}), 401
    rows = get_all_otps(50)
    formatted = [{
        "number": row.get("number", ""),
        "otp": row.get("otp", ""),
        "timestamp": row.get("timestamp", ""),
        "service": row.get("service", "UNKNOWN"),
        "country": row.get("country", "Unknown"),
        "country_code": row.get("country_code", ""),
        "message": row.get("full_message", ""),
        "payout": row.get("payout", "")
    } for row in rows]
    return jsonify({
        "status": "success",
        "Sms": f"Found {len(formatted)} recent OTPs",
        "data": {"total": len(formatted), "otps": formatted}
    })

@api_app.route('/get_otp', methods=['GET'])
def get_otp_api():
    token = request.args.get('token')
    number = request.args.get('number')
    if not token or not number:
        return jsonify({"status": "error", "message": "Token and number required"}), 400
    info = get_token_info(token)
    if not info or info["is_active"] != 1 or info["expires_at"] < datetime.now().strftime("%Y-%m-%d %H:%M:%S"):
        return jsonify({"status": "error", "error": "invalid_token"}), 401
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "SELECT otp, timestamp, service, country, country_code, full_message, payout FROM messages WHERE number=? ORDER BY timestamp DESC LIMIT 50",
        (number,)
    )
    rows = c.fetchall()
    conn.close()
    if not rows:
        return jsonify({"status": "not_found", "data": {"number": number, "total_otps": 0, "otps": []}})
    formatted = [{
        "otp": row[0],
        "timestamp": row[1],
        "service": row[2],
        "country": row[3],
        "country_code": row[4],
        "message": row[5],
        "payout": row[6]
    } for row in rows]
    return jsonify({"status": "success", "data": {"number": number, "total_otps": len(formatted), "otps": formatted}})

@api_app.route('/stats', methods=['GET'])
def api_stats():
    token = request.args.get('token')
    if not token:
        return jsonify({"status": "error", "message": "Token required"}), 400
    info = get_token_info(token)
    if not info or info["is_active"] != 1:
        return jsonify({"status": "error", "error": "invalid_token"}), 401
    return jsonify({
        "status": "success",
        "data": {
            "total_otps": get_otp_count(),
            "total_tokens": get_token_count(),
            "active_tokens": get_active_count()
        }
    })

@api_app.route('/check_token', methods=['GET'])
def check_token_api():
    token = request.args.get('token')
    if not token:
        return jsonify({"status": "error", "error": "missing_token"}), 400
    info = get_token_info(token)
    if not info:
        return jsonify({"status": "error", "error": "invalid_token"}), 401
    is_valid = info["is_active"] == 1 and info["expires_at"] > datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return jsonify({
        "status": "success",
        "data": {
            "token": token,
            "is_valid": is_valid,
            "name": info["name"],
            "expires_at": info["expires_at"],
            "is_active": bool(info["is_active"])
        }
    })

@api_app.route('/tokens', methods=['GET'])
def list_tokens_api():
    token = request.args.get('token')
    if not token:
        return jsonify({"status": "error", "error": "missing_token"}), 400
    info = get_token_info(token)
    if not info or info["is_active"] != 1 or info["created_by"] not in ADMIN_IDS:
        return jsonify({"status": "error", "error": "unauthorized"}), 401
    tokens = get_all_tokens()
    return jsonify({"status": "success", "data": tokens})

def start_api_server():
    api_app.run(host=API_HOST, port=API_PORT, debug=False, use_reloader=False)

# ================= TELEGRAM BOT =================
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("⛔ Unauthorized")
        return
    await update.message.reply_text(
        "🤖 <b>OTP Bot</b>\n\n"
        "📌 /start - This message\n"
        "📌 /panel - Management Panel\n"
        "📌 /stats - Statistics\n"
        "📌 /otps - Recent OTPs\n"
        "📌 /search <number> - Search",
        parse_mode="HTML"
    )

async def panel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    keyboard = [
        [InlineKeyboardButton("📋 Recent OTPs", callback_data="otps")],
        [InlineKeyboardButton("📊 Statistics", callback_data="stats")],
        [InlineKeyboardButton("🔑 Create Token (7d)", callback_data="token_7")],
        [InlineKeyboardButton("🔑 Create Token (30d)", callback_data="token_30")],
        [InlineKeyboardButton("🔑 Create Token (90d)", callback_data="token_90")],
        [InlineKeyboardButton("📋 List Tokens", callback_data="list_tokens")],
        [InlineKeyboardButton("ℹ️ Token Info", callback_data="token_info")],
        [InlineKeyboardButton("❌ Remove Token", callback_data="remove_token")],
        [InlineKeyboardButton("✅ Enable Token", callback_data="enable_token")],
        [InlineKeyboardButton("🔄 Refresh", callback_data="refresh")],
    ]
    await update.message.reply_text(
        f"🤖 <b>Management Panel</b>\n\n"
        f"📊 Total OTPs: <b>{get_otp_count()}</b>\n"
        f"🔑 Active Tokens: <b>{get_active_count()}</b>",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="HTML"
    )

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    await update.message.reply_text(
        f"📊 <b>Statistics</b>\n\n"
        f"📈 Total OTPs: <b>{get_otp_count()}</b>\n"
        f"🔑 Total Tokens: <b>{get_token_count()}</b>\n"
        f"🟢 Active: <b>{get_active_count()}</b>\n"
        f"🔴 Inactive: <b>{get_inactive_count()}</b>",
        parse_mode="HTML"
    )

async def otps_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    rows = get_all_otps(10)
    if not rows:
        await update.message.reply_text("📭 No OTPs found")
        return
    text = "📋 <b>Recent OTPs</b>\n\n"
    for row in rows:
        text += f"📱 {row['number']}\n🔑 <code>{row['otp']}</code>\n🏷️ {row['service']}\n🌍 {row['country']} ({row.get('country_code', '')})\n⏰ {row['timestamp']}\n─\n"
    await update.message.reply_text(text, parse_mode="HTML")

async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not context.args:
        await update.message.reply_text("Usage: /search <number>")
        return
    number = context.args[0]
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "SELECT otp, timestamp, service FROM messages WHERE number=? ORDER BY timestamp DESC LIMIT 10",
        (number,)
    )
    rows = c.fetchall()
    conn.close()
    if not rows:
        await update.message.reply_text(f"❌ No OTPs found for {number}")
        return
    text = f"🔍 <b>OTPs for {number}</b>\n\n"
    for row in rows:
        text += f"🔑 <code>{row[0]}</code> | 🏷️ {row[2]} | ⏰ {row[1]}\n"
    await update.message.reply_text(text, parse_mode="HTML")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if query.data == "otps":
        rows = get_all_otps(10)
        if not rows:
            await query.edit_message_text("📭 No OTPs found")
            return
        text = "📋 <b>Recent OTPs</b>\n\n"
        for row in rows:
            text += f"📱 {row['number']} | 🔑 <code>{row['otp']}</code>\n🏷️ {row['service']} | 🌍 {row['country']} ({row.get('country_code', '')})\n⏰ {row['timestamp']}\n─\n"
        await query.edit_message_text(text, parse_mode="HTML")
    
    elif query.data == "stats":
        text = (
            f"📊 <b>Statistics</b>\n\n"
            f"📈 Total OTPs: <b>{get_otp_count()}</b>\n"
            f"🔑 Total Tokens: <b>{get_token_count()}</b>\n"
            f"🟢 Active: <b>{get_active_count()}</b>\n"
            f"🔴 Inactive: <b>{get_inactive_count()}</b>"
        )
        await query.edit_message_text(text, parse_mode="HTML")
    
    elif query.data.startswith("token_"):
        days = int(query.data.split("_")[1])
        token, created, expires = create_token(f"Token_{datetime.now().strftime('%Y%m%d')}", days)
        text = (
            f"✅ <b>New Token Created!</b>\n\n"
            f"🔑 Token: <code>{token}</code>\n"
            f"📅 Expires: {expires}\n"
            f"📆 Duration: {days} days"
        )
        await query.edit_message_text(text, parse_mode="HTML")
    
    elif query.data == "list_tokens":
        tokens = get_all_tokens()
        if not tokens:
            await query.edit_message_text("⚠️ No tokens found")
            return
        text = "📋 <b>All Tokens</b>\n\n"
        for t in tokens[:10]:
            status = "🟢" if t["is_active"] == 1 and t["expires_at"] > datetime.now().strftime("%Y-%m-%d %H:%M:%S") else "🔴"
            text += f"{status} <b>{t['name']}</b>\n"
            text += f"<code>{t['token']}</code>\n"
            text += f"⏰ {t['expires_at']}\n"
            text += "─" * 20 + "\n"
        await query.edit_message_text(text, parse_mode="HTML")
    
    elif query.data == "token_info":
        await query.edit_message_text(
            "ℹ️ <b>Token Info</b>\n\n"
            "Send token like:\n"
            "<code>/tokeninfo your_token_here</code>",
            parse_mode="HTML"
        )
    
    elif query.data == "remove_token":
        await query.edit_message_text(
            "❌ <b>Remove Token</b>\n\n"
            "Send token like:\n"
            "<code>/removetoken your_token_here</code>",
            parse_mode="HTML"
        )
    
    elif query.data == "enable_token":
        await query.edit_message_text(
            "✅ <b>Enable Token</b>\n\n"
            "Send token like:\n"
            "<code>/enabletoken your_token_here</code>",
            parse_mode="HTML"
        )
    
    elif query.data == "refresh":
        keyboard = [
            [InlineKeyboardButton("📋 Recent OTPs", callback_data="otps")],
            [InlineKeyboardButton("📊 Statistics", callback_data="stats")],
            [InlineKeyboardButton("🔑 Create Token (7d)", callback_data="token_7")],
            [InlineKeyboardButton("🔑 Create Token (30d)", callback_data="token_30")],
            [InlineKeyboardButton("🔑 Create Token (90d)", callback_data="token_90")],
            [InlineKeyboardButton("📋 List Tokens", callback_data="list_tokens")],
            [InlineKeyboardButton("ℹ️ Token Info", callback_data="token_info")],
            [InlineKeyboardButton("❌ Remove Token", callback_data="remove_token")],
            [InlineKeyboardButton("✅ Enable Token", callback_data="enable_token")],
            [InlineKeyboardButton("🔄 Refresh", callback_data="refresh")],
        ]
        await query.edit_message_text(
            f"🤖 <b>Panel Refreshed</b>\n\n📊 Total OTPs: {get_otp_count()}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML"
        )

async def tokeninfo_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not context.args:
        await update.message.reply_text("Usage: /tokeninfo <token>")
        return
    token = context.args[0]
    info = get_token_info(token)
    if not info:
        await update.message.reply_text("❌ Token not found")
        return
    is_valid = info["is_active"] == 1 and info["expires_at"] > datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status = "🟢 Active" if is_valid else "🔴 Inactive"
    text = (
        f"ℹ️ <b>Token Information</b>\n\n"
        f"🔑 Token: <code>{token}</code>\n"
        f"🏷️ Name: {info['name']}\n"
        f"📊 Status: {status}\n"
        f"📅 Created: {info['created_at']}\n"
        f"⏰ Expires: {info['expires_at']}"
    )
    await update.message.reply_text(text, parse_mode="HTML")

async def removetoken_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not context.args:
        await update.message.reply_text("Usage: /removetoken <token>")
        return
    token = context.args[0]
    info = get_token_info(token)
    if not info:
        await update.message.reply_text("❌ Token not found")
        return
    deactivate_token(token)
    await update.message.reply_text(f"✅ Token <code>{token[:16]}...</code> deactivated", parse_mode="HTML")

async def enabletoken_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return
    if not context.args:
        await update.message.reply_text("Usage: /enabletoken <token>")
        return
    token = context.args[0]
    info = get_token_info(token)
    if not info:
        await update.message.reply_text("❌ Token not found")
        return
    activate_token(token)
    await update.message.reply_text(f"✅ Token <code>{token[:16]}...</code> activated", parse_mode="HTML")

# ================= MAIN =================
async def main_async():
    init_db()
    asyncio.create_task(monitor_loop())
    threading.Thread(target=start_api_server, daemon=True).start()
    time.sleep(2)
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("panel", panel_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("otps", otps_command))
    app.add_handler(CommandHandler("search", search_command))
    app.add_handler(CommandHandler("tokeninfo", tokeninfo_command))
    app.add_handler(CommandHandler("removetoken", removetoken_command))
    app.add_handler(CommandHandler("enabletoken", enabletoken_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    
    print("🚀 Bot Started!")
    print(f"🔄 Checking API every {REFRESH_INTERVAL} second(s)")
    print("📱 Commands: /start, /panel, /stats, /otps, /search")
    
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    
    while True:
        await asyncio.sleep(1)

def main():
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print("🛑 Bot stopped")

if __name__ == "__main__":
    main()
