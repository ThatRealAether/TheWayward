import discord
from discord import ui
from flask import Flask
from threading import Thread
from discord.ext import commands
from dotenv import load_dotenv
load_dotenv()
import os
import logging
import asyncio
import json
import asyncpg
import re
from datetime import datetime
import random
from collections import Counter
from milestones import MILESTONES

app = Flask('')

@app.route('/')
def home():
    return "I'm alive!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

GAME_DATA = {
    "Horror": {
        "pizzeria survival": "## __Pizzeria Survival__\n"
                "Pizzeria Survival revolves around you surviving against a plethora of different monsters roaming around a pizzeria. Different monsters do different things so make sure to pay attention when they are explained. This is THE gamemode that started it all 3 years ago.",
        "hide and seek": "## __Hide and Seek__\n"
                "You and your peers will be trapped within a facility, a monster will roam the area, similar to pizzeria survival, the catch is that if you are found, you are dead with no chase. This gamemode prioritizes hiding rather than running.",
        "ghost hunting": "## __Ghost Hunting__\n"
                "You are trapped in a facility with your peers, it does not matter if they die, all that matters is that *you* survive. Your goal is to capture as much paranormal activity as possible on your body \"camera\". This can range from a tray floating, random sounds, or the ghost itself, though it is recommended that you avoid seeing the ghost, those that do usually never live to tell the tale.",
        "liminality": "## __Liminality__\n"
                "You and everyone else present is thrown into a liminal space with a monster lurking around the premises, try to stay quiet and low to the ground, other instructions are given by the bot that roams those halls.",
        "night forest": "## __Night Forest__\n"
                "You and a bunch of your peers decided to go wandering into a remote forest. There is an eldritch monster waiting for you in those woods. Stay alive as long as you can and pray it doesn't find you.",
        "invaders": "## __Invaders__\n"
                "You are brought to a very small room with a closet and two doors in front of you, including a bed behind you. A monster will constantly try to get in through all four areas, use your flashlight or the doors to scare it away. More is explained during the game.",
    },
    "Free For All": {
        "troll on the bridge": "## __Troll on the Bridge__\n"
                "You and your peers are at the start of a bridge trying to cross it to get into a facility. But, something named *Helper Bot* is blocking your path, one by one you must go up and convince him to pass, succeed, and you make it through, fail, and you are killed. **DO NOT USE WINS AS AN ARGUEMENT TO GET INSIDE, THINK OF IT AS GETTING INTO CHARACTER**.",
        "property listing": "## __Property Listing__\n"
                "The opposite of guessing game, you will be given a prompt and then you and your peers must come up with descriptors for said prompt. The more niche it is, the more points you get. But if you have to *really* stretch it to make it work, you get less points. capping out at 20. The person with the least points at the end of each round dies.",
        "monkeys paw": "## __Monkey's Paw__\n"
                "Everyone must think of a cause for a wish that someone at random will think of, the wish must be somewhat vague, so that everyone can come up with something creative to not die. The least creative and interesting cause will die.\n",
        "city rushdown": "## __City Rushdown__\n"
                "The game takes place in a huge and booming city, except you are stuck on a platform. Your goal is to not die from electrocution, if the purple electricity happens to get passed to you, pass it to others by colliding with their bounding box.",
        "hook chasers": "## __Hook Chasers__\n"
                "Hook Chasers is all about aerial tag, everyone except one random person every round. The tagger's goal is to tag everyone, the runner's goal is to run away, the time for each round ranges from 8-15 minutes depending on player count. The tagger gets points for tagging people, runners get points for time alive, the person with the least amount of points every round dies.",
        "karts": "## __Karts__\n"
                "You and your peers are placed onto a racetrack, your goal is to not be in one of the last 2 positions when you finish, if you are, you get eliminated from the event. Each track has its own obstacles that you need to avoid ranging from icy floors, to giant pinballs in the sky.",
        "art gallery": "## __Art Gallery__\n"
                "You and everyone else present must draw whatever you want! (following rules ofc). There are no stakes when this game is being played, as it is usually the entire event itself. Your art will be presented to the host and it will be ranked as the following (placement/total). Multiple factors are taken into account, like presentation, story, and visuals. Have fun and relax!",
        "cupcake chase": "## __Cupcake Chase__\n"
                "Your goal is to chase down a cupcake that taunts you while you do so, the person that catches it gains points, this is repeated multiple times. The one with the lowest amount of points dies.",
        "blackout": "## __Blackout__\n"
                "You and everyone else are put in one avatar. One person will be randomly selected to kill someone, either with everyone knowing, or not. At random a \"whiteout\" or \"blackout\" round will be chosen, whiteout is where the shooting is public, blackout is the opposite."
    },
    "Team Based": {
        # "locate the spy": "## __Locate the Spy__\n"
        #        "You and your peers are thrown into an abandoned facility with a catch, some of you are spies, or worse. Use the role you are assigned to either survive on your own, help everyone, or sabotage those around you. But make sure to leave in time before the core reactor explodes. If a spy is let on at the end, everyone loses and the spies win. Though, there may be others with different plans in mind.",
        "team attack": "## __Team Attack__\n"
               "Team Attack is an altered version of locate the spy but instead of there being spies you have to locate, you are split into teams. There are many exclusive roles to this mode, your goal is to beat the other team by taking all of them out, coordinate with your team and team leader to best use your abilities and plan on how to take out the other team.",
        "competitive cooking": "## __Competitive Cooking__\n"
                "Your goal is to work with the team you have been assigned to out-cook the other team! The opposing team gets eliminated, doesn't matter about the team size, ranging from 2 all the way to 8, just come out on top.",
        "co-operative cooking": "## __Co-operative Cooking__\n"
                "Your goal is to survive as many rounds as possible; you will work with your fellow chefs to make it through said rounds. But it won't be so easy, there are monsters outside trying to stop your progress. They range from customers to the health inspector. Try to keep the floors clean and have good teamwork, you may be docked points for doing otherwise. You have 2 lives before its over.",
        "acting": "## __Acting__\n"
                "You will be grouped into teams with other people, the teams range from sizes of 2 - 4. Your goal is to follow the prompt but to ALSO be entertaining! If you fail either the host will decide, or the audience will vote for you to move onto the next round or not.",
        "guessing game": "## __Guessing Game__\n"
                "The host will think of a prompt, your goal is to guess what it is in 10-15 questions. The questions *have* to be yes or no questions, the host will not respond otherwise, and if you repeatedly mess up you die. Once the questions are used up, the host will call on someone random, they can discuss what they think with their peers but if you get it wrong, you die.",
    },
    "Prebuilts": {
        "spy check": "## __Spy Check__\n"
                "A group of 6 at a time is brought up to a stand where everyone has to answer questions, the spy does not get to know the question. After a certain amount of rounds if the spy is not found then the spy wins. If the spy is found, the spy dies, if the spy is not found, they get to sit out, and a random innocent dies.",
        "xcross": "## __Xcross__\n"
                "You and everyone else present will take part in a gamemode where you fling discs at each other to try and eliminate them, the more people you get, the more points you have.",
        "watchguard": "## __Watchguard__\n"
                "One person is selected as a seeker, everyone else becomes pawns trying to collect coins. As the rounds progress, the players with the least amount of coins will die. A monster will roam near the center pointing out other players that get near it. One person is selected to be the shooter, their goal is to just constantly shoot the pawns to make them lose all of their coins."
    }
}

EVENT_ALIASES = {
    "Pizzeria Survival": ["Pizzeria Survival Hard", "Pizzeria Survival Normal", "Pizzeria Survival Easy", "Twisted Pizzeria"],
    "Locate the Spy": ["Locate the Spy", "LtS Doubles", "LtS Legacy"],
    "Battle Royal": ["Battle Royal", "Mini-Royal", "Co-operative Royal", "Prize Battle Royal $10"] 
}

async def db_fetchrow(pool, query, *args):
    for attempt in range(2):
        try:
            async with pool.acquire() as conn:
                return await conn.fetchrow(query, *args)
        except (asyncpg.ConnectionDoesNotExistError, asyncpg.InterfaceError):
            if attempt == 1:
                raise

async def db_fetch(pool, query, *args):
    for attempt in range(2):
        try:
            async with pool.acquire() as conn:
                return await conn.fetch(query, *args)
        except (asyncpg.ConnectionDoesNotExistError, asyncpg.InterfaceError):
            if attempt == 1:
                raise

async def db_execute(pool, query, *args):
    for attempt in range(2):
        try:
            async with pool.acquire() as conn:
                return await conn.execute(query, *args)
        except (asyncpg.ConnectionDoesNotExistError, asyncpg.InterfaceError):
            if attempt == 1:
                raise

class GameModal(discord.ui.Modal, title="Look up a Game"):
    game_name = discord.ui.TextInput(
        label="Enter a game name",
        placeholder="e.g. Hide and Seek",
        style=discord.TextStyle.short
    )

    async def on_submit(self, interaction: discord.Interaction):
        name = self.game_name.value.lower()
        found = None
        for category, games in GAME_DATA.items():
            if name in games:
                found = (category, games[name])
                break

        if found:
            category, desc = found
            embed = discord.Embed(
                title=f"Mist of the Rapture Game Index: {name.title()}",
                description=desc,
                color=discord.Color(0x55C7F2)
            )
            embed.set_footer(text=f"Category: {category}")
            await interaction.response.send_message(embed=embed, ephemeral=True)
        else:
            await interaction.response.send_message(
                f"❌ Could not find a game called **{self.game_name.value}**.",
                ephemeral=True
            )

def parse_event_date(event_str):
    match = re.search(r"\(Date:\s*(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\)", event_str)
    if match:
        month = int(match.group(1))
        day = int(match.group(2))
        year = int(match.group(3)) if match.group(3) else datetime.now().year
        return datetime(year, month, day)
    else:
        return datetime.min

def normalize_event(raw_event: str) -> str:
    """Normalize event name, merge aliases, and strip date info."""
    event = raw_event.split("(Date:")[0].split("(")[0].strip()
    for main_event, variants in EVENT_ALIASES.items():
        if event in variants:
            return main_event
    return event

class EventCog(commands.Cog):
    def __init__(self, bot, pool):
        self.bot = bot
        self.pool = pool

    class ListView(ui.View):
        def __init__(self, ctx):
            super().__init__(timeout=180)
            self.ctx = ctx
            self.page = 0
            self.pages = [
                ("Bot Commands", (
                    "# __Bot Commands__\n"
                    "- **?leaderboard** - Displays the stats of all users\n"
                    "- **?profile [@user]** - Displays the stats of a specific user\n"
                    "- **?index** — Show list of game modes (reply with name to see description)\n"
                    "- **?search [game name]** — Show winners of a specific game mode\n"
                    "- **?variety [@user]** - Displays the amount of event wins they have, and their most commonly won events\n"
                    "- **?allevents [@user]** - Lists every event registered under a user\n"
                    "- **?milestones [@user]** - Lists all of the milestones, and the ones that user has achieved, can be used without pinging someone to see your own\n"
                    "- **?milestoneinfo [milestone id]** - View the info of a milestone\n"
                    "- **?geninfo** - lists the group and host links for hosting plus some legacy content."
                )),
                ("Dev Commands", (
                    "**REQUIRES FERRYMAN PERMISSIONS TO USE**\n"
                    "- **?eventreg** - Log an event\n"
                    "  - `Example: ?eventreg @User Cooking false 7/25`\n"
                    "  - `BR Example: ?eventreg @User Cooking true 1st 8/17`\n"
                    "- **?bulkreg** - Same format as ?eventreg minus br logic\n"
                    "  - `Example: ?eventreg @User1 @User2.. Cooking 7/25`\n"
                    "- **?editreg** - Edit an entry for an event of a given user\n"
                    "  - `Example: ?editreg @User Cooking 5/6 => Cooking 5/6/2024`\n"
                    "- **?removereg** - Remove a specific entry rather than the most recent\n"
                    "  - `Example: ?regremove \"Cooking\" \"8/20/2025\" @User`\n"
                    "- **?clearall [@user]** - Clear all stats for a user\n"
                    "- **?clearrec [@user]** - Clear most recent stat for a user\n"
                    "- **?clone [@user1] [@user2]** - Clone event registries from one user to another\n"
                    "- **?recalc [@user]** - Recalculates the amount of wins a given user has\n"
                    "- **?checkplacements [@user]** - Displays the raw data array for BR placments for a given user. Used for debugging purposes"
                )),
                ("Secret Commands", (
                    "# __Secret Commands__\n"
                    "**?ibrokearule**\n"
                    "**?killaether**\n"
                    "**?omegaflowey**\n"
                    "**?imstrong**\n"
                    "**?rannum**\n"
                    "**?superman** - you will die. do not use this.\n"
                ))
            ]
            self.update_buttons()

        def update_buttons(self):
            pass

        async def get_embed(self):
            title, text = self.pages[self.page]
            embed = discord.Embed(
                title=f"{title} (Page {self.page + 1}/{len(self.pages)})",
                description=text,
                color=discord.Color(0x55C7F2)
            )
            return embed

        @ui.button(label="Previous", style=discord.ButtonStyle.blurple)
        async def prev_button(self, interaction: discord.Interaction, button: ui.Button):
            if interaction.user != self.ctx.author:
                    return await interaction.response.send_message("This isn’t your session!", ephemeral=True)
            self.page = (self.page - 1) % len(self.pages)
            embed = await self.get_embed()
            await interaction.response.edit_message(embed=embed, view=self)

        @ui.button(label="Next", style=discord.ButtonStyle.blurple)
        async def next_button(self, interaction: discord.Interaction, button: ui.Button):
            if interaction.user != self.ctx.author:
                    return await interaction.response.send_message("This isn’t your session!", ephemeral=True)
            self.page = (self.page + 1) % len(self.pages)
            embed = await self.get_embed()
            await interaction.response.edit_message(embed=embed, view=self)

    async def save_user_stats(self, uid, wins, br_placements, events, marathon_wins):
        await db_execute(
            self.pool,
            """
            INSERT INTO stats (user_id, wins, br_placements, events, marathon_wins)
            VALUES ($1, $2, $3, $4, $5)
            ON CONFLICT (user_id) DO UPDATE
            SET wins = EXCLUDED.wins,
                br_placements = EXCLUDED.br_placements,
                events = EXCLUDED.events,
                marathon_wins = EXCLUDED.marathon_wins
            """,
            uid, wins, br_placements, events, marathon_wins
        )

    async def get_stats(self):
        rows = await db_fetch(
            self.pool,
            "SELECT * FROM stats"
        )
        data = {}
        for row in rows:
            row_dict = dict(row)
            data[row_dict['user_id']] = {
                "wins": row_dict.get('wins') or 0,
                "br_placements": row_dict.get('br_placements') or [],
                "events": row_dict.get('events') or [],
                "marathon_wins": row_dict.get('marathon_wins') or 0,
                "attended_count": row_dict.get('attended_count') or 0,
            }
        return data

    async def get_user_stats(self, user_id):
        row = await db_fetchrow(
            self.pool,
            "SELECT * FROM stats WHERE user_id=$1",
            user_id
        )
        if row:
            row_dict = dict(row)
            br_placements = row_dict.get('br_placements') or []
            events = row_dict.get('events') or []
            unlocked_milestones = row_dict.get('unlocked_milestones') or []
            marathon_wins = row_dict.get('marathon_wins') or 0
            attended_count = row_dict.get('attended_count')

            br_wins = sum(1 for placement in br_placements if placement == "1st")
            total_wins = len(events) + br_wins

            return {
                "wins": total_wins,
                "br_placements": br_placements,
                "events": events,
                "marathon_wins": marathon_wins,
                "unlocked_milestones": unlocked_milestones,
                "attended_count": attended_count,
            }
        else:
            return {
                "wins": 0,
                "br_placements": [],
                "events": [],
                "marathon_wins": 0,
                "unlocked_milestones": [],
                "attended_count": None,
            }

    @commands.command()
    async def list(self, ctx):
        view = self.ListView(ctx)
        embed = await view.get_embed()
        await ctx.send(embed=embed, view=view)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def sync(self, ctx):
        existing = await self.bot.tree.fetch_commands()
        existing_names = {cmd.name for cmd in existing}
        local_commands = self.bot.tree.get_commands()
        new_commands = [cmd.name for cmd in local_commands if cmd.name not in existing_names]

        if not new_commands:
            return await ctx.send("All slash commands are already synced—nothing new to add!")

        await self.bot.tree.sync()
        await ctx.send(f"Added **{len(new_commands)}** new slash command(s): {', '.join(f'`/{name}`' for name in new_commands)}")

    @commands.hybrid_command(description="View all of the important info for the vrchat events! Also includes some legacy info.")
    async def geninfo(self, ctx):
        credit_text = (
            "# __General Info__\n"
            "[Host Profile](https://vrchat.com/home/user/usr_f70dd843-7c41-4cd8-b9b7-1d19bb49cab1)\n"
            "-# This is the vrchat link for the host, friend them to join events.\n\n"
            "[Mist of the Rapture](https://vrchat.com/home/group/grp_f1381926-3f5e-4578-81c9-609b074c3f1e)\n"
            "-# This is the VRChat group for Mist of the Rapture, join the group so you are able to join the events.\n\n"
            "# __Legacy Info__\n"
            "[Full Establishment Survival Credits](https://docs.google.com/document/d/1KOF-V0HDE6PwnxB5CD_4hyK4OCy4nDYxvINBdF2GX1g/edit?usp=sharing)\n"
            "-# This is a google document listing all of the credits for Establishment Survival ranging from worlds, to music, to helpers\n\n"
            "[Establishment Survival Clip Montage](https://youtu.be/1DBn-YMvkvw)\n"
            "-# This is a youtube video containing all of ES' best moments\n\n"
        )
        await ctx.send(credit_text, suppress_embeds=True)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def eventreg(self, ctx, player: discord.Member, event_name: str, is_battle_royal: str, placement_or_date: str = None, date: str = None):
        is_br = is_battle_royal.lower() in ("true", "yes", "1", "y")
        uid = str(player.id)
        stats = await self.get_user_stats(uid)
        wins = stats["wins"]
        br_placements = stats["br_placements"]
        events = stats["events"]
        marathon_wins = stats["marathon_wins"]

        if is_br:
            if placement_or_date is None or date is None:
                await ctx.send("You must specify placement and date for a battle royal event. Example:\n!eventreg @player event_name true 1st 7/25")
                return
            placement = placement_or_date
            br_placements.append(placement)
            events.append(f"{event_name} (Date: {date})")
            if placement.lower() == "1st":
                wins += 1
            await ctx.send(f"Recorded battle royal event **{event_name}** for {player.display_name} with placement {placement} on {date}.")
        else:
            date = placement_or_date
            if date is None:
                await ctx.send("You must specify the date for a non-battle royal event. Example:\n!eventreg @player event_name false 7/25")
                return
            events.append(f"{event_name} (Date: {date})")
            wins += 1
            await ctx.send(f"Recorded non-battle royal event **{event_name}** for {player.display_name} on {date}.")

        await self.save_user_stats(uid, wins, br_placements, events, marathon_wins)
        

    def build_profile_embed(self, member: discord.Member, data: dict, is_test: bool = False) -> discord.Embed:
        wins = data.get("wins", 0)
        marathon_wins = data.get("marathon_wins", 0)
        events = data.get("events") or []
        br_placements = data.get("br_placements") or []
        unlocked = [k for k in (data.get("unlocked_milestones") or []) if k in MILESTONES]
        attended_count = data.get("attended_count")

        ordered_milestones = sorted(MILESTONES.items(), key=lambda item: item[1]["id"])
        highest_unlocked = next(
            (info for key, info in ordered_milestones if key in unlocked),
            None
        )
        embed_color = discord.Color(highest_unlocked["color"]) if highest_unlocked else discord.Color(0x55C7F2)

        embed = discord.Embed(
            title=f"{member.display_name}'s Profile",
            color=embed_color
        )
        embed.set_thumbnail(url=member.display_avatar.url)

        wins_text = f"**{wins}**"
        if marathon_wins > 0:
            wins_text += f" *(Marathon Wins: {marathon_wins})*"
        embed.add_field(name="Wins", value=wins_text, inline=False)

        def is_br_event(text: str) -> bool:
            t = text.lower()
            return ("royal" in t) or ("race royal" in t)

        won_events = []
        br_idx = 0
        for e in events:
            if is_br_event(e):
                placement = br_placements[br_idx] if br_idx < len(br_placements) else ""
                br_idx += 1
                if isinstance(placement, str) and placement.strip().lower() == "1st":
                    won_events.append(e)
            else:
                won_events.append(e)

        recent_raw = won_events[-3:][::-1]
        if recent_raw:
            cleaned_recent = [e.split("(Date:")[0].split("(")[0].strip() for e in recent_raw]
            recent_counts = Counter(cleaned_recent)
            formatted_recent = [
                f"{name} ({count})" if count > 1 else name
                for name, count in recent_counts.items()
            ]
            recent_text = f"-# {', '.join(formatted_recent)}"
        else:
            recent_text = "-# None"
        embed.add_field(name="3 Most Recent Wins", value=recent_text, inline=False)

        if br_placements:
            placement_counts = Counter(br_placements)
            def placement_sort_key(p):
                m = re.search(r"\d+", p)
                return int(m.group()) if m else 999

            sorted_placements = sorted(placement_counts.items(), key=lambda x: placement_sort_key(x[0]))
            formatted_placements = [
                f"{p} ({c})" if c > 1 else p
                for p, c in sorted_placements
            ]
            br_text = f"**{len(br_placements)} Total** — {', '.join(formatted_placements)}"
        else:
            br_text = "None"
        embed.add_field(name="BR Placements", value=br_text, inline=False)

        if attended_count is not None and attended_count > 0:
            winrate = min(100.0, (wins / attended_count) * 100)
            attendance_text = f"**{attended_count}** *({winrate:.1f}% Winrate)*"
        elif attended_count == 0:
            attendance_text = "**0**"
        else:
            attendance_text = "*Tracking Soon*"
        embed.add_field(name="Total Attendance", value=attendance_text, inline=False)

        total_milestones = len(MILESTONES)
        unlocked_count = len(unlocked)
        highest_str = (
            f"{highest_unlocked['name']} (#{highest_unlocked['id']})"
            if highest_unlocked else "None"
        )
        milestones_text = (
            f"**{unlocked_count}/{total_milestones}**\n"
            f"**Highest Milestone:** {highest_str}"
        )
        embed.add_field(name="Milestones Unlocked", value=milestones_text, inline=False)

        if won_events:
            normalized_counts = Counter(normalize_event(e) for e in won_events)
            best_game, best_count = normalized_counts.most_common(1)[0]
            win_label = "win" if best_count == 1 else "wins"
            best_game_text = f"**{best_game}** ({best_count} {win_label})"
        else:
            best_game_text = "None"
        embed.add_field(name="Best Game", value=best_game_text, inline=False)

        if is_test:
            embed.set_footer(text="⚠️ Simulated Test Profile")

        return embed

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def attend(self, ctx, *players: discord.Member):
        """Add +1 to attended_count for one or more users."""
        if not players:
            return await ctx.send("No Players Found. Usage: `?attend @user1 @user2 ...`")

        unique_players = list(dict.fromkeys(players))

        for player in unique_players:
            uid = str(player.id)
            await db_execute(
                self.pool,
                """
                INSERT INTO stats (user_id, attended_count)
                VALUES ($1, 1)
                ON CONFLICT (user_id) DO UPDATE
                SET attended_count = COALESCE(stats.attended_count, 0) + 1
                """,
                uid
            )

        mentions = ", ".join(p.mention for p in unique_players)
        await ctx.send(f"Added **+1** attendance to: {mentions}")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def setattended(self, ctx, player: discord.Member, count: int):
        """Overwrite a user's attended_count."""
        if count < 0:
            return await ctx.send("Attendance count cannot be negative.")

        uid = str(player.id)
        await db_execute(
            self.pool,
            """
            INSERT INTO stats (user_id, attended_count)
            VALUES ($1, $2)
            ON CONFLICT (user_id) DO UPDATE
            SET attended_count = EXCLUDED.attended_count
            """,
            uid, count
        )
        await ctx.send(f"Set {player.display_name}'s total attendance to **{count}**.")

    @commands.hybrid_command(name="leaderboard", aliases=["lb", "stats"], description="See the stat leaderboard to see who is on top")
    async def leaderboard(self, ctx):
        stats = await self.get_stats()
        if not stats:
            return await ctx.send("No stats found yet.")

        class LeaderboardView(ui.View):
            def __init__(self, ctx, raw_stats):
                super().__init__(timeout=180)
                self.ctx = ctx
                self.raw_stats = raw_stats
                self.category = "wins"
                self.page = 1
                self.per_page = 8
                self.sorted_users = []
                self.max_page = 1
                self.resort()

            def resort(self):
                items = list(self.raw_stats.items())
                if self.category == "wins":
                    items = [x for x in items if x[1]["wins"] > 0]
                    items.sort(key=lambda x: (-x[1]["wins"], -len(x[1]["br_placements"])))
                elif self.category == "marathon":
                    items = [x for x in items if x[1]["marathon_wins"] > 0]
                    items.sort(key=lambda x: (-x[1]["marathon_wins"], -x[1]["wins"]))
                elif self.category == "attendance":
                    items = [x for x in items if x[1]["attended_count"] > 0]
                    items.sort(key=lambda x: (-x[1]["attended_count"], -x[1]["wins"]))
                elif self.category == "winrate":
                    items = [x for x in items if x[1]["attended_count"] >= 3]
                    items.sort(key=lambda x: (-(x[1]["wins"] / x[1]["attended_count"]), -x[1]["wins"]))

                self.sorted_users = items
                self.max_page = max(1, (len(self.sorted_users) - 1) // self.per_page + 1)
                self.page = 1
                self.update_buttons()

            def update_buttons(self):
                self.prev_button.disabled = (self.page <= 1)
                self.next_button.disabled = (self.page >= self.max_page)

            async def build_embed(self):
                titles = {
                    "wins": ("🏆 Wins Leaderboard", "Ranked by total event victories"),
                    "winrate": ("📈 Winrate Leaderboard", "Ranked by win percentage (min. 3 attended)"),
                    "attendance": ("🎟️ Attendance Leaderboard", "Ranked by total events attended"),
                }
                title, subtitle = titles[self.category]

                embed = discord.Embed(
                    title=title,
                    description=f"-# {subtitle}\n\n",
                    color=discord.Color(0x55C7F2)
                )

                if not self.sorted_users:
                    embed.description += "*No qualifying players in this category yet.*"
                    embed.set_footer(text="Page 1/1")
                    return embed

                start = (self.page - 1) * self.per_page
                end = start + self.per_page
                page_users = self.sorted_users[start:end]

                podium_headers = {
                    1: "👑 **1ST PLACE**",
                    2: "🥈 **2ND PLACE**",
                    3: "🥉 **3RD PLACE**",
                }
                podium_lines = []
                regular_lines = []

                for idx, (uid, data) in enumerate(page_users, start=start + 1):
                    member = self.ctx.guild.get_member(int(uid))
                    if not member:
                        try:
                            member = await self.ctx.guild.fetch_member(int(uid))
                        except:
                            member = None
                    mention = member.mention if member else f"<@{uid}>"

                    if self.category == "wins":
                        m_wins = data["marathon_wins"]
                        extra = f" *({m_wins} Marathon)*" if m_wins > 0 else ""
                        stat_str = f"**{data['wins']}** wins{extra}"
                    elif self.category == "winrate":
                        wr = min(100.0, (data["wins"] / data["attended_count"]) * 100)
                        stat_str = f"**{wr:.1f}%** ({data['wins']}/{data['attended_count']})"
                    elif self.category == "marathon":
                        stat_str = f"**{data['marathon_wins']}** marathon wins"
                    elif self.category == "attendance":
                        stat_str = f"**{data['attended_count']}** attended"

                    if idx in podium_headers:
                        podium_lines.append(f"{podium_headers[idx]} — {mention}\n┗ {stat_str}")
                    else:
                        regular_lines.append(f"`{idx}.` {mention} — {stat_str}")

                if podium_lines:
                    embed.description += "\n\n".join(podium_lines)
                    if regular_lines:
                        embed.description += "\n────────────────────────\n"

                if regular_lines:
                    embed.description += "\n\n".join(regular_lines)

                author_id = str(self.ctx.author.id)
                author_rank = next(
                    (i for i, (uid, _) in enumerate(self.sorted_users, start=1) if uid == author_id),
                    None
                )
                footer_parts = []
                if author_rank:
                    footer_parts.append(f"Your Rank: #{author_rank}")
                footer_parts.append(f"Page {self.page}/{self.max_page}")
                embed.set_footer(text=" • ".join(footer_parts))

                return embed

            @ui.select(
                placeholder="Switch Leaderboard Category...",
                options=[
                    discord.SelectOption(label="Total Wins", value="wins", emoji="🏆", default=True),
                    discord.SelectOption(label="Winrate", value="winrate", emoji="📈"),
                    discord.SelectOption(label="Total Attendance", value="attendance", emoji="🎟️"),
                ]
            )
            async def category_select(self, interaction: discord.Interaction, select: ui.Select):
                if interaction.user != self.ctx.author:
                    return await interaction.response.send_message("This isn’t your session!", ephemeral=True)
                self.category = select.values[0]
                for opt in select.options:
                    opt.default = (opt.value == self.category)
                self.resort()
                embed = await self.build_embed()
                await interaction.response.edit_message(embed=embed, view=self)

            @ui.button(label="Previous", style=discord.ButtonStyle.secondary)
            async def prev_button(self, interaction: discord.Interaction, button: ui.Button):
                if interaction.user != self.ctx.author:
                    return await interaction.response.send_message("This isn’t your session!", ephemeral=True)
                if self.page > 1:
                    self.page -= 1
                    self.update_buttons()
                    embed = await self.build_embed()
                    await interaction.response.edit_message(embed=embed, view=self)

            @ui.button(label="Next", style=discord.ButtonStyle.secondary)
            async def next_button(self, interaction: discord.Interaction, button: ui.Button):
                if interaction.user != self.ctx.author:
                    return await interaction.response.send_message("This isn’t your session!", ephemeral=True)
                if self.page < self.max_page:
                    self.page += 1
                    self.update_buttons()
                    embed = await self.build_embed()
                    await interaction.response.edit_message(embed=embed, view=self)

        view = LeaderboardView(ctx, stats)
        embed = await view.build_embed()
        await ctx.send(embed=embed, view=view)

    @commands.hybrid_command(description="View a player's profile, recent wins, milestones, and best game")
    async def profile(self, ctx, player: discord.Member = None):
        target = player or ctx.author
        uid = str(target.id)
        data = await self.get_user_stats(uid)

        has_attendance = (data.get("attended_count") or 0) > 0
        if (
            not data
            or (
                data["wins"] == 0
                and not data["br_placements"]
                and not data["events"]
                and data["marathon_wins"] == 0
                and not data["unlocked_milestones"]
                and not has_attendance
            )
        ):
            return await ctx.send("No Data Found")

        embed = self.build_profile_embed(target, data, is_test=False)
        await ctx.send(embed=embed)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def testprofile(self, ctx, player: discord.Member = None, *, args: str = ""):
        """Generate a simulated profile embed with optional mode and exclude rules.
        Example: ?testprofile @user max exclude: {[milestones: raptured, damnationprofessional], [br placements: 1st]}
        """
        target = player or ctx.author
        raw_args = args.strip()

        mode = "normal"
        exclude_block = ""

        exclude_match = re.search(r"exclude:\s*\{(.*)\}", raw_args, re.IGNORECASE | re.DOTALL)
        if exclude_match:
            exclude_block = exclude_match.group(1)
            prefix = raw_args[:exclude_match.start()].strip().lower()
            if prefix in ("normal", "max", "empty"):
                mode = prefix
        else:
            if raw_args.lower() in ("normal", "max", "empty"):
                mode = raw_args.lower()

        if mode == "empty":
            return await ctx.send("No Data Found")

        excluded_milestones = set()
        excluded_br = set()
        excluded_games = set()

        for bracket_content in re.findall(r"\[([^\]]+)\]", exclude_block):
            if ":" not in bracket_content:
                continue
            category, values_str = bracket_content.split(":", 1)
            cat_clean = category.strip().lower().replace("_", " ")
            items = [v.strip().lower() for v in values_str.split(",") if v.strip()]

            if cat_clean in ("milestones", "milestone"):
                for item in items:
                    for k, info in MILESTONES.items():
                        if item in (k.lower(), info["name"].lower(), str(info["id"])):
                            excluded_milestones.add(k)
            elif cat_clean in ("br placements", "br placement", "br", "placements"):
                excluded_br.update(items)
            elif cat_clean in ("games", "game", "events", "event"):
                excluded_games.update(items)

        all_games = [
            game.title()
            for category in GAME_DATA.values()
            for game in category.keys()
        ]
        alias_samples = [
            variant
            for variants in EVENT_ALIASES.values()
            for variant in variants
        ]
        sample_pool = [
            g for g in (all_games + alias_samples)
            if g.lower() not in excluded_games and normalize_event(g).lower() not in excluded_games
        ] or ["Hide and Seek"]

        br_pool = [
            p for p in ["1st", "2nd", "3rd", "4th", "5th"]
            if p.lower() not in excluded_br
        ]

        milestone_pool = [
            k for k in MILESTONES.keys()
            if k not in excluded_milestones
        ]

        if mode == "max":
            event_count = random.randint(25, 40)
            fake_events = [f"{random.choice(sample_pool)} (Date: 12/{random.randint(1, 28)})" for _ in range(event_count)]
            fake_br = random.choices(br_pool, k=random.randint(6, 12)) if br_pool else []
            fake_marathon = random.randint(3, 6)
            fake_milestones = milestone_pool
        else:
            event_count = random.randint(4, 15)
            fake_events = [f"{random.choice(sample_pool)} (Date: 12/{random.randint(1, 28)})" for _ in range(event_count)]
            fake_br = random.choices(br_pool, k=random.randint(0, 5)) if br_pool else []
            fake_marathon = random.choice([0, 0, 1, 2])
            if milestone_pool:
                max_pick = max(1, len(milestone_pool) - 1) if len(milestone_pool) > 1 else 1
                fake_milestones = random.sample(milestone_pool, k=random.randint(1, max_pick))
            else:
                fake_milestones = []

        br_wins = sum(1 for p in fake_br if p == "1st")
        total_wins = len(fake_events) + br_wins
        fake_attendance = total_wins + random.randint(2, 18)

        fake_data = {
            "wins": total_wins,
            "br_placements": fake_br,
            "events": fake_events,
            "marathon_wins": fake_marathon,
            "unlocked_milestones": fake_milestones,
            "attended_count": fake_attendance,
        }

        embed = self.build_profile_embed(target, fake_data, is_test=True)
        await ctx.send(embed=embed)
    
    @commands.hybrid_command(description="See the total amount of unique events they've won alongside their most commonly won events!")
    async def variety(self, ctx, member: discord.Member = None):
        """Show variety breakdown for a specific user."""
        member = member or ctx.author

        rows = await db_fetch(self.pool, 
            "SELECT events FROM stats WHERE user_id = $1",
            str(member.id)
        )

        if not rows:
            return await ctx.send(f"{member.display_name} has no recorded events.")

        normalized_counts = {}

        for row in rows:
            for raw_event in row["events"]:
                event = normalize_event(raw_event)
                normalized_counts[event] = normalized_counts.get(event, 0) + 1

        total_events = sum(normalized_counts.values())
        unique_events = len(normalized_counts)

        top_events = sorted(normalized_counts.items(), key=lambda x: x[1], reverse=True)[:4]

        embed = discord.Embed(
            title=f"📊 Variety Stats for {member.display_name}",
            color=discord.Color(0x55C7F2)
        )
        embed.add_field(name="Total Unique Events", value=str(unique_events), inline=False)

        if top_events:
            breakdown = "\n".join(
                f"- {event} — {count} ({round(count / total_events * 100)}%)"
                for event, count in top_events
            )
            embed.add_field(name="Most Attended Events", value=breakdown, inline=False)

        await ctx.send(embed=embed)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def checkplacements(self, ctx, member: discord.Member = None):
        """Check raw br_placements stored for a user (for debugging)."""
        member = member or ctx.author

        rows = await db_fetch(self.pool, 
            "SELECT br_placements FROM stats WHERE user_id = $1",
            str(member.id)
        )

        if not rows:
            return await ctx.send(f"No placements found for {member.display_name}.")

        placements = [row["br_placements"] for row in rows]

        await ctx.send(f"Raw placements for {member.display_name}:\n```{placements}```")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def regremove(self, ctx, event_name: str, date: str, player: discord.Member = None):
        """
        Remove a specific event entry for a user.
        Usage: !regremove "Pizzeria Survival" 7/31/2025 @user
        Optionally: !regremove "Pizzeria Survival" 7/31/2025
        """
        user = player or ctx.author
        uid = str(user.id)

        row = await db_fetchrow(self.pool,
            "SELECT wins, br_placements, events, marathon_wins FROM stats WHERE user_id = $1",
            uid
        )
        if not row or not row.get("events"):
            return await ctx.send(f"No events found for {user.display_name}.")

        events = list(row["events"] or [])
        br_placements = list(row["br_placements"] or [])
        wins = row.get("wins", 0) or 0
        marathon_wins = row.get("marathon_wins", 0) or 0

        matched_index = None
        for i, e in enumerate(events):
            if event_name.lower() in e.lower() and date in e:
                matched_index = i
                break

        if matched_index is None:
            return await ctx.send(f"Could not find an event matching `{event_name}` on `{date}` for {user.display_name}.")

        def is_br_event(text: str) -> bool:
            t = text.lower()
            return ("royal" in t) or ("battle" in t and "royal" in t) or ("race royal" in t)

        br_event_positions = [i for i, e in enumerate(events) if is_br_event(e)]

        removed_event = events.pop(matched_index)

        removed_placement = None
        if matched_index in br_event_positions:
            br_index = br_event_positions.index(matched_index)
            if br_index < len(br_placements):
                removed_placement = br_placements.pop(br_index)

        if removed_placement:
            if isinstance(removed_placement, str) and removed_placement.lower() == "1st":
                wins = max(0, wins - 1)
        else:
            wins = max(0, wins - 1)

        await self.save_user_stats(uid, wins, br_placements, events, marathon_wins)

        msg = f"Removed event for {user.display_name}: `{removed_event}`"
        if removed_placement:
            msg += f" (removed placement: `{removed_placement}`)"
        await ctx.send(msg)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def setwins(self, ctx, member: discord.Member, new_wins: int):
        """Overwrite a user's normal wins"""
        uid = str(member.id)
        row = await db_fetchrow(self.pool,
            "SELECT wins FROM stats WHERE user_id = $1",
            uid
        )
        old_wins = row["wins"] if row else 0

        difference = abs(new_wins - old_wins)

        if difference > 2:
            class ConfirmView(discord.ui.View):
                def __init__(self):
                    super().__init__(timeout=30)
                    self.confirmed = False

                @discord.ui.button(label="Yes", style=discord.ButtonStyle.green)
                async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                    if interaction.user != ctx.author:
                        return await interaction.response.send_message("This isn’t your confirmation session!", ephemeral=True)
                    self.confirmed = True
                    self.stop()
                    await interaction.response.edit_message(content="✅ Overwrite confirmed.", view=None)

                @discord.ui.button(label="No", style=discord.ButtonStyle.red)
                async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                    if interaction.user != ctx.author:
                        return await interaction.response.send_message("This isn’t your confirmation session!", ephemeral=True)
                    self.confirmed = False
                    self.stop()
                    await interaction.response.edit_message(content="❌ Overwrite canceled.", view=None)

            view = ConfirmView()
            await ctx.send(
                f"⚠️ Your overwrite has a moderate difference between old ({old_wins}) and new ({new_wins}) win count. Continue?",
                view=view
            )
            await view.wait()
            if not getattr(view, "confirmed", False):
                return

        await db_execute(self.pool,
            """
            INSERT INTO stats (user_id, wins)
            VALUES ($1, $2)
            ON CONFLICT (user_id) DO UPDATE
            SET wins = EXCLUDED.wins
            """,
            uid, new_wins
        )
        await ctx.send(f"Set {member.display_name}'s wins to {new_wins}.")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def recalc(self, ctx, member: discord.Member = None):
        """Recalculate wins: all events minus non-1st BR placements."""
        member = member or ctx.author
        user_id = str(member.id)

        rows = await db_fetch(self.pool,
            "SELECT events, br_placements FROM stats WHERE user_id = $1",
            user_id
        )

        if not rows:
            return await ctx.send(f"⚠️ {member.display_name} has no stats recorded.")

        total_wins = sum(len(row['events']) if isinstance(row['events'], list) else 1 for row in rows)

        for row in rows:
            br_array = row.get('br_placements') or []
            for placement in br_array:
                match = re.search(r'\d+', placement)
                if match:
                    number = int(match.group())
                    if number != 1:
                        total_wins -= 1

        if total_wins < 0:
            total_wins = 0

        await db_execute(self.pool,
            "UPDATE stats SET wins = $1 WHERE user_id = $2",
            total_wins, user_id
        )

        await ctx.send(f"Recalculated wins for {member.display_name}: **{total_wins}**")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def editreg(self, ctx, player: discord.Member, *, args: str):
        uid = str(player.id)

        if "=>" not in args:
            await ctx.send("You must separate the old and new event strings with =>.")
            return

        old_event_str, new_event_str = map(str.strip, args.split("=>", 1))
        stats = await self.get_user_stats(uid)
        events = stats["events"]

        date_pattern = r"\(?Date:\s*(\d{1,2})/(\d{1,2})/(\d{4})\)?"

        def normalize_event(e):
            return re.sub(r"\(Date:\s*", "(", e).replace(")", "").strip()

        normalized_old = normalize_event(old_event_str)

        index = None
        if old_event_str in events:
            index = events.index(old_event_str)
        else:
            for i, e in enumerate(events):
                if normalize_event(e) == normalized_old:
                    index = i
                    break

        if index is None:
            await ctx.send(f"Could not find the event {old_event_str} in {player.display_name}'s events.")
            return

        events[index] = new_event_str
        await self.save_user_stats(uid, stats["wins"], stats["br_placements"], events, stats["marathon_wins"])
        await ctx.send(f"Updated event for {player.display_name}:\n{old_event_str} → {new_event_str}")


    @commands.command()
    @commands.has_permissions(administrator=True)
    async def marathonset(self, ctx, player: discord.Member, count: int):
        uid = str(player.id)
        stats = await self.get_user_stats(uid)
        marathon_wins = count
        await self.save_user_stats(uid, stats['wins'], stats['br_placements'], stats['events'], marathon_wins)
        await ctx.send(f"Set Marathon Wins for {player.display_name} to {marathon_wins}.")

    @commands.hybrid_command(description="See every single event logged under a user")
    async def allevents(self, ctx, player: discord.Member):
        uid = str(player.id)
        data = await self.get_user_stats(uid)

        if not data or not data["events"]:
            await ctx.send(f"No events found for {player.display_name}.")
            return

        events_list = data["events"]
        display_events = ""
        for e in events_list:
            display_events += f"• {e}\n"

        embed = discord.Embed(
            title=f"All Events for {player.display_name}",
            description=display_events,
            color=discord.Color(0x55C7F2)
        )
        await ctx.send(embed=embed)
    
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def clone(self, ctx, source: discord.Member, target: discord.Member):
        """Clone all stats from source user to target user without erasing target's data"""
        if source.id == target.id:
            return await ctx.send("❌ You can’t clone stats onto the same user.")

        source_totals = await db_fetchrow(self.pool,
            "SELECT br_placements, events, marathon_wins FROM stats WHERE user_id = $1",
            str(source.id)
        )

        if not source_totals:
            return await ctx.send(f"{source.display_name} has no stats to clone.")

        target_totals = await db_fetchrow(self.pool,
            "SELECT br_placements, events, marathon_wins FROM stats WHERE user_id = $1",
            str(target.id)
        )

        if target_totals:
            new_br = target_totals["br_placements"] + source_totals["br_placements"]
            new_marathon = target_totals["marathon_wins"] + source_totals["marathon_wins"]
            new_events = target_totals["events"] + source_totals["events"]
            await db_execute(self.pool,
                "UPDATE stats SET br_placements = $1, events = $2, marathon_wins = $3 WHERE user_id = $4",
                new_br, new_events, new_marathon, str(target.id)
            )
        else:
            await db_execute(self.pool,
                "INSERT INTO stats (user_id, br_placements, events, marathon_wins) VALUES ($1, $2, $3, $4)",
                str(target.id), source_totals["br_placements"], source_totals["events"], source_totals["marathon_wins"]
            )    
    
        event_rows = await db_fetch(self.pool,
            "SELECT br_placements, events, marathon_wins FROM stats WHERE user_id = $1",
            str(source.id)
        )

        cloned_count = 0
        for row in event_rows:
            try:
                await db_execute(self.pool,
                    """
                    INSERT INTO stats (user_id, br_placements, events, marathon_wins)
                    VALUES ($1, $2, $3, $4)
                    ON CONFLICT DO NOTHING
                    """,
                    str(target.id), row["br_placements"], row["events"], row["marathon_wins"]
                )
                cloned_count += 1
            except:
                continue

        await ctx.send(
            f"Cloned **{cloned_count}** event entries and updated totals (BR placements, events, marathon wins) from {source.display_name} → {target.display_name}."
        )

    
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def clearall(self, ctx, player: discord.Member):
        uid = str(player.id)
        async with self.pool.acquire() as conn:
            await db_execute(self.pool, "DELETE FROM stats WHERE user_id=$1", uid)
        await ctx.send(f"All stats cleared for {player.display_name}.")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def bulkreg(self, ctx, *args):
        if len(args) < 3:
            await ctx.send("Usage: !bulkreg @user1 @user2 ... EventName Date")
            return

        date = args[-1]
        event_name = args[-2]
        players = []
        for mention in args[:-2]:
            try:
                member = await commands.MemberConverter().convert(ctx, mention)
                players.append(member)
            except:
                continue

        if len(players) == 0:
            await ctx.send(f"Registered **{event_name}** for Casper the Ghost on {date}. SPECIFY USERS DUMBASS :sob:")
            return
        if len(players) == 1:
            await ctx.send("Please use ?eventreg for single wins.")
            return

        event_entry = f"{event_name} (Date: {date})"
        for player in players:
            uid = str(player.id)
            stats = await self.get_user_stats(uid)
            wins = stats["wins"]
            br_placements = stats["br_placements"]
            events = stats["events"]
            marathon_wins = stats["marathon_wins"]

            events.append(event_entry)
            wins += 1
            await self.save_user_stats(uid, wins, br_placements, events, marathon_wins)

        mentions_text = "\n• ".join(p.mention for p in players)
        await ctx.send(f"Recorded **{event_name}** for the following users on {date}:\n• {mentions_text}")


    @commands.command()
    @commands.has_permissions(administrator=True)
    async def clearrec(self, ctx, player: discord.Member):
        uid = str(player.id)
        stats = await self.get_user_stats(uid)
        if not stats or (stats["wins"] == 0 and not stats["br_placements"] and not stats["events"]):
            await ctx.send(f"No stats found for {player.display_name}.")
            return

        br_placements = stats["br_placements"]
        events = stats["events"]
        wins = stats["wins"]
        marathon_wins = stats["marathon_wins"]

        removed_event = events.pop() if events else None
        removed_placement = br_placements.pop() if br_placements else None
        if removed_placement and removed_placement.lower() == "1st":
            wins = max(0, wins - 1)

        await self.save_user_stats(uid, wins, br_placements, events, marathon_wins)
        await ctx.send(
            f"Removed most recent event for {player.display_name}: "
            f"event: {removed_event or 'N/A'}, placement: {removed_placement or 'N/A'}."
        )

    @commands.hybrid_command(description="See every single gamemode that exists under Mist of the Rapture")
    async def index(self, ctx):
        
        categories = list(GAME_DATA.keys())
        page = 0

        def make_embed(page_index):
            cat = categories[page_index]
            games = GAME_DATA[cat]
            embed = discord.Embed(
                title=f"Mist of the Rapture Game Index: {cat}",
                description="\n".join(f"• {name.title()}" for name in games.keys()),
                color=discord.Color(0x55C7F2)
            )
            embed.set_footer(text=f"Page {page_index + 1}/{len(categories)}")
            return embed

        message = await ctx.send(embed=make_embed(page))

        class IndexView(discord.ui.View):
            def __init__(self, ctx, message):
                super().__init__(timeout=60)
                self.ctx = ctx
                self.message = message
                self.page = 0

            async def update_embed(self, interaction=None):
                embed = make_embed(self.page)
                if interaction:
                    await interaction.response.edit_message(embed=embed, view=self)
                else:
                    await self.message.edit(embed=embed, view=self)

            @discord.ui.button(label="Previous", style=discord.ButtonStyle.blurple)
            async def prev_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                if interaction.user != self.ctx.author:
                    return await interaction.response.send_message("This isn’t your session!", ephemeral=True)
                self.page = (self.page - 1) % len(categories)
                await self.update_embed(interaction)

            @discord.ui.button(label="Next", style=discord.ButtonStyle.blurple)
            async def next_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                if interaction.user != self.ctx.author:
                    return await interaction.response.send_message("This isn’t your session!", ephemeral=True)
                self.page = (self.page + 1) % len(categories)
                await self.update_embed(interaction)

            @discord.ui.button(label="Look Up Game", style=discord.ButtonStyle.green)
            async def lookup_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                if interaction.user != self.ctx.author:
                    return await interaction.response.send_message("This isn’t your session!", ephemeral=True)
                await interaction.response.send_modal(GameModal())

            async def on_timeout(self):
                for child in self.children:
                    child.disabled = True
                try:
                    await self.message.edit(content="⌛ This index session has expired. Use `?index` again.", view=self)
                except:
                    pass

        view = IndexView(ctx, message)
        await view.update_embed(None)

    @commands.hybrid_command(description="Search event winners by game name")
    async def search(self, ctx, *, game_name: str):
        await ctx.defer()
        game_name_lower = game_name.lower()
        async with self.pool.acquire() as conn:
            rows = await db_fetch(self.pool, "SELECT user_id, events FROM stats")

        matched_entries = []
        for row in rows:
            user_id = row['user_id']
            events = row['events'] or []
            for event_str in events:
                if game_name_lower in event_str.lower():
                    event_date = parse_event_date(event_str)
                    matched_entries.append((user_id, event_str, event_date))

        if not matched_entries:
            await ctx.send(f"No wins found for event matching '{game_name}'.")
            return

        matched_entries.sort(key=lambda x: x[2] or datetime.min, reverse=True)

        per_page = 8
        max_page = (len(matched_entries) - 1) // per_page + 1

        class SearchView(ui.View):
            def __init__(self, ctx):
                super().__init__(timeout=180)
                self.ctx = ctx
                self.page = 1
                self.per_page = per_page
                self.max_page = max_page
                self.user_cache = {}
                self.prev_button.disabled = True
                if self.max_page <= 1:
                    self.next_button.disabled = True

            async def update_embed(self):
                start = (self.page - 1) * self.per_page
                end = start + self.per_page
                page_entries = matched_entries[start:end]

                embed = discord.Embed(
                    title=f"Search Results for '{game_name}' (Page {self.page}/{self.max_page})",
                    description="",
                    color=discord.Color(0x55C7F2)
                )
                for idx, (uid, ev_str, _) in enumerate(page_entries, start=start + 1):
                    if uid in self.user_cache:
                        member = self.user_cache[uid]
                    else:
                        member = ctx.guild.get_member(int(uid))
                        if not member:
                            try:
                                member = await ctx.guild.fetch_member(int(uid))
                            except:
                                member = None
                        self.user_cache[uid] = member
                    mention = member.mention if member else f"<@{uid}>"
                    embed.description += f"**{idx}. {mention}** — {ev_str}\n"
                return embed

            @ui.button(label="Previous", style=discord.ButtonStyle.blurple)
            async def prev_button(self, interaction: discord.Interaction, button: ui.Button):
                if interaction.user != self.ctx.author:
                    return await interaction.response.send_message("This isn’t your session!", ephemeral=True)
                if self.page > 1:
                    self.page -= 1
                    self.prev_button.disabled = self.page == 1
                    self.next_button.disabled = False
                    embed = await self.update_embed()
                    await interaction.response.edit_message(embed=embed, view=self)

            @ui.button(label="Next", style=discord.ButtonStyle.blurple)
            async def next_button(self, interaction: discord.Interaction, button: ui.Button):
                if interaction.user != self.ctx.author:
                    return await interaction.response.send_message("This isn’t your session!", ephemeral=True)
                if self.page < self.max_page:
                    self.page += 1
                    self.next_button.disabled = self.page == self.max_page
                    self.prev_button.disabled = False
                    embed = await self.update_embed()
                    await interaction.response.edit_message(embed=embed, view=self)

        view = SearchView(ctx)
        embed = await view.update_embed()
        await ctx.send(embed=embed, view=view)

class DiscordBot(commands.Bot):
    def __init__(self, pool):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        super().__init__(command_prefix="?", intents=intents, help_command=None)
        self.logger = logging.getLogger(__name__)
        self.pool = pool

    async def setup_hook(self):
        await self.add_cog(EventCog(self, self.pool))
        for ext in ["milestones", "secret"]:
            try:
                await self.load_extension(ext)
                print(f"Loaded extension: {ext}")
            except Exception as e:
                print(f"Failed to load extension {ext}: {e}")
        self.logger.info("Cogs loaded.")

    async def on_ready(self):
        self.logger.info(f"Logged in as {self.user} (ID: {self.user.id})")
        await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="Watching over the mist"))
        self.logger.info("Bot is alive!")

    async def on_command_error(self, ctx, error):
        if isinstance(error, commands.CommandNotFound):
            await ctx.send(f"I'm sorry, but {ctx.invoked_with} is not a real command. Please read ?list or use the slash commands.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"❌ Missing argument {error.param.name}. Use ?list to see what {ctx.command} can do.")
        elif isinstance(error, commands.BadArgument):
            await ctx.send(f"❌ Invalid argument. Use ?list to see what {ctx.command} accepts.")
        elif isinstance(error, commands.CommandOnCooldown):
            await ctx.send(f"❌ Command cooldown: try again in {error.retry_after:.1f}s.")
        else:
            self.logger.error(f"Error in command {ctx.command}: {error}")
            await ctx.send(f"Error: {error}")

    async def on_message(self, message):
        if message.author.bot:
            return
        await self.process_commands(message)


async def main():
    logging.basicConfig(level=logging.INFO)
    TOKEN = os.getenv("DISCORD_BOT_TOKEN")
    DATABASE_URL = os.getenv("DATABASE_URL")
    if not TOKEN:
        print("Error: DISCORD_BOT_TOKEN not set.")
        return
    if not DATABASE_URL:
        print("Error: DATABASE_URL not set.")
        return

    pool = await asyncpg.create_pool(
        DATABASE_URL,
        min_size=0,
        max_size=5,
        max_inactive_connection_lifetime=60,
        command_timeout=30,
    )
    bot = DiscordBot(pool)
    await bot.start(TOKEN)

if __name__ == "__main__":
    keep_alive()
    asyncio.run(main())
