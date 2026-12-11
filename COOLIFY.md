# Deploy the redesign on a VPS with Coolify

This deploys only the redesigned site from `compose.coolify.yaml`. The service listens on container port **8423** and keeps its CMS database and downloaded assets in the `focus-redesign-data` volume.

## 1. Prerequisites

- A VPS with Coolify installed (server reachable, proxy configured).
- The repository pushed to GitHub: `https://github.com/algolyteLab/Focus-Website.git`.
- A DNS **A/AAAA record** for the domain you want, pointing at the VPS.

## 2. Create the DNS record

In your DNS provider, add:

| Type | Name | Value |
| --- | --- | --- |
| A | `focus` (or `@`) | your VPS IPv4 |

Wait for the record to resolve before enabling HTTPS in Coolify.

## 3. Create the resource in Coolify

1. Open your **Project** and choose **+ New**.
2. Choose **Public Repository** (or your Git App) and enter the repository URL.
3. Set **Build Pack** to **Docker Compose**.
4. Set:
   - **Base Directory**: `/`
   - **Docker Compose Location**: `/compose.coolify.yaml`
5. Save, then open **Environment Variables** and add:

   | Name | Value |
   | --- | --- |
   | `FOCUS_PUBLIC_URL` | `https://focus.your-domain.com` |
   | `FOCUS_OFFLINE` | `0` |

   `FOCUS_PUBLIC_URL` must be the public HTTPS URL **without** the internal port. It enables the `/admin` CMS behind the proxy, secure cookies, and correct sitemap URLs. The Compose file marks it as required, so deployment waits until it is set.

## 4. Add the domain

1. Open the **Domains** tab for the resource.
2. Choose **Add domain**.
3. Select the **redesign** service.
4. Enter the domain **including the internal port**, for example:

   ```text
   https://focus.your-domain.com:8423
   ```

   The `:8423` tells the Coolify proxy which container port to reach. The public URL stays `https://focus.your-domain.com`.
5. Save and enable HTTPS.

## 5. Deploy

Choose **Deploy** and watch **Deployment Logs**. The image builds from the repo `Dockerfile`, then the container starts with:

```text
python serve.py --bind 0.0.0.0 --data-dir /data --asset-cache /data/assets --no-open
```

On the first start the server downloads the 19 original image/font files that are not bundled in `site/`. This needs outbound internet and can take a minute. Later starts reuse the copies in `/data/assets`.

Check **Runtime Logs** for:

```text
Focus CFS redesign is ready at https://focus.your-domain.com/
Admin: https://focus.your-domain.com/admin
```

If you see that URL, the container picked up `FOCUS_PUBLIC_URL` correctly.

## 6. Seed the first CMS administrator

The CMS starts with no accounts. Create the first Super Admin with an interactive terminal once:

**Option A – Coolify terminal**

1. Open the resource → **Terminal** (or the container terminal for the `redesign` service).
2. Run:

   ```sh
   python serve.py --data-dir /data --seed-admin
   ```

3. Enter a name, email, and a password of at least 12 characters.

**Option B – SSH into the VPS**

```sh
docker ps --format '{{.Names}}' | grep redesign
docker exec -it <container-name> python serve.py --data-dir /data --seed-admin
```

Then sign in at `https://focus.your-domain.com/admin` or via **Staff sign-in** in the footer. The account and any CMS changes live in the `focus-redesign-data` volume.

## 7. Verify

- `https://focus.your-domain.com/` loads the redesigned homepage.
- `/services` and a service detail page load.
- `/admin/login` returns the sign-in page (not `421 Misdirected Request`).
- `https://focus.your-domain.com/sitemap.xml` lists your public domain.
- Refreshing after sign-in keeps the session (secure cookie is set over HTTPS).

## Updating the site

Push to the branch Coolify watches and select **Deploy**. The named volume survives redeploys, so CMS content and uploaded media persist. Do not delete the `focus-redesign-data` volume unless you intend to wipe the CMS database.

## Local test of the same stack

```sh
FOCUS_PUBLIC_URL=http://localhost:8423 docker compose -f compose.coolify.yaml up --build
```

Open `http://localhost:8423/`. `Secure` cookies are only enabled for `https://` public URLs.

## Troubleshooting

- **Domain shows "No Available Server"** – check the domain value includes `:8423`, and the container is healthy (`/healthz`).
- **`421 Misdirected Request` on `/admin`** – `FOCUS_PUBLIC_URL` does not match the domain in the browser. Set it to the exact public origin (scheme + host, no trailing slash) and redeploy.
- **Images missing** – the first-start download failed. Check outbound network in Runtime Logs, or set `FOCUS_OFFLINE=1` to serve only bundled files.
- **"Choose either --seed-admin..."** – run `--seed-admin` without `--sync-only`/`--offline`.
