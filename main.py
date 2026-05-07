from flask import Flask, render_template, request, redirect, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

app.config['SECRET_KEY'] = 'social_secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///social.db'

db = SQLAlchemy(app)

# ================= MODELS =================

class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(200),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(300),
        nullable=False
    )

    posts = db.relationship(
        'Post',
        backref='author',
        lazy=True
    )

    def __repr__(self):
        return self.username

class Post(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    content = db.Column(
        db.Text,
        nullable=False
    )

    likes = db.Column(
        db.Integer,
        default=0
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False
    )

    comments = db.relationship(
        'Comment',
        backref='post',
        lazy=True
    )

class Comment(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    text = db.Column(
        db.Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    post_id = db.Column(
        db.Integer,
        db.ForeignKey('post.id'),
        nullable=False
    )

# ================= ROUTES =================

@app.route('/')
def home():

    posts = Post.query.order_by(
        Post.created_at.desc()
    ).all()

    return render_template(
        'home.html',
        posts=posts
    )

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        user = User(
            username=username,
            email=email,
            password=password
        )

        db.session.add(user)
        db.session.commit()

        flash("Account Created")

        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:

            session['user_id'] = user.id

            return redirect('/')

        flash("Invalid Login")

    return render_template('login.html')

@app.route('/create-post', methods=['GET', 'POST'])
def create_post():

    if request.method == 'POST':

        content = request.form['content']

        post = Post(
            content=content,
            user_id=session['user_id']
        )

        db.session.add(post)
        db.session.commit()

        return redirect('/')

    return render_template('create_post.html')

@app.route('/like/<int:id>')
def like_post(id):

    post = Post.query.get_or_404(id)

    post.likes += 1

    db.session.commit()

    return redirect('/')

@app.route('/comment/<int:id>', methods=['GET', 'POST'])
def add_comment(id):

    post = Post.query.get_or_404(id)

    if request.method == 'POST':

        text = request.form['text']

        comment = Comment(
            text=text,
            post_id=post.id
        )

        db.session.add(comment)
        db.session.commit()

        return redirect('/')

    return render_template(
        'comment.html',
        post=post
    )

# ================= MAIN =================

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)
