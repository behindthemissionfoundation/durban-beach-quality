# Server setup, part 1: the daily collector

For Andrew. No software experience needed: copy each command exactly, one at a time, and check that the result looks
like the example. If anything looks different, stop and send Claude what you saw (never passwords or keys).

**Why first?** The city shows only its latest results and replaces its sheet each week. Every day without a collector
is a day of results lost for good. This part makes server 2 save them twice a day and download the weather data. The
website, database and backups come in later parts.

**Time needed:** about an hour. **Cost:** nothing beyond the servers.

## Server 2: already done (17 December 2026)

The engine runs on server 2 only (docs/DECISIONS.md). Andrew logs in as `btmf` (with `ssh btmf`) and uses `sudo` for
admin commands. These were done with Claude in chat:

- Ubuntu 26.04 was updated.
- HestiaCP, which came pre-installed and was never used, was removed by hand: its firewall, accounts, programs
  (nginx, PHP, MariaDB), download sources and SSH settings.
- The unused half of the 60 GB disk was added: 56 GB in total, 45 GB free.
- A firewall (ufw) now allows only SSH (port 22). fail2ban blocks password guessing. Security updates install
  automatically. The clock is in UTC.
- The server was restarted and checked: no failed services and no Hestia traces.

There is no provider console for this server, so never change the firewall or SSH settings without keeping one
logged-in window open, and test logging in from a second window.

Every command from here on starts with `sudo` where it needs admin rights.

## Step 1. A separate account for the engine

The engine never runs as root:

```bash
sudo useradd --system --create-home --home-dir /home/swimrisk --shell /bin/bash swimrisk
```

```bash
sudo mkdir -p /opt/swimrisk /srv/swimrisk/data && sudo chown swimrisk:swimrisk /opt/swimrisk /srv/swimrisk/data
```

## Step 2. Let the server read the code (read-only)

The repository is private, so the server needs its own key, which can only read.

```bash
sudo -u swimrisk mkdir -m 700 -p /home/swimrisk/.ssh
```

```bash
sudo -u swimrisk ssh-keygen -t ed25519 -N "" -f /home/swimrisk/.ssh/id_ed25519 -C "server2-read-only"
```

```bash
sudo cat /home/swimrisk/.ssh/id_ed25519.pub
```

Copy the line it prints (it starts with `ssh-ed25519`). On GitHub, open the repository
**behindthemissionfoundation/durban-beach-quality**, then **Settings → Deploy keys → Add deploy key**:

- Title: `server2 read-only`.
- Paste the line.
- Leave **"Allow write access" unticked**.
- Click **Add key**.

This line is a public key, so it is safe to paste into GitHub. The private half never leaves the server.

## Step 3. Install the engine

```bash
sudo -iu swimrisk
```

You are now the `swimrisk` user: the prompt changes to `swimrisk@...`. Run these one at a time:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```bash
source ~/.local/bin/env
```

```bash
git clone --branch claude/cool-maxwell-6x1onu git@github.com:behindthemissionfoundation/durban-beach-quality.git /opt/swimrisk/app
```

The first time, it asks to trust github.com: type `yes`.

```bash
cd /opt/swimrisk/app/engine && uv sync --frozen --no-dev
```

This installs Python and the engine's parts. It takes a few minutes. (The clone before it downloads about 220 MB.) Next, copy the archive into the data folder.
This is done only once; from now on the server adds to its own copy:

```bash
cp -a /opt/swimrisk/app/data/raw /srv/swimrisk/data/raw
```

```bash
SWIMRISK_DATA_DIR=/srv/swimrisk/data .venv/bin/swimrisk archive verify
```

It should print `Archive OK.`. Now do a first collection by hand:

```bash
SWIMRISK_DATA_DIR=/srv/swimrisk/data .venv/bin/swimrisk collect
```

You should see `Stored site/live_...html`, and perhaps a sheet. Leave the `swimrisk` user:

```bash
exit
```

## Step 4. Switch on the schedule

Back as `btmf`:

```bash
sudo cp /opt/swimrisk/app/deploy/systemd/swimrisk-* /etc/systemd/system/ && sudo systemctl daemon-reload
```

```bash
sudo systemctl enable --now swimrisk-collect.timer swimrisk-inputs.timer && systemctl list-timers 'swimrisk-*'
```

You should see two timers with their next run times (in UTC):

- **Results:** collected at 06:35 and 18:35 South African time.
- **Weather data:** downloaded once a day.

At first, the weather download stops each day when it hits the free daily allowance. That is normal: it carries on the
next day until the history is complete.

## Step 5. Check it worked (the next day)

```bash
sudo journalctl -u swimrisk-collect --since yesterday --no-pager | tail -20
```

```bash
systemctl --failed
```

The first should show `Stored ...` or `Unchanged since ...` lines, and the second `0 loaded units listed`. **Send
Claude both outputs** the first time.

If the city changes its website, the collector does not guess. It stores nothing for that part and records a
`Problem:` line. The job then shows as failed in `systemctl --failed`. Send Claude that line.

## Updating the code later

When Claude says there is an update:

```bash
sudo -iu swimrisk bash -c 'cd /opt/swimrisk/app && git pull --ff-only && cd engine && ~/.local/bin/uv sync --frozen --no-dev'
```

Collected files live in `/srv/swimrisk/data`, apart from the code, so updates never touch them.

## Still to come

- **Part 2. Backups:** every night, rclone copies `/srv/swimrisk/data` to a folder in the foundation's Google Drive.
  Raw files never change, so this is a simple copy. Collected files also need to reach the project's development copy: the options are a private data repository
  the server pushes to, or a nightly copy we fetch. Claude will ask before setting up either.
- **Part 3. Database and website:** PostgreSQL, the private website behind HTTPS (Caddy), and a login so only you and
  reviewers see it.
- **Part 4. Monitoring:** an email to you when a job fails.
