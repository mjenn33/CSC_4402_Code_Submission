import sqlite3
from pathlib import Path


def queryDatabase(title, sql):
    conn = sqlite3.connect("store.db")
    c = conn.cursor()

    print(f"\n--- {title} ---")
    c.execute(sql)

    print(" | ".join(column[0] for column in c.description))
    rows = c.fetchall()

    for row in rows:
        print(" | ".join(str(value) for value in row))

    if not rows:
        print("No results")

    conn.close()

def main():
    # (1) Check all brands to make sure they exist in the database
    queryDatabase("1. Every brand in the Database", """
        SELECT name
        FROM Brand
        ORDER BY name
    """)

    # (2) A display of Crocks brand shoes from most expensive to least expensive
    queryDatabase("2. All Crocks Sorted by Price", """
        SELECT shoe_ID, price
        FROM Shoe
        JOIN Brand ON Shoe.brand_ID = Brand.brand_ID
        WHERE Brand.name = 'Crocks'
        ORDER BY price
    """)

    # (3) Locate shoes that have <5 shoes left and need to be restocked
    queryDatabase("3. Locate Shoes that need Restocking", """
        SELECT Shoe_ID, stock
        FROM Inventory
        WHERE stock <= 5
        ORDER BY Shoe_ID
    """)

    # (4) Check All Customers who have purchased Shoes
    queryDatabase("4. Check the Purchases of Customers who have purchased Nike Shoes", """
        SELECT Purchase.purchase_ID, Customer.name, Brand.name, Purchase.quantity
        FROM Purchase
        JOIN Customer ON Purchase.customer_ID = Customer.customer_ID
        JOIN Shoe ON Purchase.shoe_ID = Shoe.shoe_ID
        JOIN Brand ON Shoe.brand_ID = Brand.brand_ID
        WHERE Brand.name = 'Nike'
        ORDER BY Customer.name
    """)

    # (5) Find all emails with the customer name Axel
    queryDatabase("5. Find every customer email with the first name Axel", """
        SELECT name, email
        FROM Customer
        WHERE name LIKE '%Axel%'
        ORDER BY email
    """)

    input("Press Enter to Exit")

if __name__ == "__main__":
    main()