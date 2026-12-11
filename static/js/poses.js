/** Smart Pose Studio with custom SVG pose illustrations and Pose Match Assistant. */

import { apiRequest, escapeHtml, showToast } from "./api.js";

function renderPoseSvg(svgPose) {
  const stroke = "#e6ddff";
  const accent = "#a78bfa";
  const frameGuides = `
    <rect x="8" y="8" width="124" height="134" rx="10" stroke="rgba(200,182,255,0.22)" stroke-dasharray="4 4" fill="none"/>
    <line x1="49" y1="8" x2="49" y2="142" stroke="rgba(200,182,255,0.12)" stroke-width="1"/>
    <line x1="91" y1="8" x2="91" y2="142" stroke="rgba(200,182,255,0.12)" stroke-width="1"/>
  `;

  const figures = {
    over_shoulder: `
      <circle cx="64" cy="36" r="12" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M58 49 C48 58, 46 84, 52 114" stroke="${stroke}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
      <path d="M72 49 C82 58, 84 84, 78 114" stroke="${stroke}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
      <path d="M55 56 C46 52, 48 42, 57 38" stroke="${accent}" stroke-width="2.6" stroke-linecap="round" fill="none"/>
      <path d="M54 114 L50 134 M76 114 L82 134" stroke="${stroke}" stroke-width="2.6" stroke-linecap="round"/>
    `,
    traditional_drape: `
      <circle cx="70" cy="34" r="11" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M56 50 L84 50 L96 124 L44 124 Z" stroke="${stroke}" stroke-width="2.4" fill="rgba(124,58,237,0.16)"/>
      <path d="M56 54 C42 66, 36 80, 48 86" stroke="${accent}" stroke-width="2.6" stroke-linecap="round" fill="none"/>
      <path d="M84 52 C98 62, 102 82, 88 94" stroke="${accent}" stroke-width="2.4" stroke-dasharray="3 3" fill="none"/>
    `,
    wall_lean: `
      <line x1="34" y1="20" x2="34" y2="136" stroke="${accent}" stroke-width="3" stroke-linecap="round"/>
      <circle cx="60" cy="35" r="11" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M48 52 L74 52 L72 95 L50 95 Z" stroke="${stroke}" stroke-width="2.5" fill="rgba(124,58,237,0.14)"/>
      <path d="M50 95 L48 134 M70 95 L82 115 L72 134" stroke="${stroke}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
      <path d="M74 55 L82 76 L72 86" stroke="${accent}" stroke-width="2.5" stroke-linecap="round" fill="none"/>
    `,
    cuff_adjust: `
      <circle cx="70" cy="35" r="11" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M52 52 L88 52 L84 102 L56 102 Z" stroke="${stroke}" stroke-width="2.5" fill="rgba(124,58,237,0.15)"/>
      <path d="M52 56 L44 78 L66 76" stroke="${accent}" stroke-width="2.6" stroke-linecap="round" fill="none"/>
      <path d="M88 56 L92 78 L72 76" stroke="${accent}" stroke-width="2.6" stroke-linecap="round" fill="none"/>
      <path d="M60 102 L58 134 M80 102 L82 134" stroke="${stroke}" stroke-width="2.6" stroke-linecap="round"/>
    `,
    stairs_sit: `
      <path d="M26 124 L62 124 L62 104 L96 104 L96 86 L120 86" stroke="rgba(200,182,255,0.38)" stroke-width="2.2" fill="none"/>
      <circle cx="64" cy="40" r="11" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M62 52 L56 88 L82 88 L90 120" stroke="${stroke}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
      <path d="M56 88 L42 74 L42 108" stroke="${accent}" stroke-width="2.8" stroke-linecap="round" fill="none"/>
    `,
    cafe_sit: `
      <line x1="28" y1="104" x2="114" y2="104" stroke="${accent}" stroke-width="2.6" stroke-linecap="round"/>
      <circle cx="66" cy="42" r="11" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M58 56 L52 102 M76 56 L82 102" stroke="${stroke}" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M56 64 L44 82 L60 54" stroke="${accent}" stroke-width="2.5" stroke-linecap="round" fill="none"/>
      <rect x="86" y="90" width="14" height="14" rx="3" stroke="${stroke}" stroke-width="2" fill="none"/>
    `,
    walking_stride: `
      <circle cx="72" cy="34" r="11" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M70 46 L68 88" stroke="${stroke}" stroke-width="3" stroke-linecap="round"/>
      <path d="M68 88 L48 130 M68 88 L90 128" stroke="${stroke}" stroke-width="2.8" stroke-linecap="round"/>
      <path d="M70 54 L48 76 M70 54 L92 74" stroke="${accent}" stroke-width="2.5" stroke-linecap="round"/>
    `,
    mirror_selfie: `
      <rect x="26" y="20" width="88" height="114" rx="8" stroke="${accent}" stroke-width="2.2" fill="rgba(124,58,237,0.10)"/>
      <circle cx="68" cy="48" r="10" stroke="${stroke}" stroke-width="2.5" fill="rgba(167,139,250,0.18)"/>
      <path d="M54 64 L82 64 L86 120 L50 120 Z" stroke="${stroke}" stroke-width="2.4" fill="none"/>
      <rect x="82" y="66" width="12" height="20" rx="3" stroke="${accent}" stroke-width="2.2" fill="rgba(200,182,255,0.3)"/>
    `,
    chair_lean: `
      <path d="M44 92 L96 92 M48 92 L48 130 M92 92 L92 130" stroke="rgba(200,182,255,0.4)" stroke-width="2.2"/>
      <circle cx="72" cy="40" r="11" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M66 52 L58 88 L46 126 M78 52 L84 88 L94 126" stroke="${stroke}" stroke-width="2.7" stroke-linecap="round" fill="none"/>
      <path d="M62 58 L54 80 L70 84 L82 62" stroke="${accent}" stroke-width="2.4" stroke-linecap="round" fill="none"/>
    `,
    jhumka_touch: `
      <circle cx="68" cy="48" r="15" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M42 126 C44 92, 54 78, 68 78 C82 78, 92 92, 96 126" stroke="${stroke}" stroke-width="2.6" fill="rgba(124,58,237,0.14)"/>
      <path d="M88 94 C98 80, 96 62, 84 56" stroke="${accent}" stroke-width="2.6" stroke-linecap="round" fill="none"/>
      <circle cx="83" cy="60" r="3" fill="${accent}"/>
    `,
    candid_laugh: `
      <circle cx="70" cy="36" r="11" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M65 38 Q70 43 75 38" stroke="${accent}" stroke-width="2" fill="none"/>
      <path d="M68 48 L66 90 M66 90 L52 130 M66 90 L84 128" stroke="${stroke}" stroke-width="2.8" stroke-linecap="round"/>
      <path d="M68 56 L46 66 M68 56 L88 46" stroke="${accent}" stroke-width="2.5" stroke-linecap="round"/>
    `,
    window_sit: `
      <rect x="24" y="20" width="38" height="92" rx="4" stroke="${accent}" stroke-width="2" fill="rgba(200,182,255,0.12)"/>
      <circle cx="84" cy="60" r="10" stroke="${stroke}" stroke-width="2.6" fill="rgba(167,139,250,0.18)"/>
      <path d="M82 72 L76 112 L52 120 L74 126 L104 124" stroke="${stroke}" stroke-width="2.7" stroke-linecap="round" fill="none"/>
    `,
  };

  return `<svg viewBox="0 0 140 150" xmlns="http://www.w3.org/2000/svg">${frameGuides}${figures[svgPose] || figures.over_shoulder}</svg>`;
}

export function initPoseStudio(onAskChatPose) {
  const genderEl = document.getElementById("poseGender");
  const styleEl = document.getElementById("poseStyle");
  const locationEl = document.getElementById("poseLocation");
  const postureEl = document.getElementById("posePosture");
  const searchEl = document.getElementById("poseSearch");
  const resetBtn = document.getElementById("poseResetBtn");
  const grid = document.getElementById("posesGrid");

  async function loadPoses() {
    try {
      const data = await apiRequest("/api/poses/match", {
        method: "POST",
        body: {
          gender: genderEl.value,
          style: styleEl.value,
          location: locationEl.value,
          posture: postureEl.value,
          query: searchEl.value,
        },
      });
      renderPoses(data.poses || []);
    } catch (err) {
      showToast(err.message, true);
    }
  }

  function renderPoses(poses) {
    if (!poses.length) {
      grid.innerHTML = `<div class="empty-studio-card" style="grid-column: 1 / -1;"><h3>No exact pose match</h3><p>Try widening one of the filters or resetting filters.</p></div>`;
      return;
    }
    grid.innerHTML = poses
      .map(
        (p) => `
      <article class="pose-card">
        <div class="pose-visual">
          ${renderPoseSvg(p.svg_pose)}
          <span class="pose-vibe-tag">${escapeHtml(p.vibe)}</span>
        </div>
        <div class="pose-body">
          <h3>${escapeHtml(p.title)}</h3>
          <div class="pose-tags">
            <span class="badge-pill purple">${escapeHtml(p.gender)}</span>
            <span class="badge-pill">${escapeHtml(p.posture)}</span>
            <span class="badge-pill">${escapeHtml(p.environment)}</span>
            ${p.categories.slice(0, 3).map((c) => `<span class="badge-pill">${escapeHtml(c.replace("_", " "))}</span>`).join("")}
          </div>
          <ol class="pose-steps">
            ${p.instructions.map((step) => `<li>${escapeHtml(step)}</li>`).join("")}
          </ol>
          <div class="pose-meta">
            <div><strong>Angle:</strong> ${escapeHtml(p.camera_angle)}</div>
            <div style="margin-top:4px;"><strong>Light:</strong> ${escapeHtml(p.lighting_note)}</div>
          </div>
          <button class="btn btn-soft compact pose-ask-btn" data-title="${escapeHtml(p.title)}">✨ Ask AI to Customize This Pose</button>
        </div>
      </article>
    `
      )
      .join("");

    grid.querySelectorAll(".pose-ask-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        onAskChatPose(`Customize the "${btn.dataset.title}" pose for my shoot with outfit & lighting tips.`);
      });
    });
  }

  [genderEl, styleEl, locationEl, postureEl].forEach((el) => el.addEventListener("change", loadPoses));
  searchEl.addEventListener("input", loadPoses);
  resetBtn.addEventListener("click", () => {
    genderEl.value = "all";
    styleEl.value = "all";
    locationEl.value = "all";
    postureEl.value = "all";
    searchEl.value = "";
    loadPoses();
  });

  loadPoses();
  return { loadPoses };
}
