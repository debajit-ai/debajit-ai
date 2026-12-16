# Setup Guide — `debajit-ai/debajit-ai`

## 1. Create / Activate the Profile Repository

GitHub displays `README.md` on your profile page from the default branch (`main`) of the special repository matching your username: **`debajit-ai/debajit-ai`**.

1. If the repo does not exist yet, create a **Public** repository named `debajit-ai` under your `debajit-ai` account.
2. Push or merge this branch (`profile-v5-crimson`) into `main`.

## 2. Enable GitHub Actions Write Permissions

The scheduled workflow ([`.github/workflows/update-profile.yml`](.github/workflows/update-profile.yml)) uses GitHub's built-in `GITHUB_TOKEN` (no extra secret required for public stats) to query the GraphQL API every 6 hours and commit updated SVGs into `/assets`.

1. Open **`debajit-ai/debajit-ai` → Settings → Actions → General**.
2. Scroll to **Workflow permissions**, select **Read and write permissions**, and click **Save**.
3. *(Optional)* To include private repository activity in your stats and heatmap, enable **Include private contributions on my profile** under GitHub Profile settings, or add a read-only fine-grained PAT as a repository secret named `GH_STATS_TOKEN`.

## 3. Replace `<!-- TODO -->` Placeholders & Regenerate Avatar (Optional)

- **Links:** Search `README.md` for `<!-- TODO` and insert your LinkedIn and Instagram URLs.
- **Taglines / Stack:** Edit `HERO_TAGLINES` or stack items in [`scripts/build_static.py`](scripts/build_static.py), then run:
  ```bash
  pip install pillow
  python scripts/avatar_to_svg.py
  python scripts/build_static.py
  ```
  (Replace `assets/avatar-source.jpg` any time you want a new pixelated red portrait.)

## 4. Trigger the First Workflow Run

1. Open **`debajit-ai/debajit-ai` → Actions → Update Profile Telemetry**.
2. Click **Run workflow** → choose `main` → click **Run workflow**.

The script [`scripts/generate.py`](scripts/generate.py) uses only the Python standard library and refreshes `assets/stats.svg`, `assets/languages.svg`, `assets/streak.svg`, `assets/project-*.svg`, and the `PROJECTS` links in `README.md` whenever values change.
