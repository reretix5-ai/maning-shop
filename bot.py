import asyncio impor
import asyncio
import json
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
===== НАСТРОЙКИ (ТВОИ ДАННЫЕ) =====
TOKEN = "8999199828:AAEihbopEtFffxURbSsv52qB4WjQcJUAYdM"
ADMIN_ID = 8835115053
bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())
Файл для хранения товаров
DATA_FILE = "accounts.json"
===== СОСТОЯНИЯ ДЛЯ АДМИНА =====
class AddAccount(StatesGroup):
    waiting_for_name = State()
    waiting_for_price = State()
    waiting_for_login = State()
class WaitForCode(StatesGroup):
    waiting_for_code = State()
===== ЗАГРУЗКА/СОХРАНЕНИЕ ТОВАРОВ =====
def load_accounts():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []
def save_accounts(accounts):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(accounts, f, ensure_ascii=False, indent=2)
===== КЛАВИАТУРЫ =====
def main_menu():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛒 Каталог", callback_data="catalog")],
        [InlineKeyboardButton(text="👤 Мой профиль", callback_data="profile")]
    ])
Кнопка для админа (видна только тебе)
    kb.inline_keyboard.append([InlineKeyboardButton(text="⚙️ Админ-панель", callback_data="admin_panel")])
    return kb
def admin_panel_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить аккаунт", callback_data="add_account")],
        [InlineKeyboardButton(text="📋 Список аккаунтов", callback_data="list_accounts")],
        [InlineKeyboardButton(text="❌ Удалить аккаунт", callback_data="delete_account")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")]
    ])
def catalog_kb(accounts):
    kb = InlineKeyboardMarkup(inline_keyboard=[])
    for i, acc in enumerate(accounts):
        kb.inline_keyboard.append([
            InlineKeyboardButton(text=f"{acc['name']} - {acc['price']}₽", callback_data=f"buy_{i}")
        ])
    kb.inline_keyboard.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")])
    return kb
===== КОМАНДА /START =====
@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "👋 Привет! Добро пожаловать в магазин аккаунтов!\n\n"
        "📌 Выбери действие ниже:",
        reply_markup=main_menu()
    )
===== ОБРАБОТЧИК КНОПОК =====
@dp.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "📌 Главное меню:",
        reply_markup=main_menu()
    )
    await callback.answer()
@dp.callback_query(F.data == "profile")
async def profile(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    username = callback.from_user.username or "без юзернейма"
    await callback.message.edit_text(
        f"👤 Ваш профиль:\n"
        f"🆔 ID: {user_id}\n"
        f"📛 Юзернейм: @{username}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")]
        ])
    )
    await callback.answer()
@dp.callback_query(F.data == "catalog")
async def show_catalog(callback: types.CallbackQuery):
    accounts = load_accounts()
    if not accounts:
        await callback.message.edit_text(
            "❌ Каталог пуст. Зайдите позже!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔙 Назад", callback_data="back_to_menu")]
            ])
        )
        await callback.answer()
        return
    await callback.message.edit_text(
        "🛒 Выберите аккаунт для покупки:",
        reply_markup=catalog_kb(accounts)
    )
    await callback.answer()
@dp.callback_query(F.data.startswith("buy_"))
async def buy_account(callback: types.CallbackQuery):
    index = int(callback.data.split("_")[1])
    accounts = load_accounts()
    if index >= len(accounts):
        await callback.answer("❌ Аккаунт уже продан!", show_alert=True)
        return
    acc = accounts[index]
Кнопки для покупки
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Оплатить", callback_data=f"pay_{index}")],
        [InlineKeyboardButton(text="📋 Скопировать логин", callback_data=f"copy_{index}")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="catalog")]
    ])
    await callback.message.edit_text(
        f"📱 {acc['name']}\n"
        f"💰 Цена: {acc['price']}₽\n\n"
        f"📋 Данные для входа:\n<code>{acc['login']}</code>\n\n"
        f"⬇️ Нажмите «Оплатить» для покупки",
        reply_markup=kb,
        parse_mode="HTML"
    )
    await callback.answer()
@dp.callback_query(F.data.startswith("copy_"))
async def copy_login(callback: types.CallbackQuery):
    index = int(callback.data.split("_")[1])
    accounts = load_accounts()
    if index < len(accounts):
        acc = accounts[index]
        await callback.answer(f"✅ Данные скопированы!", show_alert=True)
Отправляем логин отдельным сообщением для копирования
        await callback.message.answer(
            f"📋 Данные для входа:\n<code>{acc['login']}</code>",
            parse_mode="HTML"
        )
@dp.callback_query(F.data.startswith("pay_"))
async def pay_account(callback: types.CallbackQuery):
    index = int(callback.data.split("_")[1])
    accounts = load_accounts()
    if index >= len(accounts):
        await callback.answer("❌ Аккаунт уже продан!", show_alert=True)
        return
    acc = accounts[index]
===== ИНСТРУКЦИЯ ПО ОПЛАТЕ =====
    pay_text = (
        f"💳 ОПЛАТА АККАУНТА\n\n"
        f"📱 {acc['name']}\n"
        f"💰 Сумма: {acc['price']}₽\n\n"
        f"⬇️ Для оплаты переведите сумму на кошелёк:\n"
        f"<code>0x742d35Cc6634C0532925a3b844Bc9e7598f0b0a0</code>\n\n"
        f"📤 После оплаты НАЖМИТЕ КНОПКУ «Я оплатил»"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Я оплатил", callback_data=f"confirm_{index}")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="catalog")]
    ])
    await callback.message.edit_text(
        pay_text,
        reply_markup=kb,
        parse_mode="HTML"
    )
    await callback.answer()
===== КНОПКА "Я ОПЛАТИЛ" =====
@dp.callback_query(F.data.startswith("confirm_"))
async def confirm_pay(callback: types.CallbackQuery):
    index = int(callback.data.split("_")[1])
    user_id = callback.from_user.id
    username = callback.from_user.username or "без юзернейма"
    accounts = load_accounts()
    if index >= len(accounts):
        await callback.answer("❌ Аккаунт уже продан!", show_alert=True)
        return
    acc = accounts[index]
Отправляем уведомление админу
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 Отправить код", callback_data=f"send_code_{user_id}_{index}")]
    ])
    await bot.send_message(
        ADMIN_ID,
        f"🔔 НОВАЯ ЗАЯВКА!\n"
        f"👤 Пользователь: @{username} (ID: {user_id})\n"
        f"📱 Товар: {acc['name']}\n"
        f"💰 Цена: {acc['price']}₽\n\n"
        f"⏳ Проверьте оплату и нажмите «Отправить код»",
        reply_markup=kb
    )
    await callback.message.edit_text(
        "✅ Ваша заявка отправлена!\n"
        "Ожидайте код от администратора.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 В меню", callback_data="back_to_menu")]
        ])
    )
    await callback.answer()
===== АДМИН ОТПРАВЛЯЕТ КОД =====
@dp.callback_query(F.data.startswith("send_code_"))
async def admin_send_code(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ Нет доступа!", show_alert=True)
        return
    _, _, user_id, index = callback.data.split("_")
    user_id = int(user_id)
    index = int(index)
Сохраняем данные в состояние
    await state.update_data(user_id=user_id, index=index)
    await callback.message.answer(
        f"✏️ Введите код для пользователя (ID: {user_id}):\n"
        f"📱 Товар: {load_accounts()[index]['name']}"
    )
    await state.set_state(WaitForCode.waiting_for_code)
    await callback.answer()
@dp.message(WaitForCode.waiting_for_code)
async def get_code_from_admin(message: types.Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    data = await state.get_data()
    user_id = data.get('user_id')
    index = data.get('index')
    if not user_id:
        await message.answer("❌ Ошибка, попробуйте заново")
        await state.clear()
        return
Отправляем код пользователю
    try:
        await bot.send_message(
            user_id,
            f"🔑 ВАШ КОД ДЛЯ АККАУНТА:\n\n"
            f"<code>{message.text}</code>\n\n"
            f"✅ Сделка завершена! Спасибо за покупку!",
            parse_mode="HTML"
        )
        await message.answer("✅ Код успешно отправлен пользователю!")
Удаляем аккаунт из базы (продан)
        accounts = load_accounts()
        if index is not None and index < len(accounts):
            name = accounts[index]['name']
            del accounts[index]
            save_accounts(accounts)
            await message.answer(f"📦 Аккаунт «{name}» удалён из каталога (продан)")
    except Exception as e:
        await message.answer(f"❌ Ошибка отправки: {e}")
    await state.clear()
===== АДМИН-ПАНЕЛЬ =====
@dp.callback_query(F.data == "admin_panel")
async def admin_panel(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ Нет доступа!", show_alert=True)
        return
    await callback.message.edit_text(
        "⚙️ Админ-панель:\nВыберите действие:",
        reply_markup=admin_panel_kb()
    )
    await callback.answer()
@dp.callback_query(F.data == "add_account")
async def add_account_start(callback: types.CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ Нет доступа!", show_alert=True)
        return
    await callback.message.answer("📝 Введите НАЗВАНИЕ аккаунта (например: Netflix Premium):")
    await state.set_state(AddAccount.waiting_for_name)
    await callback.answer()
@dp.message(AddAccount.waiting_for_name)
async def add_account_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("💰 Введите ЦЕНУ аккаунта (только цифры):")
    await state.set_state(AddAccount.waiting_for_price)
@dp.message(AddAccount.waiting_for_price)
async def add_account_price(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Введите число!")
        return
    await state.update_data(price=message.text)
    await message.answer("📋 Введите ДАННЫЕ ДЛЯ ВХОДА (логин/пароль/ссылку):")
    await state.set_state(AddAccount.waiting_for_login)
@dp.message(AddAccount.waiting_for_login)
async def add_account_login(message: types.Message, state: FSMContext):
    data = await state.get_data()
    accounts = load_accounts()
    accounts.append({
        "name": data['name'],
        "price": data['price'],
        "login": message.text
    })
    save_accounts(accounts)
    await message.answer(f"✅ Аккаунт «{data['name']}» добавлен в каталог!")
    await state.clear()
@dp.callback_query(F.data == "list_accounts")
async def list_accounts(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ Нет доступа!", show_alert=True)
        return
    accounts = load_accounts()
    if not accounts:
        await callback.message.answer("📭 Каталог пуст")
        await callback.answer()
        return
    text = "📋 Список аккаунтов:\n\n"
    for i, acc in enumerate(accounts):
        text += f"{i+1}. {acc['name']} - {acc['price']}₽\n"
        text += f"   Данные: {acc['login'][:30]}...\n\n"
    await callback.message.answer(text)
    await callback.answer()
@dp.callback_query(F.data == "delete_account")
async def delete_account(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ Нет доступа!", show_alert=True)
        return
    accounts = load_accounts()
    if not accounts:
        await callback.message.answer("📭 Нет аккаунтов для удаления")
        await callback.answer()
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[])
    for i, acc in enumerate(accounts):
        kb.inline_keyboard.append([
            InlineKeyboardButton(text=f"❌ {acc['name']} - {acc['price']}₽", callback_data=f"del_{i}")
        ])
    kb.inline_keyboard.append([InlineKeyboardButton(text="🔙 Назад", callback_data="admin_panel")])
    await callback.message.edit_text(
        "🗑 Выберите аккаунт для удаления:",
        reply_markup=kb
    )
    await callback.answer()
@dp.callback_query(F.data.startswith("del_"))
async def confirm_delete(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ Нет доступа!", show_alert=True)
        return
    index = int(callback.data.split("_")[1])
    accounts = load_accounts()
    if index < len(accounts):
        name = accounts[index]['name']
        del accounts[index]
        save_accounts(accounts)
        await callback.message.edit_text(f"✅ Аккаунт «{name}» удалён!")
    await callback.answer()
===== ЗАПУСК =====
async def main():
    print("🚀 Бот запущен!")
    print(f"📱 Твой бот: https://t.me/{(await bot.get_me()).username}")
    await dp.start_polling(bot)
if name == "main":
    asyncio.run(main())
