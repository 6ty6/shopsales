from flask import Flask, render_template_string, request
import sqlite3
import os

app = Flask(__name__)

# On Render, attach a persistent disk mounted at /var/data (see render.yaml)
# so the SQLite file survives deploys/restarts. Falls back to local file
# for development.
DB_PATH = os.environ.get("DB_PATH", "sales.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            total REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


init_db()

BASE_STYLE = """
<style>
    :root {
        --bg: #0a0d0c;
        --panel-header: #0c1815;
        --card: #1a1d1c;
        --card-border: #2c302f;
        --input-bg: #232726;
        --input-border: #3a3f3d;
        --text-primary: #f4f5f4;
        --text-muted: #9a9f9c;
        --accent-teal: #3fd6b8;
        --accent-teal-dark: #0d2b26;
        --accent-red: #c0392b;
        --accent-red-dark: #3a1210;
        --accent-red-mid: #7a2119;
        --stat-dark: #161918;
        --radius-lg: 18px;
        --radius-md: 12px;
    }

    * { box-sizing: border-box; }

    body {
        font-family: 'Manrope', sans-serif;
        margin: 0;
        background: var(--bg);
        color: var(--text-primary);
        min-height: 100vh;
    }

    h1, h2, h3 {
        font-family: 'Outfit', sans-serif;
        margin: 0;
    }

    .header {
        background: radial-gradient(circle at 20% 0%, #0f2a24 0%, var(--panel-header) 55%, var(--bg) 100%);
        padding: 36px 24px 28px;
        border-bottom: 1px solid var(--card-border);
    }

    .header h1 {
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    .header p {
        color: var(--text-muted);
        margin: 8px 0 18px;
        font-size: 0.95rem;
    }

    .badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(63, 214, 184, 0.12);
        color: var(--accent-teal);
        border: 1px solid rgba(63, 214, 184, 0.35);
        padding: 7px 16px;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 600;
    }

    .badge .dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--accent-teal);
        box-shadow: 0 0 6px var(--accent-teal);
    }

    .content {
        max-width: 560px;
        margin: 0 auto;
        padding: 24px 20px 60px;
    }

    .card {
        background: var(--card);
        border: 1px solid var(--card-border);
        border-radius: var(--radius-lg);
        padding: 24px;
        margin-bottom: 20px;
    }

    .card h2 {
        color: var(--accent-teal);
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 18px;
    }

    label {
        display: block;
        font-size: 0.85rem;
        color: var(--text-muted);
        margin-bottom: 6px;
        margin-top: 14px;
    }

    label:first-of-type { margin-top: 0; }

    input {
        width: 100%;
        background: var(--input-bg);
        border: 1px solid var(--input-border);
        border-radius: var(--radius-md);
        padding: 13px 14px;
        color: var(--text-primary);
        font-family: 'Manrope', sans-serif;
        font-size: 0.95rem;
    }

    input::placeholder { color: #6b716f; }

    input:focus {
        outline: none;
        border-color: var(--accent-teal);
    }

    button {
        cursor: pointer;
        font-family: 'Outfit', sans-serif;
    }

    .btn-primary {
        width: 100%;
        margin-top: 22px;
        background: var(--accent-red);
        color: white;
        border: none;
        border-radius: var(--radius-md);
        padding: 15px;
        font-size: 1rem;
        font-weight: 600;
        transition: background 0.15s ease;
    }

    .btn-primary:hover { background: #a5311f; }

    .stats-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
    }

    .stat-box {
        border-radius: var(--radius-md);
        padding: 16px;
    }

    .stat-box .label {
        font-size: 0.72rem;
        letter-spacing: 0.06em;
        color: var(--text-muted);
        text-transform: uppercase;
        font-weight: 600;
    }

    .stat-box .value {
        font-family: 'Outfit', sans-serif;
        font-size: 1.5rem;
        font-weight: 700;
        margin-top: 8px;
    }

    .stat-total { background: var(--accent-teal-dark); }
    .stat-total .value { color: var(--accent-teal); }

    .stat-transactions { background: var(--accent-red-dark); }
    .stat-transactions .value { color: var(--accent-teal); }

    .stat-units { background: var(--accent-red-mid); }
    .stat-units .value { color: var(--text-primary); }

    .stat-best { background: var(--stat-dark); border: 1px solid var(--card-border); }
    .stat-best .value { color: var(--text-primary); font-size: 1.1rem; }

    table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.9rem;
    }

    th {
        text-align: left;
        color: var(--text-muted);
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        padding: 8px 10px;
        border-bottom: 1px solid var(--card-border);
    }

    td {
        padding: 10px;
        border-bottom: 1px solid var(--card-border);
    }

    .empty {
        color: var(--text-muted);
        font-size: 0.9rem;
        text-align: center;
        padding: 12px 0;
    }

    .btn-secondary {
        display: block;
        width: 100%;
        text-align: center;
        background: transparent;
        color: var(--accent-teal);
        border: 1px solid rgba(63, 214, 184, 0.4);
        border-radius: var(--radius-md);
        padding: 13px;
        font-weight: 600;
        text-decoration: none;
        margin-top: 16px;
    }

    .btn-secondary:hover { background: rgba(63, 214, 184, 0.08); }

    .back-link {
        display: inline-block;
        color: var(--text-muted);
        text-decoration: none;
        font-size: 0.9rem;
        margin-bottom: 16px;
    }

    .back-link:hover { color: var(--accent-teal); }
</style>
"""

HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Shop Sales App</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700&family=Manrope:wght@400;600;700&display=swap" rel="stylesheet">
    """ + BASE_STYLE + """
</head>
<body>

    <div class="header">
        <h1>Dashboard</h1>
        <p>Record sales, watch your totals update instantly</p>
        <span class="badge"><span class="dot"></span> Connected</span>
    </div>

    <div class="content">

        <div class="card">
            <h2>Record a Sale</h2>
            <form method="POST">
                <label for="product">Item name</label>
                <input type="text" id="product" name="product" placeholder="e.g. Rice (5kg bag)" required>

                <label for="price">Unit price (GH₵)</label>
                <input type="number" id="price" name="price" placeholder="e.g. 45.00" step="0.01" required>

                <label for="quantity">Quantity sold</label>
                <input type="number" id="quantity" name="quantity" placeholder="e.g. 2" required>

                <button type="submit" class="btn-primary">Add Sale</button>
            </form>
        </div>

        <div class="card">
            <h2>Today's Summary</h2>
            <div class="stats-grid">
                <div class="stat-box stat-total">
                    <div class="label">Total Sales</div>
                    <div class="value">GH₵ {{ "%.2f"|format(total_sales) }}</div>
                </div>
                <div class="stat-box stat-transactions">
                    <div class="label">Transactions</div>
                    <div class="value">{{ number_of_sales }}</div>
                </div>
                <div class="stat-box stat-units">
                    <div class="label">Units Sold</div>
                    <div class="value">{{ items_sold }}</div>
                </div>
                <div class="stat-box stat-best">
                    <div class="label">Best Seller</div>
                    <div class="value">{{ best_seller if best_seller else "—" }}</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>Sales</h2>
            {% if sales %}
            <table>
                <tr>
                    <th>Product</th>
                    <th>Qty</th>
                    <th>Price</th>
                    <th>Total</th>
                </tr>
                {% for sale in sales %}
                <tr>
                    <td>{{ sale.product }}</td>
                    <td>{{ sale.quantity }}</td>
                    <td>GH₵ {{ "%.2f"|format(sale.price) }}</td>
                    <td>GH₵ {{ "%.2f"|format(sale.total) }}</td>
                </tr>
                {% endfor %}
            </table>
            <a href="/report" class="btn-secondary">Download Sales Report</a>
            {% else %}
                <p class="empty">No sales recorded yet.</p>
            {% endif %}
        </div>

    </div>
</body>
</html>
"""

REPORT_HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Shop Sales Report</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700&family=Manrope:wght@400;600;700&display=swap" rel="stylesheet">
    """ + BASE_STYLE + """
</head>
<body>

    <div class="header">
        <h1>Sales Report</h1>
        <p>Full history of recorded sales</p>
    </div>

    <div class="content">
        <a href="/" class="back-link">&larr; Back to Dashboard</a>

        <div class="card">
            {% if sales %}
            <table>
                <tr>
                    <th>Product</th>
                    <th>Qty</th>
                    <th>Price</th>
                    <th>Total</th>
                </tr>
                {% for sale in sales %}
                <tr>
                    <td>{{ sale.product }}</td>
                    <td>{{ sale.quantity }}</td>
                    <td>GH₵ {{ "%.2f"|format(sale.price) }}</td>
                    <td>GH₵ {{ "%.2f"|format(sale.total) }}</td>
                </tr>
                {% endfor %}
            </table>
            <div class="stat-box stat-total" style="margin-top:18px;">
                <div class="label">Total Sales</div>
                <div class="value">GH₵ {{ "%.2f"|format(total_sales) }}</div>
            </div>
            {% else %}
                <p class="empty">No sales recorded yet.</p>
            {% endif %}
        </div>
    </div>
</body>
</html>
"""


def get_summary(sales):
    total_sales = sum(sale["total"] for sale in sales)
    number_of_sales = len(sales)
    items_sold = sum(sale["quantity"] for sale in sales)

    best_seller = None
    if sales:
        qty_by_product = {}
        for sale in sales:
            qty_by_product[sale["product"]] = qty_by_product.get(sale["product"], 0) + sale["quantity"]
        best_seller = max(qty_by_product, key=qty_by_product.get)

    return total_sales, number_of_sales, items_sold, best_seller


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        product = request.form["product"]
        quantity = int(request.form["quantity"])
        price = float(request.form["price"])

        total = quantity * price

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO sales (product, quantity, price, total) VALUES (?, ?, ?, ?)",
            (product, quantity, price, total)
        )
        conn.commit()
        conn.close()

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM sales ORDER BY id DESC")
    sales = cursor.fetchall()

    conn.close()

    total_sales, number_of_sales, items_sold, best_seller = get_summary(sales)

    return render_template_string(
        HTML,
        sales=sales,
        total_sales=total_sales,
        number_of_sales=number_of_sales,
        items_sold=items_sold,
        best_seller=best_seller
    )


@app.route("/report")
def report():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM sales ORDER BY id DESC")
    sales = cursor.fetchall()

    conn.close()

    total_sales, _, _, _ = get_summary(sales)

    return render_template_string(
        REPORT_HTML,
        sales=sales,
        total_sales=total_sales
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
