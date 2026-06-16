import discord
from discord.ext import commands

TOKEN = "MTUxNjMyMzkzOTQ5OTExNDU4OQ.GBXMhy.rI4DQAe9fZpJ4pDxLA0CDdei-Ei5BkqLAKpvlc"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

active_events = {}


class ContentView(discord.ui.View):
    def __init__(self, event_id):
        super().__init__(timeout=None)
        self.event_id = event_id

    @discord.ui.button(
        label="Записаться",
        style=discord.ButtonStyle.green,
        emoji="✅"
    )
    async def join(self, interaction: discord.Interaction, button: discord.ui.Button):
        event = active_events[self.event_id]

        if interaction.user.id not in event["participants"]:
            event["participants"].append(interaction.user.id)

        await update_message(interaction, self.event_id)

    @discord.ui.button(
        label="Выйти",
        style=discord.ButtonStyle.red,
        emoji="❌"
    )
    async def leave(self, interaction: discord.Interaction, button: discord.ui.Button):
        event = active_events[self.event_id]

        if interaction.user.id in event["participants"]:
            event["participants"].remove(interaction.user.id)

        await update_message(interaction, self.event_id)


async def update_message(interaction, event_id):
    event = active_events[event_id]

    text = f"📋 **{event['title']}**\n\n"

    if len(event["participants"]) == 0:
        text += "Пока никто не записался."
    else:
        for i, user_id in enumerate(event["participants"], start=1):
            member = interaction.guild.get_member(user_id)

            if member:
                text += f"{i}. {member.mention}\n"

    await interaction.response.edit_message(
        content=text,
        view=ContentView(event_id)
    )


@bot.command()
@commands.has_permissions(administrator=True)
async def content(ctx, *, title):

    event_id = str(ctx.message.id)

    active_events[event_id] = {
        "title": title,
        "participants": []
    }

    msg = await ctx.send(
        f"@everyone\n\n📋 **{title}**\n\nПока никто не записался.",
        view=ContentView(event_id)
    )

    active_events[event_id]["message_id"] = msg.id


@bot.command()
@commands.has_permissions(administrator=True)
async def add(ctx, member: discord.Member):

    for event_id, event in active_events.items():
        if member.id not in event["participants"]:
            event["participants"].append(member.id)

            channel = ctx.channel
            message = await channel.fetch_message(event["message_id"])

            text = f"📋 **{event['title']}**\n\n"

            for i, user_id in enumerate(event["participants"], start=1):
                m = ctx.guild.get_member(user_id)
                text += f"{i}. {m.mention}\n"

            await message.edit(
                content=text,
                view=ContentView(event_id)
            )

            await ctx.send(f"{member.mention} добавлен.")
            return


@bot.command()
@commands.has_permissions(administrator=True)
async def close(ctx):

    for event_id, event in active_events.items():

        message = await ctx.channel.fetch_message(event["message_id"])

        await message.edit(
            content=f"🔒 Набор закрыт\n\n{message.content}",
            view=None
        )

    await ctx.send("Сбор закрыт.")


bot.run(TOKEN)
