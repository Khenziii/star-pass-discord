import discord
import asyncio
from datetime import datetime, timedelta, timezone
from star_pass_discord.environment import get_environment
from star_pass_discord.core.tasks.task import Task, TaskName
from star_pass_discord.socials import (
    YouTubeGetter,
    BlueskyGetter,
    MastodonGetter,
    InstagramGetter,
    ThreadsGetter,
)
from star_pass_discord.socials.infrastructure import RSSBridgeGetter
from star_pass_discord.database import database, TableName

# A single day.
FRESH_POST_SECONDS = 24 * 60 * 60


# Getter fetches most recent posts.
async def check_platform(getter: RSSBridgeGetter, ctx: discord.Client):
    print(f"Fetching most recent posts from {getter.platform}...")
    posts = await asyncio.to_thread(getter.query)

    db_posts = database.get_table_by_name(TableName.POSTS)

    env = get_environment()

    fresh_posts = []
    for post in posts:
        posted_at_date = datetime.fromisoformat(post.posted_at)
        now = datetime.now(timezone.utc)

        diference = now - posted_at_date
        is_fresh = diference < timedelta(seconds=FRESH_POST_SECONDS)

        if is_fresh:
            fresh_posts.append(post)

    new_posts = []
    for post in fresh_posts:
        db_post = db_posts.find_one("id", post.id)

        if db_post is None:
            new_posts.append(post)

    if len(new_posts) == 0:
        print(f"No new posts (posted in last ~{FRESH_POST_SECONDS // 60} minutes) on {getter.platform}!")
        return

    env = get_environment()
    channel = ctx.get_channel(int(env.discord.channels.social_media.id))

    for post in new_posts:
        db_posts.insert((post.id, post.posted_at))
        await channel.send(f"{getter.platform}: {post.title} \n\n {post.url}")


class CheckSocialMediaTask(Task):
    def __init__(self, client: discord.Client):
        super().__init__(client, TaskName.CHECK_SOCIAL_MEDIA)

    async def run(self):
        platforms = [
            YouTubeGetter(), BlueskyGetter(), MastodonGetter(),
            InstagramGetter(), ThreadsGetter(),
        ]
        errors = []
        for platform in platforms:
            try:
                await check_platform(platform, self.client)
            except Exception as e:
                print(f"Failed to download posts from {platform}, continuing...")
                errors.append(e)

        if len(errors) > 0:
            raise ExceptionGroup(
                "Failed to download posts from some social media!",
                errors
            )
