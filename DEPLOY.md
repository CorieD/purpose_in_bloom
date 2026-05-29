# Automated Deploy Guide

This document explains how to set up GitHub Actions secrets, push images to Docker Hub, and trigger a Render deploy using their API. It assumes you already added the workflow `.github/workflows/ci-deploy.yml` in this repo.

---

## 1) GitHub Secrets (required)

Open your GitHub repository → Settings → Secrets and variables → Actions → New repository secret and add the following:

- `DOCKERHUB_USERNAME` — your Docker Hub username
- `DOCKERHUB_TOKEN` — a Docker Hub access token (create at https://hub.docker.com/settings/security)
- `RENDER_API_KEY` — Render API key (Account → API Keys)
- `RENDER_SERVICE_ID` — the Render service id (see step 3)

Notes:
- `DOCKERHUB_TOKEN` should be a read/write token created in Docker Hub (do NOT use your Docker password).
- Keep all secrets private.

## 2) Docker Hub: test push locally

Login locally and test a manual push before CI:

```bash
docker login -u YOUR_DOCKERHUB_USERNAME
docker build -t YOUR_DOCKERHUB_USERNAME/purpose-in-bloom:localtest .
docker push YOUR_DOCKERHUB_USERNAME/purpose-in-bloom:localtest
```

If that succeeds, the GitHub Actions workflow should be able to push images using `DOCKERHUB_TOKEN`.

## 3) Create a Render Web Service (recommended via UI)

The simplest approach is to create a Web Service in the Render dashboard (https://dashboard.render.com) and connect it to Docker Hub or leave it unconnected — we'll trigger deploys via image in CI.

1. In Render, click **New** → **Web Service**.
2. Choose **Docker** and select Docker Hub image or leave blank (we'll specify the image via the deploy API).
3. After creating the service, copy the service ID from the URL. Example: `https://dashboard.render.com/services/srv-abc123...` → `srv-abc123...` is the `RENDER_SERVICE_ID`.

Alternatively, list services with the API to find your ID:

```bash
curl -s -H "Authorization: Bearer $RENDER_API_KEY" \
  https://api.render.com/v1/services | jq -r '.[] | "id: \(.id) - name: \(.name)"'
```

## 4) Trigger a deploy using Render API (used by the workflow)

Once you have the image pushed by CI (for example `myuser/purpose-in-bloom:<sha>`), trigger a deploy with:

```bash
curl -X POST https://api.render.com/v1/services/$RENDER_SERVICE_ID/deploys \
  -H "Authorization: Bearer $RENDER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"image": "myuser/purpose-in-bloom:your-tag-or-sha"}'
```

Render will enqueue a deploy and return a JSON response with deploy details. The GitHub Actions workflow included in this repo uses the same approach.

## 5) Example: Full local test sequence

1. Build and tag the image locally:

```bash
docker build -t youruser/purpose-in-bloom:ci-test .
```

2. Push the image:

```bash
docker push youruser/purpose-in-bloom:ci-test
```

3. Trigger Render deploy:

```bash
export RENDER_API_KEY="<your key>"
export RENDER_SERVICE_ID="srv-..."
curl -X POST https://api.render.com/v1/services/$RENDER_SERVICE_ID/deploys \
  -H "Authorization: Bearer $RENDER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"image":"youruser/purpose-in-bloom:ci-test"}'
```

## 6) DNS / custom domain (purposeinbloom.com)

1. In Render, add a custom domain `purposeinbloom.com` in the service settings.
2. Render will provide DNS records (CNAME / A) to add at your domain registrar. Add those records and wait for propagation.
3. Render will provision TLS automatically after DNS resolves.

## 7) Troubleshooting

- If the workflow fails to push to Docker Hub: verify `DOCKERHUB_TOKEN` has push permissions.
- If Render returns 4xx/5xx: ensure the `RENDER_API_KEY` is valid and the `RENDER_SERVICE_ID` is correct.
- Use Render logs (Dashboard → Service → Events / Logs) to debug runtime errors.

---

If you want, I can:
- add a GitHub Actions step to automatically create the Render service via API (requires more fields), or
- create a Heroku alternative workflow that doesn't need Docker Hub.
