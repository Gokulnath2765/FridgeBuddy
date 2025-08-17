from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime, timedelta, date
from collections import Counter

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('fridge.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            expiry_date DATE NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect('fridge.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    search_query = request.args.get('search', '').lower()
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM items').fetchall()
    conn.close()
    today = date.today()

    item_list = []
    alert_items = []
    for item in items:
        expiry_str = item['expiry_date']
        expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d").date()
        item_dict = dict(item)
        item_dict['expiry_date'] = expiry_date
        if expiry_date <= today + timedelta(days=3):
            alert_items.append(item_dict)
        item_list.append(item_dict)

    if search_query:
        item_list = [item for item in item_list if search_query in item['name'].lower() or search_query in item['category'].lower()]

    return render_template('index.html', items=item_list, today=today, alert_items=alert_items, search_query=search_query)

@app.route('/add', methods=['POST'])
def add_item():
    name = request.form['name']
    category = request.form['category']
    expiry_date = request.form['expiry_date']
    conn = get_db_connection()
    conn.execute("INSERT INTO items (name, category, expiry_date) VALUES (?, ?, ?)", (name, category, expiry_date))
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

@app.route('/delete/<int:item_id>')
def delete_item(item_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

@app.route('/stats')
def show_stats():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT category FROM items")
    categories = [row[0] for row in c.fetchall()]
    conn.close()
    counter = Counter(categories)
    labels = list(counter.keys())
    counts = list(counter.values())
    return render_template('stats.html', labels=labels, counts=counts)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
