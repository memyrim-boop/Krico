
import asyncio
import os

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@kricoshop1")
CHANNEL_LINK = os.getenv(
    "CHANNEL_LINK",
    "https://t.me/kricoshop1"
)
SUPPORT_LINK = os.getenv("SUPPORT_LINK")

if not TOKEN:
    raise ValueError("Не указан BOT_TOKEN в файле .env")

if not SUPPORT_LINK:
    raise ValueError("Не указан SUPPORT_LINK в файле .env")

bot = Bot(token=TOKEN)
dp = Dispatcher()


def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🛍 Каталог",
                callback_data="catalog"
            )
        ],
        [
            InlineKeyboardButton(
                text="📦 Мои заказы",
                callback_data="orders"
            ),
            InlineKeyboardButton(
                text="ℹ️ Информация",
                callback_data="info"
            )
        ],
        [
            InlineKeyboardButton(
                text="💬 Поддержка",
                url=SUPPORT_LINK
            )
        ],
        [
            InlineKeyboardButton(
                text="📢 Наш канал",
                url=CHANNEL_LINK
            )
        ]
    ])


def subscribe_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📢 Подписаться",
                url=CHANNEL_LINK
            )
        ],
        [
            InlineKeyboardButton(
                text="✅ Проверить подписку",
                callback_data="check_sub"
            )
        ]
    ])


async def check_subscription(user_id):
    try:
        member = await bot.get_chat_member(
            chat_id=CHANNEL_ID,
            user_id=user_id
        )
        return member.status in (
            "member",
            "administrator",
            "creator"
        )
    except Exception as error:
        print("Ошибка проверки:", error)
        return False


async def show_menu(message):
    await message.answer(
        "🏪 Добро пожаловать в KRICO SHOP!\n\n"
        "Выбирай нужный раздел:",
        reply_markup=main_menu()
    )


@dp.message(CommandStart())
async def start(message: Message):
    if not await check_subscription(message.from_user.id):
        await message.answer(
            "👋 Привет! Добро пожаловать в KRICO SHOP!\n\n"
            "Для доступа к магазину подпишись на наш канал:",
            reply_markup=subscribe_menu()
        )
        return

    await show_menu(message)


@dp.callback_query(F.data == "check_sub")
async def check_sub(callback: CallbackQuery):
    if await check_subscription(callback.from_user.id):
        await callback.answer("Подписка подтверждена!")
        await callback.message.edit_text(
            "✅ Отлично! Ты подписан на канал.",
            reply_markup=main_menu()
        )
    else:
        await callback.answer(
            "Сначала подпишись на канал!",
            show_alert=True
        )


@dp.callback_query(F.data == "catalog")
async def catalog(callback: CallbackQuery):
    if not await check_subscription(callback.from_user.id):
        await callback.message.edit_text(
            "Подпишись на канал для доступа.",
            reply_markup=subscribe_menu()
        )
        await callback.answer()
        return

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="⭐ Товар №1 — 100 ₽",
                callback_data="product1"
            )
        ],
        [
            InlineKeyboardButton(
                text="⭐ Товар №2 — 200 ₽",
                callback_data="product2"
            )
        ],
        [
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data="home"
            )
        ]
    ])

    await callback.message.edit_text(
        "🛍 КАТАЛОГ KRICO SHOP\n\n"
        "Выбери товар:",
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data.in_({"product1", "product2"}))
async def product(callback: CallbackQuery):
    products = {
        "product1": ("Товар №1", "100 ₽"),
        "product2": ("Товар №2", "200 ₽")
    }

    if not await check_subscription(callback.from_user.id):
        await callback.message.edit_text(
            "Подпишись на канал для доступа.",
            reply_markup=subscribe_menu()
        )
        await callback.answer()
        return

    name, price = products[callback.data]

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🛒 Заказать",
                url=SUPPORT_LINK
            )
        ],
        [
            InlineKeyboardButton(
                text="⬅️ В каталог",
                callback_data="catalog"
            )
        ]
    ])

    await callback.message.edit_text(
        f"🛍 {name}\n\n"
        f"💰 Цена: {price}\n\n"
        "Для заказа нажми кнопку ниже.",
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data == "orders")
async def orders(callback: CallbackQuery):
    await callback.message.edit_text(
        "📦 Мои заказы\n\n"
        "Для проверки заказа обратись в поддержку.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💬 Поддержка",
                    url=SUPPORT_LINK
                )
            ],
            [
                InlineKeyboardButton(
                    text="⬅️ Назад",
                    callback_data="home"
                )
            ]
        ])
    )
    await callback.answer()


@dp.callback_query(F.data == "info")
async def info(callback: CallbackQuery):
    await callback.message.edit_text(
        "ℹ️ KRICO SHOP\n\n"
        "Магазин Krico.\n"
        "По вопросам обращайся в поддержку.",
        reply_markup=main_menu()
    )
    await callback.answer()


@dp.callback_query(F.data == "home")
async def home(callback: CallbackQuery):
    if not await check_subscription(callback.from_user.id):
        await callback.message.edit_text(
            "Подпишись на канал для доступа.",
            reply_markup=subscribe_menu()
        )
    else:
        await callback.message.edit_text(
            "🏪 Главное меню KRICO SHOP:",
            reply_markup=main_menu()
        )
    await callback.answer()


@dp.message(F.text)
async def auto_answers(message: Message):
    text = message.text.lower()

    if "привет" in text:
        answer = "👋 Привет! Добро пожаловать в KRICO SHOP!"
    elif "цена" in text or "сколько" in text:
        answer = "💰 Все цены находятся в каталоге."
    elif "заказ" in text:
        answer = "📦 По вопросам заказов пиши в поддержку."
    elif "помощь" in text:
        answer = "💬 Поддержка: " + SUPPORT_LINK
    else:
        answer = "Выбери раздел в меню или напиши «помощь»."

    await message.answer(answer)


async def main():
    print("KRICO SHOP запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
