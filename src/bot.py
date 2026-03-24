"""
bot.py
Telegram bot with RAG integration.

Commands:
  /start   — welcome message
  /help    — usage guide
  /ask     — RAG query
  /history — last 3 interactions
  /summarize — summarise last retrieved context
"""

import logging
import os
from pathlib import Path

from telegram import Update, constants
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from rag_engine import RAGEngine
from history import HistoryManager

# ──────────────────────────────────────────────
# Logging
# ──────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────
# Global singletons (initialised in main)
# ──────────────────────────────────────────────
rag: RAGEngine | None = None
history_mgr: HistoryManager | None = None

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")


# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────
def _escape(text: str) -> str:
    """Escape characters that break Telegram MarkdownV2."""
    # We use HTML parse mode to avoid the escaping headache.
    return text


def _format_sources(sources: list[str]) -> str:
    if not sources:
        return ""
    bullets = "\n".join(f"  • <code>{s}</code>" for s in sources)
    return f"\n\n<b>Sources used:</b>\n{bullets}"


def _format_chunks(chunks: list[dict]) -> str:
    if not chunks:
        return ""
    lines = ["\n\n<b>Relevant snippets:</b>"]
    for i, c in enumerate(chunks, 1):
        preview = c["text"][:180].replace("<", "&lt;").replace(">", "&gt;")
        score   = c.get("score", 0)
        lines.append(f"\n<b>[{i}] {c['source']}</b> (similarity: {score:.2f})\n<i>{preview}…</i>")
    return "\n".join(lines)


# ──────────────────────────────────────────────
# Command handlers
# ──────────────────────────────────────────────
async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    name = update.effective_user.first_name or "there"
    msg = (
        f"Hello, <b>{name}</b>! I'm your RAG-powered knowledge assistant.\n\n"
        "I have a built-in knowledge base covering:\n"
        "  • Tech FAQs (Python, Docker, Git, APIs…)\n"
        "  • AI &amp; ML concepts (RAG, embeddings, LLMs…)\n"
        "  • General Science\n"
        "  • Recipes\n"
        "  • Company Policies\n\n"
        "Type /help to see all commands."
    )
    await update.message.reply_text(msg, parse_mode=constants.ParseMode.HTML)


async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    msg = (
        " <b>Available Commands</b>\n\n"
        "/ask <code>&lt;your question&gt;</code>\n"
        "   Ask anything from the knowledge base.\n"
        "   Example: <code>/ask What is RAG?</code>\n\n"
        "/summarize\n"
        "   Summarise the context from your last /ask.\n\n"
        "/history\n"
        "   Show your last 3 questions &amp; answers.\n\n"
        "/help\n"
        "   Show this message.\n\n"
        "<b>Tips:</b>\n"
        "  • Be specific in your questions for better results.\n"
        "  • Answers are grounded in the knowledge base only.\n"
        "  • Repeated questions are served from cache instantly."
    )
    await update.message.reply_text(msg, parse_mode=constants.ParseMode.HTML)


async def cmd_ask(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Handle /ask <query>"""
    user_id = update.effective_user.id
    query = " ".join(ctx.args).strip() if ctx.args else ""

    if not query:
        await update.message.reply_text(
            "⚠️ Please provide a question.\nExample: <code>/ask What is Docker?</code>",
            parse_mode=constants.ParseMode.HTML,
        )
        return

    # Typing indicator
    await update.message.chat.send_action(action=constants.ChatAction.TYPING)

    try:
        # Check cache first
        cached = history_mgr.get_cached(query)
        if cached:
            result = cached
            cache_note = " <i>(from cache ⚡)</i>"
        else:
            result = rag.answer(query)
            history_mgr.set_cached(query, result)
            cache_note = ""

        # Store in per-user history
        history_mgr.add(user_id, query, result)

        answer  = result["answer"].replace("<", "&lt;").replace(">", "&gt;")
        sources = _format_sources(result.get("sources", []))
        chunks  = _format_chunks(result.get("chunks", []))

        msg = (
            f"<b>Query:</b> {query}{cache_note}\n\n"
            f"<b>Answer:</b>\n{answer}"
            f"{sources}"
            f"{chunks}"
        )

        # Telegram message limit is 4096 chars; truncate if needed
        if len(msg) > 4000:
            msg = msg[:3990] + "\n…<i>(truncated)</i>"

        await update.message.reply_text(msg, parse_mode=constants.ParseMode.HTML)

    except Exception as e:
        logger.exception("Error in /ask handler")
        await update.message.reply_text(
            f"❌ Something went wrong: <code>{e}</code>",
            parse_mode=constants.ParseMode.HTML,
        )


async def cmd_summarize(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Summarise the context from the user's last query."""
    user_id = update.effective_user.id
    chunks  = history_mgr.last_chunks(user_id)

    if not chunks:
        await update.message.reply_text(
            "⚠️ No previous query found. Use /ask first.",
            parse_mode=constants.ParseMode.HTML,
        )
        return

    await update.message.chat.send_action(action=constants.ChatAction.TYPING)

    try:
        summary = rag.summarize_chunks(chunks)
        summary_escaped = summary.replace("<", "&lt;").replace(">", "&gt;")
        await update.message.reply_text(
            f"<b>Summary of last context:</b>\n\n{summary_escaped}",
            parse_mode=constants.ParseMode.HTML,
        )
    except Exception as e:
        logger.exception("Error in /summarize handler")
        await update.message.reply_text(
            f"❌ Summarisation failed: <code>{e}</code>",
            parse_mode=constants.ParseMode.HTML,
        )


async def cmd_history(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Show last N interactions for this user."""
    user_id = update.effective_user.id
    text    = history_mgr.format_history(user_id)
    text_escaped = text.replace("<", "&lt;").replace(">", "&gt;")

    if text == "No history yet.":
        await update.message.reply_text(
            "No history yet. Ask something with /ask!",
            parse_mode=constants.ParseMode.HTML,
        )
    else:
        await update.message.reply_text(
            f"<b>Your last conversations:</b>\n\n{text_escaped}",
            parse_mode=constants.ParseMode.HTML,
        )


async def handle_plain_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    """Friendly nudge for messages that aren't commands."""
    await update.message.reply_text(
        "Use <code>/ask &lt;your question&gt;</code> to query the knowledge base.\n"
        "Type /help for all commands.",
        parse_mode=constants.ParseMode.HTML,
    )


# ──────────────────────────────────────────────
# Error handler
# ──────────────────────────────────────────────
async def error_handler(update: object, ctx: ContextTypes.DEFAULT_TYPE):
    logger.error("Unhandled exception", exc_info=ctx.error)


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────
def main():
    global rag, history_mgr

    if not TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN environment variable is not set!")

    logger.info("Starting RAG engine…")
    rag         = RAGEngine()
    history_mgr = HistoryManager()

    logger.info("Building Telegram application…")
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    # Register handlers
    app.add_handler(CommandHandler("start",     cmd_start))
    app.add_handler(CommandHandler("help",      cmd_help))
    app.add_handler(CommandHandler("ask",       cmd_ask))
    app.add_handler(CommandHandler("summarize", cmd_summarize))
    app.add_handler(CommandHandler("history",   cmd_history))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_plain_text))
    app.add_error_handler(error_handler)

    logger.info("Bot is polling…")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
