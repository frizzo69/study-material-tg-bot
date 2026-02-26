import logging
import json
import os
from typing import Callable, Dict, Any, Awaitable
from aiogram import Bot, Dispatcher, types, F, BaseMiddleware
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import API_TOKEN, OWNER_ID, ADMIN_USERNAME

# --- DATABASE SETUP ---
DATA_FILE = "bot_data.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"whitelist": [], "wl_enabled": True, "files": {}}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

db = load_data()

# --- WHITELIST MIDDLEWARE ---
class WhitelistMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: types.Message, data: Dict[str, Any]):
        user_id = event.from_user.id
        if db["wl_enabled"] and user_id not in db["whitelist"] and user_id != OWNER_ID:
            await event.answer(f"⚠️ Access Denied. Contact {ADMIN_USERNAME} to get whitelisted.")
            return
        return await handler(event, data)

# --- BOT INITIALIZATION ---
bot = Bot(token=API_TOKEN)
dp = Dispatcher()
dp.message.outer_middleware(WhitelistMiddleware())

# --- ADMIN COMMANDS ---
@dp.message(Command("add"), F.from_user.id == OWNER_ID)
async def add_user(message: types.Message):
    try:
        user_id = int(message.text.split()[1])
        if user_id not in db["whitelist"]:
            db["whitelist"].append(user_id)
            save_data(db)
            await message.answer(f"✅ User {user_id} added to whitelist.")
    except: await message.answer("Usage: /add 12345678")

@dp.message(Command("toggle"), F.from_user.id == OWNER_ID)
async def toggle_wl(message: types.Message):
    db["wl_enabled"] = not db["wl_enabled"]
    save_data(db)
    status = "ENABLED" if db["wl_enabled"] else "DISABLED"
    await message.answer(f"⚙️ Whitelist is now {status}.")

# --- CONTENT UPLOAD (ADMIN ONLY) ---
@dp.message(F.document, F.from_user.id == OWNER_ID)
async def handle_upload(message: types.Message):
    file_id = message.document.file_id
    file_name = message.document.file_name
    await message.answer(f"📂 **File Captured!**\nName: `{file_name}`\nID: `{file_id}`\n\nCopy this ID into your menu logic.")

# --- NAVIGATION MENUS ---
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="📚 CLASS 10", callback_data="class_10"))
    builder.row(types.InlineKeyboardButton(text="📚 CLASS 12", callback_data="class_12"))
    await message.answer("Select your Class:", reply_markup=builder.as_markup())

@dp.callback_query(F.data == "class_10")
async def class_10_menu(callback: types.CallbackQuery):
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="📑 Question Bank", callback_data="c10_qb"))
    builder.row(types.InlineKeyboardButton(text="📝 Sample Papers", callback_data="c10_sp"))
    builder.row(types.InlineKeyboardButton(text="🔙 Back", callback_data="back_main"))
    await callback.message.edit_text("Class 10 Sub-Categories:", reply_markup=builder.as_markup())

# --- BACK BUTTON LOGIC ---
@dp.callback_query(F.data == "back_main")
async def back_main(callback: types.CallbackQuery):
    await cmd_start(callback.message)

# --- SENDING THE FILE ---
@dp.callback_query(F.data == "c10_qb")
async def send_qb(callback: types.CallbackQuery):
    # This is where you paste the File ID you got from uploading
    FILE_ID = "PASTE_YOUR_FILE_ID_HERE" 
    try:
        await callback.message.answer_document(FILE_ID, caption="Here is your Question Bank!")
    except:
        await callback.answer("❌ File not linked yet!", show_alert=True)

async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
