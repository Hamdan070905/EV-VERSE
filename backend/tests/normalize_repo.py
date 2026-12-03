with open("D:/EVVERSE/backend/database/repository.py", "rb") as f:
    content = f.read()
content = content.replace(b"\r\n", b"\n")
with open("D:/EVVERSE/backend/database/repository.py", "wb") as f:
    f.write(content)
print("Normalized line endings in repository.py")
