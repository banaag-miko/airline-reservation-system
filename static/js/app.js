function showToast(message, type = "info") {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.className = `toast ${type} show`;

  void toast.offsetWidth;

  toast.classList.add("show");

  setTimeout(() => {
    toast.classList.remove("show");
  }, 5000);
}

let currentTab = "specific";
let highlightedSeat = null;

function switchTab(tab, event) {
  currentTab = tab;

  document
    .querySelectorAll(".tab-btn")
    .forEach((btn) => btn.classList.remove("active"));
  event.currentTarget.classList.add("active");

  const seatInputWrapper = document.getElementById("seatInputWrapper");
  const reserveBtn = document.getElementById("reserveBtn");
  const assignBtn = document.getElementById("assignBtn");
  const passengerNameInput = document.getElementById("passengerName");
  const chatContainer = document.getElementById("chat_wrapper");

  if (tab === "specific") {
    passengerNameInput.style.display = "block";
    seatInputWrapper.style.display = "block";
    reserveBtn.style.display = "inline-block";
    assignBtn.style.display = "none";
    chatContainer.style.display = "none";
  } else if (tab === "auto") {
    passengerNameInput.style.display = "block";
    seatInputWrapper.style.display = "none";
    reserveBtn.style.display = "none";
    assignBtn.style.display = "inline-block";
    chatContainer.style.display = "none";
    removeHighlight();
  } else if (tab === "chat") {
    chatContainer.style.display = "block";
    passengerNameInput.style.display = "none";
    seatInputWrapper.style.display = "none";
    reserveBtn.style.display = "none";
    assignBtn.style.display = "none";
    removeHighlight();

    const container = document.getElementById("chatContainer");
    if (!container.hasChildNodes()) {
      addMessage(
        "Hello! I'm your airline assistant. How can I help you today?",
        true,
      );
    }
  }
}

function selectSeat(seatElement) {
  if (seatElement.classList.contains("occupied")) return;
  const seatInput = document.getElementById("selectedSeat");
  seatInput.value = seatElement.dataset.seat;
  highlightSeat(seatElement);
}

function highlightSeat(seatElement) {
  removeHighlight();
  seatElement.classList.add("selected-seat");
  highlightedSeat = seatElement;
}

function removeHighlight() {
  if (highlightedSeat) {
    highlightedSeat.classList.remove("selected-seat");
    highlightedSeat = null;
  }
}

document.getElementById("selectedSeat").addEventListener("input", () => {
  const value = document
    .getElementById("selectedSeat")
    .value.trim()
    .toUpperCase();
  const seatFormat = /^\d{1,2}[A-Z]$/;

  removeHighlight();

  if (seatFormat.test(value)) {
    const seatElement = document.querySelector(`.seat[data-seat='${value}']`);
    if (seatElement && !seatElement.classList.contains("occupied")) {
      highlightSeat(seatElement);
    }
  }
});

// Assign specific
async function assignSeat() {
  const name = document.getElementById("passengerName").value.trim();
  const seat_id = document
    .getElementById("selectedSeat")
    .value.trim()
    .toUpperCase();

  if (!name) return showToast("Please enter passenger name.", "error");
  console.log("Seat ID:", seat_id);
  const seatFormat = /^\d{1,2}[A-Z]$/;
  if (!seatFormat.test(seat_id))
    return showToast("Invalid seat format (e.g., A1).", "error");

  const response = await fetch("/assign-seat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, seat_id }),
  });

  const data = await response.json();
  console.log("Response:", data);

  if (response.ok) {
    showToast(data.data.message, "success");
    setTimeout(() => location.reload(), 1000);
  } else {
    showToast(data.error.message, "error");
  }
}

// Auto assign first
async function assignFirst() {
  const name = document.getElementById("passengerName").value.trim();
  if (!name) return showToast("Please enter passenger name.", "error");

  const response = await fetch("/assign-first", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name }),
  });

  const data = await response.json();

  if (response.ok) {
    showToast(data.data.message, "success");
    setTimeout(() => location.reload(), 1000);
  } else {
    showToast(data.error.message, "error");
  }
}

// Chatbot
function addMessage(text, isBot = true) {
  const container = document.getElementById("chatContainer");
  const message = document.createElement("div");
  message.style.marginBottom = "10px";
  message.style.padding = "8px 12px";
  message.style.borderRadius = "12px";
  message.style.maxWidth = "80%";
  message.style.alignSelf = isBot ? "flex-start" : "flex-end";
  message.style.background = isBot ? "#e3f2fd" : "#4CAF50";
  message.style.color = isBot ? "#000" : "#fff";
  message.innerText = text;
  container.appendChild(message);
  container.scrollTop = container.scrollHeight;
}

// function showOptions(options) {
//   const optionsDiv = document.getElementById("chatOptions");
//   optionsDiv.innerHTML = "";
//   options.forEach((option) => {
//     const btn = document.createElement("button");
//     btn.innerText = option;
//     btn.className = "followup-btn";
//     btn.onclick = () => handleQuestion(option);
//     optionsDiv.appendChild(btn);
//   });
// }

async function handleQuestion(question) {
  addMessage(question, false);
  const loader = document.getElementById("loader");
  loader.style.display = "block";
  try {
    const response = await fetch("/chatbot", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await response.json();
    if (!response.ok) {
      addMessage(data.error.message || "An error occurred.", true);
      showToast(data.error.message || "An error occurred.", "error");
      return;
    }
    setTimeout(() => {
      addMessage(data.data.answer, true);
      // showOptions(data.data.followups || []);
    }, 400);
  } finally {
    loader.style.display = "none";
  }
}

switchTab("specific", {
  currentTarget: document.querySelector(".tab-btn.active"),
});

async function sendMessage() {
  const input = document.getElementById("chatInput");
  const question = input.value.trim();

  if (!question) return;

  input.value = "";
  await handleQuestion(question);
}
