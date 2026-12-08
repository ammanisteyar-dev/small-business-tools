import csv
import random
from datetime import date, timedelta

random.seed(7)

spend = [
    ("CARREFOUR HYPERMARKET 4471", 25, 140),
    ("UBER *TRIP", 6, 30),
    ("SHELL FUEL STATION", 20, 60),
    ("STARBUCKS COFFEE", 4, 15),
    ("NETFLIX.COM", 13, 13),
    ("AMAZON MARKETPLACE", 15, 120),
    ("ELECTRICITY BILL", 40, 90),
    ("INTERNET BILL", 35, 35),
    ("PIZZA RESTAURANT", 12, 50),
    ("RANDOM SHOP 8812", 5, 80),
]

rows = [["Date", "Description", "Amount"]]
start = date(2024, 1, 1)

for month in range(3):
    base = start + timedelta(days=30 * month)
    rows.append([base.strftime("%Y-%m-%d"), "SALARY ACME LLC", 3200.00])
    rows.append([(base + timedelta(days=2)).strftime("%Y-%m-%d"), "RENT PAYMENT", -1100.00])
    for _ in range(18):
        name, low, high = random.choice(spend)
        day = base + timedelta(days=random.randint(0, 28))
        amount = -round(random.uniform(low, high), 2)
        rows.append([day.strftime("%Y-%m-%d"), name, amount])

with open("statement.csv", "w", newline="") as f:
    csv.writer(f).writerows(rows)

print("Created statement.csv with", len(rows) - 1, "transactions")
