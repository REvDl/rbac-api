# RBAC API with JWT Authentication

FastAPI-based REST API with role-based access control (RBAC), JWT authentication, and rate limiting.

## Features

- 🔐 **JWT Authentication** - Secure token-based auth
- 👥 **Role-Based Access Control** - Admin, User, Guest roles
- 🚫 **Rate Limiting** - Different limits per role (Admin: 1000/hr, User: 20/hr, Guest: 5/hr)
- 🛡️ **Security** - Protection against timing attacks, password hashing with Argon2
- 📝 **Ownership System** - Users can only access their own resources
- 🏷️ **Resource Permissions** - Public/private resource access control

## Roles & Permissions

| Role  | Permissions                     |
|-------|---------------------------------|
| Admin | read, create, update, delete    |
| User  | read, create, update            |
| Guest | read                            |

## API Endpoints

### Authentication
- `POST /register` - Register new user (User/Guest roles only)
- `POST /login` - Login and get JWT token

### Items Management
- `POST /api/items/item` - Create item (requires create permission)
- `PUT /api/items/{item_id}` - Update item (requires update permission)  
- `DELETE /api/items/{item_id}` - Delete item (requires delete permission)

### Protected Resources
- `GET /api/items/protected_resource/{username}` - Read resource
- `POST /api/items/protected_resource/{username}` - Create resource
- `PUT /api/items/protected_resource/{username}` - Update resource
- `DELETE /api/items/protected_resource/{username}` - Delete resource

## Setup

1. **Clone repository**
```bash
git clone https://github.com/REvDl/rbac-api.git
cd rbac-api

Default Users
Username	Password	Role
admin	adminpass	Admin
user	userpass	User
guest	guestpass	Guest
Technology Stack
FastAPI - Web framework

JWT - Authentication

Argon2 - Password hashing

Redis - Rate limiting storage

Pydantic - Data validation

Project Structure
rbac-api/
├── auth.py           # Authentication logic
├── config.py         # Settings and configuration
├── database.py       # In-memory data storage
├── dependencies.py   # FastAPI dependencies
├── main.py           # Application entry point
├── models.py         # Pydantic models
└── routers.py        # API routes
Development
Docs available at /docs

OpenAPI schema at /openapi.json
