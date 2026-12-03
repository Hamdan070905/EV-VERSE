with open("D:/EVVERSE/backend/simulation/engine.py", "rb") as f:
    data = f.read()
target = b"self.total_energy_consumed = 0.0"
pos = data.find(target)
print("Found target at byte offset:", pos)
print("Bytes around target:", data[pos-30:pos+50])
