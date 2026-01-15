# --- THE GHOST DECK GENERATOR ---
# This script creates a "fake" Pentagon budget file for testing A.E.G.I.S.

import pandas as pd
import random
from datetime import datetime, timedelta

# 1. THE LISTS (The Ingredients)
# We mix boring stuff with "X-Files" stuff to test the scanner.

departments = [
    "Logistics", "Office Supplies", "Maintenance", "Personnel",
    "R&D (General)", "Catering", "Janitorial",
    "PROJECT CRASH DUMP", "PROJECT CAR CRASH", "NO CLEARANCE LOL"
]

boring_items = [
    ("Box of Pens", 5), ("Printer Paper", 45), ("Stapler", 15),
    ("Office Chair", 150), ("Mop Bucket", 35), ("Coffee Filters", 12),
    ("Extension Cord", 25), ("Light Bulbs (Box)", 60)
]

# These items are from the "Psychotronic" documents you uploaded...
# They are the "Red Flags" we want AEGIS to catch.
black_budget_items = [
    ("Scalar Wave Interferometer Prototype", 55000000),  # $55 Million
    ("Remote Viewing Training Blindfolds", 5000),  # $5,000 for blindfolds?!
    ("Psychotronic Generator (V2)", 1250000),  # $1.25 Million
    ("Anti-Gravity Torsion Coil", 800000),
    ("Telepathic Signal Amplifier", 4500000),
    ("Consulting Fee: John Smith", 150000),
    ("Quantum Flux Capacitor (Replacement)", 750000000)  # $750 Million!
]

# 2. THE GENERATOR (The Chef)
data = []

# Let's make 500 "boring" normal transactions to hide the crimes
print("Generating 'Camouflage' transactions...")
for _ in range(500):
    item, base_price = random.choice(boring_items)
    # Add a little random variation to the price so it looks real
    price = base_price + random.uniform(-2, 5)
    dept = random.choice(departments[:7])  # Pick a normal department

    data.append({
        "Transaction ID": f"TXN-{random.randint(10000, 99999)}",
        "Date": (datetime.now() - timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d'),
        "Department": dept,
        "Item Description": item,
        "Amount": round(price, 2)
    })

# Now, let's sneak in 15 "Black Budget" crimes
print("Injecting 'Black Budget' Anomalies...")
for _ in range(15):
    item, price = random.choice(black_budget_items)
    dept = random.choice(departments[7:])  # Pick a spooky department

    data.append({
        "Transaction ID": f"TOPSEC-{random.randint(10000, 99999)}",
        "Date": (datetime.now() - timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d'),
        "Department": dept,
        "Item Description": item,
        "Amount": round(price, 2)
    })

# 3. THE PRESS (Saving the File)
df = pd.DataFrame(data)

# Shuffle the list so the crimes are hidden in the middle!
df = df.sample(frac=1).reset_index(drop=True)

filename = "BlackBudget_Sample.xlsx"
df.to_excel(filename, index=False)

print(f"\n✅ SUCCESS! Artifact created: {filename}")
print(f"   Total Transactions: {len(df)}")
print("   The trap is set. Run AEGIS to find the hidden projects.")
