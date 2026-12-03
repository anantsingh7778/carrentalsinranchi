# Car Rentals in Ranchi — Flask MVP

A Flask website for Sedan and SUV / Innova booking enquiries in Ranchi. Customers create an account, submit trip details, then choose either WhatsApp contact. Fare is confirmed manually on WhatsApp; no online fare or payment is collected.

## Included
- 18 SEO-focused service and route pages with unique title/description copy
- Customer signup/login/logout and dashboard
- Booking requests, booking history and cancellation
- Admin booking list and status management
- Sedan and SUV / Innova vehicle selection
- WhatsApp booking contact: +91 83105 24216
- Sitemap, robots.txt, canonical links and LocalBusiness-style JSON-LD
- Responsive green/white design

## Local run
1. Install Python 3.10+.
2. Create a virtual environment (recommended).
3. `pip install -r requirements.txt`
4. Set `SECRET_KEY` to a long random value.
5. `python app.py`
6. Open http://127.0.0.1:5000

SQLite is used by default for local testing.

## Make first account admin
Create an account through the website, stop the app, then run:
```bash
python -c "from app import app,db,User; c=app.app_context(); c.push(); u=User.query.filter_by(email='YOUR_EMAIL').first(); u.is_admin=True; db.session.commit(); print('Admin enabled')"
```
Replace `YOUR_EMAIL` with the account email.

## Deploy to GitHub + Vercel
1. Push this folder to a GitHub repository.
2. Import the repository into Vercel.
3. Add environment variables in Vercel:
   - `SECRET_KEY`: long random secret
   - `DATABASE_URL`: PostgreSQL connection string from Neon or another managed PostgreSQL provider
   - `COOKIE_SECURE`: `true`
4. Deploy.
5. Update the canonical and sitemap host in `templates/base.html` and `app.py` if your final custom domain differs.
6. In Search Console, verify your domain and submit `/sitemap.xml`.

**Important:** Vercel serverless storage is not persistent. Do not use the default SQLite database for production; configure managed PostgreSQL. `db.create_all()` creates missing tables but does not perform schema migrations.

## Create admin on deployed database
For a production database, use a secure one-time admin provisioning process or run a trusted local command with the same `DATABASE_URL`. Never publish admin credentials or commit `.env`.

## Before real paid trips
The business owner should verify applicable commercial vehicle registration/permits, insurance, driver eligibility and local transport requirements. This starter does not verify these.

## Limitations / production hardening
- Email verification, password reset, rate limiting, booking email notifications, payment gateway, live vehicle tracking and driver app are not included.
- Protect admin access and rotate the default secret before public launch.
- Review privacy notice and terms before collecting customer data.
- Route pages are starter content: publish route-specific pages only where the service is actually offered and add original, accurate details (don't create thin duplicate pages).
- Test all flows and deployment environment before accepting customer bookings.


## Booking options and homepage layout
- The homepage includes quick booking without login; it prepares a WhatsApp message and does not create a customer account.
- Website booking continues to use customer login, dashboard tracking and the existing database.
- The header includes Call to book and Our Fleet navigation.
- The homepage includes service tabs, fleet photos and a booking-options page.
