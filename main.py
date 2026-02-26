import os
import json
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder

# --- CONFIGURATION FROM REPLIT SECRETS ---
TOKEN = os.environ.get('BOT_TOKEN')
OWNER_ID = int(os.environ.get('OWNER_ID'))
ADMIN_HANDLE = "@NOT_SPARSH"

bot = Bot(token=TOKEN)
dp = Dispatcher()
DATA_FILE = "settings.json"

# --- DATABASE LOGIC ---
def load_settings():
    if not os.path.exists(DATA_FILE):
        return {"whitelist": [], "wl_enabled": True}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_settings(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

settings = load_settings()

# --- REPLICATED MENUS ---
def get_main_menu():
    builder = InlineKeyboardBuilder()
    # Design based on uploaded main menu
    builder.row(types.InlineKeyboardButton(text="𝗖 𝗕 𝗦 𝗘  𝗚 𝗨 𝗬  𝗘 𝗫 𝗖 𝗟 𝗨 𝗦 𝗜 𝗩 𝗘", callback_data="none"))
    builder.row(types.InlineKeyboardButton(text="𝗖 𝗟 𝗔 𝗦 𝗦 𝟭️⃣𝟬️⃣", callback_data="open_c10"))
    builder.row(types.InlineKeyboardButton(text="Class 11 & 12", callback_data="open_c12"))
    builder.row(types.InlineKeyboardButton(text="𝗖 𝗟 𝗔 𝗦 𝗦 𝟵️⃣", callback_data="open_c9"))
    builder.row(types.InlineKeyboardButton(text="🙏 DONATE US 🙏", url="https://t.me/example"))
    builder.adjust(1)
    return builder.as_markup()

def get_c10_menu():
    builder = InlineKeyboardBuilder()
    # Design based on uploaded sub-category
    builder.row(types.InlineKeyboardButton(text="𝗤𝗨𝗘𝗦𝗧𝗜𝗢𝗡 𝗕𝗔𝗡𝗞", callback_data="file_qb"))
    builder.row(types.InlineKeyboardButton(text="EDUCART PRAYAS", callback_data="file_educart"))
    builder.row(types.InlineKeyboardButton(text="Score100 by Kriti Sharma", callback_data="file_score100"))
    builder.row(types.InlineKeyboardButton(text="Sample Question Papers 🔥🥇", callback_data="file_sample"))
    builder.row(types.InlineKeyboardButton(text="🔙 Back", callback_data="to_main"))
    builder.adjust(1)
    return builder.as_markup()

# --- PROTECTION & ACCESS ---
@dp.message(Command("start"))
async def start_handler(message: types.Message):
    user_id = message.from_user.id
    if settings["wl_enabled"] and user_id not in settings["whitelist"] and user_id != OWNER_ID:
        await message.answer(f"🚫 Access Denied.\nContact {ADMIN_HANDLE} for whitelist access.")
        return
    await message.answer("Select your class:", reply_markup=get_main_menu())

# --- ADMIN FUNCTIONS ---
@dp.message(Command("add"))
async def add_user(message: types.Message):
    if message.from_user.id != OWNER_ID: return
    try:
        new_id = int(message.text.split()[1])
        if new_id not in settings["whitelist"]:
            settings["whitelist"].append(new_id)
            save_settings(settings)
            await message.answer(f"✅ User {new_id} whitelisted.")
    except: await message.answer("Usage: /add ID")

@dp.message(Command("toggle"))
async def toggle_wl(message: types.Message):
    if message.from_user.id != OWNER_ID: return
    settings["wl_enabled"] = not settings["wl_enabled"]
    save_settings(settings)
    await message.answer(f"Whitelist is now {'ENABLED' if settings['wl_enabled'] else 'DISABLED'}.")

# --- CONTENT CAPTURE (UPLOAD METHOD) ---
@dp.message(F.document)
async def capture_file_id(message: types.Message):
    if message.from_user.id == OWNER_ID:
        file_id = message.document.file_id
        name = message.document.file_name
        await message.answer(f"📝 **File ID Captured**\nName: `{name}`\nID: `{file_id}`\n\nMap this ID in your callback logic.")

# --- NAVIGATION & FILE DELIVERY ---
@dp.callback_query(F.data == "open_c10")
async def show_c10(callback: types.CallbackQuery):
    await callback.message.edit_text("Which of the following do you want?", reply_markup=get_c10_menu())

@dp.callback_query(F.data == "to_main")
async def go_home(callback: types.CallbackQuery):
    await callback.message.edit_text("Select your class:", reply_markup=get_main_menu())

@dp.callback_query(F.data.startswith("file_"))
async def send_pdf(callback: types.CallbackQuery):
    # Map your captured File IDs here
    file_ids = {
        "file_qb": "FILE_ID_FOR_QUESTION_BANK",
        "file_educart": "FILE_ID_FOR_EDUCART"
    }
    fid = file_ids.get(callback.data)
    if fid and fid != "FILE_ID_FOR_...":
        await callback.message.answer_document(fid)
    else:
        await callback.answer("File not linked yet.", show_alert=True)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    import asyncio
    asyncio.run(dp.start_polling(bot))
