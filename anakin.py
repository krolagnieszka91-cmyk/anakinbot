import discord
from discord.ext import commands
from discord import app_commands
import json
import random
import time
import os


# ---------------- SETTINGS ----------------

TOKEN = "******"


bot = commands.Bot(
    command_prefix="/",
    intents=discord.Intents.all()
)


DATA_FILE = "economy.json"



# ---------------- DATABASE ----------------

def load_data():

    if not os.path.exists(DATA_FILE):
        return {}

    with open(DATA_FILE, "r") as file:
        return json.load(file)



def save_data(data):

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)



users = load_data()



def create_user(user_id):

    user_id = str(user_id)

    if user_id not in users:

        users[user_id] = {
            "coins": 0,
            "messages": 0,
            "last_collect": 0
        }

        save_data(users)



# ---------------- BOT READY ----------------

@bot.event
async def on_ready():

    await bot.tree.sync()

    print(f"Logged in as {bot.user}")



# ---------------- MESSAGE COINS ----------------

@bot.event
async def on_message(message):

    if message.author.bot:
        return


    user_id = str(message.author.id)

    create_user(user_id)


    users[user_id]["messages"] += 1



    # Every 100 messages = 2 coins

    if users[user_id]["messages"] >= 100:

        users[user_id]["coins"] += 2

        users[user_id]["messages"] = 0


        await message.channel.send(
            f"🎉 {message.author.mention} earned **2 🪙** for sending 100 messages!"
        )



    save_data(users)


    await bot.process_commands(message)



# ---------------- BALANCE ----------------

@bot.tree.command(
    name="balance",
    description="Check your or another user's coin balance"
)
@app_commands.describe(
    user="User whose balance you want to check"
)
async def balance(
    interaction: discord.Interaction,
    user: discord.Member = None
):

    target = user or interaction.user

    create_user(target.id)


    coins = users[str(target.id)]["coins"]


    await interaction.response.send_message(
        f"💰 {target.mention} has **{coins} 🪙**"
    )



# ---------------- COLLECT INCOME ----------------

@bot.tree.command(
    name="collect-income",
    description="Collect your daily income"
)
async def collect_income(interaction: discord.Interaction):

    create_user(interaction.user.id)


    user = users[str(interaction.user.id)]


    current_time = time.time()

    cooldown = 24 * 60 * 60



    if current_time - user["last_collect"] < cooldown:


        remaining = cooldown - (current_time - user["last_collect"])


        hours = int(remaining // 3600)

        minutes = int((remaining % 3600) // 60)



        await interaction.response.send_message(
            f"⏳ You need to wait **{hours}h {minutes}m** before collecting again."
        )

        return



    # Daily reward 5-10 coins

    reward = random.randint(5, 10)


    user["coins"] += reward

    user["last_collect"] = current_time


    save_data(users)



    await interaction.response.send_message(
        f"🎁 You received **{reward} 🪙**!"
    )



# ---------------- LEADERBOARD ----------------

@bot.tree.command(
    name="leaderboard",
    description="Show the richest players"
)
async def leaderboard(interaction: discord.Interaction):


    if len(users) == 0:

        await interaction.response.send_message(
            "No players found."
        )

        return



    ranking = sorted(
        users.items(),
        key=lambda x: x[1]["coins"],
        reverse=True
    )



    embed = discord.Embed(
        title="🏆 Coin Leaderboard",
        color=discord.Color.gold()
    )



    position = 1



    for user_id, data in ranking[:10]:

        user = await bot.fetch_user(int(user_id))


        embed.add_field(
            name=f"#{position} {user.name}",
            value=f"🪙 {data['coins']} coins",
            inline=False
        )


        position += 1



    await interaction.response.send_message(
        embed=embed
    )



# ---------------- RUN BOT ----------------

bot.run(TOKEN)