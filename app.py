from flask import Flask, render_template, request, redirect, url_for, flash
from flask_mail import Mail
from dotenv import load_dotenv
import os
import tasks

load_dotenv()

def create_app():
    app = Flask(__name__)
    app.secret_key = os.getenv('SECRET_KEY', 'dev-secret')

    # Mail configuration (used for local development UI, worker uses env too)
    app.config.update(
        MAIL_SERVER=os.getenv('MAIL_SERVER'),
        MAIL_PORT=int(os.getenv('MAIL_PORT', 587)),
        MAIL_USERNAME=os.getenv('MAIL_USERNAME'),
        MAIL_PASSWORD=os.getenv('MAIL_PASSWORD'),
        MAIL_USE_TLS=os.getenv('MAIL_USE_TLS', 'True') in ['True', 'true', '1'],
        MAIL_DEFAULT_SENDER=os.getenv('MAIL_DEFAULT_SENDER', os.getenv('MAIL_USERNAME'))
    )

    Mail(app)
    return app


app = create_app()

BOOKS = []

@app.route('/')
def index():
    return render_template('index.html', books=BOOKS)


@app.route('/add', methods=['POST'])
def add_book():
    title = request.form.get('title', '').strip()
    author = request.form.get('author', '').strip()
    email = request.form.get('email', '').strip()
    if not title or not email:
        flash('Título y correo son obligatorios', 'danger')
        return redirect(url_for('index'))

    book = {'id': len(BOOKS) + 1, 'title': title, 'author': author}
    BOOKS.append(book)

    try:
        tasks.send_book_email.delay(email, f'Confirmación: libro agregado — {title}', 'email/new_book.html', {'title': title, 'author': author})
        flash('Libro agregado. Email de confirmación encolado (asíncrono).', 'success')
    except Exception as e:
        flash(f'Libro agregado, pero no se pudo encolar el email: {e}', 'warning')

    return redirect(url_for('index'))


@app.route('/delete/<int:book_id>', methods=['POST'])
def delete_book(book_id):
    book = next((b for b in BOOKS if b['id'] == book_id), None)
    if not book:
        flash('Libro no encontrado', 'danger')
        return redirect(url_for('index'))

    BOOKS.remove(book)
    email = request.form.get('email', '').strip()
    if email:
        try:
            tasks.send_book_email.delay(email, f'Confirmación: libro eliminado — {book["title"]}', 'email/delete_book.html', {'title': book['title'], 'author': book.get('author')})
            flash('Libro eliminado. Email de confirmación encolado (asíncrono).', 'success')
        except Exception as e:
            flash(f'Libro eliminado, pero fallo al encolar email: {e}', 'warning')
    else:
        flash('Libro eliminado. No se proporcionó correo.', 'info')

    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
