from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from states import SellPetState, BuyPetState
import sqlite3

router = Router()


# Asosiy menyu
def main_menu():
    kb = [
        [
            types.KeyboardButton(text="🛒 Sotib olish"),
            types.KeyboardButton(text="💸 Sotish"),
        ],
        [
            types.KeyboardButton(text="🕒 Vaqtinchalik olish"),
            types.KeyboardButton(text="🎁 Tekinga berish"),
        ],
        [
            types.KeyboardButton(text="🎉 Tekinga olish"),
            types.KeyboardButton(text="🏥 Veterinariya klinikalari manzili"),
        ],
    ]
    return types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


# Hayvon turi menyusi
def pet_types_menu():
    kb = [
        [types.KeyboardButton(text="🐶 It"), types.KeyboardButton(text="🐱 Mushuk")],
        [types.KeyboardButton(text="🐦 Qush"), types.KeyboardButton(text="🐰 Boshqa")],
    ]
    return types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


# Tasdiqlash menyusi
def confirm_menu():
    kb = [
        [
            types.KeyboardButton(text="✅ Tasdiqlash"),
            types.KeyboardButton(text="❌ Bekor qilish"),
        ]
    ]
    return types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)


# Start
@router.message(Command("start"))
async def start_handler(msg: types.Message):
    await msg.answer(
        "🐾 Assalomu alaykum, Pet Tashkent botiga xush kelibsiz!",
        reply_markup=main_menu(),
    )


# ---------------- Sotish jarayoni ----------------
@router.message(lambda msg: msg.text == "💸 Sotish")
async def sell_pet(msg: types.Message, state: FSMContext):
    await msg.answer("Hayvon turini tanlang:", reply_markup=pet_types_menu())
    await state.set_state(SellPetState.type)


@router.message(SellPetState.type)
async def get_type(msg: types.Message, state: FSMContext):
    if msg.text == "🐰 Boshqa":
        await msg.answer(
            "Siz 'Boshqa' turini tanladingiz. Iltimos, hayvon turini matn bilan kiriting:"
        )
        return
    await state.update_data(type=msg.text)
    await msg.answer(f"{msg.text} turini tanladingiz. Endi hayvon ismini kiriting:")
    await state.set_state(SellPetState.name)


@router.message(SellPetState.type, F.text)
async def get_custom_type(msg: types.Message, state: FSMContext):
    await state.update_data(type=msg.text)
    await msg.answer(f"{msg.text} turini kiritdingiz. Endi hayvon ismini yozing:")
    await state.set_state(SellPetState.name)


@router.message(SellPetState.name)
async def get_name(msg: types.Message, state: FSMContext):
    await state.update_data(name=msg.text)
    await msg.answer("Hayvon yoshini kiriting (masalan: 2 yil, 6 oy):")
    await state.set_state(SellPetState.age)


@router.message(SellPetState.age)
async def get_age(msg: types.Message, state: FSMContext):
    await state.update_data(age=msg.text)
    await msg.answer("Hayvon zotini kiriting:")
    await state.set_state(SellPetState.breed)


@router.message(SellPetState.breed)
async def get_breed(msg: types.Message, state: FSMContext):
    await state.update_data(breed=msg.text)
    await msg.answer("Narxini kiriting (masalan: 2000 yoki 2.000):")
    await state.set_state(SellPetState.price)


@router.message(SellPetState.price)
async def get_price(msg: types.Message, state: FSMContext):
    raw_price = msg.text.replace(".", "")
    if not raw_price.isdigit():
        await msg.answer("❌ Narx faqat son bo‘lishi kerak. Qayta kiriting:")
        return
    await state.update_data(price=int(raw_price))
    await msg.answer("Hayvon rasmini yuboring 📸")
    await state.set_state(SellPetState.photo)


@router.message(SellPetState.photo, F.content_type == "photo")
async def get_photo(msg: types.Message, state: FSMContext):
    photo_id = msg.photo[-1].file_id
    await state.update_data(photo=photo_id)
    await msg.answer("Endi username’ingizni kiriting:")
    await state.set_state(SellPetState.username)


@router.message(SellPetState.username)
async def get_username(msg: types.Message, state: FSMContext):
    await state.update_data(username=msg.text)
    await msg.answer("Telefon raqamingizni kiriting (masalan: +998901234567):")
    await state.set_state(SellPetState.phone)


@router.message(SellPetState.phone)
async def get_phone(msg: types.Message, state: FSMContext):
    await state.update_data(phone=msg.text)
    data = await state.get_data()
    text = (
        f"📋 Siz kiritgan ma’lumotlar:\n\n"
        f"🐾 Turi: {data['type']}\n"
        f"📛 Ismi: {data['name']}\n"
        f"📅 Yoshi: {data['age']}\n"
        f"🧬 Zoti: {data['breed']}\n"
        f"💰 Narxi: {data['price']} so‘m\n"
        f"👤 Username: {data['username']}\n"
        f"📞 Telefon: {data['phone']}\n\n"
        "Tasdiqlaysizmi?"
    )
    await msg.answer_photo(
        photo=data["photo"], caption=text, reply_markup=confirm_menu()
    )
    await state.set_state(SellPetState.confirm)


@router.message(SellPetState.confirm)
async def confirm(msg: types.Message, state: FSMContext):
    data = await state.get_data()
    if msg.text == "✅ Tasdiqlash":
        conn = sqlite3.connect("pet_tashkent.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO pets (name, type, price, status, age, breed, photo, username, phone) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                data["name"],
                data["type"],
                data["price"],
                "sale",
                data["age"],
                data["breed"],
                data["photo"],  # ← BU YO’Q EDI!
                data["username"],
                data["phone"],
            ),
        )
        conn.commit()
        conn.close()
        await msg.answer("🎉 Hayvon muvaffaqiyatli saqlandi!", reply_markup=main_menu())
    else:
        await msg.answer("❌ Sotish jarayoni bekor qilindi.", reply_markup=main_menu())
    await state.clear()


# ---------------- Sotib olish jarayoni ----------------
@router.message(lambda msg: msg.text == "🛒 Sotib olish")
async def buy_pet(msg: types.Message, state: FSMContext):
    await msg.answer("Qaysi turdagi hayvon olmoqchisiz?", reply_markup=pet_types_menu())
    await state.set_state(BuyPetState.type)


@router.message(BuyPetState.type)
async def buy_type(msg: types.Message, state: FSMContext):
    await state.update_data(type=msg.text)
    await msg.answer("Minimal narxni kiriting (masalan: 10000):")
    await state.set_state(BuyPetState.min_price)


@router.message(BuyPetState.min_price)
async def buy_min_price(msg: types.Message, state: FSMContext):
    if not msg.text.isdigit():
        await msg.answer("❌ Minimal narx faqat son bo‘lishi kerak.")
        return
    await state.update_data(min_price=int(msg.text))
    await msg.answer("Maksimal narxni kiriting (masalan: 100000):")
    await state.set_state(BuyPetState.max_price)


@router.message(BuyPetState.max_price)
async def buy_max_price(msg: types.Message, state: FSMContext):
    if not msg.text.isdigit():
        await msg.answer("❌ Maksimal narx faqat son bo‘lishi kerak.")
        return
    await state.update_data(max_price=int(msg.text))

    data = await state.get_data()
    conn = sqlite3.connect("pet_tashkent.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name, type, age, breed, price, username, phone, photo FROM pets "
        "WHERE type=? AND price BETWEEN ? AND ? AND status='sale'",
        (data["type"], data["min_price"], data["max_price"]),
    )
    pets = cursor.fetchall()
    conn.close()

    if not pets:
        await msg.answer("❌ Bu turdagi hayvon topilmadi.", reply_markup=main_menu())
    else:
        for p in pets:
            caption = (
                f"🐾 Turi: {p[1]}\n"
                f"📛 Ismi: {p[0]}\n"
                f"📅 Yoshi: {p[2]}\n"
                f"🧬 Zoti: {p[3]}\n"
                f"💰 Narxi: {p[4]} so‘m\n"
                f"👤 Username: {p[5]}\n"
                f"📞 Telefon: {p[6]}"
            )
            if p[7]:  # photo mavjud bo‘lsa
                await msg.answer_photo(photo=p[7], caption=caption)
            else:  # photo yo‘q bo‘lsa
                await msg.answer(caption)
    await state.clear()
