# Server setup, part 1: the daily collector

For Andrew. No software experience needed: copy each command exactly, one at a time, and check that the result looks
like the example. If anything looks different, stop and send Claude what you saw (never passwords or keys).

**Why first?** The city shows only its latest results and replaces its sheet each week. Every day without a collector
is a day of results lost for good. This part makes server 1 save them twice a day and download the weather data. The
website, database and backups come in later parts.

**Time needed:** about an hour. **Cost:** nothing beyond the servers.

## What you need

- Server 1's address (an IP like `203.0.113.10`) and its root login, as your provider gave them.
- A computer with a terminal: on a Mac, open **Terminal** (Applications → Utilities).
- Your GitHub login, to add a read-only key for the server.

Throughout, `SERVER1` means server 1's address: type the real address in its place.

## Step 1. Log in and check the system

From your Mac's terminal:

```bash
ssh root@SERVER1
```

The first time, it asks "Are you sure you want to continue connecting?". Type `yes`. Then give the root password
your provider sent. Once you are in, the line starts with something like `root@...:~#`. Run:

```bash
cat /etc/os-release | head -3; df -h / | tail -1; nproc; free -h | head -2
```

**Send Claude the output.** This guide is written for **Ubuntu 24.04** or **Debian 12**. If yours is different,
wait for adjusted steps.

## Step 2. Updates, firewall and automatic security fixes

```bash
apt update && apt -y full-upgrade
```

```bash
apt -y install git curl ufw fail2ban unattended-upgrades
```

```bash
dpkg-reconfigure -f noninteractive unattended-upgrades
```

```bash
ufw allow OpenSSH && ufw --force enable && ufw status
```

The last line should show `Status: active` and `OpenSSH ALLOW`. Only SSH is open for now; the website will open ports
80 and 443 in a later part. fail2ban blocks addresses that keep guessing passwords.

```bash
timedatectl set-timezone UTC && timedatectl | grep "Time zone"
```

The server keeps time in UTC; the engine converts to South African time itself.

## Step 3. Log in with a key instead of a password (strongly advised)

Passwords can be guessed; keys cannot. On **your Mac** (open a second terminal window, not the server), check for a
key:

```bash
ls ~/.ssh/id_ed25519.pub
```

If it says "No such file", make one. Press Enter at each question, or set a passphrase you will remember:

```bash
ssh-keygen -t ed25519
```

Copy it to the server:

```bash
ssh-copy-id root@SERVER1
```

Test it: `ssh root@SERVER1` should now log you in without asking for the server password.

**Only after that test works**, switch off password logins. Run this on the server:

```bash
printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitRootLogin prohibit-password\n' > /etc/ssh/sshd_config.d/10-keys-only.conf && sshd -t && systemctl reload ssh
```

Keep your current login open, and check from a **new** Mac terminal that `ssh root@SERVER1` still works. If it doesn't,
use the still-open window to undo with `rm /etc/ssh/sshd_config.d/10-keys-only.conf && systemctl reload ssh`.

## Step 4. A separate account for the engine

The engine never runs as root:

```bash
useradd --system --create-home --home-dir /home/swimrisk --shell /bin/bash swimrisk
```

```bash
mkdir -p /opt/swimrisk /srv/swimrisk/data && chown swimrisk:swimrisk /opt/swimrisk /srv/swimrisk/data
```

## Step 5. Let the server read the code (read-only)

The repository is private, so the server needs its own key, which can only read.

```bash
sudo -u swimrisk ssh-keygen -t ed25519 -N "" -f /home/swimrisk/.ssh/id_ed25519 -C "server1-read-only"
```

```bash
cat /home/swimrisk/.ssh/id_ed25519.pub
```

Copy the line it prints (it starts with `ssh-ed25519`). On GitHub, open the repository
**behindthemissionfoundation/durban-beach-quality**, then **Settings → Deploy keys → Add deploy key**:

- Title: `server1 read-only`.
- Paste the line.
- Leave **"Allow write access" unticked**.
- Click **Add key**.

This line is a public key, so it is safe to paste into GitHub. The private half never leaves the server.

## Step 6. Install the engine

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

This installs Python and the engine's parts. It takes a few minutes. Next, copy the archive into the data folder.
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

## Step 7. Switch on the schedule

As root again:

```bash
cp /opt/swimrisk/app/deploy/systemd/swimrisk-* /etc/systemd/system/ && systemctl daemon-reload
```

```bash
systemctl enable --now swimrisk-collect.timer swimrisk-inputs.timer && systemctl list-timers 'swimrisk-*'
```

You should see two timers with their next run times (in UTC):

- **Results:** collected at 06:35 and 18:35 South African time.
- **Weather data:** downloaded once a day.

At first, the weather download stops each day when it hits the free daily allowance. That is normal: it carries on the
next day until the history is complete.

## Step 8. Check it worked (the next day)

```bash
journalctl -u swimrisk-collect --since yesterday --no-pager | tail -20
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

- **Part 2. Backups:** server 2 copies `/srv/swimrisk/data` every night. Raw files never change, so this is a simple
  copy. Collected files also need to reach the project's development copy: the options are a private data repository
  the server pushes to, or a nightly copy we fetch. Claude will ask before setting up either.
- **Part 3. Database and website:** PostgreSQL, the private website behind HTTPS (Caddy), and a login so only you and
  reviewers see it.
- **Part 4. Monitoring:** an email to you when a job fails.
