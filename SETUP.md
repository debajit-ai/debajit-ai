# Setup Guide — Profile Telemetry Automation

Your profile uses a scheduled GitHub Action ([`.github/workflows/update-profile.yml`](.github/workflows/update-profile.yml)) and [`scripts/generate_stats.mjs`](scripts/generate_stats.mjs) to query the GitHub GraphQL API daily and regenerate the Engineering Command Center and Featured Repository SVGs in `/assets`.

## 1. Add the Fine-Grained Personal Access Token (`GH_STATS_TOKEN`)

Using a fine-grained PAT lets the workflow read accurate contribution metrics across both public and private repositories (whereas the default `GITHUB_TOKEN` only sees public profile data).

1. Open **GitHub Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token**.
2. Name it e.g. `debajit-profile-stats` and set an expiration (e.g. 90 days or 1 year).
3. Under **Repository access**, select **All repositories** (so read-only GraphQL contribution/language totals include all owned repos).
4. Under **Permissions → Repository permissions**, grant **Read-only** access to:
   - **Contents** (for repo languages/metadata)
   - **Metadata** (enabled automatically)
5. Under **Permissions → Account permissions**, grant **Read-only** access to any profile/follower metadata if shown, then generate and copy the token.
6. Go to **`debajit-ai/debajit-ai` → Settings → Secrets and variables → Actions → New repository secret**:
   - **Name:** `GH_STATS_TOKEN`
   - **Secret:** paste the fine-grained PAT.

> Note: Ensure **GitHub Profile → Contribution settings → Private contributions** is enabled if you want private activity reflected in your contribution total and heatmap.

## 2. Ensure `main` Has This Branch & Trigger the First Run

GitHub renders `README.md` and runs scheduled `cron` workflows only from the repository's default branch (`main`).

1. Merge `profile-v4` into `main` (via Pull Request or fast-forward merge) and push `main` to `origin`.
2. Open **`debajit-ai/debajit-ai` → Actions → Update Profile Command Center**.
3. Click **Run workflow** → select `main` → click **Run workflow**.

The workflow will query GraphQL and update `profile-3d-contrib/profile-royal-dark.svg`, `profile-3d-contrib/profile-royal-light.svg`, `assets/stats-overview-*.svg`, `assets/stats-heatmap-*.svg`, `assets/repo-card-*.svg`, and the `FEATURED_REPOS` block in `README.md` only when changes exist.
