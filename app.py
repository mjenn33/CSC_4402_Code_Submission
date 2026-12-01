from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)


def init_db():
    conn = sqlite3.connect("store.db")
    conn.execute("PRAGMA foreign_keys = ON")
    c = conn.cursor()

    c.execute("""
              CREATE TABLE IF NOT EXISTS Brand (
                  brand_ID INTEGER PRIMARY KEY,
                  name VARCHAR
                  )
              """)
    
    c.execute("""
              CREATE TABLE IF NOT EXISTS Shoe (
                  shoe_ID INTEGER PRIMARY KEY,
                  brand_ID INTEGER,
                  name VARCHAR,
                  size INTEGER,
                  color TEXT,
                  price DECIMAL,
                  CONSTRAINT fk_Brand FOREIGN KEY (brand_ID) REFERENCES Brand(brand_ID)
                  )
              """)

    c.execute("""
              CREATE TABLE IF NOT EXISTS Inventory (
                  shoe_ID INTEGER PRIMARY KEY,
                  stock INTEGER,
                  CONSTRAINT fk_Shoe FOREIGN KEY (shoe_ID) REFERENCES Shoe(shoe_ID)
                  )
              """)

    c.execute("""
              CREATE TABLE IF NOT EXISTS Customer (
                  customer_ID INTEGER PRIMARY KEY,
                  name TEXT,
                  email VARCHAR
                  )
              """)

    c.execute("""
              CREATE TABLE IF NOT EXISTS Purchase (
                  purchase_ID INTEGER PRIMARY KEY,
                  customer_ID INTEGER,
                  shoe_ID INTEGER,
                  quantity INTEGER,
                  price DECIMAL,
                  CONSTRAINT fk_Customer FOREIGN KEY (customer_ID) REFERENCES Customer(customer_ID),
                  CONSTRAINT fk_Shoe FOREIGN KEY (shoe_ID) REFERENCES Shoe(shoe_ID)
                  )
              """)

    conn.commit()
    c.close()
    conn.close()
    

@app.route('/')
def home():
    init_db()
    return render_template("home.html")

@app.route('/cashier')
def cashierPage():
    return render_template("cashier.html", data = fetchPurchases())

@app.route('/buy', methods=["POST"])
def attemptPurchase():
    conn = sqlite3.connect("store.db")
    c = conn.cursor()

    custEmail = str(request.form["custEmail"])
    brandName = str(request.form["brand"])
    shoeName = str(request.form["shoeName"])
    size = int(request.form["size"])
    color = str(request.form["color"])
    price = float(request.form["price"])
    quantity = int(request.form["quantity"])

    if quantity <= 0:
        return "Error: Can't buy 0 product"

    c.execute(
        """
        SELECT Inventory.stock
        FROM Inventory
        JOIN Shoe ON Inventory.shoe_ID = Shoe.shoe_ID
        JOIN Brand ON Shoe.brand_ID = Brand.brand_ID
        WHERE Brand.name = ?
            AND Shoe.name = ?
            AND Shoe.size = ?
            AND Shoe.color = ?
            AND Shoe.price = ?
        """,
        (brandName, shoeName, size, color, price),
    )
    stock = c.fetchone()

    if stock == None:
        return "Error: Shoes not found in database"
    else:
        currStock = stock[0]
        if currStock >= quantity:
            newStock = currStock - quantity
            c.execute(
                """
                INSERT INTO Purchase (customer_ID, shoe_ID, quantity, price)
                SELECT Customer.customer_ID, Shoe.shoe_ID, ?, Shoe.price
                FROM Customer
                JOIN Shoe
                JOIN Brand ON Shoe.brand_ID = Brand.brand_ID
                WHERE Customer.email = ?
                    AND Brand.name = ?
                    AND Shoe.name = ?
                    AND Shoe.size = ?
                    AND Shoe.color = ?
                    AND Shoe.price = ?
                """,
                (quantity, custEmail, brandName, shoeName, size, color, price),
            )
            c.execute(
                """
                UPDATE Inventory
                SET stock = ?
                WHERE shoe_ID IN (
                    SELECT Shoe.shoe_ID
                    FROM Shoe
                    JOIN Brand ON Shoe.brand_ID = Brand.brand_ID
                    WHERE Brand.name = ?
                        AND Shoe.name = ?
                        AND Shoe.size = ?
                        AND Shoe.color = ?
                        AND Shoe.price = ?
                )
                """,
                (newStock, brandName, shoeName, size, color, price),
            )
            conn.commit()
            c.close()
            conn.close()
            return "Shoes purchased successfully"
        elif currStock < quantity:
            c.close()
            conn.close()
            return "Error: Not enough shoes left in stock to fufill order"
        else:
            c.close()
            conn.close()
            return "Unknown Error"
        

@app.route('/getPurchases', methods=["POST"])
def fetchPurchases():
    conn = sqlite3.connect("store.db")
    c = conn.cursor()

    c.execute("SELECT * FROM Purchase")
    results = c.fetchall()
    c.close()
    conn.close()
    return results

@app.route('/stocker')
def stockerPage():
    return render_template("stocker.html")

@app.route('/updateStock', methods=["POST"])
def updateStock():
    conn = sqlite3.connect("store.db")
    c = conn.cursor()

    brandName = str(request.form["brand"])
    shoeName = str(request.form["shoeName"])
    size = int(request.form["size"])
    color = str(request.form["color"])
    price = float(request.form["price"])
    newStock = int(request.form["stock"])

    c.execute(
        """
        SELECT Inventory.stock
        FROM Inventory
        JOIN Shoe ON Inventory.shoe_ID = Shoe.shoe_ID
        JOIN Brand ON Shoe.brand_ID = Brand.brand_ID
        WHERE Brand.name = ?
            AND Shoe.name = ?
            AND Shoe.size = ?
            AND Shoe.color = ?
        """,
        (brandName, shoeName, size, color),
    )
    stock = c.fetchone()
    
    if stock == None:
        c.close()
        conn.close()
        return "Error: Shoes not found in database"
    else:
        c.execute(
            """
            UPDATE Inventory
            SET stock = ?
            WHERE shoe_ID IN (
                SELECT Shoe.shoe_ID
                FROM Shoe
                JOIN Brand ON Shoe.brand_ID = Brand.brand_ID
                WHERE Brand.name = ?
                    AND Shoe.name = ?
                    AND Shoe.size = ?
                    AND Shoe.color = ?
                    AND Shoe.price = ?
            )
            """,
            (newStock, brandName, shoeName, size, color, price),
        )
        conn.commit()
        c.close()
        conn.close()
        return "Stock updated successfully"

@app.route('/updateShoes', methods=["POST"])
def updateShoes():
    conn = sqlite3.connect("store.db")
    c = conn.cursor()
    
    brandName = str(request.form["brand"])
    shoeName = str(request.form["name"])
    size = int(request.form["size"])
    color = str(request.form["color"])
    price = float(request.form["price"])
    isAdding = (request.form["update"] == "add")
    

    c.execute("SELECT brand_ID FROM Brand WHERE name = ?", (brandName,),)
    brandIDCheck = c.fetchone()
    if(brandIDCheck == None):
        c.close()
        conn.close()
        return "Error: Brand name not found in database"
    brandID = brandIDCheck[0]

    c.execute(
        """
        SELECT Shoe.shoe_ID
        FROM Shoe
        WHERE shoe.brand_ID = ?
            AND Shoe.name = ?
            AND Shoe.size = ?
            AND Shoe.color = ?
            AND Shoe.price = ?
        """,
        (brandID, shoeName, size, color, price),
    )
    shoeIDCheck = c.fetchone()

    if isAdding:
        if shoeIDCheck != None:
            c.close()
            conn.close()
            return "Error: Shoes already exist in database"
        else:
            stock = int(request.form["stock"])

            c.execute(
                """
                INSERT INTO Shoe (brand_ID, name, size, color, price)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    brandID, 
                    shoeName, 
                    size, 
                    color, 
                    price
                ),
            )

            c.execute(
                """
                SELECT Shoe.shoe_ID
                FROM Shoe
                WHERE shoe.brand_ID = ?
                    AND Shoe.name = ?
                    AND Shoe.size = ?
                    AND Shoe.color = ?
                    AND Shoe.price = ?
                """,
                (brandID, shoeName, size, color, price),
            )
            shoeID = c.fetchone()[0]

            if shoeID == None:
                c.close()
                conn.close()
                return "Error: Shoe not found in database, Code error"

            c.execute(
                "INSERT INTO Inventory (shoe_ID, stock) VALUES (?, ?)",
                (shoeID, stock),
            )
            conn.commit()
            c.close()
            conn.close()
            return "Added Shoe Entry Successfully"
    else:
        if shoeIDCheck == None:
            return "Error: Shoe not found in database"

        shoeID = shoeIDCheck[0]
        
        c.execute("DELETE FROM Shoe WHERE shoe_ID = ?", (shoeID,))
        c.execute("DELETE FROM Inventory WHERE shoe_ID = ?", (shoeID,))

        conn.commit()
        c.close()
        conn.close()
        return "Removed Shoe Entry Successfully"
