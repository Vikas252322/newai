from extensions import db


class Chat(db.Model):
    __tablename__ = 'chats'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    session_id = db.Column(db.String(64), nullable=False)
    session_title = db.Column(db.String(100), default='New Chat')
    message = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())

    def to_dict(self):
        return {
            'id': self.id,
            'session_id': self.session_id,
            'session_title': self.session_title,
            'message': self.message,
            'response': self.response,
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M') if self.timestamp else ''
        }

    def __repr__(self):
        return f'<Chat {self.id} by User {self.user_id}>'
