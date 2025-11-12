// Connect to backend
const socket = io("http://localhost:5001");

const usernameInput = document.getElementById("username");
const roomInput = document.getElementById("room");
const joinBtn = document.getElementById("join");
const rollBtn = document.getElementById("roll");
const playersDiv = document.getElementById("players");
const activityDiv = document.getElementById("activity");
const cityName = document.getElementById("city-name");
const board = document.getElementById("board");

let username = "";
let room = "";
let playerPositions = {}; // track all player positions
let playerColors = {}; // assign token colors

const COLORS = ["#e74c3c", "#3498db", "#2ecc71", "#f1c40f", "#9b59b6", "#e67e22"];

// -----------------------------
// Board Setup
// -----------------------------
function createBoard() {
  for (let i = 0; i < 40; i++) {
    const tile = document.createElement("div");
    tile.classList.add("tile");
    tile.dataset.index = i;
    tile.textContent = i;
    board.appendChild(tile);
  }
}
createBoard();

// -----------------------------
// Join Room
// -----------------------------
joinBtn.addEventListener("click", () => {
  username = usernameInput.value.trim();
  room = roomInput.value.trim();

  if (!username || !room) {
    alert("Please enter both username and room ID.");
    return;
  }

  socket.emit("join", { username, room });
});

// -----------------------------
// Joined Successfully (self)
// -----------------------------
socket.on("joined_successfully", (data) => {
  cityName.textContent = `🏙️ Room: ${data.room}`;
  updatePlayers(data.players);
  activityDiv.textContent = `✅ You joined room ${data.room}`;
  rollBtn.disabled = false;
});

// -----------------------------
// Broadcast when any player joins
// -----------------------------
socket.on("player_joined", (data) => {
  updatePlayers(data.players);
  activityDiv.textContent = data.message;
});

// -----------------------------
// Dice Roll
// -----------------------------
rollBtn.addEventListener("click", () => {
  socket.emit("roll_dice", { username, room });
});

// -----------------------------
// Dice Result
// -----------------------------
socket.on("dice_result", (data) => {
  activityDiv.textContent = `${data.player} rolled a ${data.roll} 🎲 → moved to tile ${data.new_position}`;
  movePlayer(data.player, data.new_position);
});

// -----------------------------
// Extra Turn
// -----------------------------
socket.on("extra_turn", (data) => {
  activityDiv.textContent = data.message;
});

// -----------------------------
// Turn Update
// -----------------------------
socket.on("turn_update", (data) => {
  activityDiv.textContent = `🎯 Next player: ${data.next_player}`;
});

// -----------------------------
// Invalid Turn
// -----------------------------
socket.on("invalid_turn", (data) => {
  activityDiv.textContent = data.message;
});

// -----------------------------
// Utility: Update player list
// -----------------------------
function updatePlayers(players) {
  playersDiv.innerHTML = "";
  players.forEach((p, i) => {
    const div = document.createElement("div");
    div.className = "player-tag";
    div.textContent = p;
    if (p === username) div.classList.add("self");
    playersDiv.appendChild(div);

    if (!playerColors[p]) playerColors[p] = COLORS[i % COLORS.length];
    if (!playerPositions[p]) playerPositions[p] = 0;
    renderToken(p, 0);
  });
}

// -----------------------------
// Render a player token on a tile
// -----------------------------
function renderToken(player, position) {
  const oldToken = document.getElementById(`token-${player}`);
  if (oldToken) oldToken.remove();

  const token = document.createElement("div");
  token.id = `token-${player}`;
  token.className = "token";
  token.style.backgroundColor = playerColors[player];
  const tile = document.querySelector(`.tile[data-index='${position}']`);
  if (tile) tile.appendChild(token);
}

// -----------------------------
// Move a player smoothly
// -----------------------------
function movePlayer(player, newPos) {
  const oldPos = playerPositions[player];
  let current = oldPos;

  const moveInterval = setInterval(() => {
    current = (current + 1) % 40;
    renderToken(player, current);
    if (current === newPos) {
      clearInterval(moveInterval);
      playerPositions[player] = newPos;
    }
  }, 200);
}