import os
import subprocess
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv

load_dotenv()


# Fonction appelée quand l'utilisateur envoie un document (offre d'emploi)
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.document:
        await update.message.reply_text("Merci d'envoyer un fichier texte contenant l'offre d'emploi.")
        return

    # Sauvegarde le fichier reçu
    file = await update.message.document.get_file()
    offre_path = f"offre_{update.message.from_user.id}.txt"
    await file.download_to_drive(offre_path)

    # Exécute main.py avec le fichier reçu
    process = subprocess.run([
        "python3", "main.py", offre_path
    ], capture_output=True, text=True)

    # Récupère le nom du PDF généré (le script main.py doit afficher le nom du PDF)
    pdf_name = process.stdout.strip().split('\n')[-1]
    if os.path.exists(pdf_name):
        # Envoie le PDF à l'utilisateur
        with open(pdf_name, "rb") as pdf:
            await update.message.reply_document(pdf)
        os.remove(pdf_name)
    else:
        await update.message.reply_text(
            f"Erreur lors de la génération du CV.\nSTDOUT:\n{process.stdout}\nSTDERR:\n{process.stderr}"
        )

    # Nettoyage du fichier temporaire
    if os.path.exists(offre_path):
        os.remove(offre_path)

# Fonction appelée quand l'utilisateur envoie un message texte
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    offre_path = f"offre_{update.message.from_user.id}.txt"
    with open(offre_path, "w", encoding="utf-8") as f:
        f.write(update.message.text)

    process = subprocess.run([
        "python3", "main.py", offre_path
    ], capture_output=True, text=True)

    pdf_name = process.stdout.strip().split('\n')[-1]
    if os.path.exists(pdf_name):
        with open(pdf_name, "rb") as pdf:
            await update.message.reply_document(pdf)
        os.remove(pdf_name)
    else:
        await update.message.reply_text(
            f"Erreur lors de la génération du CV.\nSTDOUT:\n{process.stdout}\nSTDERR:\n{process.stderr}"
        )

    if os.path.exists(offre_path):
        os.remove(offre_path)

# Commande /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bienvenue ! Envoie-moi un fichier texte contenant l'offre d'emploi pour recevoir ton CV PDF.")
    await update.message.reply_document("projets_actuels.txt")

if __name__ == "__main__":
    app = ApplicationBuilder().token(os.getenv("TELEGRAM_TOKEN")).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    print("Bot en écoute...")
    app.run_polling()
