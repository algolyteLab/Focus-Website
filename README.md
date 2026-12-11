# Focus CFS local website and CMS

Captured from https://www.focus.co.ke/ on 26 November 2026. The archive includes all 21 pages in the public sitemap, two public redirects, the published HTML, the stylesheets and the browser JavaScript.

## Run with Docker

From the extracted `fouces-archive` folder, with Docker running:

```sh
docker compose up -d --build --wait
docker compose logs app
```

| Version | Website | Staff CMS |
| --- | --- | --- |
| Original archive | http://127.0.0.1:8422/ | http://127.0.0.1:8422/admin |
| Redesign | http://127.0.0.1:8423/ | http://127.0.0.1:8423/admin |

The `app` and `redesign` services start from the same captured content. The redesign introduces a new homepage and service directory, with shared navigation and footer around the captured detail pages. Both services fetch the original Focus CFS assets on first start and publish their HTTP ports on localhost.

### Deploy the redesign with Coolify

`compose.coolify.yaml` deploys only the redesign (container port 8423) behind Coolify's HTTPS proxy. See [COOLIFY.md](COOLIFY.md) for DNS, domain, environment and CMS seeding steps.

The original archive keeps its CMS accounts, edits, uploaded images and asset cache in `focus-data`. The redesign uses its own `focus-redesign-data` volume, so you can try CMS changes independently. Use `docker compose down` to stop both containers while keeping the volumes. To change the local ports, set `FOCUS_PORT` or `FOCUS_REDESIGN_PORT`. Set `FOCUS_OFFLINE=1` to start both using the bundled and cached assets.

### Develop with Compose Watch

Run both sites in watch mode from the project folder:

```sh
docker compose -f compose.yaml -f compose.watch.yaml up --build --watch
```

Append `app` or `redesign` to watch just one service. Changes under `site/` sync into the running containers. Refresh the browser to see them. Changes to Python files or `manifest.json` restart the servers, and changes to the Dockerfile rebuild the images. A server restart signs you out of the CMS because sessions live in memory.

### Bring over existing standalone CMS data

If you already have a `.focus-local.sqlite3` in this folder, close the standalone launcher and import it before starting the Docker app for the first time. From this folder, run:

```sh
docker compose run --rm --build -v "${PWD}:/previous:ro" app python -c "from pathlib import Path; import shutil; src=Path('/previous/.focus-local.sqlite3'); dest=Path('/data/.focus-local.sqlite3'); shutil.copyfileobj(src.open('rb'), dest.open('xb'))"
```

The import creates the database in a fresh Docker volume and preserves the original file. Then start the Docker app using the commands above.

## Run with the Windows launcher

1. Extract the ZIP if you downloaded it.
2. Double-click `launch.cmd` on Windows. The launcher uses Python 3 and opens the site at `http://127.0.0.1:8422/`.
3. Keep the terminal open while you browse. Press `Ctrl+C` in the terminal to stop the server.

## Open the CMS

Go to `http://127.0.0.1:8422/admin` or click **Staff sign-in** in the public footer. If you are updating an existing copy, rebuild it from your existing Compose project folder to keep using the same volume. The update creates the account tables in the existing CMS database.

For a new database, seed the first Super Admin from an interactive terminal. With Docker running, use:

```sh
docker compose exec app python serve.py --data-dir /data --seed-admin
```

For the redesign CMS, run `docker compose exec redesign python serve.py --data-dir /data --seed-admin`. For the standalone Windows installation, run `launch.cmd --seed-admin` from the project directory.

Enter a name, email and password of at least 12 characters. The password prompt hides input, and the database stores a salted password hash. Sign in with that email and password. Existing CMS accounts can sign in with their current credentials and skip seeding.

As Super Admin, open **Users** to add users, assign roles, reset their passwords or disable accounts. All users can change their own password under **My account**.

Content Managers can publish site content. Editors can save and preview drafts. Sales Managers and Analysts have access to the lead and analytics sections, respectively. Changes made by signed-in users are attributed to their email in the audit log.

## Publish a service

1. Open **Services** and expand **New service**.
2. Add a title, short summary, page content, and an image. Upload a JPG, PNG, or WebP up to 8 MB, or select a photo from **Media**. Add alt text for the photo. The CMS generates a URL slug if you leave it blank.
3. Choose **Save draft** to keep the content private. Expand the saved record and use **Preview editor content** to see it while signed in.
4. Choose **Publish** to add the service page, its listing, image, and sitemap entry. **Unpublish** removes the public copy and keeps the content in the editor. Draft edits to an already published service leave the last published copy visible.

## Manage the site

- Edit the homepage headline, description and photograph. Publish services, photos, facilities, homepage statistics, news, vacancies, FAQs, and general pages.
- Use **Navigation** to add, rename, retarget, or hide header links. Use **SEO** to edit the archive pages' titles and descriptions, or use the search metadata fields on a CMS record.
- **Media** holds uploaded images for reuse and lets you delete unused uploads. Uploaded images attached only to drafts require sign-in to view.
- **Audit log** records CMS changes. The SQLite file `.focus-local.sqlite3` holds drafts, published versions, and uploaded photos outside the public directory. The ZIP contains the app and captured website files. Your local edits are stored in the database next to the launcher.

This CMS publishes to the local site. The lead and reporting screens use demonstration data. The production backend and its data are separate.

The first launch downloads the original photos, logos, icons and fonts recorded in `manifest.json`. An internet connection is needed for that download. Check the terminal for the asset count or any failed URLs. Later launches keep the existing copies and retry missing files. For an offline session after the downloads finish, use `launch.cmd --offline`. On macOS or Linux, use `python3 serve.py` from the archive folder.

## What the archive covers

- Home, About, Facilities, Sustainability, Careers, News, Contact, FAQs, Quote, Shipment Enquiry, Privacy and Terms, and the services index and eight service pages.
- The quote, enquiry and contact forms are available as read-only previews. The local server does not accept submissions.
- The OpenStreetMap embed and external links need an internet connection.

`site/` contains the HTML and frontend assets. `manifest.json` lists the original page and asset URLs alongside their local paths. Use the launcher to browse the archived routes and images.
