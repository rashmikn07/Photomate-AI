/** PhotoMate AI Main Controller: Theme, Navigation, Session Memory, Chat, Voice Input & Upload. */

import { apiRequest, escapeHtml, showToast } from "./api.js";
import { initCameraModal } from "./camera.js";
import { initPoseStudio } from "./poses.js";
import { initStudioModules } from "./studio.js";

const VIEW_META = {
  chat: ["AI Photography Companion", "Your interactive creative director, lighting mentor & photo studio"],
  poses: ["Smart Pose Studio", "Curated poses with SVG guides, posture filters & camera angle tips"],
  analysis: ["AI Photo Analysis & Doctor", "6-pillar computer vision feedback, Lighting Doctor & One Photo, Five Looks"],
  filters: ["Smart Filter Studio", "10 real OpenCV/Pillow studio filters with live Before/After comparison"],
  stylist: ["Outfit & Colour Stylist", "Coordinate wardrobe colours, accessories & backgrounds"],
  ideas: ["Photo Idea Generator", "Mood-driven concepts with pose, light, backdrop & editing recipes"],
  challenges: ["Challenges & Skill Tracker", "Daily creative photography missions, XP & unlockable studio badges"],
  journal: ["Personal Photo Journal", "Saved favourite photos, albums, memories & custom editing recipes"],
};

const state = {
  currentView: "chat",
  currentSessionId: null,
  chatMode: "companion",
  activeImageId: null,
  activeImageUrl: null,
};

// Elements
const sidebar = document.getElementById("sidebar");
const viewTitle = document.getElementById("viewTitle");
const viewSubtitle = document.getElementById("viewSubtitle");
const activePhotoChip = document.getElementById("activePhotoChip");
const activePhotoThumb = document.getElementById("activePhotoThumb");
const composerAttachment = document.getElementById("composerAttachment");
const composerAttachThumb = document.getElementById("composerAttachThumb");
const globalFileInput = document.getElementById("globalFileInput");

const welcomeHero = document.getElementById("welcomeHero");
const messagesList = document.getElementById("messagesList");
const chatScroll = document.getElementById("chatScroll");
const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");
const chatSendBtn = document.getElementById("chatSendBtn");
const gearSelect = document.getElementById("gearSelect");
const sessionsList = document.getElementById("sessionsList");

// ---------------- Theme Toggle ----------------
function initTheme() {
  const saved = localStorage.getItem("photomate_theme") || "dark";
  document.documentElement.setAttribute("data-theme", saved);
  const btn = document.getElementById("themeToggleBtn");
  btn.textContent = saved === "dark" ? "🌙" : "☀️";
  btn.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("photomate_theme", next);
    btn.textContent = next === "dark" ? "🌙" : "☀️";
  });
}

// ---------------- View Navigation ----------------
function switchView(viewName) {
  state.currentView = viewName;
  document.querySelectorAll(".nav-item").forEach((el) => el.classList.toggle("active", el.dataset.view === viewName));
  document.querySelectorAll(".studio-view").forEach((el) => el.classList.toggle("active", el.id === `view-${viewName}`));
  const [title, sub] = VIEW_META[viewName] || VIEW_META.chat;
  viewTitle.textContent = title;
  viewSubtitle.textContent = sub;
  sidebar.classList.remove("open");
}

document.querySelectorAll(".nav-item").forEach((btn) => {
  btn.addEventListener("click", () => switchView(btn.dataset.view));
});
document.getElementById("openSidebarBtn").addEventListener("click", () => sidebar.classList.add("open"));
document.getElementById("closeSidebarBtn").addEventListener("click", () => sidebar.classList.remove("open"));

// ---------------- Active Photo & Upload ----------------
function setActivePhoto(imageId, imageUrl) {
  state.activeImageId = imageId;
  state.activeImageUrl = imageUrl;
  if (imageId && imageUrl) {
    activePhotoThumb.src = imageUrl;
    activePhotoChip.classList.remove("hidden");
    composerAttachThumb.src = imageUrl;
    composerAttachment.classList.remove("hidden");
  } else {
    activePhotoChip.classList.add("hidden");
    composerAttachment.classList.add("hidden");
  }
}

async function handleImageFile(file) {
  if (!file) return;
  const form = new FormData();
  form.append("file", file);
  if (state.currentSessionId) form.append("session_id", state.currentSessionId);

  try {
    showToast("Uploading photo to PhotoMate Studio…");
    const uploaded = await apiRequest("/api/images/upload", { method: "POST", body: form });
    setActivePhoto(uploaded.id, uploaded.url);
    showToast(`Photo ready! Detected mood: ${uploaded.mood?.mood || "Balanced"} ✨`);

    const autoView = state.currentView === "analysis" ? "analysis" : state.currentView === "filters" ? "filters" : null;
    studio.onPhotoUpdated(uploaded.id, uploaded.url, autoView);
  } catch (err) {
    showToast(err.message, true);
  }
}

function triggerUpload() {
  globalFileInput.value = "";
  globalFileInput.click();
}

globalFileInput.addEventListener("change", () => {
  if (globalFileInput.files && globalFileInput.files[0]) {
    handleImageFile(globalFileInput.files[0]);
  }
});

document.getElementById("globalUploadBtn").addEventListener("click", triggerUpload);
document.getElementById("chatUploadBtn").addEventListener("click", triggerUpload);
document.getElementById("detachPhotoBtn").addEventListener("click", () => composerAttachment.classList.add("hidden"));

const camera = initCameraModal(handleImageFile);
document.getElementById("globalCameraBtn").addEventListener("click", camera.openCamera);
document.getElementById("chatCameraBtn").addEventListener("click", camera.openCamera);

const studio = initStudioModules(state, {
  switchView,
  triggerUpload,
  openCamera: camera.openCamera,
  sendDirectorPrompt: (promptText) => {
    switchView("chat");
    setChatMode("creative_director");
    sendChatMessage(promptText);
  },
});

document.getElementById("chipAnalyzeBtn").addEventListener("click", () => {
  switchView("analysis");
  studio.runAnalysis(state.activeImageId);
});
document.getElementById("chipFilterBtn").addEventListener("click", () => {
  switchView("filters");
  studio.applyCurrentFilter();
});

initPoseStudio((promptText) => {
  switchView("chat");
  sendChatMessage(promptText);
});

// ---------------- Chat Mode & Sessions ----------------
function setChatMode(mode) {
  state.chatMode = mode;
  document.querySelectorAll(".mode-pill[data-mode]").forEach((p) => p.classList.toggle("active", p.dataset.mode === mode));
}

document.querySelectorAll(".mode-pill[data-mode]").forEach((pill) => {
  pill.addEventListener("click", () => setChatMode(pill.dataset.mode));
});

async function loadHealth() {
  try {
    const data = await apiRequest("/api/health");
    const pill = document.getElementById("aiStatusPill");
    const dot = pill.querySelector(".status-dot");
    const txt = document.getElementById("aiStatusText");
    if (data.ai?.connected) {
      dot.classList.add("cloud");
      txt.textContent = `${data.ai.provider} Active`;
    } else {
      dot.classList.remove("cloud");
      txt.textContent = "Smart Offline Studio";
    }
    const poseMsg = data.pose_engine?.active_engine ? ` | Pose: ${data.pose_engine.active_engine}` : "";
    pill.title = `${data.ai?.message || ""}${poseMsg}`;
  } catch {
    document.getElementById("aiStatusText").textContent = "Studio Backend Offline";
  }
}

async function loadSessions() {
  try {
    const data = await apiRequest("/api/sessions");
    const sessions = data.sessions || [];
    if (!state.currentSessionId && sessions.length) {
      state.currentSessionId = sessions[0].id;
    }
    renderSessionsList(sessions);
    if (state.currentSessionId) await loadSessionDetail(state.currentSessionId);
  } catch (err) {
    showToast(err.message, true);
  }
}

function renderSessionsList(sessions) {
  sessionsList.innerHTML = sessions
    .map(
      (s) => `
    <div class="session-row ${s.id === state.currentSessionId ? "active" : ""}" data-id="${escapeHtml(s.id)}">
      <span>💬 ${escapeHtml(s.title)}</span>
      ${sessions.length > 1 ? `<button class="session-del" data-del="${escapeHtml(s.id)}" title="Delete session">✕</button>` : ""}
    </div>
  `
    )
    .join("");

  sessionsList.querySelectorAll(".session-row").forEach((row) => {
    row.addEventListener("click", async (e) => {
      if (e.target.dataset.del) return;
      state.currentSessionId = row.dataset.id;
      await loadSessionDetail(state.currentSessionId);
      renderSessionsList(sessions);
      switchView("chat");
    });
  });

  sessionsList.querySelectorAll(".session-del").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const delId = btn.dataset.del;
      await apiRequest(`/api/sessions/${delId}`, { method: "DELETE" });
      if (state.currentSessionId === delId) state.currentSessionId = null;
      await loadSessions();
    });
  });
}

async function loadSessionDetail(sessionId) {
  const detail = await apiRequest(`/api/sessions/${sessionId}`);
  if (detail.active_image) {
    setActivePhoto(detail.active_image.id, detail.active_image.url);
  } else {
    setActivePhoto(null, null);
  }
  renderMessages(detail.messages || []);
}

function renderMessages(messages) {
  welcomeHero.classList.toggle("hidden", messages.length > 0);
  messagesList.innerHTML = messages.map((m) => renderMessageBubble(m)).join("");
  bindMessageActions();
  chatScroll.scrollTop = chatScroll.scrollHeight;
}

function renderMessageBubble(msg) {
  if (msg.role === "user") {
    return `<div class="msg-bubble msg-user">${escapeHtml(msg.content)}</div>`;
  }
  const st = msg.structured || {};
  const headline = st.headline || "PhotoMate Studio";
  const replyText = st.reply || msg.content;
  const cards = Array.isArray(st.cards) ? st.cards : [];
  const quick = st.quick_action;
  const followUps = Array.isArray(st.follow_ups) ? st.follow_ups : [];

  return `
    <div class="msg-bubble msg-assistant">
      <div class="msg-headline">${escapeHtml(headline)}</div>
      <p>${escapeHtml(replyText)}</p>
      ${
        cards.length
          ? `<div class="msg-cards-grid">
          ${cards
            .map(
              (c) => `
            <div class="resp-subcard">
              <h4>${escapeHtml(c.title)}</h4>
              <ul>${(c.items || []).map((i) => `<li>${escapeHtml(i)}</li>`).join("")}</ul>
            </div>`
            )
            .join("")}
        </div>`
          : ""
      }
      <div class="msg-actions-footer">
        ${
          quick && quick.tab
            ? `<button class="btn btn-soft compact msg-quick-btn" data-tab="${escapeHtml(quick.tab)}" data-filter="${escapeHtml(quick.filter_name || "")}">✨ ${escapeHtml(quick.label || "Open Studio")}</button>`
            : ""
        }
        ${followUps.map((f) => `<button class="followup-chip" data-prompt="${escapeHtml(f)}">${escapeHtml(f)}</button>`).join("")}
      </div>
    </div>
  `;
}

function bindMessageActions() {
  messagesList.querySelectorAll(".msg-quick-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.dataset.filter) {
        studio.openFilterWithPreset(btn.dataset.filter);
      } else {
        switchView(btn.dataset.tab);
      }
    });
  });
  messagesList.querySelectorAll(".followup-chip").forEach((btn) => {
    btn.addEventListener("click", () => sendChatMessage(btn.dataset.prompt));
  });
}

async function sendChatMessage(text) {
  const clean = text.trim();
  if (!clean || !state.currentSessionId) return;

  chatSendBtn.disabled = true;
  chatInput.value = "";

  // Optimistic user bubble
  welcomeHero.classList.add("hidden");
  messagesList.insertAdjacentHTML("beforeend", `<div class="msg-bubble msg-user">${escapeHtml(clean)}</div>`);
  chatScroll.scrollTop = chatScroll.scrollHeight;

  try {
    const res = await apiRequest("/api/chat", {
      method: "POST",
      body: {
        session_id: state.currentSessionId,
        message: clean,
        image_id: state.activeImageId,
        mode: state.chatMode,
        camera_gear: gearSelect.value,
      },
    });
    messagesList.insertAdjacentHTML("beforeend", renderMessageBubble(res.assistant_message));
    bindMessageActions();
    chatScroll.scrollTop = chatScroll.scrollHeight;
    // Refresh session titles silently
    const sList = await apiRequest("/api/sessions");
    renderSessionsList(sList.sessions || []);
  } catch (err) {
    showToast(err.message, true);
  } finally {
    chatSendBtn.disabled = false;
    chatInput.focus();
  }
}

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  sendChatMessage(chatInput.value);
});

document.getElementById("newSessionBtn").addEventListener("click", async () => {
  const res = await apiRequest("/api/sessions", { method: "POST", body: { title: "New Studio Session ✨" } });
  state.currentSessionId = res.session.id;
  await loadSessions();
  switchView("chat");
});

document.getElementById("clearChatBtn").addEventListener("click", async () => {
  if (!state.currentSessionId) return;
  await apiRequest(`/api/sessions/${state.currentSessionId}/clear`, { method: "POST" });
  renderMessages([]);
  showToast("Chat history cleared.");
});

// Welcome Screen 6 Suggested Buttons
document.querySelectorAll(".suggest-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const action = btn.dataset.action;
    if (action === "pose") return switchView("poses");
    if (action === "analyze") {
      switchView("analysis");
      if (state.activeImageId) studio.runAnalysis(state.activeImageId);
      return;
    }
    if (action === "filters") return switchView("filters");
    if (action === "ideas") return switchView("ideas");
    if (action === "stylist") return switchView("stylist");
    if (action === "photoshoot") {
      setChatMode("creative_director");
      sendChatMessage("Create my photoshoot plan with dreamy twilight lighting, poses, outfit colours, and camera angles.");
    }
  });
});

// ---------------- Voice Input (Web Speech API) ----------------
function initVoiceInput() {
  const voiceBtn = document.getElementById("voiceInputBtn");
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) {
    voiceBtn.addEventListener("click", () => {
      showToast("Voice input is supported in Chrome / Edge browsers over localhost or HTTPS.", true);
    });
    return;
  }

  const recognition = new SpeechRec();
  recognition.lang = "en-US";
  recognition.interimResults = false;
  let listening = false;

  voiceBtn.addEventListener("click", () => {
    if (listening) {
      recognition.stop();
      return;
    }
    try {
      listening = true;
      voiceBtn.classList.add("recording");
      recognition.start();
    } catch {
      listening = false;
      voiceBtn.classList.remove("recording");
    }
  });

  recognition.onresult = (event) => {
    const transcript = event.results?.[0]?.[0]?.transcript || "";
    if (transcript) {
      chatInput.value = (chatInput.value ? `${chatInput.value} ` : "") + transcript;
      chatInput.focus();
    }
  };
  recognition.onerror = (ev) => {
    showToast(`Voice input error: ${ev.error}`, true);
  };
  recognition.onend = () => {
    listening = false;
    voiceBtn.classList.remove("recording");
  };
}

// Boot
initTheme();
initVoiceInput();
loadHealth();
loadSessions();
