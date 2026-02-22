import discord
from discord import app_commands
import asyncio
import os

GUILD_ID = 1404792684115267625

intents = discord.Intents.default()
intents.message_content = True

class SpamBot(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
        self.active_channels = []
        self.allowed_users = set()
        self.spam_task = None
        self.interval = 1.2

    async def setup_hook(self):
        guild = discord.Object(id=GUILD_ID)
        await self.tree.sync(guild=guild)

bot = SpamBot()

# KANAL EKLE
@bot.tree.command(name="kanalid", description="Virgülle kanal ID gir", guild=discord.Object(id=GUILD_ID))
async def kanalid(interaction: discord.Interaction, ids: str):
    if interaction.user.id not in bot.allowed_users:
        await interaction.response.send_message("Yetkin yok.", ephemeral=True)
        return

    try:
        bot.active_channels = [int(i.strip()) for i in ids.split(",")]
        await interaction.response.send_message("Kanallar ayarlandı.", ephemeral=True)
    except:
        await interaction.response.send_message("Format yanlış.", ephemeral=True)

# SPAM BAŞLAT
@bot.tree.command(name="spam", description="Spam başlat", guild=discord.Object(id=GUILD_ID))
async def spam(interaction: discord.Interaction, mesaj: str):
    if interaction.user.id not in bot.allowed_users:
        await interaction.response.send_message("Yetkin yok.", ephemeral=True)
        return

    if not bot.active_channels:
        await interaction.response.send_message("Önce kanal ekle.", ephemeral=True)
        return

    async def spam_loop():
        while True:
            for channel_id in bot.active_channels:
                channel = bot.get_channel(channel_id)
                if channel:
                    try:
                        await channel.send(mesaj)
                    except:
                        pass
            await asyncio.sleep(bot.interval)

    if bot.spam_task is None or bot.spam_task.done():
        bot.spam_task = asyncio.create_task(spam_loop())

    await interaction.response.send_message("Spam başladı.", ephemeral=True)

# DUR
@bot.tree.command(name="dur", description="Spam durdur", guild=discord.Object(id=GUILD_ID))
async def dur(interaction: discord.Interaction):
    if interaction.user.id not in bot.allowed_users:
        await interaction.response.send_message("Yetkin yok.", ephemeral=True)
        return

    if bot.spam_task:
        bot.spam_task.cancel()
        bot.spam_task = None

    await interaction.response.send_message("Spam durduruldu.", ephemeral=True)

# EKLE
@bot.tree.command(name="ekle", description="Kullanıcıya yetki ver", guild=discord.Object(id=GUILD_ID))
async def ekle(interaction: discord.Interaction, user: discord.User):
    bot.allowed_users.add(user.id)
    await interaction.response.send_message(f"{user} artık kullanabilir.", ephemeral=True)

# SİL
@bot.tree.command(name="sil", description="Yetki kaldır", guild=discord.Object(id=GUILD_ID))
async def sil(interaction: discord.Interaction, user: discord.User):
    bot.allowed_users.discard(user.id)
    await interaction.response.send_message(f"{user} artık kullanamaz.", ephemeral=True)

@bot.event
async def on_ready():
    print(f"{bot.user} aktif!")

TOKEN = os.getenv("TOKEN")

if not TOKEN:
    raise ValueError("TOKEN bulunamadı!")

bot.run(TOKEN)