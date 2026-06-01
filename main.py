
import telebot, subprocess
from config import BOT_TOKEN, ADMIN_ID
from db import conn, cur

bot = telebot.TeleBot(BOT_TOKEN)
processes = {}

def admin(uid):
    return uid == ADMIN_ID

@bot.message_handler(commands=["start"])
def start(m):
    if not admin(m.from_user.id): return
    bot.reply_to(m, "Hosting Panel Online")

@bot.message_handler(commands=["addbot"])
def addbot(m):
    if not admin(m.from_user.id): return
    p = m.text.split(maxsplit=2)
    if len(p) < 3:
        bot.reply_to(m, "/addbot <name> <path>")
        return
    cur.execute("INSERT OR REPLACE INTO bots VALUES (?,?)",(p[1],p[2]))
    conn.commit()
    bot.reply_to(m,"Saved")

@bot.message_handler(commands=["list"])
def listbots(m):
    if not admin(m.from_user.id): return
    rows = cur.execute("SELECT name,path FROM bots").fetchall()
    txt = "\\n".join(f"{n} -> {p}" for n,p in rows) or "No bots"
    bot.reply_to(m, txt)

@bot.message_handler(commands=["run"])
def runbot(m):
    if not admin(m.from_user.id): return
    p=m.text.split(maxsplit=1)
    if len(p)<2: return
    name=p[1]
    row=cur.execute("SELECT path FROM bots WHERE name=?",(name,)).fetchone()
    if not row:
        bot.reply_to(m,"Not found"); return
    processes[name]=subprocess.Popen(["python",row[0]])
    bot.reply_to(m,f"Started {name}")

@bot.message_handler(commands=["stop"])
def stopbot(m):
    if not admin(m.from_user.id): return
    p=m.text.split(maxsplit=1)
    if len(p)<2: return
    name=p[1]
    proc=processes.get(name)
    if proc:
        proc.terminate()
        del processes[name]
        bot.reply_to(m,f"Stopped {name}")

bot.infinity_polling()
