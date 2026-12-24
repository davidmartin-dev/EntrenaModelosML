# Installing EntrenaModelosML

> English version of [instalacion.md](../instalacion.md). If the two differ, the Spanish version is the reference. Commands, file names and settings keep their original (Spanish) names.

There are two ways of installing the platform on the school's server. Both leave the same things running: the website with HTTPS, the workers that train the models, and the backups.

- **[Classic installation](installation-classic.md)**: Apache and systemd on Debian or Ubuntu.
- **[Docker installation](installation-docker.md)**: containers with Caddy.

If the server already has Apache with other websites, MySQL without root access or ports in use, also read **[Installing on a server already in use](installation-existing-server.md)**.

To get to know the platform on a Windows PC, without a server, there is the [quick test on Windows](../prueba-windows.en.md). It is only for trying it out: it is not suitable for the classroom.

| | Classic package | Docker package |
|---|---|---|
| For whom | A Debian/Ubuntu server, dedicated or with other websites | A server that already uses Docker, or for testing |
| Web server | Apache with HTTPS | Caddy with HTTPS |
| Database | SQLite or local or external MySQL/MariaDB | SQLite or MariaDB in a container (or external MySQL) |
| Services | systemd: `entrenamodelosml-web` and `entrenamodelosml-trabajador` | containers `api`, `trabajadores`, `caddy` and `mysql` |
| Time (tested) | 2 min (SQLite, no neural networks) · 4 min (MySQL, with neural networks) | 4.5 min for the image + under 1 min to start |

The times were measured on a fresh Ubuntu 26.04, with 4 cores and a good connection. With a slow connection, the TensorFlow download (about 600 MB) is what counts most.

## Requirements

- Ubuntu 24.04 or newer, or Debian 12 or newer. Tested on Ubuntu 26.04 (Python 3.14).
- 4 GB of RAM minimum; 8 GB are recommended for neural networks and 16 GB for 30 queued projects.
- 2 cores minimum (4 or more recommended) and 10 GB free on disk, plus the data.
- Internet connection during installation. Afterwards the platform works without internet.
- Optional: an NVIDIA GPU with its driver (`nvidia-smi` must work).

**Why HTTPS is needed:** browsers only allow the camera and microphone on HTTPS pages (or on `localhost`). Without HTTPS, students cannot record audio or take photos from the browser.

## Opening the platform outside the school (NAT and HTTPS)

Normally the platform is used only inside the school network, and that is how it is installed. If students need to connect from home, the server has to be reachable from the internet. It is almost always behind the school's router (NAT), so three things are needed.

### 1. A public name

The server needs a domain pointing to the school's public IP, for example `ml.myschool.org`.

- If the school has its own domain, ask whoever manages it to create an `A` record with the public IP.
- If the public IP changes, use a dynamic DNS service that the router can update.
- You can find the public IP by visiting any "what is my IP" page from the server.

### 2. Forward the ports on the router

On the router (or the school firewall), forward **TCP ports 80 and 443** from the public IP to the server's local IP, for example `192.168.1.50`. Port 80 is needed to obtain and renew the Let's Encrypt certificate, and to send anyone who comes in through `http://` to HTTPS.

- Give the server a fixed local IP (or a DHCP reservation), so the forwarding doesn't break.
- **CGNAT:** if the provider shares the public IP between several customers, ports cannot be opened. Ask them for a public IP or use a tunnel (for example, Cloudflare Tunnel or Tailscale Funnel), which publishes the server without opening ports.
- **Inside the school:** some routers don't allow reaching their own public IP from inside (*NAT loopback* or *hairpin*). If `https://ml.myschool.org` works from home but not from the classroom, create an entry in the school DNS that points that name to the server's local IP. For testing, a line in a computer's `/etc/hosts` also works.

### 3. A real certificate

With the name and the ports ready, request a Let's Encrypt certificate. It is free and renews itself:

- Classic package: `--https letsencrypt` (see [installation-classic.md](installation-classic.md#opening-the-platform-outside-the-school)).
- Docker: `EMML_TLS=your-email` (see [installation-docker.md](installation-docker.md#opening-the-platform-outside-the-school)).

With a self-signed certificate, every browser from outside would have to accept a warning, and some phones don't allow the camera.

### Before opening it: security

- Use long passwords for teacher and administration accounts. The attempt limit (`[seguridad]` in `config.toml`) slows down anyone trying passwords.
- Turn off students creating projects with the group code if you are not going to use it: `alta_alumnado = false` in `[general]`.
- Open only ports 80 and 443. In the classic installation, with `ufw`: `sudo ufw allow OpenSSH && sudo ufw allow 80,443/tcp && sudo ufw enable`. Never open 8000, nor MySQL's 3306.
- Keep the system and the platform up to date (`sudo apt upgrade` and `actualizar.sh`, or `docker compose up -d --build`).
- Turn on the daily backup in the panel and keep copies outside the server (`copia.sh exportar`).
- Check from time to time the failed sign-ins shown in the administrator panel.
- Remember the GDPR: students' photos and voices are personal data. Set up project expiry in the panel.

## Common problems

Each manual has its own problems table: [classic](installation-classic.md#common-problems) and [Docker](installation-docker.md#common-problems). The most frequent ones in both:

- **The browser won't allow the camera or microphone:** connect through `https://`, not `http://`.
- **"The platform is not responding yet":** look at `journalctl -u entrenamodelosml-web` (classic) or `docker compose logs api` (Docker).
- **A training stays "queued":** check that the workers service is running.
- **Error 413 when importing a large .zip:** the Apache and Caddy limit is 1 GB; the platform also applies the project quota.
- **pip fails with `CERTIFICATE_VERIFY_FAILED`:** the network inspects HTTPS. Install the school certificate in the system (`/usr/local/share/ca-certificates/` and `update-ca-certificates`) and export `PIP_CERT=/etc/ssl/certs/ca-certificates.crt` before installing.

## Tests carried out (phase 8)

All tests were run on a fresh Ubuntu 26.04, in containers. For the classic package a `systemctl` substitute was used, because the test machine cannot start systemd inside a container.

| Test | Result |
|---|---|
| Classic, SQLite, no neural networks, 16 GB | Installed in 2 min. Tested `copia.sh` (create, list, export and restore), `actualizar.sh`, `desinstalar.sh`, reinstall with the data and `--purgar` |
| Classic, MySQL (MariaDB 11.8 installed by the script), with neural networks, 16 GB | Installed in 4 min. Full walkthrough in the browser |
| Docker, SQLite, 8 GB limit | Image in 4.5 min and start in 13 s. The profile detects 8 GB. Full walkthrough, backup and persistence after `down`/`up` |
| Docker, MariaDB, 16 GB | Start in 21 s. Full walkthrough and backup |

The full walkthrough is `tests/e2e/recorrido_fase8.mjs` and always goes over HTTPS:

1. The administrator created by the installer signs in.
2. An image project is created and 180 flower photos are imported.
3. Students enter the project.
4. A model is trained with MobileNet, in 35 to 45 s.
5. It is tested with a sunflower photo: the result is "girasol 100 %".

The browser console shows no errors.

The GPU variant has not been tested: the test machine has no GPU.
