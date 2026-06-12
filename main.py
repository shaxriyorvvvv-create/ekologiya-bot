import logging
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from datetime import datetime

# ⚠️ YANGI BOT TOKENI JOYLASHTIRILDI ⚠️
API_TOKEN = '8521067484:AAFo2WMrLQ_m7ZlzH16d7u3AI33ez0Y66-k'

# Loglarni sozlash
logging.basicConfig(level=logging.INFO)

# Bot va Dispatcher obyektlari
bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# Bosqichlar (States) sinfi
class ReportStates(StatesGroup):
    haydovchi = State()
    yuklovchi = State()
    texnika = State()
    grafik = State()
    hudud = State()
    texnika_holat = State()
    shikoyat = State()
    talon = State()

# /start buyrug'i
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Assalomu alaykum! Kunlik hisobot botiga xush kelibsiz.\n\n"
        "📝 Yangi hisobot yaratish uchun /hisobot buyrug'ini yuboring."
    )

# /hisobot boshlanishi
@dp.message(Command("hisobot"))
async def start_report(message: types.Message, state: FSMContext):
    await message.answer("👤 1. Haydovchining F.I.Sh. (masalan: To'lqinjon Axmedov):")
    await state.set_state(ReportStates.haydovchi)

# 1. Haydovchi kiritilganda
@dp.message(ReportStates.haydovchi)
async def process_haydovchi(message: types.Message, state: FSMContext):
    await state.update_data(haydovchi=message.text)
    await message.answer("👷 2. Yuklovchining F.I.Sh. (masalan: Jamshid Norboyev):")
    await state.set_state(ReportStates.yuklovchi)

# 2. Yuklovchi kiritilganda
@dp.message(ReportStates.yuklovchi)
async def process_yuklovchi(message: types.Message, state: FSMContext):
    await state.update_data(yuklovchi=message.text)
    await message.answer("🚚 3. Texnika turi va raqami (masalan: Musurovoz (25 | 777 AAA)):")
    await state.set_state(ReportStates.texnika)

# 3. Texnika kiritilganda
@dp.message(ReportStates.texnika)
async def process_texnika(message: types.Message, state: FSMContext):
    await state.update_data(texnika=message.text)
    await message.answer("⏰ 4. Grafikka rioya qilish foizi (faqat son yozing, masalan: 85):")
    await state.set_state(ReportStates.grafik)

# 4. Grafik kiritilganda
@dp.message(ReportStates.grafik)
async def process_grafik(message: types.Message, state: FSMContext):
    try:
        grafik_val = int(message.text)
        await state.update_data(grafik=grafik_val)
        await message.answer("🗺 5. Hudud qamrov darajasi (faqat son yozing, masalan: 100):")
        await state.set_state(ReportStates.hudud)
    except ValueError:
        await message.answer("⚠️ Iltimos, grafikni faqat son ko'rinishida yuboring (masalan: 85):")

# 5. Hudud kiritilganda
@dp.message(ReportStates.hudud)
async def process_hudud(message: types.Message, state: FSMContext):
    try:
        hudud_val = int(message.text)
        await state.update_data(hudud=hudud_val)
        await message.answer("⛽ 6. Texnika va yoqilg'i holati foizi (faqat son yozing, masalan: 100):")
        await state.set_state(ReportStates.texnika_holat)
    except ValueError:
        await message.answer("⚠️ Iltimos, hudud qamrovini faqat son ko'rinishida yuboring (masalan: 100):")

# 6. Texnika holati kiritilganda
@dp.message(ReportStates.texnika_holat)
async def process_texnika_holat(message: types.Message, state: FSMContext):
    try:
        texnika_val = int(message.text)
        await state.update_data(texnika_holat=texnika_val)
        await message.answer("🚯 7. Aholidan shikoyatlar soni (masalan: 0):")
        await state.set_state(ReportStates.shikoyat)
    except ValueError:
        await message.answer("⚠️ Iltimos, holatni faqat son ko'rinishida yuboring (masalan: 100):")

# 7. Shikoyatlar kiritilganda
@dp.message(ReportStates.shikoyat)
async def process_shikoyat(message: types.Message, state: FSMContext):
    await state.update_data(shikoyat=message.text)
    await message.answer("📄 8. Poligon talonlari holati (masalan: To'liq topshirildi):")
    await state.set_state(ReportStates.talon)

# 8. Yakuniy bosqich
@dp.message(ReportStates.talon)
async def process_talon(message: types.Message, state: FSMContext):
    await state.update_data(talon=message.text)
    
    data = await state.get_data()
    await state.clear()

    grafik = data['grafik']
    hudud = data['hudud']
    texnika = data['texnika_holat']
    
    umumiy_kpi = int((grafik + hudud + texnika) / 3)
    
    if umumiy_kpi >= 90:
        bonus = int(umumiy_kpi * 335)
    else:
        bonus = 0

    grafik_emoji = "✅ (To'liq)" if grafik == 100 else f"⚠️ ({100 - grafik}% kechikish)"
    hudud_emoji = "✅ (To'liq)" if hudud == 100 else f"⚠️ ({hudud}%)"
    texnika_emoji = "✅ (Yaxshi)" if texnika == 100 else f"⚠️ ({texnika}%)"
    shikoyat_emoji = "0 ta ✅" if data['shikoyat'] == '0' else f"{data['shikoyat']} ta ❌"
    
    izoh = "Ertaga grafikni buzmaslikka harakat qiling! Hamkorlik uchun rahmat!" if grafik < 100 else "A'lo darajadagi ish! Rahmat!"
    bugun = datetime.now().strftime("%d.%m.%Y")

    hisobot_matni = f"""
[📊 BUGUNGI ISH NATIJANGIZ]
🗓 Sana: {bugun}
👤 Haydovchi: {data['haydovchi']}
👷 Yuklovchi: {data['yuklovchi']}
🚚 Texnika: {data['texnika']}
➡️ Ish holati: Ishga kelgan (Aktiv)

📊 Kunlik ko'rsatkichlar:
• Grafikka rioya qilish: {grafik}% {grafik_emoji}
• Hudud qamrov darajasi: {hudud}% {hudud_emoji}
• Texnika va yoqilg'i holati: {texnika}% {texnika_emoji}
• Aholidan shikoyatlar: {shikoyat_emoji}

📄 Hujjatlar:
• Poligon talonlari: {data['talon']}  

⭐ Bugungi umumiy KPI: {umumiy_kpi}%
💰 Kunlik hisoblangan bonus: +{bonus:,} so'm
__________
📝 Izoh: {izoh}
    """
    
    await message.answer(hisobot_matni)

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
