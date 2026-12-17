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

## Sending collected files to the development copy

The server sends new raw files twice a day to a private data repository,
**behindthemissionfoundation/durban-beach-quality-data**. Claude then merges them into the development copy with
`swimrisk archive merge`. The data repository is also an off-site copy of everything collected.

The server's key for the data repository can write to that repository only. It cannot change the code, and the
code key stays read-only.

**A. A second key, for writing data** (as `btmf`):

```bash
sudo -u swimrisk ssh-keygen -t ed25519 -N "" -f /home/swimrisk/.ssh/id_data -C "server2-data-write"
```

```bash
sudo cat /home/swimrisk/.ssh/id_data.pub
```

On GitHub, open **durban-beach-quality-data** (not the code repository), then **Settings → Deploy keys → Add deploy
key**:

- Title: `server2 data write`.
- Paste the line.
- **Tick "Allow write access"**.
- Click **Add key**.

**B. Get the latest code, then turn the data folder into a copy of the data repository:**

```bash
sudo -iu swimrisk
```

```bash
cd /opt/swimrisk/app && git pull --ff-only && cd engine && ~/.local/bin/uv sync --frozen --no-dev
```

```bash
cd /srv/swimrisk/data && git init -b main && git config user.name "server2 collector" && git config user.email "collector@server2.invalid" && git config core.sshCommand "ssh -i /home/swimrisk/.ssh/id_data -o IdentitiesOnly=yes"
```

```bash
printf 'cache/\n' > .gitignore && git add .gitignore raw && git commit -qm "Start: archive as copied from the code repository" && git remote add origin git@github.com:behindthemissionfoundation/durban-beach-quality-data.git && git push -u origin main
```

The first push sends about 360 MB, which takes a few minutes. Then leave the `swimrisk` account:

```bash
exit
```

**C. Switch on the twice-daily publishing:**

```bash
sudo cp /opt/swimrisk/app/deploy/systemd/swimrisk-publish.* /etc/systemd/system/ && sudo systemctl daemon-reload && sudo systemctl enable --now swimrisk-publish.timer
```

```bash
sudo systemctl start swimrisk-publish.service; sudo journalctl -u swimrisk-publish --no-pager | tail -5
```

It should say `Published ...` or `Nothing new to publish.`.

## Part 3. The website: swim.behindthemission.co.za

The site is a small set of files from the code (`site/`) plus two data files the server remakes after every
collection (`/srv/swimrisk/www/data`). Caddy serves it over HTTPS and renews the certificate by itself. It keeps no
visitor logs, sets no cookies and loads nothing from other sites. Nothing on server 1 or WordPress changes.

### 3a. Point the name at server 2 (Cloudflare)

1. Find server 2's public address. On server 2: `curl -4 -s https://ifconfig.me; echo`
2. In Cloudflare: **behindthemission.co.za → DNS → Records → Add record**.
   - Type **A**, Name **swim**, IPv4 address: the number from step 1.
   - Proxy status: **DNS only (grey cloud)**. This lets Caddy get its certificate. It can be switched to proxied
     later, with SSL/TLS set to **Full (strict)**.
   - Save. It usually works within a few minutes. Check from any computer: `nslookup swim.behindthemission.co.za`

### 3b. Update the code on server 2

```bash
sudo -iu swimrisk bash -c 'cd /opt/swimrisk/app && git pull --ff-only && cd engine && ~/.local/bin/uv sync --frozen --no-dev'
```

### 3c. Make the first forecast

```bash
sudo mkdir -p /srv/swimrisk/www/data /srv/swimrisk/www/reports && sudo chown -R swimrisk:swimrisk /srv/swimrisk/www && sudo chmod 755 /srv/swimrisk /srv/swimrisk/www /srv/swimrisk/www/data
```

```bash
sudo cp /opt/swimrisk/app/deploy/systemd/swimrisk-forecast.* /etc/systemd/system/ && sudo systemctl daemon-reload && sudo systemctl start swimrisk-forecast.service && ls -l /srv/swimrisk/www/data
```

It takes about a minute. You should see `accuracy.json` and `forecast.json`. Then switch on the schedule:

```bash
sudo systemctl enable --now swimrisk-forecast.timer && systemctl list-timers 'swimrisk-*'
```

### 3d. Install the web server and open the web ports

```bash
sudo apt update && sudo apt install -y caddy
```

```bash
sudo cp /opt/swimrisk/app/deploy/caddy/Caddyfile /etc/caddy/Caddyfile && sudo caddy validate --config /etc/caddy/Caddyfile && sudo ufw allow 80/tcp && sudo ufw allow 443/tcp && sudo systemctl reload caddy
```

Caddy needs to read the site files. Check it can (both lines should print a file name, not "Permission denied"):

```bash
sudo -u caddy head -c 0 /opt/swimrisk/app/site/index.html && echo site ok; sudo -u caddy head -c 0 /srv/swimrisk/www/data/forecast.json && echo data ok
```

If the first says "Permission denied": `sudo chmod 755 /opt/swimrisk /opt/swimrisk/app`

### 3e. Check

Open https://swim.behindthemission.co.za on your phone. The first visit can take up to a minute while the certificate
is made. If it does not load: `sudo journalctl -u caddy --since "10 min ago" --no-pager | tail -30` and paste it to
Claude.

## Updating the code later

When Claude says there is an update:

```bash
sudo -iu swimrisk bash -c 'cd /opt/swimrisk/app && git pull --ff-only && cd engine && ~/.local/bin/uv sync --frozen --no-dev'
```

Collected files live in `/srv/swimrisk/data`, apart from the code, so updates never touch them.

## Still to come

- **Part 2. Backups:** a nightly copy of `/srv/swimrisk/data` to the foundation's Google Drive (rclone), once the
  server and engine are fully set up (Andrew, 17 December 2026). Until then, the data repository holds an off-site copy
  of the raw files.
- **Database:** PostgreSQL on the server, when the API needs more than the daily files.
- **Part 4. Monitoring:** an email to you when a job fails.

## Part 4: The page on behindthemission.co.za (server 1, WordPress)

The public page is https://behindthemission.co.za/swim/ (WordPress page 285, published 17 December 2026). Its content is
`site/wordpress-block.html`; it loads the map, styles and data from server 2, so most changes need only a `git pull` there.
When `site/assets/embed.css` or `app.js` changes, raise the `?v=` number in the page so browsers fetch the new file
(server 2 lets browsers keep assets for an hour).

- Menu: "Safe to Swim" is a top-level item in "MFOL primary", after "Our Work". "Home" was removed (the logo goes home).
- Pattern "BTM page header with breadcrumb" (blue header, no photo) is saved in WordPress for other pages;
  source `site/wordpress-page-header-pattern.html`.
- Site-wide banners (pop-down, alert bar) are hidden with one line in Appearance > Customise > Additional CSS.
- Map tiles: CARTO Basemaps (Voyager), Behind the Mission's free key, in `site/assets/app.js`. Restrict it to
  behindthemission.co.za in the CARTO dashboard. Leaflet 1.9.4 (BSD-2) is self-hosted in `site/assets/vendor/leaflet/`.
- Theme change: `wp-content/themes/mfol-rebuild/inc/abilities.php` lets the application password "Claude swim page"
  use the full REST API (backup `abilities.php.bak-claude`). A theme update overwrites it. Revoke the password when
  the work is finished (Users > Profile > Application Passwords).
