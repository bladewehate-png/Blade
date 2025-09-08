import discord
from discord.ext import commands
import json
import os

# --- CONFIG ---
TOKEN = "MTQxNDQzNDc1OTk3ODc3ODY2NQ.G2U_XF.954rdBcmrLcSKEnCzuyXErDGQaOKdcOl_NpFk8"
PREFIX = "!"
DATA_FILE = "vouches.json"

# --- BOT SETUP ---
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=PREFIX, intents=intents)

# --- DATA HANDLING ---
def load_data():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump({}, f)
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

vouches = load_data()

# --- VOUCH MODAL ---
class VouchModal(discord.ui.Modal, title="Leave a Vouch"):
    reason = discord.ui.TextInput(label="Why are you vouching?", style=discord.TextStyle.paragraph)

    def __init__(self, target: discord.Member):
        super().__init__()
        self.target = target

    async def on_submit(self, interaction: discord.Interaction):
        user_id = str(self.target.id)
        if user_id not in vouches:
            vouches[user_id] = {"count": 0, "reasons": []}

        vouches[user_id]["count"] += 1
        vouches[user_id]["reasons"].append(f"{interaction.user} vouched: {self.reason.value}")
        save_data(vouches)

        # Public announcement
        channel = interaction.channel
        await channel.send(
            f"✅ {interaction.user.mention} vouched for {self.target.mention}!
"
            f"???? Reason: *{self.reason.value}*
"
            f"???? {self.target.mention} now has **{vouches[user_id]['count']}** vouches!"
        )

        await interaction.response.send_message("Your vouch was recorded!", ephemeral=True)

# --- BUTTON VIEW ---
class VouchButton(discord.ui.View):
    def __init__(self, target: discord.Member):
        super().__init__(timeout=None)
        self.target = target

    @discord.ui.button(label="Vouch", style=discord.ButtonStyle.green)
    async def vouch_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(VouchModal(self.target))

# --- COMMANDS ---
@bot.command()
async def vouchpanel(ctx, member: discord.Member):
    """Create a vouch panel for a user"""
    embed = discord.Embed(
        title="???? Vouch System",
        description=f"Click the button below to vouch for {member.mention}.",
        color=discord.Color.green()
    )
    await ctx.send(embed=embed, view=VouchButton(member))

@bot.command()
async def vouches_of(ctx, member: discord.Member = None):
    """Check someone's vouches"""
    member = member or ctx.author
    data = vouches.get(str(member.id), {"count": 0})
    await ctx.send(f"???? {member.mention} has **{data['count']}** vouches.")

# --- RUN ---
bot.run(TOKEN)
