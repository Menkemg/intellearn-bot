#!/usr/bin/env python3
import os
import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes
)
from telegram.constants import ParseMode
from telegram.error import BadRequest, TimedOut, NetworkError

# -----------------------------
# TOKEN
# -----------------------------
BOT_TOKEN = "7835070050:AAGa5DssKvIARFXAEuplqoP7m5aHmnZjtF0"

# -----------------------------
# HELPERS
# -----------------------------
def btn(text, data):
    return InlineKeyboardButton(text, callback_data=data)

def back(data):
    return InlineKeyboardButton("🔙 Back", callback_data=data)

# -----------------------------
# DATA (BOOKS & QUIZZES)
# -----------------------------
def get_subject_list(category):
    if category == "general" or category == "quizzes":
        return ["🧬 Biology", "🧪 Chemistry", "📐 Mathematics", "⚛️ Physics", "📖 English", 
                "📜 History", "🌍 Geography", "💰 Economics", "🏃 Hpe", "💻 Ict"]
    elif category == "natural":
        return ["🧬 Biology", "🧪 Chemistry", "⚛️ Physics", "📐 Mathematics", "📖 English", "🌾 Agriculture", "💻 Ict", "🏃 Hpe"]
    elif category == "social":
        return ["💰 Economics", "📐 Mathematics", "📖 English", "📜 History", "🌍 Geography", "💻 Ict", "🏃 Hpe"]
    elif category == "freshman_natural":
        return ["📐 Mathematics", "🗿 Anthropology", "⚛️ Physics", "🧪 Chemistry", "📊 Applied Math 1", "🌍 Geography", "🧠 Critical thinking", "📖 English", "🤝 Citizenship", "🏃 Hpe", "🤖 Emerging Tech"]
    elif category == "freshman_social":
        return ["📉 Math for Social", "💰 Economics", "📖 English", "🌐 Global Affairs", "♿ Inclusiveness", "🚀 Entrepreneurship", "💪 Physical fitness", "🧠 Psychology", "📜 History"]
    return []

# -----------------------------
# MENUS
# -----------------------------
def main_menu():
    return InlineKeyboardMarkup([
        [btn("📝 Quizzes", "quizzes"), btn("📚 Books", "books")],
        [btn("📊 Report Card", "report"), btn("👥 Study Group", "group")],
        [btn("🏆 Leaderboard", "leaderboard"), btn("🤔 Ask Question", "ask")]
    ])

def books_menu():
    return InlineKeyboardMarkup([
        [btn("Grade 9", "book_nav/grade9"), btn("Grade 10", "book_nav/grade10")],
        [btn("Grade 11", "book_nav/grade11"), btn("Grade 12", "book_nav/grade12")],
        [btn("🎓 Freshman", "book_nav/freshman")],
        [back("main")]
    ])

def build_grid_menu(items, current_path, cols=2):
    rows = []
    path_parts = current_path.split("/")
    parent_path = "/".join(path_parts[:-1]) if len(path_parts) > 1 else "main"
    
    def clean(s): return s.encode("ascii", "ignore").decode().lower().strip().replace(" ", "_")

    for i in range(0, len(items), cols):
        row = [btn(items[i], f"{current_path}/{clean(items[i])}")]
        if i + 1 < len(items) and cols > 1:
            row.append(btn(items[i+1], f"{current_path}/{clean(items[i+1])}"))
        rows.append(row)
    rows.append([back(parent_path)])
    return InlineKeyboardMarkup(rows)

# -----------------------------
# RENDER LOGIC
# -----------------------------
async def render(update: Update, path: str):
    q = update.callback_query
    try: await q.answer()
    except: pass

    parts = path.split("/")
    text = "👋 *Hello Student!* \nWhat would you like to learn today?"
    kb = main_menu()

    # --- MAIN CATEGORIES ---
    if path == "main":
        pass 
    elif path == "books":
        text = "📚 *Study Materials*\nSelect your grade level to access textbooks."
        kb = books_menu()
    
    # --- QUIZ SYSTEM (From Uploaded File) ---
    elif path == "quizzes":
        text = "📝 *Select a Subject for Quizzes:*"
        subjects = get_subject_list("quizzes") # [cite: 1, 2]
        kb = build_grid_menu(subjects, "quiz_nav")

    elif path.startswith("quiz_nav/"):
        if len(parts) == 2:
            subject_name = parts[1].replace("_", " ").title()
            text = f"📝 *{subject_name} Quizzes*\nSelect a quiz level to start:"
            # Each subject has Quiz 1 to 4 
            quiz_options = ["Quiz 1", "Quiz 2", "Quiz 3", "Quiz 4"]
            kb = build_grid_menu(quiz_options, path, cols=2)
        else:
            quiz_num = parts[2].replace("_", " ").title()
            subject_name = parts[1].replace("_", " ").title()
            text = f"🚀 *Starting {subject_name} - {quiz_num}*\n\nPrepare yourself! The quiz will begin shortly."
            kb = InlineKeyboardMarkup([[back("/".join(parts[:-1]))]])

    # --- OTHER FEATURES ---
    elif path == "ask":
        text = "🤔 *Ask IntelLearn AI*\n\nAsk me anything and I'll do my best to respond by referencing your textbooks. \n\n*Example:* _Explain the carbon cycle._"
        kb = InlineKeyboardMarkup([[back("main")]])
    elif path == "group":
        text = "👥 *Community*\nJoin our group to discuss with other students: @IntelLearnn"
        kb = InlineKeyboardMarkup([[back("main")]])
    elif path == "leaderboard":
        text = "🏆 *Leaderboard*\nTop students this week will appear here soon!"
        kb = InlineKeyboardMarkup([[back("main")]])
    elif path == "report":
        text = "📊 *Progress Report*\nComplete quizzes to see your scores here."
        kb = InlineKeyboardMarkup([[back("main")]])

    # --- BOOK NAVIGATION ---
    elif path.startswith("book_nav/"):
        depth = len(parts)
        if depth == 2:
            grade = parts[1]
            if grade == "freshman":
                text, kb = "🎓 *Select Stream:*", InlineKeyboardMarkup([[btn("🔬 Natural", f"{path}/natural"), btn("⚖️ Social", f"{path}/social")], [back("books")]])
            elif grade in ["grade11", "grade12"]:
                text, kb = f"🎓 *{grade.title()} Stream:*", InlineKeyboardMarkup([[btn("🔬 Natural", f"{path}/natural"), btn("⚖️ Social", f"{path}/social")], [back("books")]])
            else:
                text, kb = "📚 *Select Curriculum:*", InlineKeyboardMarkup([[btn("🆕 New", f"{path}/new"), btn("📕 Old", f"{path}/old")], [back("books")]])
        elif depth == 3:
            p1, p2 = parts[1], parts[2]
            if p1 == "freshman":
                kb = build_grid_menu(get_subject_list("freshman_natural" if p2=="natural" else "freshman_social"), path)
            elif p1 in ["grade11", "grade12"]:
                text, kb = "📚 *Select Curriculum:*", InlineKeyboardMarkup([[btn("🆕 New", f"{path}/new"), btn("📕 Old", f"{path}/old")], [back(f"book_nav/{p1}")]])
            else:
                if p2 == "new":
                    text, kb = "📘 *Select Guide Type:*", InlineKeyboardMarkup([[btn("👨‍🎓 Student", f"{path}/student"), btn("👨‍🏫 Teacher", f"{path}/teacher")], [back(f"book_nav/{p1}")]])
                else: kb = build_grid_menu(get_subject_list("general"), path)
        elif depth == 4:
            p1, p2, p3 = parts[1], parts[2], parts[3]
            if p1 in ["grade11", "grade12"]:
                if p3 == "new":
                    text, kb = "📘 *Select Guide Type:*", InlineKeyboardMarkup([[btn("👨‍🎓 Student", f"{path}/student"), btn("👨‍🏫 Teacher", f"{path}/teacher")], [back(f"book_nav/{p1}/{p2}")]])
                else: kb = build_grid_menu(get_subject_list(p2), path)
            else: kb = build_grid_menu(get_subject_list("general"), path)
        elif depth == 5:
            kb = build_grid_menu(get_subject_list(parts[2]), path)
        else:
            await show_download(q, parts)
            return

    # Final Edit with Error Suppression
    try:
        await q.edit_message_text(text=text, reply_markup=kb, parse_mode=ParseMode.MARKDOWN)
    except BadRequest as e:
        if "Message is not modified" not in str(e): raise e

async def show_download(q, parts):
    subj = parts[-1].replace("_", " ").title()
    kb = InlineKeyboardMarkup([[btn("📥 Download PDF", "dummy")], [back("/".join(parts[:-1]))]])
    try: await q.edit_message_text(text=f"📖 *{subj} Book*\nReady for download.", reply_markup=kb, parse_mode=ParseMode.MARKDOWN)
    except: pass

# -----------------------------
# RUN
# -----------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚀 *Welcome to IntelLearn Bot!* 🇪🇹\nYour Ultimate Study Companion.",
        reply_markup=main_menu(), parse_mode=ParseMode.MARKDOWN
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await render(update, update.callback_query.data)

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    print("✅ Bot with Quizzes and Fixed Navigation is running.")
    app.run_polling()

if __name__ == "__main__":
    main()
