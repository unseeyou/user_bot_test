import logging

import aiosqlite
import discord
from discord.ext import commands
from rich.logging import RichHandler

from bot import utils
from bot.settings import Settings


def configure_logging() -> None:
    file_handler = logging.FileHandler("botcmds.log", encoding="utf-8")
    file_formatter = logging.Formatter(
        "%(asctime)s:%(levelname)s:%(name)s: %(message)s",
        "%Y-%m-%d:%H:%M:%S",
    )
    file_handler.setFormatter(file_formatter)

    logging.basicConfig(
        format="%(message)s",
        level=logging.INFO,
        datefmt="%X",
        handlers=[RichHandler(), file_handler],
    )


class Bot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()

        super().__init__(
            command_prefix="?",
            intents=intents,
            case_insensitive=True,
            allowed_contexts=discord.app_commands.AppCommandContext(guild=True, dm_channel=True, user=True),
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="you all the time",
            ),
        )

        self.settings = Settings()  # pyright: ignore[reportCallIssue]

        self.invites = {}

        configure_logging()
        self.logger = logging.getLogger("botcmds")


        @self.event
        async def setup_hook() -> None:
            self.logger.info("Syncing commands...")
            cmds = await self.tree.sync(guild=None)
            self.logger.info("Sync complete!")
            self.logger.info(f"Loaded {len(cmds)} commands / command groups!")  # noqa: G004

    async def load_extensions(self, path: str) -> None:
        for file in utils.search_directory(path):
            self.logger.info(f"Loading extension: {file}")  # noqa: G004
            await self.load_extension(file)
