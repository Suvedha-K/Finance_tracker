from flask import render_template, request, redirect, url_for, session
from models import db, Transaction

def configure_routes(app):
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/dashboard')
    def dashboard():
        transactions = Transaction.query.order_by(Transaction.date.desc()).all()
        total_balance = sum(t.amount for t in transactions)
        # can_undo tells the HTML whether to show the "Press Ctrl+Z" message
        can_undo = 'last_deleted' in session
        return render_template('dashboard.html', transactions=transactions, total_balance=total_balance, can_undo=can_undo)

    @app.route('/add', methods=['POST'])
    def add_transaction():
        amount = float(request.form.get('amount'))
        curr = request.form.get('currency', 'INR').upper()
        # Conversion rates
        rates = {'USD': 83.0, 'EUR': 90.0, 'MYR': 17.5, 'INR': 1.0}
        final_amount = amount * rates.get(curr, 1.0)

        new_tx = Transaction(
            amount=final_amount,
            category=request.form.get('category'),
            description=request.form.get('description', ''),
            date=request.form.get('date')
        )
        db.session.add(new_tx)
        db.session.commit()
        return redirect(url_for('dashboard'))

    @app.route('/delete/<int:id>')
    def delete_transaction(id):
        tx = Transaction.query.get_or_404(id)
        
        # 1. Save data to memory
        session['last_deleted'] = {
            'amount': tx.amount,
            'category': tx.category,
            'description': tx.description,
            'date': tx.date
        }
        session.modified = True # Force save
        
        # 2. Remove from database
        db.session.delete(tx)
        db.session.commit()
        return redirect(url_for('dashboard'))

    @app.route('/undo')
    def undo_delete():
        # 3. Pull data back from memory
        last_item = session.pop('last_deleted', None)
        
        if last_item:
            restored_tx = Transaction(
                amount=last_item['amount'],
                category=last_item['category'],
                description=last_item['description'],
                date=last_item['date']
            )
            db.session.add(restored_tx)
            db.session.commit()
            
        return redirect(url_for('dashboard'))