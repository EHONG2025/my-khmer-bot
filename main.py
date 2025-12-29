import google.generativeai as genai
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# --- ផ្នែកកំណត់លេខកូដ (Configuration) ---
TELEGRAM_TOKEN = "8571953505:AAGrWMpnlAY2i1uauYwt7UVLrRFzzgB_Ze0"
GEMINI_API_KEY = "AIzaSyASWwVJhWLmUnzbsAZ4-KFCYpSlc3TSILA"

# កំណត់ការតភ្ជាប់ទៅ Google Gemini
genai.configure(api_key=GEMINI_API_KEY)

# --- មុខងារស្វែងរក Model ដោយស្វ័យប្រវត្តិ ---
def get_working_model():
    print("កំពុងស្វែងរក Model ដែលប្រើបាន...")
    try:
        # ស្វែងរកមើលតើមាន Model ឈ្មោះអ្វីខ្លះ
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"ឃើញ Model: {m.name}")
                return genai.GenerativeModel(m.name)
    except Exception as e:
        print(f"មានបញ្ហាក្នុងការស្វែងរក Model: {e}")
    
    # បើរកមិនឃើញសោះ សាកល្បងប្រើឈ្មោះស្តង់ដារ
    print("រកមិនឃើញ! សាកល្បងប្រើ gemini-1.5-flash")
    return genai.GenerativeModel('gemini-1.5-flash')

# ហៅមុខងារស្វែងរកមកប្រើ
model = get_working_model()

# --- មុខងារកាត់សារវែងៗ (Split Message) ---
async def send_long_message(update, text):
    # Telegram កំណត់ឱ្យផ្ញើបានត្រឹម 4096 តួអក្សរ ដូច្នេះយើងកាត់ត្រឹម 4000
    max_length = 4000
    for i in range(0, len(text), max_length):
        await update.message.reply_text(text[i:i+max_length])

# --- មុខងារទី ១: ឱ្យ Gemini ឆ្លើយតបសារ ---
async def chat_with_gemini(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_message = update.message.text
    chat_id = update.effective_chat.id

    # បង្ហាញថា Bot កំពុងវាយអក្សរ (Typing...)
    await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)

    try:
        # ផ្ញើសំណួរទៅ Gemini AI
        response = await model.generate_content_async(user_message)
        ai_reply = response.text
        
        # ហៅមុខងារផ្ញើសារ (ដែលចេះកាត់សារវែងៗ)
        await send_long_message(update, ai_reply)
        
    except Exception as e:
        await update.message.reply_text("សុំទោស បណ្តាញមានបញ្ហា ឬសំណួរវែងពេក! សូមសាកម្តងទៀត។")
        print(f"Error: {e}")

# --- មុខងារទី ២: ពេលចុច Start ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("សួស្តី! សួរខ្ញុំបានទាំងអស់ 🤖!")

# --- ដំណើរការកម្មវិធី ---
if __name__ == '__main__':
    print("Bot កំពុងដំណើរការ...")
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), chat_with_gemini))
    
    app.run_polling()