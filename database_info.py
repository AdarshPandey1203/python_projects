import argparse
from app import app, db, bcrypt
from app.models import User, Book

def create_tables():
    """Creates all database tables."""
    with app.app_context():
        db.create_all()
    print("Database tables created successfully.")

def seed_data():
    """Seeds the database with sample data. WARNING: This will delete all existing data."""
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()

        # Create a sample admin user
        hashed_password = bcrypt.generate_password_hash('admin').decode('utf-8')
        admin_user = User(username='admin', email='admin@example.com', password=hashed_password, role='admin')
        db.session.add(admin_user)

        # Create a sample student user
        hashed_password = bcrypt.generate_password_hash('student').decode('utf-8')
        student_user = User(username='student', email='student@example.com', password=hashed_password)
        db.session.add(student_user)

        # Create some sample books
        books = [
            Book(title='The Great Gatsby', author='F. Scott Fitzgerald', category='Fiction', quantity=5, isbn='9780743273565'),
            Book(title='To Kill a Mockingbird', author='Harper Lee', category='Fiction', quantity=3, isbn='9780061120084'),
            Book(title='1984', author='George Orwell', category='Dystopian', quantity=7, isbn='9780451524935'),
            Book(title='The Catcher in the Rye', author='J.D. Salinger', category='Fiction', quantity=2, isbn='9780316769488'),
            Book(title='Pride and Prejudice', author='Jane Austen', category='Romance', quantity=4, isbn='9780141439518'),
            Book(title='The Hobbit', author='J.R.R. Tolkien', category='Fantasy', quantity=6, isbn='9780618260300'),
            Book(title='The Lord of the Rings', author='J.R.R. Tolkien', category='Fantasy', quantity=3, isbn='9780618640157'),
            Book(title='The Chronicles of Narnia', author='C.S. Lewis', category='Fantasy', quantity=5, isbn='9780066238500'),
            Book(title='Animal Farm', author='George Orwell', category='Dystopian', quantity=4, isbn='9780451526342'),
            Book(title='Fahrenheit 451', author='Ray Bradbury', category='Dystopian', quantity=3, isbn='9781451673319')
        ]

        db.session.bulk_save_objects(books)
        db.session.commit()

        print('Database seeded with sample data.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Manage the Smart Library database.')
    parser.add_argument('command', choices=['create_tables', 'seed'], help='The command to execute.')
    args = parser.parse_args()

    if args.command == 'create_tables':
        create_tables()
    elif args.command == 'seed':
        seed_data()
