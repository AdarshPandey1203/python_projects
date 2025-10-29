from flask import render_template, url_for, flash, redirect, request, send_from_directory
from app import app, db, bcrypt, mail
from app.forms import RegistrationForm, LoginForm, UpdateAccountForm, BookForm, EbookForm, RequestResetForm, ResetPasswordForm, UserRoleForm, UserRoleForm
from flask_login import login_required

# ... (existing routes) ...

@app.route("/admin")
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('You do not have permission to access this page.', 'danger')
        return redirect(url_for('home'))
    return render_template('admin_dashboard.html', title='Admin Dashboard')

@app.route("/manage_users")
@login_required
def manage_users():
    if current_user.role != 'admin':
        flash('You do not have permission to access this page.', 'danger')
        return redirect(url_for('home'))
    users = User.query.all()
    return render_template('manage_users.html', title='Manage Users', users=users)

@app.route("/edit_user/<int:user_id>", methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    if current_user.role != 'admin':
        flash('You do not have permission to access this page.', 'danger')
        return redirect(url_for('home'))
    user = User.query.get_or_404(user_id)
    form = UserRoleForm()
    if form.validate_on_submit():
        user.role = form.role.data
        db.session.commit()
        flash(f"User {user.username}'s role has been updated to {user.role}!", 'success')
        return redirect(url_for('manage_users'))
    elif request.method == 'GET':
        form.role.data = user.role
    return render_template('edit_user.html', title='Edit User Role', form=form, user=user)
from app.models import User, Book, Transaction, Ebook
from flask_login import login_user, current_user, logout_user, login_required
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
import os
import secrets

@app.route("/")
@app.route("/home")
def home():
    return render_template('home.html')

@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, email=form.email.data, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You are now able to log in', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)

@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('home'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('login.html', title='Login', form=form)

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('home'))

def save_picture(form_picture):
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext
    picture_path = os.path.join(app.root_path, 'static/profile_pics', picture_fn)
    form_picture.save(picture_path)
    return picture_fn

@app.route("/account", methods=['GET', 'POST'])
@login_required
def account():
    form = UpdateAccountForm(original_username=current_user.username, original_email=current_user.email)
    if form.validate_on_submit():
        if form.picture.data:
            picture_file = save_picture(form.picture.data)
            current_user.image_file = picture_file
        current_user.username = form.username.data
        current_user.email = form.email.data
        db.session.commit()
        flash('Your account has been updated!', 'success')
        return redirect(url_for('account'))
    elif request.method == 'GET':
        form.username.data = current_user.username
        form.email.data = current_user.email
    image_file = url_for('static', filename='profile_pics/' + current_user.image_file)
    transactions = Transaction.query.filter_by(borrower=current_user).all()
    return render_template('account.html', title='Account', image_file=image_file, form=form, transactions=transactions, timedelta=timedelta)

@app.route("/books")
def books():
    page = request.args.get('page', 1, type=int)
    search_query = request.args.get('search', '')
    category_filter = request.args.get('category', '')

    books_query = Book.query

    if search_query:
        books_query = books_query.filter(
            Book.title.ilike(f'%{search_query}%') | 
            Book.author.ilike(f'%{search_query}%')
        )
    
    if category_filter:
        books_query = books_query.filter_by(category=category_filter)

    books = books_query.paginate(page=page, per_page=6)

    categories = [book.category for book in Book.query.distinct(Book.category).all()]

    return render_template('books.html', books=books, search_query=search_query, categories=categories, selected_category=category_filter)

@app.route("/book/<int:book_id>")
def book(book_id):
    book = Book.query.get_or_404(book_id)
    return render_template('book.html', title=book.title, book=book)

@app.route("/add_book", methods=['GET', 'POST'])
@login_required
def add_book():
    if current_user.role != 'admin':
        flash('You do not have permission to access this page.', 'danger')
        return redirect(url_for('home'))
    form = BookForm()
    if form.validate_on_submit():
        book = Book(title=form.title.data, author=form.author.data, category=form.category.data, quantity=form.quantity.data, isbn=form.isbn.data)
        db.session.add(book)
        db.session.commit()
        flash('The book has been added!', 'success')
        return redirect(url_for('books'))
    return render_template('add_book.html', title='Add Book', form=form)

@app.route("/borrow/<int:book_id>", methods=['POST'])
@login_required
def borrow_book(book_id):
    book = Book.query.get_or_404(book_id)
    if book.quantity > 0:
        transaction = Transaction(user_id=current_user.id, book_id=book.id, issue_date=datetime.utcnow())
        db.session.add(transaction)
        book.quantity -= 1
        db.session.commit()
        flash('You have successfully borrowed the book!', 'success')
    else:
        flash('Sorry, this book is currently out of stock.', 'danger')
    return redirect(url_for('book', book_id=book.id))

@app.route("/return/<int:transaction_id>", methods=['POST'])
@login_required
def return_book(transaction_id):
    transaction = Transaction.query.get_or_404(transaction_id)
    if transaction.borrower != current_user:
        flash('You do not have permission to perform this action.', 'danger')
        return redirect(url_for('account'))

    if transaction.return_date:
        flash('This book has already been returned.', 'info')
        return redirect(url_for('account'))

    # Fine calculation
    due_date = transaction.issue_date + timedelta(days=14)
    overdue_days = (datetime.utcnow() - due_date).days
    fine_amount = 0
    if overdue_days > 0:
        fine_amount = overdue_days * 1  # $1 per day

    transaction.return_date = datetime.utcnow()
    transaction.fine = fine_amount
    transaction.book_borrowed.quantity += 1
    db.session.commit()

    if fine_amount > 0:
        flash(f'Book returned successfully. A fine of ${fine_amount} has been charged for the overdue book.', 'warning')
    else:
        flash('You have successfully returned the book!', 'success')
        
    return redirect(url_for('account'))

@app.route("/transactions")
@login_required
def transactions():
    if current_user.role != 'admin':
        flash('You do not have permission to access this page.', 'danger')
        return redirect(url_for('home'))
    
    page = request.args.get('page', 1, type=int)
    transactions = Transaction.query.order_by(Transaction.issue_date.desc()).paginate(page=page, per_page=10)
    return render_template('transactions.html', title='All Transactions', transactions=transactions)

@app.route("/add_ebook", methods=['GET', 'POST'])
@login_required
def add_ebook():
    if current_user.role != 'admin':
        flash('You do not have permission to access this page.', 'danger')
        return redirect(url_for('home'))
    form = EbookForm()
    if form.validate_on_submit():
        # Save the uploaded file
        file = form.ebook_file.data
        filename = secure_filename(file.filename)
        upload_folder = os.path.join(app.root_path, 'static', 'ebooks')
        os.makedirs(upload_folder, exist_ok=True)
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)

        ebook = Ebook(title=form.title.data, author=form.author.data, category=form.category.data, file_path=filename)
        db.session.add(ebook)
        db.session.commit()
        flash('The e-book has been added!', 'success')
        return redirect(url_for('ebooks'))
    return render_template('add_ebook.html', title='Add E-book', form=form)

@app.route("/ebooks")
def ebooks():
    ebooks = Ebook.query.all()
    return render_template('ebooks.html', ebooks=ebooks)

@app.route("/download_ebook/<int:ebook_id>")
@login_required
def download_ebook(ebook_id):
    ebook = Ebook.query.get_or_404(ebook_id)
    ebook_path = os.path.join(app.root_path, 'static', 'ebooks')
    return send_from_directory(ebook_path, ebook.file_path, as_attachment=True)

@app.route("/read_ebook/<int:ebook_id>")
@login_required
def read_ebook(ebook_id):
    ebook = Ebook.query.get_or_404(ebook_id)
    return render_template('read_ebook.html', ebook_file=ebook.file_path)

from flask_mail import Message

def send_reset_email(user):
    token = user.get_reset_token()
    msg = Message('Password Reset Request', sender='noreply@demo.com', recipients=[user.email])
    msg.body = f'''To reset your password, visit the following link:
{url_for('reset_token', token=token, _external=True)}

If you did not make this request then simply ignore this email and no changes will be made.
'''
    mail.send(msg)


@app.route("/reset_password", methods=['GET', 'POST'])
def reset_request():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    form = RequestResetForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        send_reset_email(user)
        flash('An email has been sent with instructions to reset your password.', 'info')
        return redirect(url_for('login'))
    return render_template('reset_request.html', title='Reset Password', form=form)


@app.route("/reset_password/<token>", methods=['GET', 'POST'])
def reset_token(token):
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    user = User.verify_reset_token(token)
    if user is None:
        flash('That is an invalid or expired token', 'warning')
        return redirect(url_for('reset_request'))
    form = ResetPasswordForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user.password = hashed_password
        db.session.commit()
        flash('Your password has been updated! You are now able to log in', 'success')
        return redirect(url_for('login'))
    return render_template('reset_token.html', title='Reset Password', form=form)


