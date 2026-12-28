
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3, os, random, time
from datetime import datetime

app = Flask(__name__)
CORS(app)
DB = os.path.join(os.path.dirname(__file__), "hotel_orders.db")
DEV_MODE = True

def db():
    con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
    return con

def init_db():
    con=db()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,mobile TEXT);
    CREATE TABLE IF NOT EXISTS menu(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,description TEXT,price REAL,available INTEGER DEFAULT 1);
    CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY AUTOINCREMENT,customer_id INTEGER,order_type TEXT,address TEXT,table_no TEXT,payment_method TEXT,total REAL,status TEXT DEFAULT 'PENDING_APPROVAL',created_at TEXT);
    CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY AUTOINCREMENT,order_id INTEGER,item_id INTEGER,item_name TEXT,price REAL,qty INTEGER);
    CREATE TABLE IF NOT EXISTS otps(mobile TEXT,code TEXT,expires INTEGER);
    """)
    if con.execute("SELECT COUNT(*) FROM menu").fetchone()[0]==0:
        con.executemany("INSERT INTO menu(name,description,price) VALUES(?,?,?)",[
        ("Veg Pizza","Cheese and vegetable pizza",180),("Paneer Burger","Paneer patty burger",90),
        ("Masala Dosa","Crispy dosa with chutney",80),("Veg Biryani","Spiced rice with vegetables",140),
        ("Cold Coffee","Chilled coffee",70),("French Fries","Crispy potato fries",80)])
    con.commit(); con.close()

@app.get("/api/health")
def health(): return jsonify(ok=True,message="SmartTap Menu API running")

@app.get("/api/menu")
def get_menu():
    con=db(); rows=con.execute("SELECT * FROM menu ORDER BY id").fetchall(); con.close()
    return jsonify([dict(x) for x in rows])

@app.post("/api/menu")
def add_menu():
    d=request.json or {}
    if not d.get("name") or not d.get("price"): return jsonify(error="Name and price required"),400
    con=db(); con.execute("INSERT INTO menu(name,description,price) VALUES(?,?,?)",(d["name"],d.get("description",""),float(d["price"])))
    con.commit(); con.close(); return jsonify(message="Menu item added")

@app.post("/api/otp")
def send_otp():
    d=request.json or {}; mobile=str(d.get("mobile",""))
    if len(mobile)!=10 or not mobile.isdigit(): return jsonify(error="Enter valid 10 digit mobile number"),400
    code=str(random.randint(100000,999999)); con=db()
    con.execute("DELETE FROM otps WHERE mobile=?",(mobile,))
    con.execute("INSERT INTO otps VALUES(?,?,?)",(mobile,code,int(time.time())+300)); con.commit(); con.close()
    # Demo only: real deployment must send OTP through an SMS provider.
    return jsonify(message="Demo OTP generated. Do not use this method in production.",demo_otp=code)

@app.post("/api/verify-otp")
def verify_otp():
    d=request.json or {}; con=db()
    row=con.execute("SELECT * FROM otps WHERE mobile=? ORDER BY expires DESC LIMIT 1",(d.get("mobile",""),)).fetchone()
    ok=bool(row and row["code"]==str(d.get("otp","")) and row["expires"]>=int(time.time()))
    con.close()
    return (jsonify(verified=True) if ok else (jsonify(error="OTP incorrect or expired"),400))

@app.post("/api/orders")
def create_order():
    d=request.json or {}
    if d.get("order_type") not in ["DINE_IN","HOME_DELIVERY","TAKEAWAY"]: return jsonify(error="Invalid order type"),400
    if not d.get("mobile") or not d.get("items"): return jsonify(error="Mobile and items required"),400
    if d["order_type"]=="HOME_DELIVERY" and not d.get("address"): return jsonify(error="Delivery address required"),400
    con=db()
    customer=con.execute("SELECT id FROM customers WHERE mobile=?",(d["mobile"],)).fetchone()
    if customer: cid=customer["id"]
    else:
        cur=con.execute("INSERT INTO customers(name,mobile) VALUES(?,?)",(d.get("name","Customer"),d["mobile"])); cid=cur.lastrowid
    total=0; valid=[]
    for item in d["items"]:
        m=con.execute("SELECT * FROM menu WHERE id=? AND available=1",(item.get("id"),)).fetchone()
        if not m: con.close(); return jsonify(error="Menu item unavailable"),400
        qty=max(1,int(item.get("qty",1))); total+=m["price"]*qty; valid.append((m["id"],m["name"],m["price"],qty))
    cur=con.execute("""INSERT INTO orders(customer_id,order_type,address,table_no,payment_method,total,status,created_at)
    VALUES(?,?,?,?,?,?,?,?)""",(cid,d["order_type"],d.get("address",""),d.get("table_no",""),d.get("payment_method","Cash"),total,"PENDING_APPROVAL",datetime.now().isoformat(timespec="seconds")))
    oid=cur.lastrowid
    con.executemany("INSERT INTO order_items(order_id,item_id,item_name,price,qty) VALUES(?,?,?,?,?)",[(oid,*x) for x in valid])
    con.commit(); con.close(); return jsonify(order_id=oid,total=total,status="PENDING_APPROVAL")

@app.get("/api/orders")
def orders():
    con=db(); rows=con.execute("""SELECT o.*,c.name,c.mobile FROM orders o JOIN customers c ON c.id=o.customer_id ORDER BY o.id DESC""").fetchall()
    result=[]
    for r in rows:
        x=dict(r); x["items"]=[dict(i) for i in con.execute("SELECT item_name,price,qty FROM order_items WHERE order_id=?",(r["id"],))]
        result.append(x)
    con.close(); return jsonify(result)

@app.post("/api/orders/<int:oid>/status")
def set_status(oid):
    status=(request.json or {}).get("status")
    allowed=["APPROVED","REJECTED","PREPARING","READY","SERVED","OUT_FOR_DELIVERY","DELIVERED","PICKED_UP"]
    if status not in allowed: return jsonify(error="Invalid status"),400
    con=db(); con.execute("UPDATE orders SET status=? WHERE id=?",(status,oid)); con.commit(); con.close()
    return jsonify(message="Order status updated")

if __name__=="__main__":
    init_db()
    print("SmartTap Menu backend: http://localhost:5000")
    app.run(host="0.0.0.0",port=5000,debug=True)
