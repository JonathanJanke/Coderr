# Coderr API

Coderr is a Django REST Framework backend for a marketplace that connects
customers with business users. Businesses publish offers, customers place
orders based on an offer detail, and customers can review businesses.

## Features

- Customer and business registration
- Token-based authentication
- Public offer browsing with filtering, search, sorting, and pagination
- Offer creation and management by business users
- Orders created from immutable offer-detail snapshots
- Order status updates and aggregate order counts
- Business reviews with one review per customer/business pair
- Comprehensive API tests for users, offers, orders, and reviews

## Technology

- Python 3.13
- Django 6.1
- Django REST Framework 3.18
- SQLite
- DRF token authentication

## Project Structure

```text
Coderr/
|-- core/          # Django settings and root URL configuration
|-- users_app/     # Custom user model, registration, and login
|-- offers_app/    # Offers and basic/standard/premium offer details
|-- orders_app/    # Customer orders and order status counts
|-- reviews_app/   # Customer reviews of business users
|-- profile_app/   # User profile data and role-specific profile lists
`-- manage.py
```

## Local Setup

### 1. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv env
.\env\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python -m venv env
source env/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

`python-dotenv` is required because the Django settings load configuration from
a `.env` file.

### 3. Configure the environment

Create a `.env` file in the repository root:

```dotenv
SECRET_KEY=replace-with-a-secure-secret-key
```

The `.env` file is ignored by Git and must not be committed.

### 4. Apply migrations

```bash
python manage.py migrate
```

### 5. Start the development server

```bash
python manage.py runserver
```

The API is available at `http://127.0.0.1:8000/api/`.

### Profiles

Profile data is stored in `profile_app` and linked one-to-one with each user.
Existing users receive profiles during migration, and newly registered users
receive one automatically.

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/profile/{user_id}/` | Authenticated | Retrieve a complete profile |
| `PATCH` | `/api/profile/{user_id}/` | Profile owner | Update profile fields |
| `GET` | `/api/profiles/business/` | Authenticated | List business profiles |
| `GET` | `/api/profiles/customer/` | Authenticated | List customer profiles |

## Authentication

Registration and login return an authentication token. Send that token with
protected requests:

```http
Authorization: Token <token>
```

The two user types are:

- `customer`: creates orders and reviews
- `business`: creates offers and updates the status of received orders

## API Overview

### Users

| Method | Endpoint | Authentication | Description |
| --- | --- | --- | --- |
| `POST` | `/api/registration/` | Public | Register a customer or business user |
| `POST` | `/api/login/` | Public | Authenticate a user and return a token |

Example registration:

```json
{
  "username": "maxmustermann",
  "email": "max.mustermann@example.com",
  "password": "SecurePass123!",
  "repeated_password": "SecurePass123!",
  "type": "customer"
}
```

### Offers

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/offers/` | Public | List and paginate offers |
| `POST` | `/api/offers/` | Business | Create an offer with three details |
| `GET` | `/api/offers/{id}/` | Authenticated | Retrieve an offer |
| `PATCH` | `/api/offers/{id}/` | Offer owner | Update an offer or selected details |
| `DELETE` | `/api/offers/{id}/` | Offer owner | Delete an offer |
| `GET` | `/api/offerdetails/{id}/` | Authenticated | Retrieve one offer detail |

Supported offer-list query parameters:

- `creator_id`
- `min_price`
- `max_delivery_time`
- `search`
- `ordering`: `updated_at` or `min_price`, optionally prefixed with `-`
- `page_size`

An offer must contain exactly one `basic`, one `standard`, and one `premium`
detail.

Example offer payload:

```json
{
  "title": "Grafikdesign-Paket",
  "image": null,
  "description": "Ein umfassendes Grafikdesign-Paket.",
  "details": [
    {
      "title": "Basic Design",
      "revisions": 2,
      "delivery_time_in_days": 5,
      "price": 100,
      "features": ["Logo Design", "Visitenkarte"],
      "offer_type": "basic"
    },
    {
      "title": "Standard Design",
      "revisions": 5,
      "delivery_time_in_days": 7,
      "price": 200,
      "features": ["Logo Design", "Visitenkarte", "Briefpapier"],
      "offer_type": "standard"
    },
    {
      "title": "Premium Design",
      "revisions": 10,
      "delivery_time_in_days": 10,
      "price": 500,
      "features": ["Logo Design", "Visitenkarte", "Briefpapier", "Flyer"],
      "offer_type": "premium"
    }
  ]
}
```

### Orders

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/orders/` | Authenticated | List orders related to the current user |
| `POST` | `/api/orders/` | Customer | Create an order from an offer detail |
| `PATCH` | `/api/orders/{id}/` | Related business | Update the order status |
| `GET` | `/api/order-count/{business_user_id}/` | Authenticated | Count in-progress orders |
| `GET` | `/api/completed-order-count/{business_user_id}/` | Authenticated | Count completed orders |

Create an order:

```json
{
  "offer_detail_id": 1
}
```

Supported status values are:

- `in_progress`
- `completed`
- `cancelled`

Order details are copied from the offer detail when the order is created. Later
changes to the offer therefore do not change an existing order.

### Reviews

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/reviews/` | Authenticated | List reviews |
| `POST` | `/api/reviews/` | Customer | Review a business user |
| `PATCH` | `/api/reviews/{id}/` | Reviewer | Update rating or description |
| `DELETE` | `/api/reviews/{id}/` | Reviewer | Delete a review |

Supported review-list query parameters:

- `business_user_id`
- `reviewer_id`
- `ordering`: `updated_at` or `rating`, optionally prefixed with `-`

Create a review:

```json
{
  "business_user": 2,
  "rating": 5,
  "description": "Sehr professioneller Service."
}
```

Ratings must be between 1 and 5. A customer can review each business user only
once.

### Platform statistics

| Method | Endpoint | Access | Description |
| --- | --- | --- | --- |
| `GET` | `/api/base-info/` | Public | Return aggregate platform counts and average rating |

## Running Tests

Run the complete test suite:

```bash
python manage.py test
```

Run one app's tests:

```bash
python manage.py test users_app
python manage.py test offers_app
python manage.py test orders_app
python manage.py test reviews_app
```

Check the Django configuration:

```bash
python manage.py check
```

## Development Notes

- Database-backed data is stored in `db.sqlite3` locally.
- Offer uploads use the `offers/` upload path. Configure `MEDIA_ROOT` and
  `MEDIA_URL` for the intended local or production storage setup.
- Migrations are committed and should be applied before starting the server.
- The project is configured as a development backend; production requires
  appropriate secret management, `DEBUG=False`, explicit allowed hosts, and a
  production database and file-storage strategy.
