# Saauzi E-Commerce Backend

Django REST Framework backend configured for deployment on [Render](https://render.com).

## Deploy to Render (Blueprint)

1. Push this repository to GitHub/GitLab.
2. In the Render Dashboard, choose **New + -> Blueprint** and select this repository.
3. Render reads [`render.yaml`](render.yaml), provisions the PostgreSQL database (`saauzi-db`) and web service (`saauzi-backend`), runs [`build.sh`](build.sh), and starts Gunicorn.
4. In the Render service's **Environment** tab, fill in the prompted secret values:
   - `EMAIL_HOST_USER` — Gmail sender address
   - `EMAIL_HOST_PASSWORD` — Gmail App Password
   - Optional: add `CORS_ALLOWED_ORIGINS` (comma-separated frontend URLs, e.g. `https://your-app.onrender.com`) to restrict CORS instead of allowing all origins.
5. After the first deploy, open the Render Shell for `saauzi-backend` and create an admin superuser:
   ```bash
   python manage.py createsuperuser
   ```

## Manual Render Web Service Setup (Alternative)

If creating a Web Service manually instead of using Blueprints:

- **Runtime**: Python
- **Build Command**: `bash build.sh`
- **Start Command**: `gunicorn Djangofirstday.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120`
- **Health Check Path**: `/health/`
- **Environment Variables**:
  - `PYTHON_VERSION`: `3.14.7`
  - `DEBUG`: `False`
  - `SECRET_KEY`: generate a random value
  - `DATABASE_URL`: your Render PostgreSQL connection string
  - `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD`: Gmail SMTP credentials

## Notes for Production

- **Media Uploads (`Product.image`)**: Render's default container filesystem is ephemeral, so files saved to `media/` are lost on redeploy or restart. Attach a Render Persistent Disk (e.g., mounted at `/var/data/media` with `MEDIA_ROOT=/var/data/media`) or configure S3/R2 storage for persistent product images.
- **Credential Rotation**: If a real Gmail App Password was previously committed to `Djangofirstday/settings.py` in git history, revoke and regenerate that App Password in your Google Account security settings before deploying.
- **Render Free Tier**: Free web services spin down after inactivity, and free PostgreSQL databases have Render's free-tier retention/resource limits.

## Local Development

```bash
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```
## Contributors
- Samrat (owner)
- Jenish (collaborator)

## Data Models

| Model | What it stores |
|---|---|
| User | Customers with name, unique phone and email |
| Category, Product | Shop items with price, stock, image and rating |
| Cart, CartDetails | A user's cart and the items in it |
| Rating | 1 to 5 star reviews, one per user per product |
| Coupon | Discount codes with expiry and usage limit |
| Order, OrderItem | Checkout details, payment and order status |