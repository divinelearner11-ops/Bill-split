import mysql.connector
from decimal import Decimal, ROUND_HALF_UP

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Sury@123",
    database="bill_split"
)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    person VARCHAR(50) PRIMARY KEY,
    amount DECIMAL(10,2) NOT NULL
)
""")


# Utility

def round2(x):
    return float(Decimal(x).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


# Add / Update Expense

def add_expense():
    name = input("Enter name: ").strip()

    if not name:
        print("Invalid name!")
        return

    try:
        amt = float(input("Enter amount: "))
        if amt < 0:
            print("Amount cannot be negative")
            return
    except:
        print("Invalid amount!")
        return

    # Check if exists
    cursor.execute("SELECT amount FROM expenses WHERE person=%s", (name,))
    result = cursor.fetchone()

    if result:
        new_amt = result[0] + amt
        cursor.execute("UPDATE expenses SET amount=%s WHERE person=%s", (new_amt, name))
        print("Updated existing person")
    else:
        cursor.execute("INSERT INTO expenses(person, amount) VALUES(%s,%s)", (name, amt))
        print("Added new person")

    conn.commit()



# Show Data

def show_all():
    cursor.execute("SELECT * FROM expenses")
    data = cursor.fetchall()

    if not data:
        
        print("No data")
        return

    print("\n--- Expenses ---")
    for p, amt in data:
        print(f"{p}: ₹{amt}")



# Settlement Logic

def settle():
    cursor.execute("SELECT person, amount FROM expenses")
    data = cursor.fetchall()

    if len(data) < 2:
        print("Need at least 2 people")
        return

    total = sum(float(x[1]) for x in data)
    n = len(data)
    share = round2(total / n)

    balances = []

    for person, amt in data:
        bal = round2(float(amt) - share)
        balances.append([person, bal])

    givers = []
    takers = []

    for p, bal in balances:
        if bal < 0:
            givers.append([p, -bal])
        elif bal > 0:
            takers.append([p, bal])

    # Sort for stability
    givers.sort(key=lambda x: x[1])
    takers.sort(key=lambda x: x[1], reverse=True)

    print(f"\nTotal: ₹{total}")
    print(f"Each should pay: ₹{share}")

    print("\n--- Settlements ---")

    i, j = 0, 0
    while i < len(givers) and j < len(takers):
        give = round2(min(givers[i][1], takers[j][1]))

        if give == 0:
            break

        print(f"{givers[i][0]} pays {takers[j][0]}: ₹{give}")

        givers[i][1] = round2(givers[i][1] - give)
        takers[j][1] = round2(takers[j][1] - give)

        if givers[i][1] == 0:
            i += 1
        if takers[j][1] == 0:
            j += 1



# Delete Person

def delete_person():
    name = input("Enter name to delete: ")

    cursor.execute("DELETE FROM expenses WHERE person=%s", (name,))
    conn.commit()

    if cursor.rowcount:
        print("Deleted")
    else:
        print("Person not found")



# Reset Table

def reset():
    confirm = input("Are you sure? (yes/no): ")
    if confirm.lower() == "yes":
        cursor.execute("DELETE FROM expenses")
        conn.commit()
        print("All data cleared")



# Menu

while True:
    print("\n--- Bill Split System ---")
    print("1. Add / Update Expense")
    print("2. Show All")
    print("3. Settle")
    print("4. Delete Person")
    print("5. Reset")
    print("6. Exit")

    try:
        ch = int(input("Choice: "))
    except:
        print("Invalid input")
        continue

    if ch == 1:
        add_expense()
    elif ch == 2:
        show_all()
    elif ch == 3:
        settle()
    elif ch == 4:
        delete_person()
    elif ch == 5:
        reset()
    elif ch == 6:
        break
    else:
        print("Invalid choice")