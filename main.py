import discord
from discord.ext import commands
import random
import re
import asyncio
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET


from config import DISCORD_TOKEN
from ai_handler import get_ai_response

# Configure Discord intents
intents = discord.Intents.default()
intents.message_content = True

# Create the bot
bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    help_command=None
)

# ---------------- AI CONVERSATION SETTINGS ----------------

conversation_history = {}

SYSTEM_PROMPT = """
You are rururoar, a friendly, funny and intelligent AI assistant.
Be conversational, helpful and creative.
Remember the context of the current conversation.
Explain technical concepts clearly when needed.
"""

MAX_HISTORY = 20


def get_conversation_key(ctx):
    return (
        ctx.guild.id if ctx.guild else None,
        ctx.channel.id,
        ctx.author.id
    )


async def send_response(ctx, answer):
    for i in range(0, len(answer), 2000):
        await ctx.send(answer[i:i + 2000])


# Event: Runs when the bot connects
@bot.event
async def on_ready():
    print(f"Bot is online as {bot.user}")

# Command: Chat with the AI
@bot.command(name="chat", aliases=["c"])
async def chat(ctx, *, message):

    key = get_conversation_key(ctx)

    if key not in conversation_history:
        conversation_history[key] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    history = conversation_history[key]

    history.append({
        "role": "user",
        "content": message
    })

    history[:] = [history[0]] + history[1:][-MAX_HISTORY:]

    async with ctx.typing():
        answer = await get_ai_response(history)

    history.append({
        "role": "assistant",
        "content": answer
    })

    history[:] = [history[0]] + history[1:][-MAX_HISTORY:]

    await send_response(ctx, answer)

    
# ==========================================
# 💗 KINDNESS & CHAOS COMMANDS
# ==========================================

async def ask_ai(prompt):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]
    return await get_ai_response(messages)


@bot.command()
async def compliment(ctx, member: discord.Member = None):
    if member is None:
        member = ctx.author

    async with ctx.typing():
        response = await ask_ai(
            f"Give {member.display_name} a very sweet, funny, "
            "creative and wholesome compliment. Keep it short."
        )

    await ctx.send(f"💗 {member.mention} {response}")


@bot.command()
async def roast(ctx, member: discord.Member = None):
    if member is None:
        member = ctx.author

    async with ctx.typing():
        response = await ask_ai(
            f"Give {member.display_name} a playful, harmless roast. "
            "Make it witty, not genuinely mean or personal."
        )

    await ctx.send(f"🔥 {member.mention} {response}")


@bot.command()
async def joke(ctx):
    async with ctx.typing():
        response = await ask_ai(
            "Tell one extremely silly, dumb, clean joke. "
            "Include the punchline. Keep it short."
        )

    await send_response(ctx, response)


@bot.command()
async def rate(ctx, *, thing: str):
    async with ctx.typing():
        response = await ask_ai(
            f"Rate {thing} out of 10 in a funny way. "
            "Give a score and a short explanation."
        )

    await send_response(ctx, response)


@bot.command()
async def excuse(ctx):
    async with ctx.typing():
        response = await ask_ai(
            "Invent a ridiculous, funny excuse for being late."
        )

    await send_response(ctx, response)


@bot.command()
async def ship(ctx, first: discord.Member, second: discord.Member):
    score = random.randint(1, 100)

    async with ctx.typing():
        response = await ask_ai(
            f"Write a funny fictional compatibility reading for "
            f"{first.display_name} and {second.display_name}. "
            f"Their compatibility score is {score}%. Keep it playful."
        )

    await send_response(
    ctx,
    f"💞 **THE SHIPPING MACHINE**\n"
    f"{first.mention} + {second.mention}\n"
    f"Compatibility: **{score}%**\n\n{response}"
    )


@bot.command()
async def vibe(ctx):
    vibes = [
        "🧚 Forest fairy with WiFi",
        "🐈 Suspicious cat energy",
        "🍓 Strawberry with unresolved ambitions",
        "🦇 Victorian ghost with unfinished business",
        "🪩 Disco ball having an existential crisis",
        "🌷 Emotionally attached to a flower",
        "🧃 37% juice, 63% chaos",
        "✨ Main character energy"
    ]

    await ctx.send(f"🔮 Your vibe: **{random.choice(vibes)}**")


@bot.command()
async def fortune(ctx):
    fortunes = [
        "A mysterious opportunity approaches. It may be a snack.",
        "Your future is bright. Please charge your phone.",
        "Beware of suspiciously confident pigeons.",
        "Someone will soon compliment your excellent taste.",
        "The universe says yes. Your bank account says no."
    ]

    await ctx.send(f"🔮 **THE ORACLE SAYS:**\n{random.choice(fortunes)}")


@bot.command()
async def coinflip(ctx):
    result = random.choice(["HEADS 🪙", "TAILS 🪙"])
    await ctx.send(f"The universe has decided: **{result}**")


@bot.command(name="8ball")
async def eightball(ctx, *, question: str):
    answers = [
        "Absolutely yes. ✨",
        "The stars say no.",
        "Ask again after eating something.",
        "My sources are suspiciously optimistic.",
        "It is highly likely.",
        "I wouldn't count on it.",
        "The universe is buffering...",
        "YES. Obviously. 💅"
    ]

    await ctx.send(
        f"🎱 **{question}**\n"
        f"The magic 8-ball says: **{random.choice(answers)}**"
    )


@bot.command()
async def spell(ctx):
    spells = [
        "✨ Productivity spell! Complete one task.",
        "🌸 Good luck charm! May your WiFi never disconnect.",
        "🧚 Fairy blessing! Your enemies shall step on LEGO.",
        "🌙 Moonlight shield! Bad vibes shall bounce off you.",
        "🍓 Strawberry summoning! A snack shall appear."
    ]

    await ctx.send(random.choice(spells))


@bot.command()
async def quest(ctx):
    quests = [
        "Find something pink around you.",
        "Drink some water. The hydration council demands it.",
        "Compliment someone without making it weird.",
        "Listen to one song and pretend you're in a movie.",
        "Find a snack. This is a matter of national importance.",
        "Take a picture of something beautiful."
    ]

    await ctx.send(f"📜 **YOUR SIDE QUEST:**\n{random.choice(quests)}")


@bot.command()
async def wouldyourather(ctx):
    questions = [
        ("Fight one horse-sized duck", "Fight 100 duck-sized horses"),
        ("Have unlimited pizza", "Have unlimited ice cream"),
        ("Read minds", "Become invisible"),
        ("Live in a castle", "Live in a treehouse"),
        ("Never use the internet", "Never listen to music"),
        ("Have a pet dragon", "Have a pet unicorn")
    ]

    a, b = random.choice(questions)

    await ctx.send(
        f"🤔 **WOULD YOU RATHER?**\n\n"
        f"🅰️ {a}\n"
        f"🅱️ {b}\n\n"
        "Tell us A or B!"
    )


# ==========================================
# 📰 NEWSROOM COMMANDS
# ==========================================

def fetch_news(topic):
    query = urllib.parse.quote(topic)

    url = (
        "https://news.google.com/rss/search?q="
        f"{query}&hl=en-IN&gl=IN&ceid=IN:en"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        data = response.read()

    root = ET.fromstring(data)
    headlines = []

    for item in root.findall(".//item")[:5]:
        title = item.findtext("title", "Untitled")
        link = item.findtext("link", "")
        headlines.append((title, link))

    return headlines


async def show_news(ctx, topic):
    try:
        headlines = await asyncio.to_thread(fetch_news, topic)

        if not headlines:
            await ctx.send("No headlines found right now!")
            return

        message = f"📰 **rururoar NEWSROOM: {topic.upper()}**\n\n"

        for number, (title, link) in enumerate(headlines, start=1):
            message += f"**{number}. {title}**\n{link}\n\n"

        await send_response(ctx, message)

    except Exception as error:
        print(f"News error: {error}")
        await ctx.send(
            "📰 The newsroom is temporarily unavailable. Try again later!"
        )


@bot.command()
async def news(ctx, *, topic="latest world news"):
    await show_news(ctx, topic)


@bot.command()
async def technews(ctx):
    await show_news(ctx, "technology artificial intelligence")


# ==========================================
# 🎮 GAME CORNER
# ==========================================

guess_games = {}
word_games = {}
quiz_games = {}
ttt_games = {}


# ---------- TRIVIA ----------

TRIVIA = [
    ("Largest planet in our solar system?", "jupiter"),
    ("Chemical symbol for gold?", "au"),
    ("How many sides does a hexagon have?", "6"),
    ("Capital of Japan?", "tokyo"),
    ("Which planet is called the Red Planet?", "mars"),
    ("How many colours are in a rainbow?", "7"),
    ("What gas do plants absorb?", "carbon dioxide"),
    ("What is the fastest land animal?", "cheetah")
]


@bot.command()
async def trivia(ctx):
    question, answer = random.choice(TRIVIA)

    quiz_games[ctx.channel.id] = {
        "answer": answer,
        "player": ctx.author.id
    }

    await ctx.send(
        f"🧠 **TRIVIA TIME!**\n{question}\n\n"
        "Answer using `!answer <your answer>`"
    )


@bot.command()
async def answer(ctx, *, response: str):
    game = quiz_games.get(ctx.channel.id)

    if game is None:
        await ctx.send("There is no active trivia question!")
        return

    if game["player"] != ctx.author.id:
        await ctx.send("Let the person who started the quiz answer!")
        return

    if response.strip().lower() == game["answer"]:
        await ctx.send("🎉 CORRECT! Your brain deserves a cookie. 🍪")
    else:
        await ctx.send(f"❌ Nope! The answer was **{game['answer']}**.")

    quiz_games.pop(ctx.channel.id, None)


# ---------- RIDDLES ----------

RIDDLES = [
    ("What has keys but cannot open locks?", "piano"),
    ("What gets wetter as it dries?", "towel"),
    ("What has hands but cannot clap?", "clock"),
    ("What has a neck but no head?", "bottle"),
    ("What has one eye but cannot see?", "needle")
]


@bot.command()
async def riddle(ctx):
    question, answer = random.choice(RIDDLES)

    quiz_games[ctx.channel.id] = {
        "answer": answer,
        "player": ctx.author.id
    }

    await ctx.send(
        f"🧩 **RIDDLE TIME!**\n{question}\n\n"
        "Answer using `!answer <your answer>`"
    )


# ---------- NUMBER GUESSING ----------

@bot.command()
async def guess(ctx, number: int = None):
    key = (ctx.channel.id, ctx.author.id)

    if number is None:
        guess_games[key] = {
            "number": random.randint(1, 20),
            "attempts": 5
        }

        await ctx.send(
            "🎯 I'm thinking of a number between 1 and 20!\n"
            "You have 5 attempts. Use `!guess <number>`."
        )
        return

    game = guess_games.get(key)

    if game is None:
        await ctx.send("Start a game using `!guess` first!")
        return

    if not 1 <= number <= 20:
        await ctx.send("Choose a number between 1 and 20!")
        return

    game["attempts"] -= 1

    if number == game["number"]:
        await ctx.send("🎉 YOU WON! Guessing champion!")
        guess_games.pop(key)
    elif game["attempts"] == 0:
        await ctx.send(f"Game over! The number was {game['number']}.")
        guess_games.pop(key)
    elif number < game["number"]:
        await ctx.send(f"Too low! {game['attempts']} attempts left.")
    else:
        await ctx.send(f"Too high! {game['attempts']} attempts left.")


# ---------- HANGMAN ----------

HANGMAN_WORDS = [
    "strawberry", "unicorn", "rainbow",
    "butterfly", "chocolate", "galaxy",
    "sunshine", "marshmallow"
]


@bot.command()
async def hangman(ctx):
    key = (ctx.channel.id, ctx.author.id)

    word_games[key] = {
        "word": random.choice(HANGMAN_WORDS),
        "guessed": [],
        "mistakes": 0
    }

    await ctx.send(
        "🎮 **HANGMAN STARTED!**\n"
        "You have 6 incorrect guesses.\n"
        "Use `!letter <letter>` to guess."
    )

    await show_hangman(ctx, key)


async def show_hangman(ctx, key):
    game = word_games[key]
    word = game["word"]

    display = " ".join(
        letter if letter in game["guessed"] else "_"
        for letter in word
    )

    await ctx.send(
        f"Word: `{display}`\n"
        f"Guessed: {', '.join(game['guessed']) or 'None'}\n"
        f"Incorrect guesses: {game['mistakes']}/6"
    )


@bot.command()
async def letter(ctx, guess: str):
    key = (ctx.channel.id, ctx.author.id)

    if key not in word_games:
        await ctx.send("Start with `!hangman` first!")
        return

    if len(guess) != 1 or not guess.isalpha():
        await ctx.send("Guess one letter at a time!")
        return

    game = word_games[key]
    guess = guess.lower()

    if guess in game["guessed"]:
        await ctx.send("You already guessed that letter!")
        return

    game["guessed"].append(guess)

    if guess not in game["word"]:
        game["mistakes"] += 1

    word = game["word"]

    if all(char in game["guessed"] for char in word):
        await ctx.send(f"🎉 YOU WON! The word was **{word}**!")
        word_games.pop(key)
        return

    if game["mistakes"] >= 6:
        await ctx.send(f"💀 Game over! The word was **{word}**.")
        word_games.pop(key)
        return

    await show_hangman(ctx, key)


# ---------- DICE ----------

@bot.command()
async def roll(ctx, sides: int = 6):
    if not 2 <= sides <= 1000:
        await ctx.send("Choose between 2 and 1000 sides!")
        return

    result = random.randint(1, sides)

    await ctx.send(f"🎲 You rolled **{result}**!")


# ==========================================
# ❌⭕ TIC-TAC-TOE
# ==========================================

ttt_games = {}


def display_board(board):
    cells = [
        board[i] if board[i] != " " else str(i + 1)
        for i in range(9)
    ]

    return (
        f" {cells[0]} | {cells[1]} | {cells[2]}\n"
        "---+---+---\n"
        f" {cells[3]} | {cells[4]} | {cells[5]}\n"
        "---+---+---\n"
        f" {cells[6]} | {cells[7]} | {cells[8]}"
    )


def check_winner(board):
    combinations = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]

    for a, b, c in combinations:
        if board[a] != " " and board[a] == board[b] == board[c]:
            return board[a]

    return None


@bot.command()
async def tictactoe(ctx, opponent: discord.Member):
    if opponent.bot or opponent.id == ctx.author.id:
        await ctx.send("Choose another human player!")
        return

    channel = ctx.channel.id

    if channel in ttt_games:
        await ctx.send("A game is already running here!")
        return

    ttt_games[channel] = {
        "players": [ctx.author.id, opponent.id],
        "symbols": {
            ctx.author.id: "X",
            opponent.id: "O"
        },
        "board": [" "] * 9,
        "turn": ctx.author.id
    }

    await ctx.send(
        f"🎮 **TIC-TAC-TOE!**\n"
        f"❌ {ctx.author.mention} = X\n"
        f"⭕ {opponent.mention} = O\n\n"
        f"{display_board([' '] * 9)}\n\n"
        f"{ctx.author.mention} starts!\n"
        "Use `!move <1-9>` to play."
    )


@bot.command()
async def move(ctx, position: int):
    channel = ctx.channel.id

    if channel not in ttt_games:
        await ctx.send("Start a game with `!tictactoe @user`!")
        return

    game = ttt_games[channel]

    if ctx.author.id not in game["players"]:
        await ctx.send("You're not playing in this game!")
        return

    if game["turn"] != ctx.author.id:
        await ctx.send("It's not your turn!")
        return

    if not 1 <= position <= 9:
        await ctx.send("Choose a position from 1 to 9!")
        return

    index = position - 1

    if game["board"][index] != " ":
        await ctx.send("That position is already occupied!")
        return

    game["board"][index] = game["symbols"][ctx.author.id]

    winner = check_winner(game["board"])

    if winner:
        await ctx.send(
            f"{display_board(game['board'])}\n\n"
            f"🏆 {ctx.author.mention} wins!"
        )
        ttt_games.pop(channel)
        return

    if " " not in game["board"]:
        await ctx.send(
            f"{display_board(game['board'])}\n\n🤝 It's a draw!"
        )
        ttt_games.pop(channel)
        return

    game["turn"] = next(
        player for player in game["players"]
        if player != ctx.author.id
    )

    next_player = ctx.guild.get_member(game["turn"])

    await ctx.send(
        f"{display_board(game['board'])}\n\n"
        f"Next turn: {next_player.mention if next_player else 'Opponent'}"
    )


# ==========================================
# BASIC BOT COMMANDS
# ==========================================

@bot.command()
async def ping(ctx):
    latency = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! {latency} ms")


@bot.command()
async def about(ctx):
    await ctx.send(
        "✨ **RURURoar — Your Chaotic AI Companion** ✨\n\n"
        "I'm an AI-powered Discord bot built with Python, "
        "Discord.py and OpenRouter.\n\n"
        "I can chat, tell jokes, give compliments, "
        "share news and play games. 💗"
    )


@bot.command(aliases=["reset"])
async def clear(ctx):
    key = get_conversation_key(ctx)
    conversation_history.pop(key, None)

    await ctx.send("🧹 Memory cleared! Fresh start.")


@bot.command()
async def history(ctx):
    key = get_conversation_key(ctx)

    if key not in conversation_history:
        await ctx.send("No conversation history yet!")
        return

    messages = conversation_history[key][1:]

    if not messages:
        await ctx.send("Your conversation is empty!")
        return

    output = "📜 **RECENT CHAT HISTORY**\n\n"

    for item in messages[-10:]:
        role = item["role"].capitalize()
        output += f"**{role}:** {item['content']}\n\n"

    await send_response(ctx, output)


@bot.command()
async def summarize(ctx):
    key = get_conversation_key(ctx)

    if key not in conversation_history:
        await ctx.send("Nothing to summarize yet!")
        return

    messages = conversation_history[key][1:]

    if not messages:
        await ctx.send("Nothing to summarize yet!")
        return

    conversation = "\n".join(
        f"{item['role']}: {item['content']}"
        for item in messages
    )

    prompt = (
        "Summarize this conversation. Include its main "
        "topics and important details:\n\n"
        + conversation
    )

    async with ctx.typing():
        summary = await ask_ai(prompt)

    await send_response(ctx, f"📝 **SUMMARY**\n\n{summary}")


# Command: Display help menu
@bot.command(name="help")
async def help_command(ctx):
    help_text = """
**🤖 rururoar — YOUR CHAOTIC AI COMPANION**

**💬 CHAT & MEMORY**
`!chat <message>` - Chat with AI
`!c <message>` - Chat shortcut
`!clear` - Clear memory
`!reset` - Reset conversation
`!history` - Check conversation history
`!summarize` - Summarize conversation

**💗 KINDNESS & CHAOS**
`!compliment @user` - Compliment someone
`!roast @user` - Playfully roast someone
`!joke` - Tell a dumb joke
`!rate <thing>` - Rate anything
`!ship @user @user` - Compatibility calculator
`!excuse` - Generate a ridiculous excuse
`!vibe` - Random vibe check
`!fortune` - Receive a prophecy
`!8ball <question>` - Ask the magic 8-ball
`!spell` - Cast a random spell
`!quest` - Get a side quest
`!wouldyourather` - Random dilemma
`!coinflip` - Flip a coin

**📰 NEWSROOM**
`!news` - Latest headlines
`!news <topic>` - News by topic
`!technews` - Technology and AI news

**🎮 GAME CORNER**
`!trivia` - Start trivia
`!riddle` - Solve a riddle
`!answer <answer>` - Submit an answer
`!guess` - Start number guessing
`!guess <number>` - Make a guess
`!hangman` - Start hangman
`!letter <letter>` - Guess a letter
`!tictactoe @user` - Challenge someone
`!move <1-9>` - Make a tic-tac-toe move
`!roll` - Roll a dice

**⚙️ UTILITIES**
`!ping` - Check latency
`!about` - About the bot
`!help` - Show commands

✨ Have fun. Be nice. Blame the bot.
"""
    await ctx.send(help_text)


# Start the bot
bot.run(DISCORD_TOKEN)
