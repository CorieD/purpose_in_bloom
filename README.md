# Purpose in Bloom

A Flask web application for Purpose in Bloom by Michelle.

## Local Development

1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

2. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   python run.py
   ```

5. Open your browser to `http://localhost:5000`

## Deployment

### Heroku

1. Create a Heroku app
2. Push your code to Heroku
3. The Procfile will handle the deployment

### Docker

1. Build the Docker image:
   ```bash
   docker build -t purpose-in-bloom .
   ```

2. Run the container with environment variables from `.env`:
   ```bash
   docker run --env-file .env -p 5000:5000 purpose-in-bloom
   ```

3. Or use Docker Compose:
   ```bash
   docker compose up --build
   ```

4. Open your browser to:
   ```bash
   http://localhost:5000
   ```

> If you want this to be publicly accessible, run the container on a public server or cloud host, and make sure the host firewall/port forwarding allows incoming traffic to port `5000`.

### Security notes

- **Set `SECRET_KEY`** in your production environment; never commit real secrets to the repo.
- **Enable HTTPS/TLS** in front of the container (reverse proxy, load balancer, or platform-managed TLS).
- **CSRF protection** is enabled; ensure forms send the CSRF token and keep `SESSION_COOKIE_SECURE` true in production.

## Automated deploy (GitHub -> Docker Hub -> Render)

1. Create a GitHub repository and push your code.
2. Create accounts and set up these services:
   - Docker Hub (for container registry)
   - Render (for managed host with TLS and custom domain)
3. In your GitHub repository, add these Secrets (Settings → Secrets → Actions):
   - `DOCKERHUB_USERNAME` — your Docker Hub username
   - `DOCKERHUB_TOKEN` — a Docker Hub access token (not your password)
   - `RENDER_API_KEY` — an API key from Render (Account → API Keys)
   - `RENDER_SERVICE_ID` — the Render service id (create a Web Service on Render first)
4. The included GitHub Actions workflow `.github/workflows/ci-deploy.yml` will build and push the image, then trigger a Render deploy.

### Domain and DNS (example: purposeinbloom.com)

1. Buy the domain from a registrar (Namecheap, GoDaddy, Google Domains, etc.).
2. In Render, open your service and add a custom domain `purposeinbloom.com`.
3. Render will show the DNS records to add — typically a CNAME for the `www` subdomain and an A/ALIAS or CNAME for the root. Add those at your registrar.
4. Render provisions HTTPS automatically once DNS is set and propagated.

If you prefer a different host (Heroku, Fly, DigitalOcean), I can provide an alternative workflow.

### Other Platforms

The app is configured to run on any WSGI server. Use `gunicorn wsgi:app` for production.