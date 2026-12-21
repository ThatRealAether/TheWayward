from datetime import timedelta
import discord
from discord.ext import commands
from discord.utils import utcnow
import random

class Secret(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def secret(self, ctx):
        commands_list = (
            "**?ibrokearule**\n"
            "**?killaether**\n"
            "**?omegaflowey**\n"
            "**?imstrong**\n"
            "**?rannum**\n"
            "**?ike**"
        )
        await ctx.send(commands_list)

    @commands.command()
    async def ibrokearule(self, ctx):
        try:
            until = utcnow() + timedelta(seconds=60)
            await ctx.author.timeout(until)
            await ctx.send("Please do not break rules within MOTR")
        except discord.Forbidden:
            await ctx.send("You have not broken a rule.")
        except discord.HTTPException:
            await ctx.send("I don't think you *really* broke a rule, did you?")

    @commands.command()
    async def superman(self, ctx):
        try:
            until = utcnow() + timedelta(seconds=604800)
            await ctx.author.timeout(until)
            await ctx.send("why?")
        except discord.Forbidden:
            await ctx.send("no :(")
        except discord.HTTPException:
            await ctx.send("I don't think you *really* broke a rule, did you?")

    @commands.command()
    async def killaether(self, ctx):
        await ctx.send("i agree")

    @commands.command()
    async def ike(self, ctx):
        await ctx.send("https://klipy.com/gifs/fire-emblem-engage-smash-bros-1")

    @commands.command()
    async def omegaflowey(self, ctx):
        image_url = "https://i.imgur.com/xzIaiDz.png"
        await ctx.send(image_url)

    @commands.command()
    async def imstrong(self, ctx):
        gif_url = "https://tenor.com/view/goku-prowler-goku-goku-mad-goku-dbs-dbs-gif-11120329515669448575"
        await ctx.send(gif_url)

    @commands.command()
    async def hi(self, ctx):
        await ctx.send("hi")

    @commands.command()
    async def rannum(self, ctx):
        num = random.randint(1, 10**30)
        await ctx.send(f"{num}")

async def setup(bot):
    await bot.add_cog(Secret(bot))
