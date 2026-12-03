from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import uuid

app = Flask(__name__)
app.config['SECRET_KEY'] = 'rahasia_tugas_python'
socketio = SocketIO(app, cors_allowed_origins="*")

# Penyimpanan sementara di memori (akan reset jika server dimatikan)
events = []

@app.route('/')
def index():
    return render_template('index.html')

# Saat user baru membuka web, kirimkan semua jadwal yang sudah ada
@socketio.on('connect')
def handle_connect():
    emit('load_events', events)

# Saat ada kolaborator menambahkan jadwal baru
@socketio.on('add_event')
def handle_add_event(data):
    new_event = {
        'id': str(uuid.uuid4()),
        'title': f"{data['title']} (oleh {data['author']})",
        'start': data['start'],
        'comments': [] # Menyimpan daftar komentar untuk jadwal ini
    }
    events.append(new_event)
    # Siarkan ke SEMUA pengguna yang sedang online
    emit('event_added', new_event, broadcast=True)

# Saat ada kolaborator menambahkan komentar pada jadwal tertentu
@socketio.on('add_comment')
def handle_add_comment(data):
    event_id = data['event_id']
    comment_obj = {
        'author': data['author'],
        'text': data['text']
    }
    
    # Cari jadwal berdasarkan ID dan tambahkan komentarnya
    for ev in events:
        if ev['id'] == event_id:
            ev['comments'].append(comment_obj)
            # Siarkan pembaruan komentar ke SEMUA pengguna
            emit('comment_added', {
                'event_id': event_id,
                'comment': comment_obj
            }, broadcast=True)
            break

if __name__ == '__main__':
    # host='0.0.0.0' agar bisa diakses oleh perangkat lain dalam satu jaringan WiFi
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)