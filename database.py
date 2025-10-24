from passlib.hash import argon2


db = {
    "admin": {"password_hash": argon2.hash("adminpass"), "role": "admin"},
    "user": {"password_hash": argon2.hash("userpass"), "role": "user"},
    "guest": {"password_hash": argon2.hash("guestpass"), "role": "guest"}
}
permissions = {"admin": ["read", "create", "update", "delete"],
               "user": ["read", "create", "update"],
               "guest": ["read"]}

fake_items = ["item1", "item2", "item3"]

resources = {
    "alice": {"content": "Секретные данные Алисы", "is_public": False},
    "bob": {"content": "Публичные заметки Боба", "is_public": True},
    "admin": {"content": "Админский ресурс", "is_public": False}
}