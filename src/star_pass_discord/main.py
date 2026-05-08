from star_pass_discord.core import Client
from star_pass_discord.environment import get_environment
from star_pass_discord.database import database


def main():
    print("Starting up...")

    database.initialize()

    env = get_environment()

    client = Client()
    client.run(env.discord.token)
