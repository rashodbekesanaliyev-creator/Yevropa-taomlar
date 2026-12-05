import asyncio
import logging
import os
import urllib.parse
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    URLInputFile,
)
from aiogram.enums import ParseMode
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("XATO: .env faylida BOT_TOKEN topilmadi! BOT_TOKEN=tokeningiz deb yozing.")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Foydalanuvchi bo'yicha faol taymer vazifalarini saqlash
active_timers: dict[tuple[int, int], asyncio.Task] = {}

EUROPEAN_MENU_KB = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🍕 Pitsa"), KeyboardButton(text="🍟 Kartoshka fri"), KeyboardButton(text="🥫 Pitsa sousi")],
        [KeyboardButton(text="🥘 Lazanya"), KeyboardButton(text="🍲 Ratatuy"), KeyboardButton(text="🍝 Karbonara")],
        [KeyboardButton(text="🥘 Paelya"), KeyboardButton(text="🥐 Kruassan"), KeyboardButton(text="🥩 Befstroganov")],
        [KeyboardButton(text="🍖 Gulash"), KeyboardButton(text="🧀 Fondyu"), KeyboardButton(text="🍊 Apelsin sharbati")],
        [KeyboardButton(text="🍎 Olma sharbati"), KeyboardButton(text="🍋 Limonad sharbati")],
    ],
    resize_keyboard=True,
)

# Barcha Yevropa taomlari, garnir, sous va sharbatlarning tayyor bazasi (rasm + to'liq retsept)
DISHES_DB = {
    "pitsa": {
        "title": "🍕 Klassik Yevropa Pitsasi (Italiya)",
        "eng": "Italian pepperoni margherita pizza food photography",
        "text": (
            "🍽 <b>Klassik Yevropa Pitsasi (Italiya)</b>\n"
            "Yupqa va chetlari qarsildoq italyan xamirli pitsa.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🌾 Un — 300 gr\n"
            "• 💧 Iliq suv — 180 ml\n"
            "• 🍞 Quruq xamirturush — 1 choy qoshiq\n"
            "• 🫒 Zaytun yog'i — 2 osh qoshiq\n"
            "• 🧂 Tuz — 1 choy qoshiq\n"
            "• 🍬 Shakar — 0.5 choy qoshiq\n"
            "• 🍅 Pitsa sousi — 4–5 osh qoshiq\n"
            "• 🧀 Motsarella pishlog'i — 200 gr\n"
            "• 🍗 Tovuq go'shti — 150 gr\n"
            "• 🍄 Qo'ziqorin — 100 gr\n"
            "• 🌿 Rayhon (bazilik) — ta'bga ko'ra\n\n"
            "⏱ <b>HAR BIR NARSANI NECHA MINUT QIZDIRISH VA TAYYORLASH VAQTI:</b>\n"
            "• 💧 Xamirturush uyg'otish: <b>5–7 minut</b> (iliq suv + shakar + droja)\n"
            "• 🌾 Xamir qorish: <b>10 minut</b> + oshirish: <b>40–60 minut</b>\n"
            "• 🍗 Tovuq go'shtini qizdirib qovurish: <b>7–10 minut</b>\n"
            "• 🍄 Qo'ziqorinni qizdirib qovurish: <b>4–5 minut</b>\n"
            "• 🔥 Pechni oldindan qizdirish: 220°C–250°C da <b>15–20 minut</b>\n\n"
            "🍕 <b>XAMIR USTIGA BIRINCHI NIMA QO'YISH, IKKINCHI BO'LIB NIMA QO'YISH KETMA-KETLIGI (5 minut):</b>\n"
            "• <b>1-bo'lib qo'yiladi:</b> Yoyilgan xamir asosi.\n"
            "• <b>2-bo'lib qo'yiladi:</b> 🍅 Pitsa sousi surtiladi.\n"
            "• <b>3-bo'lib qo'yiladi:</b> 🧀 Motsarella pishlog'ining yarmi sepiladi.\n"
            "• <b>4-bo'lib qo'yiladi:</b> 🍗 Qizdirib olingan tovuq go'shti teriladi.\n"
            "• <b>5-bo'lib qo'yiladi:</b> 🍄 Qizdirib olingan qo'ziqorin teriladi.\n"
            "• <b>6-bo'lib qo'yiladi:</b> Qolgan 🧀 motsarella pishlog'i va 🌿 rayhon sepiladi.\n\n"
            "🔥 <b>PECHDA TURISH VAQTI:</b>\n"
            "• <b>Pechda turish vaqti:</b> 220°C–250°C da <b>10–15 minut</b> pechda turadi.\n"
            "• <b>Pechdan olgach kutish:</b> Kesishdan oldin <b>2–3 minut</b> turadi.\n\n"
            "🍟 <b>PITSA YONIGA KARTOSHKA FRI VA SOUS TAYYORLASH:</b>\n"
            "• <b>Kartoshka fri:</b> 🥔 Somoncha to'g'ralgan kartoshka 170°C–180°C qizigan 🛢 yog'da <b>5–8 minut</b> qovuriladi (yoki pechda 200°C da <b>20–25 minut</b>), olingach 🧂 tuz sepiladi.\n"
            "• <b>Pitsa/fri sousi:</b> Tovada 🫒 zaytun yog'i <b>1–2 minut</b> qizdiriladi → 🧄 sarimsoq va 🍅 pomidor pyuresi solinib <b>8–12 minut</b> qizdirib quyuqlashtiriladi → 🧂 tuz, 🍬 shakar va 🌿 rayhon solib yana <b>2 minut</b> qizdiriladi."
        ),
    },
    "kartoshka fri": {
        "title": "🍟 Yevropacha Kartoshka Fri (Belgiya / Fransiya)",
        "eng": "crispy french fries in basket food photography",
        "text": (
            "🍽 <b>Yevropacha Kartoshka Fri (Belgiya / Fransiya)</b>\n"
            "Tashi qarsildoq, ichi yumshoq oltinrang kartoshka.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🥔 Kartoshka — 500 gr\n"
            "• 🛢 O'simlik yog'i (qovurish uchun) — 400–500 ml\n"
            "• 🧂 Tuz — 1 choy qoshiq\n"
            "• 🌶 Paprika (ixtiyoriy) — 0.5 choy qoshiq\n\n"
            "⏱ <b>QIZDIRISH VA TAYYORLASH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib qilinadi (5 minut):</b> 🥔 Kartoshka bir xil somoncha qilib to'g'raladi, sovuq suvda yuvilib, sochiqda to'liq quritiladi.\n"
            "• <b>2-bo'lib yog' qizdiriladi (5–7 minut):</b> Qozonchadagi 🛢 yog' 170°C–180°C gacha <b>5–7 minut</b> qizdiriladi.\n"
            "• <b>3-bo'lib kartoshka solinadi (5–8 minut):</b> Qizigan yog'ga 🥔 kartoshka solinib, oltinrang bo'lguncha <b>5–8 minut</b> qovuriladi.\n"
            "• <b>4-bo'lib tuzlanadi (1–2 minut):</b> Salfetkaga olib yog'i silqitiladi va issiqligida 🧂 tuz sepiladi.\n\n"
            "🔥 <b>PECHDA TAYYORLASH VARIANTI:</b>\n"
            "• Pechni 200°C da <b>15 minut</b> qizdiring, yog'langan kartoshkani patnisga yoyib <b>20–25 minut</b> pechda pishiring."
        ),
    },
    "pitsa sousi": {
        "title": "🥫 Klassik Italyan Pitsa va Fri Sousi (Italiya)",
        "eng": "italian marinara tomato pizza sauce in bowl food photography",
        "text": (
            "🍽 <b>Klassik Italyan Pitsa va Fri Sousi (Italiya)</b>\n"
            "Pitsa xamiri ustiga surtish va kartoshka fri bilan yeyish uchun xushbo'y pomidor sousi.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🍅 Pomidor pyuresi yoki maydalangan pomidor — 300 gr\n"
            "• 🫒 Zaytun yog'i — 2 osh qoshiq\n"
            "• 🧄 Sarimsoq — 2 tish\n"
            "• 🧂 Tuz — 0.5 choy qoshiq\n"
            "• 🍬 Shakar — 0.5 choy qoshiq\n"
            "• 🌿 Rayhon va oregano — 1 choy qoshiq\n\n"
            "⏱ <b>SOLISH VA NECHA MINUT QIZDIRISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib solinadi (1–2 minut):</b> Kichik qozonchaga 🫒 zaytun yog'i solinib, past olovda <b>1–2 minut</b> qizdiriladi.\n"
            "• <b>2-bo'lib solinadi (30 soniya):</b> Maydalangan 🧄 sarimsoq solinib, hidi chiqquncha <b>30 soniya</b> qizdiriladi.\n"
            "• <b>3-bo'lib solinadi (8–12 minut):</b> 🍅 Pomidor pyuresi solinib, past olovda <b>8–12 minut</b> qizdirib quyuqlashtiriladi.\n"
            "• <b>4-bo'lib solinadi (2 minut):</b> 🧂 Tuz, 🍬 shakar, 🌿 rayhon va oregano solinib, yana <b>2 minut</b> qizdiriladi."
        ),
    },
    "lazanya": {
        "title": "🥘 Klassik Boloneze Lazanya (Italiya)",
        "eng": "baked italian beef lasagna cheese food photography",
        "text": (
            "🍽 <b>Klassik Boloneze Lazanya (Italiya)</b>\n"
            "Qat-qat xamir varaqlari, go'shtli sous va erigan pishloqdan iborat to'yimli italyan taomi.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🍝 Lazanya xamir varaqlari — 250 gr\n"
            "• 🥩 Mol go'shti qiymasi — 400 gr\n"
            "• 🧅 Piyoz — 1 dona\n"
            "• 🍅 Pomidor sousi — 300 gr\n"
            "• 🥛 Sut (Beshamel sousi uchun) — 400 ml\n"
            "• 🧈 Sariyog' — 40 gr\n"
            "• 🌾 Un — 2 osh qoshiq\n"
            "• 🧀 Motsarella va Parmezan pishlog'i — 200 gr\n"
            "• 🫒 Zaytun yog'i, 🧂 tuz, 🌿 oregano\n\n"
            "⏱ <b>HAR BIR NARSANI NECHA MINUT QIZDIRISH:</b>\n"
            "• 🧅 Piyozni 🫒 yog'da qizdirib qovurish: <b>3–4 minut</b>\n"
            "• 🥩 Qiymani qo'shib qovurish: <b>10–12 minut</b>\n"
            "• 🍅 Pomidor sousini qo'shib qaynatish: <b>10 minut</b>\n"
            "• 🥛 Beshamel sousi (🧈 sariyog' <b>1 minut</b> + 🌾 un <b>1 minut</b> + 🥛 sut <b>5–7 minut</b> quyuqlashguncha qizdiriladi)\n"
            "• 🔥 Pechni oldindan qizdirish: 180°C da <b>15 minut</b>\n\n"
            "🥘 <b>QOLIPGA BIRINCHI VA IKKINCHI BO'LIB QO'YISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib qo'yiladi:</b> Qolip tagiga ozgina 🥛 Beshamel sousi.\n"
            "• <b>2-bo'lib qo'yiladi:</b> 🍝 Lazanya xamir varaqlari.\n"
            "• <b>3-bo'lib qo'yiladi:</b> 🥩 Go'shtli Boloneze sousi.\n"
            "• <b>4-bo'lib qo'yiladi:</b> 🥛 Beshamel sousi va 🧀 pishloq (3–4 qavat takrorlanadi, eng ustiga 🧀 pishloq sepiladi).\n\n"
            "🔥 <b>PECHDA TURISH VAQTI:</b>\n"
            "• 180°C pechda <b>30–35 minut</b> pishiriladi. Pechdan olgach kesishdan oldin <b>10 minut</b> dam oldiriladi."
        ),
    },
    "ratatuy": {
        "title": "🍲 Provans Ratatuyi (Fransiya)",
        "eng": "french ratatouille baked vegetables dish food photography",
        "text": (
            "🍽 <b>Provans Ratatuyi (Fransiya)</b>\n"
            "Halqa shaklida terilib pechda pishiriladigan xushbo'y fransuz sabzavotli taomi.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🍆 Baqlajon — 2 dona\n"
            "• 🥒 Kabachki (sukini) — 2 dona\n"
            "• 🍅 Pomidor — 4 dona\n"
            "• 🫑 Bulg'or qalampiri — 1 dona\n"
            "• 🧅 Piyoz — 1 dona\n"
            "• 🧄 Sarimsoq — 2 tish\n"
            "• 🫒 Zaytun yog'i — 3 osh qoshiq\n"
            "• 🌿 Provans o'tlari, 🧂 tuz\n\n"
            "⏱ <b>QIZDIRISH VA TAYYORLASH VAQTI:</b>\n"
            "• 🧅 Piyoz va 🫑 bulg'or qalampirini 🫒 yog'da qovurish: <b>6–8 minut</b>\n"
            "• 🍅 Maydalangan pomidor sousini qizdirish: <b>5 minut</b>\n"
            "• 🔥 Pechni oldindan qizdirish: 190°C da <b>15 minut</b>\n\n"
            "🍲 <b>IDISHGA BIRINCHI VA IKKINCHI QO'YISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib qo'yiladi:</b> Qolip tagiga pishirilgan 🍅 pomidor-qalampirli sous yoyiladi.\n"
            "• <b>2-bo'lib qo'yiladi:</b> Ustiga halqa to'g'ralgan 🍆 baqlajon, 🥒 kabachki va 🍅 pomidor ketma-ket teriladi.\n"
            "• <b>3-bo'lib qo'yiladi:</b> Ustidan 🫒 zaytun yog'i, 🧄 sarimsoq, 🧂 tuz va 🌿 ziravorlar sepiladi.\n\n"
            "🔥 <b>PECHDA TURISH VAQTI:</b>\n"
            "• Ustini folga bilan yopib 190°C da <b>30 minut</b>, folgasini olib yana <b>15 minut</b> (jami <b>45 minut</b>) pechda turadi."
        ),
    },
    "karbonara": {
        "title": "🍝 Spagetti Karbonara (Italiya)",
        "eng": "italian spaghetti carbonara creamy pasta food photography",
        "text": (
            "🍽 <b>Spagetti Karbonara (Italiya)</b>\n"
            "Tuxum sarig'i, qattiq pishloq va qovurilgan go'sht bo'laklari bilan tayyorlanadigan rimcha pasta.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🍝 Spagetti — 250 gr\n"
            "• 🥩 Dudlangan mol go'shti yoki kurka — 150 gr\n"
            "• 🥚 Tuxum sarig'i — 3 dona\n"
            "• 🧀 Parmezan pishlog'i — 80 gr\n"
            "• 🫒 Zaytun yog'i — 1 osh qoshiq\n"
            "• 🧂 Tuz va 🌶 qora murch\n\n"
            "⏱ <b>HAR BIR NARSANI NECHA MINUT QIZDIRISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib (8–10 minut):</b> Qaynagan tuzli suvda 🍝 spagetti <b>8–10 minut</b> pishiriladi.\n"
            "• <b>2-bo'lib (4–5 minut):</b> Tovada 🫒 yog' <b>1 minut</b> qizdirilib, 🥩 go'sht bo'laklari <b>4–5 minut</b> qizarguncha qovuriladi.\n"
            "• <b>3-bo'lib (1–2 minut, olov o'chirilgan holda):</b> Issiq spagetti tovaga solinadi, olov o'chirilib, 🥚 tuxum sarig'i + 🧀 parmezan + 🌶 murch aralashmasi solinib <b>1–2 minut</b> tez aralashtiriladi (pech kerak emas)."
        ),
    },
    "paelya": {
        "title": "🥘 Ispancha Paelya (Ispaniya)",
        "eng": "spanish seafood chicken paella pan food photography",
        "text": (
            "🍽 <b>Ispancha Paelya (Ispaniya)</b>\n"
            "Za'faron va zaytun yog'ida tayyorlanadigan an'anaviy ispan guruchli taomi.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🍚 Dumaloq guruch — 300 gr\n"
            "• 🍗 Tovuq go'shti — 250 gr\n"
            "• 🧅 Piyoz — 1 dona\n"
            "• 🫑 Bulg'or qalampiri — 1 dona\n"
            "• 🍅 Pomidor — 2 dona\n"
            "• 🫛 Yashil no'xat — 100 gr\n"
            "• 💧 Issiq bulyon yoki suv — 600 ml\n"
            "• 🫒 Zaytun yog'i, 🧂 tuz, 🌿 kurkuma/za'faron\n\n"
            "⏱ <b>SOLISH VA NECHA MINUT QIZDIRISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib (1–2 minut):</b> Keng tovada 🫒 zaytun yog'i <b>1–2 minut</b> qizdiriladi.\n"
            "• <b>2-bo'lib (7–8 minut):</b> 🍗 Tovuq bo'laklari solinib <b>7–8 minut</b> qizarguncha qovuriladi.\n"
            "• <b>3-bo'lib (5 minut):</b> 🧅 Piyoz, 🫑 qalampir va 🍅 pomidor solinib <b>5 minut</b> qovuriladi.\n"
            "• <b>4-bo'lib (18–20 minut):</b> 🍚 Guruch, 🌿 za'faron, 🧂 tuz va 💧 issiq bulyon solinib, aralashtirmasdan o'rta-past olovda <b>18–20 minut</b> pishiriladi."
        ),
    },
    "kruassan": {
        "title": "🥐 Fransuzcha Kruassan (Fransiya)",
        "eng": "freshly baked flaky french croissants food photography",
        "text": (
            "🍽 <b>Fransuzcha Kruassan (Fransiya)</b>\n"
            "Qatlama sariyog'li xamirdan pechda pishiriladigan mashhur fransuz nonushta pishirig'i.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🌾 Un — 350 gr\n"
            "• 🧈 Sariyog' (qatlama uchun) — 180 gr\n"
            "• 🥛 Iliq sut — 150 ml\n"
            "• 🍞 Xamirturush — 1.5 choy qoshiq\n"
            "• 🍬 Shakar — 2 osh qoshiq\n"
            "• 🧂 Tuz — 0.5 choy qoshiq\n"
            "• 🥚 Tuxum sarig'i (ustiga surtish uchun) — 1 dona\n\n"
            "⏱ <b>TAYYORLASH VA QIZDIRISH VAQTI:</b>\n"
            "• 🍞 Xamirturushni iliq sutda uyg'otish: <b>7 minut</b>\n"
            "• 🌾 Xamir qorish va muzlatkichda sariyog' bilan qatlash: <b>40–50 minut</b>\n"
            "• 🔥 Pechni oldindan qizdirish: 200°C da <b>15 minut</b>\n\n"
            "🥐 <b>XAMIR USTIGA QO'YISH VA PECHDA TURISH VAQTI:</b>\n"
            "• <b>1-bo'lib:</b> Uchburchak kesilgan xamir o'ralib patnisga teriladi.\n"
            "• <b>2-bo'lib:</b> Ustiga ko'pirtirilgan 🥚 tuxum sarig'i surtiladi.\n"
            "• <b>Pechda turish vaqti:</b> 200°C da <b>15–18 minut</b> oltinrang bo'lguncha pechda turadi."
        ),
    },
    "befstroganov": {
        "title": "🥩 Qaymoqli Befstroganov (Sharqiy Yevropa)",
        "eng": "creamy beef stroganoff mushrooms dish food photography",
        "text": (
            "🍽 <b>Qaymoqli Befstroganov (Sharqiy Yevropa)</b>\n"
            "Smetana va qo'ziqorinli qaylada yumshoq pishirilgan yupqa mol go'shti.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🥩 Mol go'shti (lahm) — 400 gr\n"
            "• 🍄 Qo'ziqorin — 150 gr\n"
            "• 🧅 Piyoz — 1 dona\n"
            "• 🥛 Smetana (20%) — 200 gr\n"
            "• 🧈 Sariyog' — 30 gr\n"
            "• 🌾 Un — 1 osh qoshiq\n"
            "• 🧂 Tuz va 🌶 qora murch\n\n"
            "⏱ <b>SOLISH VA NECHA MINUT QIZDIRISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib (1–2 minut):</b> Tovada 🧈 sariyog' <b>1–2 minut</b> qizdiriladi.\n"
            "• <b>2-bo'lib (6–8 minut):</b> Somoncha kesilgan 🥩 go'sht baland olovda <b>6–8 minut</b> qovuriladi.\n"
            "• <b>3-bo'lib (5 minut):</b> 🧅 Piyoz va 🍄 qo'ziqorin solinib <b>5 minut</b> qizdirib qovuriladi.\n"
            "• <b>4-bo'lib (7–10 minut):</b> 🌾 Un, 🥛 smetana, 🧂 tuz va 🌶 murch solinib past olovda <b>7–10 minut</b> dimlanadi."
        ),
    },
    "gulash": {
        "title": "🍖 Vengercha Gulash (Vengriya)",
        "eng": "hungarian beef goulash stew paprika food photography",
        "text": (
            "🍽 <b>Vengercha Gulash (Vengriya)</b>\n"
            "Shirin paprika va sabzavotlar bilan quyuq qaylada pishiriladigan milliy venger taomi.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🥩 Mol go'shti — 500 gr\n"
            "• 🥔 Kartoshka — 3 dona\n"
            "• 🧅 Piyoz — 2 dona\n"
            "• 🫑 Bulg'or qalampiri — 1 dona\n"
            "• 🍅 Pomidor — 2 dona\n"
            "• 🌶 Shirin qizil paprika — 1.5 osh qoshiq\n"
            "• 💧 Suv yoki bulyon — 500 ml\n"
            "• 🛢 Yog' va 🧂 tuz\n\n"
            "⏱ <b>SOLISH VA NECHA MINUT QIZDIRISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib (5 minut):</b> Qozonda 🛢 yog' qizdirilib, 🧅 piyoz <b>5 minut</b> qovuriladi.\n"
            "• <b>2-bo'lib (10 minut):</b> 🥩 Go'sht va 🌶 paprika solinib <b>10 minut</b> qizdirib qovuriladi.\n"
            "• <b>3-bo'lib (35–40 minut):</b> 💧 Suv quyilib, past olovda <b>35–40 minut</b> go'sht yumshaguncha qaynatiladi.\n"
            "• <b>4-bo'lib (15–20 minut):</b> 🥔 Kartoshka, 🫑 qalampir, 🍅 pomidor va 🧂 tuz solinib yana <b>15–20 minut</b> pishiriladi."
        ),
    },
    "fondyu": {
        "title": "🧀 Shveysariya Pishloqli Fondyusi (Shveysariya)",
        "eng": "swiss cheese fondue pot bread food photography",
        "text": (
            "🍽 <b>Shveysariya Pishloqli Fondyusi (Shveysariya)</b>\n"
            "Maxsus idishda eritilgan pishloqqa qarsildoq non bo'laklarini botirib yeyiladigan taom.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🧀 Qattiq pishloq (Gryuyer / Emmental / Golland) — 400 gr\n"
            "• 🥛 Sut yoki qaymoq — 150 ml\n"
            "• 🧄 Sarimsoq — 1 tish\n"
            "• 🌽 Makkajo'xori kraxmali — 1 osh qoshiq\n"
            "• 🥖 Baget noni — 1 dona\n\n"
            "⏱ <b>SOLISH VA NECHA MINUT QIZDIRISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib (1 minut):</b> Qozoncha ichiga 🧄 sarimsoq surtiladi va 🥛 sut quyilib <b>1–2 minut</b> isitiladi.\n"
            "• <b>2-bo'lib (5–7 minut):</b> Qirg'ichdan o'tgan 🧀 pishloq va 🌽 kraxmal oz-ozdan solinib, past olovda <b>5–7 minut</b> bir xil eriguncha aralashtirib qizdiriladi."
        ),
    },
    "apelsin sharbati": {
        "title": "🍊 Yevropacha Tabiiy Apelsin Sharbati (Ispaniya / Italiya)",
        "eng": "fresh squeezed orange juice glass food photography",
        "text": (
            "🍽 <b>Yevropacha Tabiiy Apelsin Sharbati (Ispaniya / Italiya)</b>\n"
            "Yangi uzilgan apelsindan tayyorlanadigan tetiklantiruvchi Yevropa nonushta sharbati.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🍊 Apelsin — 4 dona\n"
            "• 💧 Toza ichimlik suvi — 200 ml\n"
            "• 🍬 Shakar — 1–2 osh qoshiq\n"
            "• 🧊 Muz bo'laklari — ixtiyoriy\n\n"
            "⏱ <b>QIZDIRISH VAQTI:</b>\n"
            "• Yangi siqilgan sharbat <b>0 minut</b> qizdiriladi (sovuq holda tayyorlanadi; agar qishki issiq ichimlik qilinsa <b>3–4 minut</b> isitiladi).\n\n"
            "🥤 <b>SHARBATDA BIRINCHI NIMA QILISH, SUVINI SOLISH VA KEYIN SHAKAR SOLISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib qilinadi:</b> 🍊 Apelsinlar yuviladi, o'rtasidan kesilib sharbati siqib olinadi.\n"
            "• <b>2-bo'lib suv solinadi:</b> Siqilgan apelsin sharbatiga 💧 <b>200 ml suv solinadi</b>.\n"
            "• <b>3-bo'lib shakar solinadi:</b> Suv solingandan <b>keyin 🍬 shakar solinadi</b> va shakar to'liq eriguncha aralashtiriladi."
        ),
    },
    "olma sharbati": {
        "title": "🍎 Yevropacha Olma Sharbati (Germaniya / Avstriya — Apfelschorle)",
        "eng": "fresh apple juice glass with apples food photography",
        "text": (
            "🍽 <b>Yevropacha Olma Sharbati (Germaniya / Avstriya)</b>\n"
            "Yevropada eng ko'p ichiladigan suv bilan suyultirilgan tabiiy olma sharbati.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🍎 Shirin-nordon olma — 4 dona\n"
            "• 💧 Sovuq toza suv (yoki gazli suv) — 250 ml\n"
            "• 🍬 Shakar — 1.5 osh qoshiq\n\n"
            "⏱ <b>QIZDIRISH VAQTI:</b>\n"
            "• Tabiiy sovuq sharbat <b>0 minut</b> qizdiriladi (qaynatma kompot usulida qilinsa <b>7–10 minut</b> qizdiriladi).\n\n"
            "🥤 <b>SHARBATDA BIRINCHI NIMA QILISH, SUVINI SOLISH VA KEYIN SHAKAR SOLISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib qilinadi:</b> 🍎 Olmalar yuvilib, danagidan tozalanadi va sharbat chiqargichda sharbati olinadi.\n"
            "• <b>2-bo'lib suv solinadi:</b> Tayyor olma sharbatiga 💧 <b>250 ml suv solinadi</b>.\n"
            "• <b>3-bo'lib shakar solinadi:</b> Suv solingandan <b>keyin 🍬 shakar solinadi</b> va yaxshilab aralashtiriladi."
        ),
    },
    "limonad sharbati": {
        "title": "🍋 Klassik Yevropa Limonad Sharbati (Fransiya / Italiya)",
        "eng": "fresh homemade lemonade mint glass food photography",
        "text": (
            "🍽 <b>Klassik Yevropa Limonad Sharbati (Fransiya / Italiya)</b>\n"
            "Issiq kunlarda chanqoqni bosuvchi yangi limon sharbati.\n\n"
            "🛒 <b>MASALLIQLAR:</b>\n"
            "• 🍋 Limon — 2 dona\n"
            "• 💧 Sovuq suv — 500 ml\n"
            "• 🍬 Shakar — 3 osh qoshiq\n"
            "• 🌿 Yalpiz barglari — 4–5 dona\n\n"
            "⏱ <b>QIZDIRISH VAQTI:</b>\n"
            "• Sovuq usulda <b>0 minut</b> qizdiriladi (shakar siropi qilinsa <b>2–3 minut</b> isitiladi).\n\n"
            "🥤 <b>SHARBATDA BIRINCHI NIMA QILISH, SUVINI SOLISH VA KEYIN SHAKAR SOLISH KETMA-KETLIGI:</b>\n"
            "• <b>1-bo'lib qilinadi:</b> 🍋 Limonlar yuvilib, sharbati siqib olinadi.\n"
            "• <b>2-bo'lib suv solinadi:</b> Grafindagi limon sharbati ustiga 💧 <b>500 ml suv solinadi</b>.\n"
            "• <b>3-bo'lib shakar solinadi:</b> Suv solingandan <b>keyin 🍬 shakar solinadi</b>, eriguncha aralashtiriladi va 🌿 yalpiz qo'shiladi."
        ),
    },
}

# Pitsa, kartoshka fri va sous uchun bosqichma-bosqich ma'lumotlar bazasi (taymer sekundlari bilan)
STEP_BY_STEP_GUIDES = {
    "pizza": {
        "title": "🍕 Pitsa (bosqichma-bosqich)",
        "steps": [
            {
                "text": "1️⃣ <b>Xamirturush uyg'otish (5–7 minut):</b> 💧 Iliq suv (180 ml), 🍬 shakar (0.5 choy qoshiq) va 🍞 xamirturush (1 choy qoshiq) aralashtirilib, <b>5–7 minut</b> ko'piklanguncha qoldiriladi.",
                "timer_sec": 300,
                "timer_label": "⏱ Taymer: 5 min",
            },
            {
                "text": "2️⃣ <b>Xamir qorish va oshirish (10 minut qorish + 40–60 minut oshirish):</b> 🌾 Un (300 gr), 🧂 tuz (1 choy qoshiq), 🫒 zaytun yog'i (2 osh qoshiq) va xamirturushli suv <b>10 minut</b> qoriladi, keyin <b>40–60 minut</b> oshiriladi.",
                "timer_sec": 600,
                "timer_label": "⏱ Qorish taymeri: 10 min",
            },
            {
                "text": "3️⃣ <b>Masalliqlarni qizdirish:</b> Tovada 🍗 tovuq go'shti <b>7–10 minut</b>, 🍄 qo'ziqorin esa <b>4–5 minut</b> qizdirib qovuriladi. Pech 220°C–250°C da <b>15–20 minut</b> oldindan qizdiriladi.",
                "timer_sec": 420,
                "timer_label": "⏱ Tovuq taymeri: 7 min",
            },
            {
                "text": "4️⃣ <b>Xamir ustiga ketma-ket qo'yish (5 minut):</b> Yoyilgan xamirga <b>1-bo'lib</b> 🍅 pitsa sousi surtiladi → <b>2-bo'lib</b> 🧀 motsarella pishlog'ining yarmi sepiladi → <b>3-bo'lib</b> 🍗 tovuq va 🍄 qo'ziqorin qo'yiladi → <b>4-bo'lib</b> qolgan 🧀 pishloq va 🌿 rayhon sepiladi.",
                "timer_sec": 300,
                "timer_label": "⏱ Yig'ish taymeri: 5 min",
            },
            {
                "text": "5️⃣ <b>Pechda turish va dam oldirish:</b> 220°C–250°C pechda <b>10–15 minut</b> turadi. Pechdan olgach kesishdan oldin <b>2–3 minut</b> kutib turiladi.",
                "timer_sec": 720,
                "timer_label": "🔥 Pech taymeri: 12 min",
            },
        ],
    },
    "fries": {
        "title": "🍟 Kartoshka fri (bosqichma-bosqich)",
        "steps": [
            {
                "text": "1️⃣ <b>Kartoshkani tayyorlash (5 minut):</b> 🥔 Kartoshka tozalanib, bir xil somoncha shaklida to'g'raladi, yuviladi va qog'oz sochiqda yaxshilab quritiladi.",
                "timer_sec": 300,
                "timer_label": "⏱ Taymer: 5 min",
            },
            {
                "text": "2️⃣ <b>Yog'ni qizdirish (5–7 minut):</b> Qozoncha yoki frituryuzadagi 🛢 yog' 170°C–180°C haroratgacha <b>5–7 minut</b> qizdiriladi.",
                "timer_sec": 360,
                "timer_label": "🔥 Yog' qizdirish: 6 min",
            },
            {
                "text": "3️⃣ <b>Kartoshkani solib qovurish (5–8 minut):</b> Qizigan yog'ga oz-ozdan 🥔 kartoshka solinib, tillarang bo'lguncha <b>5–8 minut</b> qovuriladi (yoki 200°C pechda <b>20–25 minut</b> pishiriladi).",
                "timer_sec": 360,
                "timer_label": "🍟 Qovurish taymeri: 6 min",
            },
            {
                "text": "4️⃣ <b>Yog'ini olish va tuzlash (1–2 minut):</b> Pishgan kartoshka olinib, ortiqcha yog'i salfetkaga o'tkaziladi, <b>1–2 minut</b> o'tgach 🧂 tuz sepilib aralashtiriladi.",
                "timer_sec": 120,
                "timer_label": "⏱ Taymer: 2 min",
            },
        ],
    },
    "sauce": {
        "title": "🥫 Pitsa va fri sousi (bosqichma-bosqich)",
        "steps": [
            {
                "text": "1️⃣ <b>Yog'ni qizdirish (1–2 minut):</b> Kichik tova yoki qozonchada 🫒 zaytun yog'i (1–2 osh qoshiq) past olovda <b>1–2 minut</b> qizdiriladi.",
                "timer_sec": 120,
                "timer_label": "🔥 Yog' taymeri: 2 min",
            },
            {
                "text": "2️⃣ <b>Sarimsoq va pomidorni solib qizdirish (8–12 minut):</b> Maydalangan 🧄 sarimsoq 30 soniya qizdiriladi, so'ng 🍅 pomidor pyuresi/sousi solinib, past olovda <b>8–12 minut</b> qizdirib quyuqlashtiriladi.",
                "timer_sec": 600,
                "timer_label": "🥫 Qaynatish taymeri: 10 min",
            },
            {
                "text": "3️⃣ <b>Ziravorlarni solish va yakunlash (2 minut):</b> 🧂 Tuz, 🍬 shakar (ozgina nordonligini olish uchun) va 🌿 rayhon/oregano solinib, yana <b>2 minut</b> aralashtirib qizdiriladi.",
                "timer_sec": 120,
                "timer_label": "⏱ Yakuniy taymer: 2 min",
            },
        ],
    },
}


def find_dish(user_text: str) -> dict | None:
    cleaned = user_text.lower().strip()
    for emoji in ["🍕", "🍟", "🥫", "🥘", "🍲", "🍝", "🥐", "🥩", "🍖", "🧀", "🍊", "🍎", "🍋"]:
        cleaned = cleaned.replace(emoji, "")
    cleaned = cleaned.strip()

    if cleaned in DISHES_DB:
        return DISHES_DB[cleaned]

    aliases = {
        "fri": "kartoshka fri",
        "sous": "pitsa sousi",
        "apelsin": "apelsin sharbati",
        "olma": "olma sharbati",
        "limonad": "limonad sharbati",
        "limon": "limonad sharbati",
        "spagetti": "karbonara",
    }
    for key, target in aliases.items():
        if key in cleaned:
            return DISHES_DB[target]

    for key, val in DISHES_DB.items():
        if key in cleaned or cleaned in key:
            return val
    return None


def format_mm_ss(seconds: int) -> str:
    mins, secs = divmod(max(0, seconds), 60)
    return f"{mins:02d}:{secs:02d}"


def build_step_keyboard(guide_key: str, step_index: int, timer_running: bool = False) -> InlineKeyboardMarkup:
    guide = STEP_BY_STEP_GUIDES[guide_key]
    step = guide["steps"][step_index]
    total = len(guide["steps"])

    nav_buttons = []
    if step_index > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="⬅️ Oldingi", callback_data=f"step:{guide_key}:{step_index - 1}")
        )
    if step_index < total - 1:
        nav_buttons.append(
            InlineKeyboardButton(text="Keyingi ➡️", callback_data=f"step:{guide_key}:{step_index + 1}")
        )

    rows = []
    if nav_buttons:
        rows.append(nav_buttons)

    if timer_running:
        rows.append([
            InlineKeyboardButton(text="⏹ Taymerni to'xtatish", callback_data=f"tstop:{guide_key}:{step_index}")
        ])
    else:
        rows.append([
            InlineKeyboardButton(text=step["timer_label"], callback_data=f"tstart:{guide_key}:{step_index}")
        ])

    rows.append([
        InlineKeyboardButton(text="🍕 Pitsa", callback_data="step:pizza:0"),
        InlineKeyboardButton(text="🍟 Fri", callback_data="step:fries:0"),
        InlineKeyboardButton(text="🥫 Sous", callback_data="step:sauce:0"),
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def format_step_message(
    guide_key: str,
    step_index: int,
    remaining_sec: int | None = None,
    finished: bool = False,
) -> str:
    guide = STEP_BY_STEP_GUIDES[guide_key]
    step = guide["steps"][step_index]
    total = len(guide["steps"])

    status_line = ""
    if finished:
        status_line = "\n\n🔔 <b>Taymer tugadi! Keyingi bosqichga o'tishingiz mumkin.</b>"
    elif remaining_sec is not None:
        status_line = f"\n\n⏳ <b>Qolgan vaqt:</b> <code>{format_mm_ss(remaining_sec)}</code>"

    return (
        f"<b>{guide['title']}</b>\n"
        f"Bosqich: <b>{step_index + 1} / {total}</b>\n\n"
        f"{step['text']}{status_line}"
    )


async def run_step_timer(
    chat_id: int,
    message_id: int,
    guide_key: str,
    step_index: int,
    total_sec: int,
):
    key = (chat_id, message_id)
    try:
        remaining = total_sec
        update_interval = 10 if total_sec >= 60 else 5

        while remaining > 0:
            text = format_step_message(guide_key, step_index, remaining_sec=remaining)
            kb = build_step_keyboard(guide_key, step_index, timer_running=True)
            try:
                await bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=text,
                    reply_markup=kb,
                    parse_mode=ParseMode.HTML,
                )
            except Exception:
                pass

            sleep_for = min(update_interval, remaining)
            await asyncio.sleep(sleep_for)
            remaining -= sleep_for

        done_text = format_step_message(guide_key, step_index, finished=True)
        done_kb = build_step_keyboard(guide_key, step_index, timer_running=False)
        try:
            await bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=done_text,
                reply_markup=done_kb,
                parse_mode=ParseMode.HTML,
            )
            await bot.send_message(
                chat_id=chat_id,
                text=(
                    f"🔔 <b>{STEP_BY_STEP_GUIDES[guide_key]['title']}</b> — "
                    f"<b>{step_index + 1}-bosqich</b> taymeri yakunlandi!"
                ),
                parse_mode=ParseMode.HTML,
            )
        except Exception:
            pass
    except asyncio.CancelledError:
        pass
    finally:
        active_timers.pop(key, None)


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    quick_steps_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🍕 Pitsa bosqichlari", callback_data="step:pizza:0"),
                InlineKeyboardButton(text="🍟 Fri bosqichlari", callback_data="step:fries:0"),
                InlineKeyboardButton(text="🥫 Sous bosqichlari", callback_data="step:sauce:0"),
            ]
        ]
    )
    text = (
        f"Assalomu alaykum, <b>{message.from_user.first_name}</b>! 👨‍🍳\n\n"
        "Men 24/7 ishlaydigan <b>Yevropa taomlari, kartoshka fri, sous va sharbatlari</b> botiman.\n"
        "Pastdagi menyudan taom yoki sharbat tanlang — rasmi, qizdirish minutlari, pechda turish vaqti va taymerlari bilan chiqarib beraman!"
    )
    await message.answer(text, reply_markup=EUROPEAN_MENU_KB, parse_mode=ParseMode.HTML)
    await message.answer("👇 Bosqichlar va ichki taymer tugmalari:", reply_markup=quick_steps_kb, parse_mode=ParseMode.HTML)


@dp.callback_query(F.data.startswith("step:"))
async def handle_step_callback(callback: types.CallbackQuery):
    _, guide_key, idx_str = callback.data.split(":")
    step_index = int(idx_str)
    if guide_key not in STEP_BY_STEP_GUIDES:
        await callback.answer("Topilmadi", show_alert=True)
        return

    key = (callback.message.chat.id, callback.message.message_id)
    running_task = active_timers.get(key)
    if running_task and not running_task.done():
        running_task.cancel()

    text = format_step_message(guide_key, step_index)
    kb = build_step_keyboard(guide_key, step_index, timer_running=False)
    await callback.message.edit_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)
    await callback.answer()


@dp.callback_query(F.data.startswith("tstart:"))
async def handle_timer_start(callback: types.CallbackQuery):
    _, guide_key, idx_str = callback.data.split(":")
    step_index = int(idx_str)
    guide = STEP_BY_STEP_GUIDES.get(guide_key)
    if not guide or step_index >= len(guide["steps"]):
        await callback.answer("Bosqich topilmadi", show_alert=True)
        return

    chat_id = callback.message.chat.id
    message_id = callback.message.message_id
    key = (chat_id, message_id)

    old_task = active_timers.get(key)
    if old_task and not old_task.done():
        old_task.cancel()

    total_sec = guide["steps"][step_index]["timer_sec"]
    task = asyncio.create_task(run_step_timer(chat_id, message_id, guide_key, step_index, total_sec))
    active_timers[key] = task
    await callback.answer(f"⏱ Taymer ishga tushdi: {format_mm_ss(total_sec)}")


@dp.callback_query(F.data.startswith("tstop:"))
async def handle_timer_stop(callback: types.CallbackQuery):
    _, guide_key, idx_str = callback.data.split(":")
    step_index = int(idx_str)
    key = (callback.message.chat.id, callback.message.message_id)

    task = active_timers.get(key)
    if task and not task.done():
        task.cancel()

    text = format_step_message(guide_key, step_index)
    kb = build_step_keyboard(guide_key, step_index, timer_running=False)
    await callback.message.edit_text(text, reply_markup=kb, parse_mode=ParseMode.HTML)
    await callback.answer("⏹ Taymer to'xtatildi")


@dp.message(F.text)
async def handle_item(message: types.Message):
    dish = find_dish(message.text)
    if not dish:
        await message.answer(
            "🍽 Iltimos, menyudagi Yevropa taomlari yoki sharbatlaridan birini tanlang (masalan: <b>Pitsa, Kartoshka fri, Pitsa sousi, Lazanya, Ratatuy, Karbonara, Paelya, Kruassan, Befstroganov, Gulash, Fondyu, Apelsin sharbati</b>).",
            reply_markup=EUROPEAN_MENU_KB,
            parse_mode=ParseMode.HTML,
        )
        return

    image_url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(dish['eng'])}?width=800&height=600&nologo=true"

    try:
        await message.answer_photo(
            photo=URLInputFile(image_url),
            caption=dish["title"],
            parse_mode=ParseMode.HTML,
        )
    except Exception as e:
        logging.warning(f"Rasm yuklanmadi: {e}")

    step_buttons = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🍕 Pitsa bosqichlari", callback_data="step:pizza:0"),
                InlineKeyboardButton(text="🍟 Fri bosqichlari", callback_data="step:fries:0"),
                InlineKeyboardButton(text="🥫 Sous bosqichlari", callback_data="step:sauce:0"),
            ]
        ]
    )

    text = dish["text"]
    if len(text) > 4000:
        for i in range(0, len(text), 4000):
            chunk = text[i:i + 4000]
            if i + 4000 >= len(text):
                await message.answer(chunk, reply_markup=step_buttons, parse_mode=ParseMode.HTML)
            else:
                await message.answer(chunk, parse_mode=ParseMode.HTML)
    else:
        await message.answer(text, reply_markup=step_buttons, parse_mode=ParseMode.HTML)


async def main():
    print("Yevropa taomlari 24/7 boti ishga tushdi...")
    while True:
        try:
            await dp.start_polling(bot)
        except Exception as e:
            logging.error(f"Xato: {e}. 5 soniyadan so'ng qayta ulanmoqda...")
            await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(main())