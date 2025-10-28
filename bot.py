# --- Telegram Bot by Mihail Sorin (versiune finală cu link unic și logging corectă) ---
import os, csv, logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# === CONFIG ===
TOKEN = "8153057035:AAEgDaYzgD9nTyfooeKaKkfQcf4BgPpCgWI"      # token de la @BotFather
ADMIN_CHAT_ID = 7748462235                                     # ID-ul tău
INVITE_LINK = "https://t.me/+_GxARuiX70hmNTI8"                 # link implicit (poate fi înlocuit la aprobare)
DATA_CSV = "requests.csv"
# ==============

# === LOGGING ===
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO
)
log = logging.getLogger("m-bot")

def ensure_csv():
    if not os.path.exists(DATA_CSV):
        with open(DATA_CSV, "w", newline="", encoding="utf-8") as f:
            f.write("user_id,username,name,reason,status\n")

# === COMENZI ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Salut! Folosește /apply <motiv> ca să ceri acces. Test: /ping")

async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("pong ✅")

async def apply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    reason = " ".join(context.args) if context.args else "Niciun motiv dat"
    with open(DATA_CSV, "a", encoding="utf-8") as f:
        f.write(f'{user.id},"{user.username or ""}","{user.full_name}","{reason}",pending\n')
    await update.message.reply_text("Cererea ta a fost înregistrată. Vei primi răspuns în curând.")
    try:
        mesaj = (
            f"Cerere nouă:\n"
            f"ID: {user.id}\n"
            f"User: @{user.username}\n"
            f"Nume: {user.full_name}\n"
            f"Motiv: {reason}\n\n"
            f"Comandă pentru aprobare:\n"
            f"/approve {user.id}"
        )
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=mesaj)
        log.info(f"Am trimis cererea către admin pentru user_id={user.id}")
    except Exception as e:
        log.error(f"Nu pot trimite mesaj adminului: {e}")

async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != ADMIN_CHAT_ID:
        await update.message.reply_text("Nu ai permisiune.")
        return
    if not context.args:
        await update.message.reply_text("Folosește: /approve <user_id> [link_opțional]")
        return

    user_id = context.args[0]
    invite_link = context.args[1] if len(context.args) > 1 else INVITE_LINK

    try:
        lines = open(DATA_CSV, "r", encoding="utf-8").read().splitlines()
    except FileNotFoundError:
        lines = []

    out, found = [], False
    for line in lines:
        if line.startswith(str(user_id)+",") and ",pending" in line and not found:
            found = True
            out.append(line.replace(",pending", ",approved"))
            try:
                await context.bot.send_message(
                    chat_id=int(user_id),
                    text=f"Ai fost aprobat! Intră în grup: {invite_link}"
                )
                await update.message.reply_text(f"Trimis link către {user_id} ✅")
                log.info(f"Trimis link către user_id={user_id}")
            except Exception as e:
                await update.message.reply_text(f"Eroare trimitere: {e}")
                log.error(f"Eroare trimitere către user_id={user_id}: {e}")
        else:
            out.append(line)

    with open(DATA_CSV, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    if not found:
        await update.message.reply_text("Nu am găsit cerere pending pentru acest user_id.")

# === MAIN ===
if __name__ == "__main__":
    ensure_csv()
    log.info("Pornesc aplicația…")
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("apply", apply))
    app.add_handler(CommandHandler("approve", approve))
    log.info("Handlers încărcați. Încep polling…")
    app.run_polling()
