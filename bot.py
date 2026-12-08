import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)

# Your exact welcome message
WELCOME_TEXT = """👋 WELCOME TO FOREX TRADING HUB! 📊

Hello, Trader! Welcome aboard! 🚀

We're here to help you learn and understand the Forex market.

📈 Market Updates
📚 Forex Education
📊 Technical Analysis
💡 Risk Management Tips

Stay informed, keep learning, and trade responsibly."""

# --- Telegram Bot Logic ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends the welcome message when /start is issued."""
    await update.message.reply_text(WELCOME_TEXT)

def run_bot():
    # Get token from environment variable
    token = os.environ.get("BOT_TOKEN")
    if not token:
        logging.error("BOT_TOKEN environment variable is missing!")
        return

    # Create the Application
    application = Application.builder().token(token).build()

    # Add handler for /start
    application.add_handler(CommandHandler("start", start))

    # Run the bot (Webhook mode is handled implicitly when you use a web server)
    # For Render, we use a simple polling loop here IF we are using a Web Service, 
    # but the standard 'run_polling' can conflict with health checks.
    # To keep it simple and working on Render Free Tier without conflicts:
    logging.info("Starting bot in polling mode...")
    application.run_polling()

# --- Health Check Server for Render ---
# This keeps the Render service alive by responding to HTTP requests
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_health_check():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    logging.info(f"Health check server running on port {port}")
    server.serve_forever()

if __name__ == "__main__":
    # Start health check in a separate thread
    threading.Thread(target=run_health_check, daemon=True).start()
    
    # Start the bot
    run_bot()
