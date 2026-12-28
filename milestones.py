import io
import discord
from discord import ui
from discord.ext import commands
import asyncpg
from PIL import Image

MILESTONES = {
    "pristinebumling": {
        "id": 7,
        "name": "Pristine Bumling",
        "description": "Die due to real life occurrences",
        "color": 0xF36E41,
    },
    "constantwanderer": {
        "id": 6,
        "name": "Constant Wanderer",
        "description": "Awarded for consistently attending events, glad to have you.",
        "color": 0x8363D2,
    },
    "experiencedsurvivor": {
        "id": 5,
        "name": "Experienced Survivor",
        "description": "Awarded for consistently placing well in events.",
        "color": 0x52E5AD,
    },
    "tokyodriftlookalike": {
        "id": 4,
        "name": "Tokyo Drift Lookalike",
        "description": "Awarded for placing 1st in a Race Royal.",
        "color": 0xFFFC9F,
    },
    "weepingeld": {
        "id": 3,
        "name": "Weeping Eld",
        "description": "Awarded for beating Invaders.",
        "color": 0x154DC7,
    },
    "damnationprofessional": {
        "id": 2,
        "name": "Damnation Professional",
        "description": "Awarded for surviving and completing Hard Mode.",
        "color": 0x9E1132,
    },
    "raptured": {
        "id": 1,
        "name": "Raptured",
        "description": "Awarded for surviving and completing Fredbear's Revenge.",
        "color": 0x4C05d1,
    }
}

async def db_fetchrow(pool, query, *args):
    for attempt in range(2):
        try:
            async with pool.acquire() as conn:
                return await conn.fetchrow(query, *args)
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


def resolve_milestone_key(query: str) -> str | None:
    """Match a milestone by dictionary key, display name, or numeric ID."""
    cleaned = query.strip().lower()
    for key, info in MILESTONES.items():
        if (
            cleaned == key.lower()
            or cleaned == info["name"].lower()
            or cleaned == str(info["id"])
        ):
            return key
    return None


class MilestonesShowcaseView(ui.View):
    def __init__(self, ctx, target: discord.Member | discord.User, unlocked: list[str]):
        super().__init__(timeout=180)
        self.ctx = ctx
        self.target = target
        self.unlocked_set = {k for k in unlocked if k in MILESTONES}

        self.ordered_items = sorted(
            MILESTONES.items(),
            key=lambda item: item[1]["id"]
        )

        self.earned_count = len(self.unlocked_set)
        self.total_count = len(self.ordered_items)

        highest_unlocked = next(
            (info for key, info in self.ordered_items if key in self.unlocked_set),
            None
        )
        self.embed_color = (
            discord.Color(highest_unlocked["color"])
            if highest_unlocked
            else discord.Color.from_rgb(44, 47, 51)
        )
        self.crown_title = highest_unlocked["name"] if highest_unlocked else "Unranked"

        self.per_page = 5
        self.page = 0
        self.max_page = max(1, (len(self.ordered_items) - 1) // self.per_page + 1)
        self.update_buttons()

    def update_buttons(self):
        if self.max_page <= 1:
            self.clear_items()
            return
        self.prev_button.disabled = (self.page == 0)
        self.next_button.disabled = (self.page >= self.max_page - 1)

    def build_embed(self) -> discord.Embed:
        start = self.page * self.per_page
        end = start + self.per_page
        chunk = self.ordered_items[start:end]

        blocks = []
        for key, info in chunk:
            is_unlocked = key in self.unlocked_set
            hex_str = f"#{info['color']:06X}"

            if is_unlocked:
                blocks.append(
                    f"👑 **〔 {info['name'].upper()} 〕** — `COMPLETED`\n"
                    f"┃ *{info['description']}*\n"
                    f"┗ Rank `#{info['id']}` • Role Color `{hex_str}`"
                )
            else:
                blocks.append(
                    f"🔒 **〔 {info['name']} 〕** — `UNCLAIMED`\n"
                    f"┃ *{info['description']}*\n"
                    f"┗ Rank `#{info['id']}` • Role Color `{hex_str}`"
                )

        header = (
            f"╔══════════════════════════════╗\n"
            f"  **Milestones Achieved:** `{self.earned_count} / {self.total_count}`\n"
            f"  **Highest Accomplishment:** **{self.crown_title}**\n"
            f"╚══════════════════════════════╝\n\n"
        )

        embed = discord.Embed(
            title=f"HALL OF MILESTONES — {self.target.display_name.upper()}",
            description=header + "\n\n".join(blocks),
            color=self.embed_color
        )
        embed.set_thumbnail(url=self.target.display_avatar.url)
        embed.set_footer(
            text=f"Page {self.page + 1}/{self.max_page} • Milestones are bestowed exclusively by the Host"
        )
        return embed

    @ui.button(label="◀ Previous", style=discord.ButtonStyle.secondary)
    async def prev_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.ctx.author:
            return await interaction.response.send_message("This isn't your session!", ephemeral=True)
        if self.page > 0:
            self.page -= 1
            self.update_buttons()
            await interaction.response.edit_message(embed=self.build_embed(), view=self)

    @ui.button(label="Next ▶", style=discord.ButtonStyle.secondary)
    async def next_button(self, interaction: discord.Interaction, button: ui.Button):
        if interaction.user != self.ctx.author:
            return await interaction.response.send_message("This isn't your session!", ephemeral=True)
        if self.page < self.max_page - 1:
            self.page += 1
            self.update_buttons()
            await interaction.response.edit_message(embed=self.build_embed(), view=self)


class MilestonesCog(commands.Cog):
    def __init__(self, bot, pool):
        self.bot = bot
        self.pool = pool

    async def sync_milestone_roles(self, guild: discord.Guild):
        """Ensure all milestone roles exist, have the right color, and put Rank #1 highest."""
        bot_member = guild.me
        if not bot_member or not bot_member.guild_permissions.manage_roles:
            return

        ordered_milestones = sorted(MILESTONES.values(), key=lambda m: m["id"], reverse=True)
        roles_bottom_to_top: list[discord.Role] = []

        for info in ordered_milestones:
            role_name = info["name"]
            target_color = discord.Color(info["color"])
            role = discord.utils.get(guild.roles, name=role_name)

            if role is None:
                try:
                    role = await guild.create_role(
                        name=role_name,
                        color=target_color,
                        reason="Created milestone role"
                    )
                except discord.Forbidden:
                    continue
            elif role.color != target_color:
                try:
                    await role.edit(color=target_color, reason="Updated milestone role color")
                except discord.Forbidden:
                    pass

            if role and role < bot_member.top_role:
                roles_bottom_to_top.append(role)

        if len(roles_bottom_to_top) < 2:
            return

        roles_bottom_to_top = [
            guild.get_role(r.id) for r in roles_bottom_to_top if guild.get_role(r.id)
        ]

        is_strictly_ordered = all(
            roles_bottom_to_top[i].position < roles_bottom_to_top[i + 1].position
            for i in range(len(roles_bottom_to_top) - 1)
        )

        if not is_strictly_ordered:
            try:
                for idx, role in enumerate(roles_bottom_to_top):
                    desired_pos = 1 + idx
                    if role.position != desired_pos:
                        await role.edit(
                            position=desired_pos,
                            reason="Auto-reordered milestone roles (Rank #1 highest)"
                        )
            except discord.HTTPException as e:
                print(f"Could not reorder milestone roles: {e}")

    @commands.Cog.listener()
    async def on_ready(self):
        for guild in self.bot.guilds:
            await self.sync_milestone_roles(guild)

    @commands.hybrid_command(description="View all milestones and see which ones a player has conquered")
    async def milestones(self, ctx, player: discord.Member = None):
        target = player or ctx.author
        uid = str(target.id)

        row = await db_fetchrow(
            self.pool,
            "SELECT unlocked_milestones FROM stats WHERE user_id = $1",
            uid
        )
        unlocked = list(row["unlocked_milestones"] or []) if row else []

        view = MilestonesShowcaseView(ctx, target, unlocked)
        await ctx.send(embed=view.build_embed(), view=view)

    @commands.hybrid_command(description="Inspect a specific milestone and preview its role color")
    async def milestoneinfo(self, ctx, *, query: str):
        key = resolve_milestone_key(query)
        if not key:
            return await ctx.send(f"❌ Could not find a milestone matching `{query}`.")

        info = MILESTONES[key]
        hex_int = info["color"]
        rgb = ((hex_int >> 16) & 255, (hex_int >> 8) & 255, hex_int & 255)

        img = Image.new("RGB", (200, 200), rgb)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        color_file = discord.File(buffer, filename="milestone_color.png")

        embed = discord.Embed(
            title=f"{info['name'].upper()}",
            description=(
                f"**Prestige Rank:** `#{info['id']}`\n"
                f"**Role Color:** `#{hex_int:06X}`\n\n"
                f"**Feat Required:**\n*{info['description']}*"
            ),
            color=discord.Color(hex_int)
        )
        embed.set_thumbnail(url="attachment://milestone_color.png")
        await ctx.send(embed=embed, file=color_file)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def givemilestone(self, ctx, player: discord.Member, *, milestone_query: str):
        """Bestow a milestone and its colored role onto a player."""
        key = resolve_milestone_key(milestone_query)
        if not key:
            valid = ", ".join(f"`{k}`" for k in MILESTONES.keys())
            return await ctx.send(f"❌ Unknown milestone `{milestone_query}`. Valid keys: {valid}")

        uid = str(player.id)
        row = await db_fetchrow(
            self.pool,
            "SELECT unlocked_milestones FROM stats WHERE user_id = $1",
            uid
        )
        unlocked = list(row["unlocked_milestones"] or []) if row else []

        if key not in unlocked:
            unlocked.append(key)
            await db_execute(
                self.pool,
                """
                INSERT INTO stats (user_id, unlocked_milestones)
                VALUES ($1, $2)
                ON CONFLICT (user_id) DO UPDATE
                SET unlocked_milestones = EXCLUDED.unlocked_milestones
                """,
                uid, unlocked
            )

        await self.sync_milestone_roles(ctx.guild)
        info = MILESTONES[key]
        role = discord.utils.get(ctx.guild.roles, name=info["name"])

        note = ""
        if role:
            try:
                if role not in player.roles:
                    await player.add_roles(role, reason=f"Granted milestone: {info['name']}")
            except discord.Forbidden:
                note = "\nMove the bot's role higher in **Server Settings → Roles** to assign milestone roles."

        embed = discord.Embed(
            title="MILESTONE ACHIEVED",
            description=(
                f"**{player.mention}** has conquered **〔 {info['name'].upper()} 〕**!\n"
                f"*{info['description']}*{note}"
            ),
            color=discord.Color(info["color"])
        )
        embed.set_thumbnail(url=player.display_avatar.url)
        await ctx.send(embed=embed)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def removemilestone(self, ctx, player: discord.Member, *, milestone_query: str):
        """Revoke a milestone and remove its colored role from a player."""
        key = resolve_milestone_key(milestone_query)
        if not key:
            valid = ", ".join(f"`{k}`" for k in MILESTONES.keys())
            return await ctx.send(f"❌ Unknown milestone `{milestone_query}`. Valid keys: {valid}")

        uid = str(player.id)
        row = await db_fetchrow(
            self.pool,
            "SELECT unlocked_milestones FROM stats WHERE user_id = $1",
            uid
        )
        unlocked = list(row["unlocked_milestones"] or []) if row else []

        if key in unlocked:
            unlocked = [k for k in unlocked if k != key]
            await db_execute(
                self.pool,
                "UPDATE stats SET unlocked_milestones = $1 WHERE user_id = $2",
                unlocked, uid
            )

        info = MILESTONES[key]
        role = discord.utils.get(ctx.guild.roles, name=info["name"])
        note = ""
        if role and role in player.roles:
            try:
                await player.remove_roles(role, reason=f"Revoked milestone: {info['name']}")
            except discord.Forbidden:
                note = "\nMissing permission to remove the milestone role."

        await ctx.send(f"Revoked **{info['name']}** from **{player.display_name}**.{note}")

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def clearmilestones(self, ctx, player: discord.Member):
        """Clear all milestones and milestone roles from a player."""
        uid = str(player.id)
        await db_execute(
            self.pool,
            "UPDATE stats SET unlocked_milestones = '{}' WHERE user_id = $1",
            uid
        )

        milestone_names = {info["name"] for info in MILESTONES.values()}
        roles_to_remove = [r for r in player.roles if r.name in milestone_names]
        if roles_to_remove:
            try:
                await player.remove_roles(*roles_to_remove, reason="Cleared all milestones")
            except discord.Forbidden:
                pass

        await ctx.send(f"Cleared all milestones for **{player.display_name}**.")


async def setup(bot):
    await bot.add_cog(MilestonesCog(bot, bot.pool))
