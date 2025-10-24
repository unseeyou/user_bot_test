from pickle import FALSE

import requests
import random
import discord
from discord.ext import commands
from discord import app_commands
from discord.ui import View


def get_comic(number):
    url = f"https://xkcd.com/{number}/info.0.json"
    req = requests.get(url)
    json = req.json()
    return json


def create_embed(t, i, u, d):
    embed = discord.Embed(title=t, colour=discord.Colour.yellow(), url=u)
    embed.set_image(url=i)
    embed.set_footer(text=d)
    embed.set_author(name='made by unseeyou - powered by xkcd.com', url='https://xkcd.com')
    return embed


class XKCDView(View):
    def __init__(self, inter: discord.Interaction) -> None:
        super().__init__()
        self.number = -1
        self.msg = None
        self.inter: discord.Interaction = inter

    def set_msg(self, msg: discord.Message) -> None:
        self.msg = msg

    @discord.ui.button(label="New XKCD", style=discord.ButtonStyle.primary, row=0)
    async def next_callback(self, inter: discord.Interaction, button: discord.ui.Button) -> None:
        await inter.response.defer(thinking=True, ephemeral=True)
        if self.number == -1:
            request = requests.get("https://xkcd.com/info.0.json")
            data = request.json()
            self.number = data["num"]
        n = random.randint(1, self.number)
        d = get_comic(n)
        em = create_embed(d["title"], d["img"], f"https://xkcd.com/{n}", d["alt"])
        msg = self.msg
        await msg.edit(embed=em, view=button.view)
        await inter.followup.send("\u200b")
        await inter.delete_original_response()


    @discord.ui.button(label="End Interaction", style=discord.ButtonStyle.secondary, row=0)
    async def end_callback(self, inter: discord.Interaction, button: discord.ui.Button):
        await inter.response.defer(thinking=True, ephemeral=True)
        for child in self.children:
            child.disabled = True
        msg = self.msg
        await msg.edit(view=button.view, embeds=msg.embeds)
        await inter.followup.send("\u200b")
        await inter.delete_original_response()
        self.stop()


class XKCD(commands.Cog):
    @app_commands.command(name="xkcd", description='gets a comic from xkcd')
    @app_commands.allowed_installs(users=True, guilds=False)
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    async def xkcd(self, interaction: discord.Interaction, number: str = None) -> None:
        await interaction.response.defer(thinking=True)

        if number is None:
            request = requests.get("https://xkcd.com/info.0.json")
            data = request.json()
            num = data["num"]
            number = random.randint(1, num)
        else:
            number = number

        data = get_comic(number)
        title = data["title"]
        img = data["img"]
        url = f"https://xkcd.com/{number}"
        desc = data["alt"]
        e = create_embed(title, img, url, desc)
        view = XKCDView(interaction)
        msg = await interaction.followup.send(embed=e, view=view)
        view.set_msg(msg)


async def setup(bot):
    await bot.add_cog(XKCD(bot))
