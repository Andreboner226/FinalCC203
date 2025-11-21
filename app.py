from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# ---------------------------------------------
# Flask Config
# ---------------------------------------------

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SECRET_KEY'] = 'your_super_secret_key_123'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# ---------------------------------------------
# Database Model
# ---------------------------------------------

class Purchase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.String(50), default='anonymous')

    def __repr__(self):
        return f"<Purchase {self.item_name} - {self.price}>"


# ---------------------------------------------
# Create DB (only once)
# ---------------------------------------------

with app.app_context():
    db.create_all()


# ---------------------------------------------
# ROUTES
# ---------------------------------------------

@app.route('/')
def index():
    # Fetch purchase history
    history = Purchase.query.order_by(Purchase.timestamp.desc()).all()
    return render_template('index.html', history=history)


@app.route('/buy', methods=['POST'])
def buy():
    item_name = request.form.get('item_name')
    price = request.form.get('price', type=float)

    print("FORM ITEM:", item_name, "PRICE:", price)  # DEBUG PRINT

    if not item_name or price is None:
        flash("Error: Missing item name or price", "error")
        return redirect(url_for('index'))

    try:
        new_purchase = Purchase(item_name=item_name, price=price)
        db.session.add(new_purchase)
        db.session.commit()

        flash(f"Successfully purchased {item_name} for ${price:.2f}!", "success")

    except Exception as e:
        db.session.rollback()
        print("ERROR SAVING PURCHASE:", e)
        flash("Internal error. Could not save purchase.", "error")

    return redirect(url_for('index'))

@app.route('/checkout', methods=['POST'])
def checkout():
    data = request.get_json()

    cart = data.get('cart', [])
    username = data.get('username', 'anonymous')

    if not cart:
        return {"status": "error", "message": "Cart is empty"}, 400

    try:
        for item in cart:
            new_purchase = Purchase(
                item_name=item['name'],
                price=item['price'],
                user_id=username
            )
            db.session.add(new_purchase)

        db.session.commit()
        return {"status": "success", "message": "Order saved successfully!"}, 200

    except Exception as e:
        db.session.rollback()
        return {"status": "error", "message": str(e)}, 500



# ---------------------------------------------
# Other Pages
# ---------------------------------------------

@app.route('/collection')
def collection():
    return render_template('sneakers.html')


@app.route('/sizing')
def sizing():
    return render_template('sizing.html')


@app.route('/contact')
def contact():
    return render_template('support.html')


@app.route('/about')
def about():
    return render_template('story.html')


# ---------------------------------------------
# Run Server
# ---------------------------------------------

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
