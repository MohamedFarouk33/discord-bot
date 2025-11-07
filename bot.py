import ssl
import certifi
import aiohttp
import discord
from discord.ext import commands
import re
import json
import os

# إعداد SSL لتجنب مشاكل الاتصال
ssl_context = ssl.create_default_context(cafile=certifi.where())

# إعداد الـ intents
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# 🔧 غيّر هنا ID القناة اللي البوت هيشتغل فيها فقط
CHANNEL_ID = 1300778847775756331  # ← غيّره لو محتاج

# 📁 اسم ملف التخزين
DATA_FILE = "scores.json"

# تحميل البيانات من الملف
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            raw = json.load(f)
            scores = {k: int(v) if str(v).isdigit() else 0 for k, v in raw.items()}
        except json.JSONDecodeError:
            scores = {}
else:
    scores = {}

def save_data():
    """حفظ البيانات في ملف JSON"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(scores, f, ensure_ascii=False, indent=2)

@bot.event
async def on_ready():
    print(f"✅ Bot جاهز باسم {bot.user}")

@bot.event
async def on_message(message):
    # تجاهل رسائل البوت نفسه
    if message.author == bot.user:
        return

    # تأكد أن الرسائل في القناة المحددة فقط
    if message.channel.id != CHANNEL_ID:
        return

    # 🔍 نلتقط المنشن ومعه الرقم الذي بعده فقط
    matches = re.findall(r"<@!?(?P<id>\d+)>\s*(?P<num>\d+)", message.content)

    if matches:
        for user_id, num_str in matches:
            try:
                value = int(num_str)
            except ValueError:
                continue

            # تأكد من وجود المستخدم في القاموس
            if user_id not in scores:
                scores[user_id] = 0
            else:
                try:
                    scores[user_id] = int(scores[user_id])
                except:
                    scores[user_id] = 0

            # أضف القيمة
            scores[user_id] += value

        save_data()
        await message.channel.send("✅ تم تحديث القيم!")

    await bot.process_commands(message)

@bot.command(name="report")
async def report(ctx):
    if not scores:
        await ctx.send("📊 لا توجد بيانات بعد.")
        return

    report_lines = []
    for user_id, total in scores.items():
        try:
            user = await bot.fetch_user(int(user_id))
            report_lines.append(f"{user.display_name}: {total}")
        except:
            report_lines.append(f"<@{user_id}>: {total}")

    report_text = "\n".join(report_lines)
    await ctx.send(f"📋 **التقرير الحالي:**\n{report_text}")

@bot.command(name="top")
async def top_users(ctx):
    if not scores:
        await ctx.send("📊 لا توجد بيانات بعد.")
        return

    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    medals = ["🥇", "🥈", "🥉"]

    top_lines = []
    for i, (user_id, total) in enumerate(sorted_scores, start=1):
        try:
            user = await bot.fetch_user(int(user_id))
            username = user.name
        except:
            username = f"<@{user_id}>"

        medal = medals[i - 1] if i <= 3 else f"{i}."
        top_lines.append(f"**{medal} {username}** — {total}")

    await ctx.send("🏆 **ترتيب المستخدمين:**\n" + "\n".join(top_lines))

@bot.command(name="clear")
@commands.has_permissions(administrator=True)
async def clear_data(ctx):
    scores.clear()
    save_data()
    await ctx.send("🧹 تم مسح كل البيانات.")

# ⚠️ غيّر التوكن بتاعك هنا
import os
TOKEN = os.getenv("DISCORD_TOKEN")
bot.run(TOKEN)

