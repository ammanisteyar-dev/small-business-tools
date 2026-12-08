import random

random.seed(3)

customers = ["Sara", "Omar", "Lina", "Khalid", "Noor"]
items = ["chocolate cake", "cupcakes", "cookies", "brownies", "cheesecake"]

orders = [
    "Hi, I want {a} {i1} and {b} {i2}",
    "Can I order {a} {i1} please",
    "{a} {i1}, {b} {i2} for tomorrow",
    "Hello! {a} box {i1} please",
]
chatter = ["Is it available today?", "What time do you open?", "Thank you!", "Great, see you then"]

lines = ["01/03/2024, 09:00 - Messages and calls are end-to-end encrypted. No one outside of this chat can read them."]
for n in range(30):
    day = 1 + n // 3
    hour = 9 + (n % 3) * 3
    stamp = f"{day:02d}/03/2024, {hour:02d}:{random.randint(0, 59):02d}"
    who = random.choice(customers)
    if random.random() < 0.7:
        i1, i2 = random.sample(items, 2)
        text = random.choice(orders).format(
            a=random.randint(1, 6), b=random.randint(1, 6), i1=i1, i2=i2
        )
    else:
        text = random.choice(chatter)
    lines.append(f"{stamp} - {who}: {text}")
    if random.random() < 0.4:
        lines.append(f"{stamp} - Sweet Corner: Thanks, noted!")

with open("whatsapp_chat.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print("Created whatsapp_chat.txt with", len(lines), "lines")
