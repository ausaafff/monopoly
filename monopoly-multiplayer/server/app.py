from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, join_room, leave_room
from game_logic import add_player, remove_player, roll_dice_for_player, get_current_player, get_players

app = Flask(__name__, static_folder="static", template_folder="templates")
socketio = SocketIO(app, cors_allowed_origins="*")

# -----------------------------
# Serve Frontend
# -----------------------------
@app.route("/")
def index():
    return render_template("index.html")


# -----------------------------
# Handle Player Join
# -----------------------------
@socketio.on("join")
def handle_join(data):
    username = data.get("username")
    room = data.get("room")

    print(f"🔹 Join event received: {data}")

    if not username or not room:
        emit("error", {"message": "Missing username or room."})
        return

    join_room(room)
    players = add_player(room, username)

    print(f"✅ {username} joined room '{room}' | Players: {players}")

    emit("player_joined", {
        "players": players,
        "message": f"{username} joined the game."
    }, to=room)

    emit("joined_successfully", {
        "room": room,
        "players": players
    }, to=request.sid)


# -----------------------------
# Handle Dice Roll
# -----------------------------
@socketio.on("roll_dice")
def handle_roll_dice(data):
    username = data.get("username")
    room = data.get("room")

    print(f"🎯 Dice roll request from {username} in room {room}")

    if not username or not room:
        emit("error", {"message": "Invalid roll request."})
        return

    current_player = get_current_player(room)
    if username != current_player:
        emit("invalid_turn", {"message": f"Not your turn, {username}!"}, to=request.sid)
        return

    result = roll_dice_for_player(room, username)
    if not result:
        emit("error", {"message": "Dice roll failed."})
        return

    emit("dice_result", {
        "player": result["player"],
        "roll": result["roll"],
        "new_position": result["new_position"]
    }, to=room)

    if result["extra_turn"]:
        emit("extra_turn", {"message": f"{username} rolled a 6! You get another turn!"}, to=room)
    else:
        emit("turn_update", {"next_player": result["next_player"]}, to=room)


# -----------------------------
# Handle Disconnect
# -----------------------------
@socketio.on("disconnect")
def handle_disconnect():
    print(f"❌ A client disconnected: {request.sid}")
    # Optional: remove_player logic can be added here


# -----------------------------
# Run Server
# -----------------------------
if __name__ == "__main__":
    print("🚀 Monopoly server started on http://localhost:5001")
    socketio.run(app, host="0.0.0.0", port=5001, debug=True)