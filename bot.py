import json
import os
import time

from bale import (
    Bot,
    Message,
    InputFile,
    Location,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from bale.ui import MenuKeyboardMarkup, MenuKeyboardButton

from config import TOKEN
from about import ABOUT_BOT, ABOUT_CITY, CHANNEL_LINK
from places import PLACES


# =========================
# تنظیمات ربات
# =========================

bot = Bot(TOKEN)

ADMIN_ID = 2093153104
USERS_FILE = "users.json"


# =========================
# منوی اصلی
# =========================

main_menu = MenuKeyboardMarkup()

main_menu.add(
    MenuKeyboardButton("🏛 مکان‌های تاریخی")
)

main_menu.add(
    MenuKeyboardButton("🏙 درباره شهر زواره")
)

main_menu.add(
    MenuKeyboardButton("ℹ️ درباره ربات")
)

main_menu.add(
    MenuKeyboardButton("📚 پایگاه حفظ و نشر آثار")
)

main_menu.add(
    MenuKeyboardButton("📢 کانال‌های زواره‌نامه")
)


# =========================
# کانال‌های زواره‌نامه
# =========================

channels_menu = InlineKeyboardMarkup()

channels_menu.add(
    InlineKeyboardButton(
        text="📱 کانال زواره‌نامه در بله",
        url="https://ble.ir/ZavarehNameOffice"
    )
)

channels_menu.add(
    InlineKeyboardButton(
        text="✈️ کانال زواره‌نامه در تلگرام",
        url="https://t.me/ZavarehNameOffice"
    )
)


# =========================
# نام‌های جایگزین
# =========================

ALIASES = {
    "جامع": "مسجد جامع زواره",
    "مسجد جامع": "مسجد جامع زواره",

    "پامنار": "مسجد پامنار زواره",
    "مسجد پامنار": "مسجد پامنار زواره",

    "قلعه": "قلعه سنگ‌بست",
    "قلعه سنگ بست": "قلعه سنگ‌بست",

    "امامزاده": "امامزاده یحیی زواره",

    "بازار": "بازار تاریخی زواره",

    "حسینیه کوچک": "حسینیه کوچک زواره",

    "حسینیه بزرگ": "حسینیه بزرگ زواره",

    "یخچال": "یخچال سنتی زواره",
}


# =========================
# عکس و لوکیشن مکان‌ها
# =========================

PLACE_MEDIA = {

    "مسجد جامع زواره": {
        "photos": [
            "photos/jame1.jpeg",
            "photos/jame2.jpeg",
            "photos/jame3.jpeg",
        ],
        "latitude": 33.44912197942945,
        "longitude": 52.491884194314466,
    },

    "مسجد پامنار زواره": {
        "photos": [
            "photos/menar1.jpeg",
            "photos/menar2.jpeg",
            "photos/menar3.jpeg",
        ],
        "latitude": 33.44862682720324,
        "longitude": 52.49495163559912,
    },

    "قلعه سنگ‌بست": {
        "photos": [
            "photos/galae1.jpeg",
            "photos/galae2.jpeg",
        ],
        "latitude": 33.450117031032775,
        "longitude": 52.49523259699343,
    },

    "امامزاده یحیی زواره": {
        "photos": [
            "photos/emam1.jpeg",
            "photos/emam2.jpeg",
            "photos/emam3.jpeg",
        ],
        "latitude": 33.45030333967893,
        "longitude": 52.4923924729228,
    },

    "حسینیه کوچک زواره": {
        "photos": [
            "photos/Hokochak1.jpeg",
            "photos/Hokochak2.jpeg",
            "photos/Hokochak3.jpeg",
        ],
        "latitude": 33.44854010533599,
        "longitude": 52.492385096848004,
    },

    "حسینیه بزرگ زواره": {
        "photos": [
            "photos/Hobozorg1.jpeg",
            "photos/Hobozorg2.jpeg",
        ],
        "latitude": 33.45020515003693,
        "longitude": 52.4927307665348,
    },

    "بازار تاریخی زواره": {
        "photos": [],
        "latitude": 33.44716261475968,
        "longitude": 52.49264359474181,
    },

    "یخچال سنتی زواره": {
        "photos": [
            "photos/yakh1.jpeg",
            "photos/yakh2.jpeg",
        ],
        "latitude": 33.45057549999998,
        "longitude": 52.49715439999999,
    },

    "مسجد کرسی زواره": {
        "photos": [],
        "latitude": 33.450400130499304,
        "longitude": 52.49261777848004,
    },
}


# =========================
# حالت ارسال همگانی
# =========================

broadcast_mode = set()


# =========================
# کاربران
# =========================

def load_users():

    if not os.path.exists(USERS_FILE):
        return []

    try:

        with open(
            USERS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except Exception:

        return []


def save_users(users):

    with open(
        USERS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            users,
            file,
            ensure_ascii=False,
            indent=2
        )


def add_user(user_id):

    users = load_users()

    user_id = str(user_id)

    if user_id not in users:

        users.append(user_id)

        save_users(users)

    return len(users)


# =========================
# بررسی ادمین
# =========================

def is_admin(message):

    try:

        return (
            str(message.from_user.user_id)
            == str(ADMIN_ID)
        )

    except Exception:

        return False


# =========================
# ارسال اطلاعات مکان
# =========================

async def send_place(message, name):

    await message.reply(
        PLACES[name],
        components=main_menu
    )

    media = PLACE_MEDIA.get(name)

    if not media:
        return

    # =========================
    # ارسال عکس‌ها
    # =========================

    for photo_path in media["photos"]:

        if not os.path.exists(photo_path):

            print(
                "عکس پیدا نشد:",
                photo_path
            )

            continue

        try:

            with open(photo_path, "rb") as f:
                photo_data = f.read()

            photo = InputFile(
                photo_data,
                file_name=os.path.basename(photo_path)
            )

            await message.reply_photo(
                photo=photo
            )

            print(
                "عکس ارسال شد:",
                photo_path
            )

        except Exception as e:

            print(
                "خطا در ارسال عکس:",
                photo_path,
                e
            )

    # =========================
    # ارسال لوکیشن
    # =========================

    try:

        location = Location(
            media["longitude"],
            media["latitude"]
        )

        await message.reply_location(
            location
        )

        print(
            "لوکیشن ارسال شد:",
            media["latitude"],
            media["longitude"]
        )

    except Exception as e:

        print(
            "خطا در ارسال لوکیشن:",
            e
        )


# =========================
# آماده شدن ربات
# =========================

@bot.event
async def on_ready():

    print(
        "================================"
    )

    print(
        "ربات زواره‌نامه اجرا شد!"
    )

    print(
        "================================"
    )

    print(
        "Admin ID:",
        ADMIN_ID
    )


# =========================
# دریافت پیام
# =========================

@bot.event
async def on_message(message: Message):

    if not message.content:
        return

    text = message.content.strip()


    # =========================
    # ثبت کاربر
    # =========================

    try:

        user_id = message.from_user.user_id

        count = add_user(
            user_id
        )

        print(
            "Users:",
            count
        )

    except Exception:

        pass


    # =========================
    # شناسه کاربر
    # =========================

    try:

        current_user_id = str(
            message.from_user.user_id
        )

    except Exception:

        current_user_id = ""


    # =========================
    # ارسال همگانی
    # =========================

    if current_user_id in broadcast_mode:

        if text == "❌ لغو":

            broadcast_mode.discard(
                current_user_id
            )

            await message.reply(
                "❌ ارسال همگانی لغو شد.",
                components=main_menu
            )

            return


        users = load_users()

        sent = 0
        failed = 0


        await message.reply(
            "⏳ ارسال پیام همگانی شروع شد..."
        )


        for target_id in users:

            try:

                await bot.send_message(
                    int(target_id),
                    text
                )

                sent += 1

            except Exception as e:

                failed += 1

                print(
                    "خطا در ارسال به",
                    target_id,
                    ":",
                    e
                )


        broadcast_mode.discard(
            current_user_id
        )


        await message.reply(
            f"""✅ ارسال همگانی تمام شد.

📨 ارسال موفق: {sent}
❌ ناموفق: {failed}
👥 تعداد کاربران: {len(users)}""",
            components=main_menu
        )

        return


    # =========================
    # شروع
    # =========================

    if text == "/start":

        await message.reply(
            """🌹 سلام، به ربات زواره‌نامه خوش آمدید.

به کمک این ربات می‌توانید با مکان‌های تاریخی و فرهنگ شهر تاریخی زواره آشنا شوید.

لطفاً یکی از گزینه‌های زیر را انتخاب کنید. 👇""",
            components=main_menu
        )

        return


    # =========================
    # پنل مدیریت
    # =========================

    if text == "/admin":

        if not is_admin(message):

            await message.reply(
                "❌ شما اجازه ورود به پنل مدیریت را ندارید."
            )

            return


        await message.reply(
            """👑 پنل مدیریت زواره‌نامه

 آمار ربات
 ارسال پیام همگانی

لطفاً دستور موردنظر را ارسال کنید.""",
            components=main_menu
        )

        return


    # =========================
    # آمار ربات
    # =========================

    if text == "آمار ربات":

        if not is_admin(message):

            await message.reply(
                "❌ شما اجازه دسترسی ندارید."
            )

            return


        users = load_users()


        await message.reply(
            f"""آمار ربات

👥 تعداد کاربران:
{len(users)}

🤖 وضعیت ربات:
فعال ✅""",
            components=main_menu
        )

        return


    # =========================
    # ارسال پیام همگانی
    # =========================

    if text == "ارسال پیام همگانی":

        if not is_admin(message):

            await message.reply(
                "❌ شما اجازه دسترسی ندارید."
            )

            return


        broadcast_mode.add(
            current_user_id
        )


        await message.reply(
            """ارسال پیام همگانی

✏️ حالا پیام موردنظر خود را ارسال کن.

برای لغو عملیات بنویس:

❌ لغو"""
        )

        return


    # =========================
    # درباره ربات
    # =========================

    if text == "ℹ️ درباره ربات":

        await message.reply(
            ABOUT_BOT,
            components=main_menu
        )

        return


    # =========================
    # درباره شهر
    # =========================

    if text == "🏙 درباره شهر زواره":

        await message.reply(
            ABOUT_CITY,
            components=main_menu
        )

        return


    # =========================
    # پایگاه آثار
    # =========================

    if text == "📚 پایگاه حفظ و نشر آثار":

        await message.reply(
            """📚 پایگاه حفظ و نشر آثار کربلایی حسین طاهری

برای ورود به پایگاه روی لینک زیر کلیک کنید:

"""
            + CHANNEL_LINK,
            components=main_menu
        )

        return


    # =========================
    # کانال‌های زواره‌نامه
    # =========================

    if text == "📢 کانال‌های زواره‌نامه":

        await message.reply(
            """📢 کانال‌های رسمی زواره‌نامه

برای ورود به هر کانال، روی دکمه موردنظر بزنید. 👇""",
            components=channels_menu
        )

        return


    # =========================
    # مکان‌های تاریخی
    # =========================

    if text == "🏛 مکان‌های تاریخی":

        names = "\n".join(
            f"• {name}"
            for name in PLACES.keys()
        )


        await message.reply(
            f"""🏛 مکان‌های تاریخی زواره:

{names}

📍 نام مکان موردنظر را ارسال کنید.""",
            components=main_menu
        )

        return


    # =========================
    # نام جایگزین
    # =========================

    if text in ALIASES:

        text = ALIASES[text]


    # =========================
    # پیدا کردن مکان
    # =========================

    for name in PLACES:

        if text == name or text in name:

            await send_place(
                message,
                name
            )

            return


    # =========================
    # پیدا نشد
    # =========================

    await message.reply(
        """❌ موردی با این نام پیدا نشد.

لطفاً از منوی اصلی استفاده کنید یا نام صحیح مکان را ارسال کنید.""",
        components=main_menu
    )


# =========================
# اجرای ربات
# =========================

# =========================
# پردازش آپدیت Webhook
# =========================

async def process_webhook_update(update: dict):
    """آپدیت دریافتی از بله رو به پیام تبدیل و پردازش می‌کنه"""
    from bale import Message

    message_data = update.get("message")
    if not message_data:
        return

    try:
        msg = Message(**message_data) if isinstance(message_data, dict) else message_data
    except Exception as e:
        print("Error parsing message:", e)
        return

    await on_message(msg)