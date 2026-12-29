from app.core.security import hash_password

password = "SmartLogi123!"

hashed = hash_password(password)

print("Original password:", password)
print("Hashed password:", hashed)
print("Different:", password != hashed)