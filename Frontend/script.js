
const API_URL = "http://127.0.0.1:8000";

// A new temporary session every time the page is opened.
// Nothing is saved permanently in browser storage.
const sessionId = (
    typeof crypto !== "undefined" && crypto.randomUUID
)
    ? crypto.randomUUID()
    : `session-${Date.now()}-${Math.random().toString(36).slice(2)}`;


const messagesContainer = document.getElementById("messages");
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");
const clearButton = document.getElementById("clear-chat");

let isWaiting = false;


// =====================================
// WELCOME SCREEN
// =====================================

function getWelcomeScreen() {

    return `
        <div class="welcome-card" id="welcome-card">

            <div class="welcome-heading">
                <div class="welcome-icon">✦</div>

                <div>
                    <h3>Where shall we go?</h3>
                    <p>Choose a suggestion or ask me anything.</p>
                </div>
            </div>

            <div class="suggestions">

                <button class="suggestion"
                    data-question="What are the best places to visit in Hunza?">
                    <span class="suggestion-icon">⛰</span>
                    <span>
                        <strong>Explore Hunza</strong>
                        <small>Best places to visit</small>
                    </span>
                    <span class="suggestion-arrow">↗</span>
                </button>

                <button class="suggestion"
                    data-question="What is the best time to visit Skardu?">
                    <span class="suggestion-icon">☀</span>
                    <span>
                        <strong>Visit Skardu</strong>
                        <small>Best season to travel</small>
                    </span>
                    <span class="suggestion-arrow">↗</span>
                </button>

                <button class="suggestion"
                    data-question="What local food should I try in Swat?">
                    <span class="suggestion-icon">🍃</span>
                    <span>
                        <strong>Discover Swat</strong>
                        <small>Local food and experiences</small>
                    </span>
                    <span class="suggestion-arrow">↗</span>
                </button>

            </div>

        </div>
    `;
}


// =====================================
// ADD MESSAGE
// =====================================

function addMessage(content, sender, sources = []) {

    const row = document.createElement("div");
    row.className = `message-row ${sender}`;

    const label = document.createElement("div");
    label.className = "message-label";
    label.textContent = sender === "user" ? "YOU" : "NICO AI";

    const message = document.createElement("div");
    message.className = "message";

    // textContent prevents HTML in messages from being executed.
    message.textContent = content;

    row.appendChild(label);
    row.appendChild(message);

    // Display retrieved source documents
    if (sender === "assistant" && sources.length > 0) {

        const details = document.createElement("details");
        details.className = "sources";

        const summary = document.createElement("summary");
        summary.textContent = `View ${sources.length} source document(s)`;

        details.appendChild(summary);

        sources.forEach((source) => {

            const item = document.createElement("div");
            item.className = "source-item";

            const title = document.createElement("strong");

            title.textContent =
                `${source.destination || "Unknown"} — ${source.source || "Unknown"}`;

            const content = document.createElement("p");
            content.textContent = source.content || "";

            item.appendChild(title);
            item.appendChild(content);

            if (typeof source.similarity === "number") {

                const similarity = document.createElement("span");
                similarity.className = "source-similarity";

                similarity.textContent =
                    `Similarity: ${(source.similarity * 100).toFixed(1)}%`;

                item.appendChild(similarity);
            }

            details.appendChild(item);

        });

        row.appendChild(details);
    }

    messagesContainer.appendChild(row);

    messagesContainer.scrollTop = messagesContainer.scrollHeight;

    return row;
}


// =====================================
// LOADING INDICATOR
// =====================================

function showTypingIndicator() {

    const row = document.createElement("div");
    row.className = "message-row assistant";
    row.id = "typing-indicator";

    const label = document.createElement("div");
    label.className = "message-label";
    label.textContent = "NICO AI";

    const indicator = document.createElement("div");
    indicator.className = "message typing-indicator";

    for (let i = 0; i < 3; i++) {

        const dot = document.createElement("span");
        indicator.appendChild(dot);
    }

    row.appendChild(label);
    row.appendChild(indicator);

    messagesContainer.appendChild(row);

    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}


function removeTypingIndicator() {

    const indicator = document.getElementById("typing-indicator");

    if (indicator) {
        indicator.remove();
    }
}


// =====================================
// API REQUEST
// =====================================

async function getAssistantReply(question) {

    const response = await fetch(`${API_URL}/chat`, {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            question: question,
            session_id: sessionId
        })

    });

    if (!response.ok) {

        let errorMessage = `Server error: ${response.status}`;

        try {
            const errorData = await response.json();

            if (errorData.detail) {
                errorMessage = errorData.detail;
            }
        } catch {
            // Keep the default error message.
        }

        throw new Error(errorMessage);
    }

    return await response.json();
}


// =====================================
// SEND QUESTION
// =====================================

async function sendQuestion(question) {

    question = question.trim();

    if (!question || isWaiting) {
        return;
    }

    isWaiting = true;

    // Remove welcome screen after the first question
    const welcomeCard = document.getElementById("welcome-card");

    if (welcomeCard) {
        welcomeCard.remove();
    }

    addMessage(question, "user");

    messageInput.value = "";
    messageInput.style.height = "auto";

    sendButton.disabled = true;

    showTypingIndicator();

    try {

        const result = await getAssistantReply(question);

        removeTypingIndicator();

        addMessage(
            result.answer || "I couldn't generate a response.",
            "assistant",
            result.sources || []
        );

    } catch (error) {

        removeTypingIndicator();

        addMessage(
            `Sorry, something went wrong.\n\n${error.message}\n\nPlease check whether the backend server is running.`,
            "assistant"
        );

        console.error("Chat error:", error);

    } finally {

        isWaiting = false;
        sendButton.disabled = false;
        messageInput.focus();

    }
}


// =====================================
// FORM EVENTS
// =====================================

chatForm.addEventListener("submit", (event) => {

    event.preventDefault();

    sendQuestion(messageInput.value);

});


// Enter sends, Shift + Enter creates a new line
messageInput.addEventListener("keydown", (event) => {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        chatForm.requestSubmit();
    }

});


// Auto-resize input
messageInput.addEventListener("input", () => {

    messageInput.style.height = "auto";

    messageInput.style.height =
        `${Math.min(messageInput.scrollHeight, 150)}px`;

});


// =====================================
// SUGGESTED QUESTIONS
// =====================================

messagesContainer.addEventListener("click", (event) => {

    const suggestion = event.target.closest(".suggestion");

    if (!suggestion) {
        return;
    }

    const question = suggestion.dataset.question;

    if (question) {
        sendQuestion(question);
    }

});


// =====================================
// CLEAR CHAT
// =====================================

clearButton.addEventListener("click", async () => {

    if (isWaiting) {
        return;
    }

    clearButton.disabled = true;

    try {

        const response = await fetch(
            `${API_URL}/chat/${encodeURIComponent(sessionId)}`,
            {
                method: "DELETE"
            }
        );

        if (!response.ok) {
            throw new Error("Could not clear chat on the server.");
        }

        messagesContainer.innerHTML = getWelcomeScreen();

    } catch (error) {

        console.error("Clear chat error:", error);

        alert("Could not clear chat. Please check your backend connection.");

    } finally {

        clearButton.disabled = false;

    }

});


// =====================================
// INTRO SCREEN
// =====================================

// Remove intro from the DOM after its 22-second animation.
// The CSS handles the visual fade.
const introScreen = document.getElementById("intro-screen");

introScreen.addEventListener("animationend", (event) => {

    if (event.animationName === "introFade") {
        introScreen.remove();
    }

});


// Focus input after the intro finishes
setTimeout(() => {

    messageInput.focus();

}, 22500);

