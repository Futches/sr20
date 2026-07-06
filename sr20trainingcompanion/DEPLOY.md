# Deploying to Render

This gets the SR20 Training Companion running on the internet, at a permanent
address you can open from your phone, tablet, or laptop.

## 1. Create a Render account

Go to [render.com](https://render.com) and sign up (email or Google — no
GitHub account needed). Free tier is fine to start.

## 2. Create the "Blueprint" deployment

1. From the Render dashboard, click **New** → **Blueprint**.
2. When asked for a repository, choose **"Public Git repository"** and paste:
   ```
   https://github.com/nqksxxhm4s-hash/RV9A
   ```
3. Set the branch to `claude/sr20-training-companion`.
4. Render will detect the `render.yaml` file in the repo and pre-fill the
   service configuration (name, Docker build, environment variables) for you.
5. You'll be asked to fill in one value it can't know on its own:
   **`ANTHROPIC_API_KEY`** — paste your Anthropic API key here (get one at
   [console.anthropic.com](https://console.anthropic.com) if you don't have
   one yet).
6. Click **Apply** / **Create**.

## 3. Wait for the first build

Render will build a Docker image (installs the backend and builds the
frontend) and start the service. The first build takes several minutes.
You can watch progress in the **Logs** tab.

## 4. Open the app

Once the deploy finishes, Render shows a URL like:

```
https://sr20-training-companion.onrender.com
```

That's your permanent address — open it from any device's browser, bookmark
it, and it's always there when you have internet access.

## Known limitations for now

- **Free tier spins down after inactivity.** If nobody uses the app for a
  while, the next visit takes 30-60 seconds to "wake up." This is normal and
  only affects the free tier.
- **Data doesn't persist across redeploys on the free tier.** Uploaded
  documents, your training log, and requirements are stored on the server's
  disk, and Render's free plan doesn't include a persistent disk — so a new
  deploy (e.g. if the code changes) wipes that data. If you start relying on
  this app day-to-day, upgrade the service to a paid plan with a **Disk**
  attached (Render dashboard → your service → Disks) so your data survives
  redeploys. This is a small monthly cost (a few dollars) and a one-click
  change — no code changes needed.

## Updating the deployed app later

Any time the code on the `claude/sr20-training-companion` branch changes,
go to the Render dashboard and click **Manual Deploy** → **Deploy latest
commit** (or enable auto-deploy in the service settings to have it happen
automatically on every push).
