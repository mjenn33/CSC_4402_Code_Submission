import sqlite3
import random

BRAND_NAMES = ["Nike", "Adidas", "New Balance", "Vans", "Crocks"]
SHOE_NAMES = ["Runner", "Trail", "Court", "Everyday", "Walker"]
COLORS = ["Black", "Grey", "White", "Red", "Blue", "Green"]
FIRST_NAMES = ["Alex", "Joseph", "Taylor", "Morgan", "Casey", "Abby", "Axel", "Maddie", "Zach", "Michaela"]
LAST_NAMES = ["Smith", "Jones", "Brown", "Garcia", "Lee", "Rodriguez"]


def populate():
    conn = sqlite3.connect("store.db")
    conn.execute("PRAGMA foreign_keys = ON")
    c = conn.cursor()

    runID = 0
    brandIDs = []
    shoeIDs = []
    custIDs = []

    for bName in BRAND_NAMES:
        c.execute(
            "INSERT INTO Brand (name) VALUES (?)",
            (bName,),
        )
        brandIDs.append(c.lastrowid)


    for i in range(50):
        runID = runID + 1
        price = (random.randint(3, 20) * 10) - .01
        stock = random.randint(0, 24)

        c.execute(
            """
            INSERT INTO Shoe (brand_ID, name, size, color, price)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                random.choice(brandIDs), 
                random.choice(SHOE_NAMES), 
                random.randint(1, 16), 
                random.choice(COLORS), 
                price
            ),
        )
        lastShoeID = c.lastrowid
        shoeIDs.append({
            "id": lastShoeID,
            "price": price,
            "stock": stock,
        })
        

        c.execute(
            "INSERT INTO Inventory (shoe_ID, stock) VALUES (?, ?)",
            (lastShoeID, stock),
        )

        firstName = random.choice(FIRST_NAMES)
        lastName = random.choice(LAST_NAMES)
        email = firstName[:1] + "." + lastName + str(runID) + "@domain.com"
        c.execute(
            "INSERT INTO Customer (name, email) VALUES (?, ?)",
            (firstName + " " + lastName, email),
        )
        custIDs.append(c.lastrowid)

    for i in range(50):

        shoeID = random.randint(0, 49)

        c.execute(
            """
            INSERT INTO Purchase (customer_ID, shoe_ID, quantity, price)
            VALUES (?, ?, ?, ?)
            """,
            (
                random.choice(custIDs), 
                shoeIDs[shoeID]["id"], 
                random.randint(1, 3), 
                shoeIDs[shoeID]["price"]),
        )
    conn.commit()
    conn.close()
    

if __name__ == "__main__":
    populate()
