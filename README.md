# Jobs_Adds — medical job postings to Telegram

Daily medical job posting for the public Telegram channel @Jobs_adds (اعلانات وظائف). One job a day at 12:30 Riyadh.

## Setup
- The bot @PallyAI_bot is an administrator of @Jobs_adds with permission to post messages.
- Repository secret TELEGRAM_BOT_TOKEN holds the bot token.

## How it works
- `posts.json` is the queue: one entry per job, appended at the END by the Pally job-search automation: `id`, `text` (job title and employer, short details, apply link), `source`, `posted` (false).
- `post-job.yml` runs daily at 09:30 UTC (12:30 Riyadh), takes the first entry with posted false, sends it as a text message to @Jobs_adds, and marks it posted with posted_at and message_id.
- Manual run: Actions -> post-job -> Run workflow.

## Files
- `.github/workflows/post-job.yml`
- `.github/scripts/post_next_job.py`
- `posts.json`
