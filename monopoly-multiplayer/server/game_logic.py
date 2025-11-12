import random

# Global in-memory storage of rooms
rooms = {}  # room_id -> {"players": [], "turn": 0, "positions": {}}


def init_room(room):
    """Initialize a new room if it doesn't exist."""
    if room not in rooms:
        rooms[room] = {"players": [], "turn": 0, "positions": {}}
        print(f"🆕 Room '{room}' created.")


def add_player(room, username):
    """Add a new player to a room."""
    init_room(room)
    if username not in rooms[room]["players"]:
        rooms[room]["players"].append(username)
        rooms[room]["positions"][username] = 0
        print(f"👤 Added player '{username}' to room '{room}'")
    else:
        print(f"⚠️ Player '{username}' already exists in room '{room}'")
    return rooms[room]["players"]


def remove_player(room, username):
    """Remove a player from the room."""
    if room in rooms and username in rooms[room]["players"]:
        rooms[room]["players"].remove(username)
        rooms[room]["positions"].pop(username, None)
        print(f"❌ Player '{username}' removed from room '{room}'")
        if not rooms[room]["players"]:
            del rooms[room]
            print(f"🗑️ Room '{room}' deleted (no players left)")


def get_players(room):
    """Return list of players in a room."""
    return rooms.get(room, {}).get("players", [])


def get_current_player(room):
    """Return the username of the player whose turn it is."""
    players = get_players(room)
    if not players:
        return None
    turn_index = rooms[room]["turn"] % len(players)
    return players[turn_index]


def roll_dice_for_player(room, username):
    """Roll the dice for a player and update position and turn logic."""
    if room not in rooms or username not in rooms[room]["players"]:
        return None

    dice_roll = random.randint(1, 6)
    old_pos = rooms[room]["positions"][username]
    new_pos = (old_pos + dice_roll) % 40  # 40 tiles on Monopoly board
    rooms[room]["positions"][username] = new_pos

    # Handle turn switching
    if dice_roll != 6:
        rooms[room]["turn"] = (rooms[room]["turn"] + 1) % len(rooms[room]["players"])
        extra_turn = False
    else:
        extra_turn = True

    next_player = get_current_player(room)

    print(f"🎲 {username} rolled {dice_roll} → moved to {new_pos} | Next: {next_player}")

    return {
        "player": username,
        "roll": dice_roll,
        "new_position": new_pos,
        "extra_turn": extra_turn,
        "next_player": next_player
    }