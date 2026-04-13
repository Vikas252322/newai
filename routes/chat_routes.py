import uuid
import requests
import time
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, current_app
from flask_login import login_required, current_user
from extensions import db, csrf
from models.chat_model import Chat
from models.user_model import User

chat_bp = Blueprint('chat', __name__)


# ==============================
# GEMINI API FUNCTION (SAFE)
# ==============================
def call_gemini_api(message, history=None):
    api_key = current_app.config.get('GEMINI_API_KEY')

    if not api_key:
        return "⚠️ API key missing."

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"

    contents = []

    if history:
        for item in history[-6:]:
            contents.append({"role": "user", "parts": [{"text": item['message']}]})
            contents.append({"role": "model", "parts": [{"text": item['response']}]})

    contents.append({"role": "user", "parts": [{"text": message}]})

    payload = {"contents": contents}

    try:
        response = requests.post(url, json=payload, timeout=20)

        if response.status_code == 429:
            # 🔥 fallback instead of retry loop
            return "I'm getting too many requests right now 😅. Try again in a moment."

        response.raise_for_status()
        data = response.json()

        return data['candidates'][0]['content']['parts'][0]['text']

    except Exception:
        # 🔥 HARD fallback (never crash)
        return f"You said: {message}\n\n(Sorry, AI is busy right now 😅)"

# ==============================
# ROUTES
# ==============================
@chat_bp.route('/dashboard')
@login_required
def dashboard():
    sessions = db.session.query(
        Chat.session_id,
        Chat.session_title,
        db.func.max(Chat.timestamp).label('last_msg')
    ).filter_by(user_id=current_user.id)\
     .group_by(Chat.session_id)\
     .order_by(db.desc('last_msg'))\
     .all()

    return render_template('dashboard.html', sessions=sessions)


@chat_bp.route('/chat/new')
@login_required
def new_chat():
    return redirect(url_for('chat.chat_session', session_id=str(uuid.uuid4())))


@chat_bp.route('/chat/<session_id>')
@login_required
def chat_session(session_id):
    sessions = db.session.query(
        Chat.session_id,
        Chat.session_title,
        db.func.max(Chat.timestamp).label('last_msg')
    ).filter_by(user_id=current_user.id)\
     .group_by(Chat.session_id)\
     .order_by(db.desc('last_msg'))\
     .all()

    messages = Chat.query.filter_by(
        user_id=current_user.id,
        session_id=session_id
    ).order_by(Chat.timestamp.asc()).all()

    return render_template('dashboard.html',
                           sessions=sessions,
                           messages=messages,
                           current_session=session_id)


# ==============================
# SEND MESSAGE
# ==============================
@chat_bp.route('/api/chat', methods=['POST'])
@csrf.exempt
@login_required
def send_message():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data'}), 400

    message = data.get('message', '').strip()
    session_id = data.get('session_id', str(uuid.uuid4()))

    if not message:
        return jsonify({'error': 'Empty message'}), 400

    history = Chat.query.filter_by(
        user_id=current_user.id,
        session_id=session_id
    ).order_by(Chat.timestamp.asc()).all()

    history_list = [{'message': c.message, 'response': c.response} for c in history]

    ai_response = call_gemini_api(message, history_list)

    session_title = history[0].session_title if history else message[:50]

    chat_entry = Chat(
        user_id=current_user.id,
        session_id=session_id,
        session_title=session_title,
        message=message,
        response=ai_response
    )

    db.session.add(chat_entry)
    db.session.commit()

    return jsonify({
        'response': ai_response or "⚠️ No response",
        'session_id': session_id,
        'session_title': session_title,
        'timestamp': chat_entry.timestamp.strftime('%H:%M') if chat_entry.timestamp else ''
    })


# ==============================
# DELETE
# ==============================
@chat_bp.route('/api/chat/<session_id>/delete', methods=['DELETE'])
@csrf.exempt
@login_required
def delete_session(session_id):
    Chat.query.filter_by(user_id=current_user.id, session_id=session_id).delete()
    db.session.commit()
    return jsonify({'success': True})


# ==============================
# ADMIN
# ==============================
@chat_bp.route('/admin-panel')
@login_required
def admin_panel():
    if not current_user.is_admin:
        return redirect(url_for('main.index'))

    users = User.query.all()
    chats = Chat.query.limit(100).all()

    return render_template('admin_panel.html', users=users, chats=chats)