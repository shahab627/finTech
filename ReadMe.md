# FinTech Transaction Management API

A secure Python REST API for managing financial transactions with JWT authentication, built with Django REST Framework.

## Features

- **User Authentication**: JWT-based authentication with secure password hashing
- **Transaction Management**: Create, retrieve, and delete financial transactions
- **Advanced Filtering**: Filter transactions by date range, type, and amount
- **Analytics**: Get transaction summaries with credits, debits, and balance
- **Pagination**: Efficient data retrieval with customizable pagination
- **Security**: Token-based authentication, password validation, and secure endpoints
- **Clean Architecture**: Modular structure with separate controllers, views, and utilities

## Tech Stack

- Python 3.x
- Django 4.2.7
- Django REST Framework 3.14.0
- PostgreSQL/MySQL/SQLite
- JWT Authentication (djangorestframework-simplejwt)

## Project Structure

```
fintech_api/
├── common/                      # Common utilities and middleware
│   ├── middleware.py           # JWT authentication middleware
│   └── utility.py              # Helper functions
├── users/                      # User management app
│   ├── models.py              # Custom User model
│   ├── serializers.py         # User serializers
│   ├── controller.py          # Business logic
│   ├── views.py               # API views
│   └── urls.py                # URL routing
├── transactions/              # Transaction management app
│   ├── models.py             # Transaction model
│   ├── serializers.py        # Transaction serializers
│   ├── controller.py         # Business logic
│   ├── views.py              # API views
│   └── urls.py               # URL routing
└── fintech_api/              # Project settings
    ├── settings.py           # Django settings with logger
    └── urls.py               # Main URL configuration
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd transection_system
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3
```

### 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 7. Run Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

## API Documentation

### Base URL
```
http://localhost:8000/api/v1
```

### Authentication Endpoints

#### 1. Register User
```http
POST /users/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "password_confirm": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response:**
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "id": 1,
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "date_joined": "2024-12-16T10:30:00Z"
  }
}
```

#### 2. Login User
```http
POST /users/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "user": {
      "id": 1,
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe"
    }
  }
}
```

#### 3. Get User Profile
```http
GET /users/profile
Authorization: Bearer <access_token>
```

### Transaction Endpoints

#### 1. Create Transaction
```http
POST /transactions/
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "amount": 150.50,
  "type": "credit",
  "description": "Salary deposit"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Transaction created successfully",
  "data": {
    "id": 1,
    "amount": "150.50",
    "type": "credit",
    "description": "Salary deposit",
    "timestamp": "2024-12-16T10:30:00Z",
    "user_email": "user@example.com"
  }
}
```

#### 2. List Transactions (with filters)
```http
GET /transactions/?type=credit&start_date=2024-01-01&end_date=2024-12-31&min_amount=100&max_amount=500&limit=20&offset=0
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `type`: Filter by transaction type (`credit` or `debit`)
- `start_date`: Start date (YYYY-MM-DD)
- `end_date`: End date (YYYY-MM-DD)
- `min_amount`: Minimum amount
- `max_amount`: Maximum amount
- `limit`: Number of results per page (default: 20)
- `offset`: Pagination offset (default: 0)
- `order_by`: Field to order by (default: `timestamp`)
- `order`: Order direction (`asc` or `desc`, default: `desc`)

**Response:**
```json
{
  "success": true,
  "message": "Transactions retrieved successfully",
  "data": {
    "transactions": [
      {
        "id": 1,
        "amount": "150.50",
        "type": "credit",
        "description": "Salary deposit",
        "timestamp": "2024-12-16T10:30:00Z",
        "user_email": "user@example.com"
      }
    ],
    "pagination": {
      "count": 50,
      "limit": 20,
      "offset": 0,
      "has_more": true
    }
  }
}
```

#### 3. Get Transaction Summary
```http
GET /transactions/summary
Authorization: Bearer <access_token>
```

**Response:**
```json
{
  "success": true,
  "message": "Transaction summary retrieved successfully",
  "data": {
    "total_credits": "5000.00",
    "total_debits": "2500.00",
    "current_balance": "2500.00",
    "transaction_count": 25
  }
}
```


## Sample cURL Requests

### Register User
```bash
curl -X POST http://localhost:8000/api/v1/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/api/v1/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

### Create Transaction
```bash
curl -X POST http://localhost:8000/api/v1/transactions/ \
  -H "Authorization: Bearer <your_access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 150.50,
    "type": "credit",
    "description": "Salary deposit"
  }'
```

### Get Transactions with Filters
```bash
curl -X GET "http://localhost:8000/api/v1/transactions/?type=credit&start_date=2024-01-01&limit=10" \
  -H "Authorization: Bearer <your_access_token>"
```

### Get Transaction Summary
```bash
curl -X GET http://localhost:8000/api/v1/transactions/summary \
  -H "Authorization: Bearer <your_access_token>"
```

## Technical Decisions

### 1. **Django REST Framework**
   - Chosen for its robust features, excellent documentation, and built-in serialization
   - Provides powerful authentication, permissions, and viewsets out of the box

### 2. **Custom User Model**
   - Implemented email-based authentication instead of username
   - Better suited for modern applications and FinTech requirements

### 3. **JWT Authentication**
   - Stateless authentication mechanism
   - Scalable and suitable for mobile/web applications
   - Uses `djangorestframework-simplejwt` for secure token handling

### 4. **Controller Pattern**
   - Separated business logic from views for better maintainability
   - Views handle HTTP requests/responses, controllers handle business logic
   - Makes testing and debugging easier

### 5. **Custom Middleware**
   - JWT authentication middleware for automatic user authentication
   - Reduces code duplication across views

### 6. **Decimal Fields for Currency**
   - Uses `DecimalField` for accurate financial calculations
   - Avoids floating-point precision issues

### 7. **Database Indexing**
   - Added indexes on frequently queried fields (user, timestamp, type)
   - Improves query performance for large datasets

### 8. **Colored Logging**
   - Custom colored formatter for better development experience
   - Easy identification of different log levels

### 9. **Standardized Responses**
   - Utility functions for consistent API responses
   - Easier frontend integration and error handling

## Security Features

- **Password Hashing**: Django's built-in PBKDF2 algorithm
- **JWT Tokens**: Secure token-based authentication
- **Input Validation**: Comprehensive validation using serializers
- **CORS Protection**: Configured CORS headers
- **Environment Variables**: Sensitive data stored in `.env` file
- **Permission Classes**: Route-level authentication requirements

## Testing

Run tests with (this tests all the cases for user and transaction app):
```bash
python manage.py test
```

## Docker Setup (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  web:
    build: .
    command: python manage.py runserver 0.0.0.0:8000
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    environment:
      - DEBUG=True
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=fintech_db
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres
    ports:
      - "5432:5432"
```

Run with Docker:
```bash
docker-compose up --build
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

