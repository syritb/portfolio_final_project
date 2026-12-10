/* Portfolio chat bubble: opens a small panel and sends questions to /chat/. */
(function () {
  "use strict";

  const root = document.querySelector(".chat-widget");
  if (!root) return;

  const launcher = root.querySelector(".chat-launcher");
  const panel = root.querySelector(".chat-panel");
  const closeBtn = root.querySelector(".chat-panel__close");
  const expandBtn = root.querySelector(".chat-panel__expand");
  const newBtn = root.querySelector(".chat-panel__new");
  const messages = root.querySelector(".chat-panel__messages");
  const greeting = messages.querySelector(".chat-msg--bot").textContent;
  const suggestions = root.querySelector(".chat-panel__suggestions");
  const form = root.querySelector(".chat-panel__form");
  const input = form.querySelector("input[name='message']");
  const sendBtn = form.querySelector(".chat-send");
  const csrf = form.querySelector("input[name='csrfmiddlewaretoken']").value;
  const url = root.dataset.chatUrl;
  const STORE = "portfolio-chat-history";

  // Conversation turns sent back to the server for context: [{role, text}]
  let history = [];
  let busy = false;

  function save() {
    try { sessionStorage.setItem(STORE, JSON.stringify(history.slice(-12))); } catch (e) { /* storage unavailable */ }
  }

  function addMessage(text, who) {
    const el = document.createElement("div");
    el.className = "chat-msg chat-msg--" + who;
    el.textContent = text; // textContent: never inject HTML from the model
    messages.appendChild(el);
    messages.scrollTop = messages.scrollHeight;
    return el;
  }

  function restore() {
    try {
      const saved = JSON.parse(sessionStorage.getItem(STORE) || "[]");
      if (Array.isArray(saved) && saved.length) {
        history = saved;
        history.forEach((t) => addMessage(t.text, t.role === "user" ? "user" : "bot"));
        suggestions.hidden = true;
      }
    } catch (e) { /* ignore */ }
  }

  function setOpen(open) {
    panel.hidden = !open;
    launcher.setAttribute("aria-expanded", String(open));
    root.classList.toggle("is-open", open);
    if (open) {
      input.focus();
      messages.scrollTop = messages.scrollHeight;
    } else {
      launcher.focus();
    }
  }

  async function ask(question) {
    question = question.trim();
    if (!question || busy) return;
    busy = true;
    sendBtn.disabled = true;
    suggestions.hidden = true;
    addMessage(question, "user");
    input.value = "";

    const typing = addMessage("", "bot");
    typing.classList.add("chat-msg--typing");
    typing.setAttribute("aria-label", "Assistant is typing");
    typing.innerHTML = "<span></span><span></span><span></span>";

    try {
      const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        credentials: "same-origin",
        body: JSON.stringify({ message: question, history: history }),
      });
      const data = await response.json().catch(() => ({}));
      typing.remove();
      if (response.ok && data.reply) {
        addMessage(data.reply, "bot");
        history.push({ role: "user", text: question }, { role: "model", text: data.reply });
        save();
      } else {
        addMessage(data.error || "Sorry, something went wrong. Please try again.", "error");
      }
    } catch (e) {
      typing.remove();
      addMessage("I couldn't connect. Please check your internet connection and try again.", "error");
    } finally {
      busy = false;
      sendBtn.disabled = false;
      input.focus();
    }
  }

    // Start over: clear the conversation, its saved copy and the screen.
  function newChat() {
    if (busy) return;
    history = [];
    try { sessionStorage.removeItem(STORE); } catch (e) { /* ignore */ }
    messages.innerHTML = "";
    addMessage(greeting, "bot");
    suggestions.hidden = false;
    input.value = "";
    input.focus();
  }

  launcher.addEventListener("click", () => setOpen(panel.hidden));
  newBtn.addEventListener("click", newChat);
  closeBtn.addEventListener("click", () => setOpen(false));
  expandBtn.addEventListener("click", () => {
    const expanded = root.classList.toggle("is-expanded");
    expandBtn.setAttribute("aria-pressed", String(expanded));
    expandBtn.setAttribute("aria-label", expanded ? "Shrink chat" : "Expand chat");
    expandBtn.querySelector("i").className = "bi " + (expanded ? "bi-arrows-angle-contract" : "bi-arrows-angle-expand");
    messages.scrollTop = messages.scrollHeight;
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !panel.hidden) setOpen(false);
  });
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    ask(input.value);
  });
  suggestions.addEventListener("click", (e) => {
    const chip = e.target.closest(".chat-chip");
    if (chip) ask(chip.textContent);
  });

  restore();
})();
