from flask import Flask, request, session, render_template_string, redirect, url_for
import os

app = Flask(__name__)
# Render akan mereset memori saat sleep, gunakan secret key dinamis untuk CTF singkat
app.secret_key = os.urandom(24)

# [!] PERBAIKAN: Flag ditarik dari Environment Variable server Render
SECRET_FLAG = os.environ.get("CTF_FLAG", "flag{dummy_jika_env_belum_diset}")

PRODUCTS = {
    "1": {"name": "Sticker Hacker", "price": 10, "desc": "Stiker laptop keren."},
    "2": {"name": "Kopi Hitam", "price": 25, "desc": "Bahan bakar coder."},
    "3": {"name": "The Ultimate Flag", "price": 999999, "desc": "Hanya sultan yang bisa beli ini.", "is_flag": True}
}

INITIAL_BALANCE = 100

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>CTF Store - Logic Flaw</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: auto; padding: 20px; }
        .product { border: 1px solid #ccc; padding: 15px; margin-bottom: 15px; border-radius: 5px; }
        .header { display: flex; justify-content: space-between; align-items: center; background: #333; color: white; padding: 10px 20px; }
        .buy-btn { background: #28a745; color: white; border: none; padding: 8px 15px; cursor: pointer; }
        .reset-btn { background: #dc3545; color: white; border: none; padding: 8px 15px; cursor: pointer; text-decoration: none; }
    </style>
</head>
<body>
    <div class="header">
        <h2>CTF Swag Store</h2>
        <h3>Saldo Kamu: ${{ balance }}</h3>
    </div>
    
    <p><a href="/reset" class="reset-btn">Reset Saldo</a></p>

    {% if message %}
        <div style="background: #e2e3e5; padding: 10px; margin-bottom: 15px; border-left: 5px solid #007bff;">
            <strong>Notifikasi:</strong> {{ message|safe }}
        </div>
    {% endif %}

    <h3>Daftar Produk:</h3>
    {% for id, item in products.items() %}
    <div class="product">
        <h4>{{ item.name }}</h4>
        <p>{{ item.desc }}</p>
        <p><strong>Harga: ${{ item.price }}</strong></p>
        
        <form action="/buy" method="POST">
            <input type="hidden" name="item_id" value="{{ id }}">
            <input type="hidden" name="price" value="{{ item.price }}">
            <button type="submit" class="buy-btn">Beli Sekarang</button>
        </form>
    </div>
    {% endfor %}
</body>
</html>
"""

@app.route('/')
def index():
    if 'balance' not in session:
        session['balance'] = INITIAL_BALANCE
    message = session.pop('message', None)
    return render_template_string(HTML_TEMPLATE, products=PRODUCTS, balance=session['balance'], message=message)

@app.route('/buy', methods=['POST'])
def buy():
    item_id = request.form.get('item_id')
    
    try:
        user_submitted_price = float(request.form.get('price', 0))
    except ValueError:
        session['message'] = "Harga tidak valid!"
        return redirect(url_for('index'))

    if item_id not in PRODUCTS:
        return redirect(url_for('index'))

    item = PRODUCTS[item_id]

    if user_submitted_price < 0:
        session['message'] = "Nice try, tidak bisa menggunakan harga negatif!"
        return redirect(url_for('index'))

    if session['balance'] >= user_submitted_price:
        session['balance'] -= user_submitted_price
        
        if item.get('is_flag'):
            # Flag aman diinjeksi di sini
            session['message'] = f"Pembelian sukses! Ini flag kamu: <b>{SECRET_FLAG}</b>"
        else:
            session['message'] = f"Berhasil membeli {item['name']} seharga ${user_submitted_price}."
    else:
        session['message'] = "Saldo tidak cukup!"

    return redirect(url_for('index'))

@app.route('/reset')
def reset():
    session.clear()
    return redirect(url_for('index'))

# Tidak perlu if __name__ == '__main__' karena Gunicorn yang akan menjalankan ini di Render
