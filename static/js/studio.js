/** Studio Modules: Analysis, Lighting Doctor, Five Looks, Filter Studio, Stylist, Ideas, Challenges, Journal. */

import { apiRequest, escapeHtml, showToast } from "./api.js";

export function initStudioModules(state, helpers) {
  let filterCatalog = [];
  let currentFilterId = "natural_look";
  let lastEditedFilename = null;
  let lastAppliedParams = null;
  let filterDebounceTimer = null;

  // ---------------- Analysis + Lighting Doctor + Five Looks + Captions ----------------
  const analysisEmpty = document.getElementById("analysisEmpty");
  const analysisResults = document.getElementById("analysisResults");
  const analysisPreviewImg = document.getElementById("analysisPreviewImg");
  const analysisPalette = document.getElementById("analysisPalette");
  const analysisScoreRing = document.getElementById("analysisScoreRing");
  const analysisScoreNum = document.getElementById("analysisScoreNum");
  const analysisMoodTitle = document.getElementById("analysisMoodTitle");
  const analysisMoodSummary = document.getElementById("analysisMoodSummary");
  const lightingDoctorBox = document.getElementById("lightingDoctorBox");
  const analysisPillars = document.getElementById("analysisPillars");
  const fiveLooksSection = document.getElementById("fiveLooksSection");
  const fiveLooksGrid = document.getElementById("fiveLooksGrid");
  const captionsSection = document.getElementById("captionsSection");
  const captionsGrid = document.getElementById("captionsGrid");

  async function runAnalysis(imageId = state.activeImageId) {
    if (!imageId) {
      analysisEmpty.classList.remove("hidden");
      analysisResults.classList.add("hidden");
      showToast("Upload or capture a photo first to analyze it.", true);
      return;
    }
    try {
      showToast("Analyzing lighting, composition & mood…");
      const data = await apiRequest(`/api/analyze/${imageId}`, { method: "POST" });
      analysisEmpty.classList.add("hidden");
      analysisResults.classList.remove("hidden");
      fiveLooksSection.classList.add("hidden");
      captionsSection.classList.add("hidden");

      analysisPreviewImg.src = data.image_url;
      analysisPalette.innerHTML = (data.palette || [])
        .map((hex) => `<div class="swatch-dot" style="background:${escapeHtml(hex)}">${escapeHtml(hex)}</div>`)
        .join("");

      analysisScoreNum.textContent = String(data.overall_score);
      analysisScoreRing.style.setProperty("--pct", String(data.overall_score));
      analysisMoodTitle.textContent = data.mood?.mood || "Balanced";
      analysisMoodSummary.textContent = data.mood?.vibe_summary || "";

      const doc = data.lighting_doctor;
      lightingDoctorBox.innerHTML = `
        <h4>💡 Lighting Doctor: ${escapeHtml(doc.diagnosis)}</h4>
        <ul>
          ${doc.practical_fixes.map((fix) => `<li>${escapeHtml(fix)}</li>`).join("")}
        </ul>
        <p style="margin-top:8px; color: var(--lavender-soft); font-size:0.8rem;"><strong>Recommended Settings:</strong> ${escapeHtml(doc.recommended_camera_settings)}</p>
      `;

      analysisPillars.innerHTML = (data.pillars || [])
        .map(
          (p) => `
        <div class="pillar-card">
          <div class="pillar-head">
            <strong>${escapeHtml(p.title)}</strong>
            <span class="pillar-score">${p.score}/100</span>
          </div>
          <div style="font-size:0.84rem; font-weight:600;">${escapeHtml(p.status)}</div>
          <div class="pillar-metrics">${escapeHtml(p.metrics)}</div>
          <p class="pillar-tip">${escapeHtml(p.suggestion)}</p>
        </div>
      `
        )
        .join("");

      refreshChallenges();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  document.getElementById("runAnalysisBtn").addEventListener("click", () => runAnalysis());
  document.getElementById("analysisUploadBtn").addEventListener("click", helpers.triggerUpload);
  document.getElementById("analysisEmptyUpload").addEventListener("click", helpers.triggerUpload);
  document.getElementById("analysisEmptyCamera").addEventListener("click", helpers.openCamera);

  document.getElementById("generateFiveLooksBtn").addEventListener("click", async () => {
    if (!state.activeImageId) return showToast("Select a photo first.", true);
    try {
      showToast("Rendering 5 curated studio looks…");
      const data = await apiRequest(`/api/five-looks/${state.activeImageId}`, { method: "POST" });
      fiveLooksSection.classList.remove("hidden");
      fiveLooksGrid.innerHTML = (data.looks || [])
        .map(
          (look) => `
        <div class="look-card" data-filter="${escapeHtml(look.filter_name)}">
          <img src="${escapeHtml(look.preview_url)}" alt="${escapeHtml(look.title)}" />
          <div class="look-card-info">
            <h4>${escapeHtml(look.title)}</h4>
            <p>${escapeHtml(look.description)}</p>
          </div>
        </div>
      `
        )
        .join("");
      fiveLooksGrid.querySelectorAll(".look-card").forEach((card) => {
        card.addEventListener("click", () => {
          openFilterWithPreset(card.dataset.filter);
        });
      });
    } catch (err) {
      showToast(err.message, true);
    }
  });

  document.getElementById("generateCaptionsBtn").addEventListener("click", async () => {
    if (!state.activeImageId) return showToast("Select a photo first.", true);
    try {
      const data = await apiRequest(`/api/captions/${state.activeImageId}`, { method: "POST" });
      captionsSection.classList.remove("hidden");
      const shortList = (data.captions?.short || []).map(
        (c) => `<div class="caption-item"><span>${escapeHtml(c)}</span><button class="mini-btn copy-cap-btn" data-txt="${escapeHtml(c)}">Copy</button></div>`
      );
      const storyList = (data.captions?.story || []).map(
        (c) => `<div class="caption-item"><span>${escapeHtml(c)}</span><button class="mini-btn copy-cap-btn" data-txt="${escapeHtml(c)}">Copy</button></div>`
      );
      captionsGrid.innerHTML = `
        <div><h4 style="margin-bottom:8px;color:var(--lavender-soft)">Short Aesthetic Captions</h4><div style="display:flex;flex-direction:column;gap:8px">${shortList.join("")}</div></div>
        <div><h4 style="margin-bottom:8px;color:var(--lavender-soft)">Storytelling Descriptions</h4><div style="display:flex;flex-direction:column;gap:8px">${storyList.join("")}</div></div>
      `;
      captionsGrid.querySelectorAll(".copy-cap-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
          await navigator.clipboard?.writeText(btn.dataset.txt);
          showToast("Caption copied!");
        });
      });
    } catch (err) {
      showToast(err.message, true);
    }
  });

  // ---------------- Smart Filter Studio ----------------
  const filterEmpty = document.getElementById("filterEmpty");
  const filterWorkspace = document.getElementById("filterWorkspace");
  const compareBeforeImg = document.getElementById("compareBeforeImg");
  const compareAfterImg = document.getElementById("compareAfterImg");
  const compareAfterWrap = document.getElementById("compareAfterWrap");
  const compareDivider = document.getElementById("compareDivider");
  const compareSlider = document.getElementById("compareSlider");
  const activeFilterLabel = document.getElementById("activeFilterLabel");
  const presetsGrid = document.getElementById("filterPresetsGrid");
  const downloadEditedBtn = document.getElementById("downloadEditedBtn");
  const saveToJournalBtn = document.getElementById("saveToJournalBtn");

  const sliders = {
    intensity: document.getElementById("sliderIntensity"),
    exposure: document.getElementById("sliderExposure"),
    contrast: document.getElementById("sliderContrast"),
    warmth: document.getElementById("sliderWarmth"),
    vignette: document.getElementById("sliderVignette"),
    fade: document.getElementById("sliderFade"),
  };

  function syncSliderLabels() {
    document.getElementById("valIntensity").textContent = `${sliders.intensity.value}%`;
    document.getElementById("valExposure").textContent = sliders.exposure.value;
    document.getElementById("valContrast").textContent = sliders.contrast.value;
    document.getElementById("valWarmth").textContent = sliders.warmth.value;
    document.getElementById("valVignette").textContent = `${sliders.vignette.value}%`;
    document.getElementById("valFade").textContent = `${sliders.fade.value}%`;
  }

  compareSlider.addEventListener("input", () => {
    const pct = Number(compareSlider.value);
    compareAfterWrap.style.clipPath = `inset(0 0 0 ${pct}%)`;
    compareDivider.style.left = `${pct}%`;
  });

  async function loadFilterCatalog() {
    try {
      const data = await apiRequest("/api/filters");
      filterCatalog = data.filters || [];
      renderPresetButtons();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  function renderPresetButtons() {
    presetsGrid.innerHTML = filterCatalog
      .map(
        (f) => `
      <button class="preset-btn ${f.id === currentFilterId ? "active" : ""}" data-id="${escapeHtml(f.id)}" title="${escapeHtml(f.tagline)}">
        <span class="preset-swatch" style="background:linear-gradient(135deg, ${f.swatch[0]}, ${f.swatch[1]})"></span>
        <span>${escapeHtml(f.name)}</span>
      </button>
    `
      )
      .join("");
    presetsGrid.querySelectorAll(".preset-btn").forEach((btn) => {
      btn.addEventListener("click", () => selectPreset(btn.dataset.id));
    });
  }

  function selectPreset(filterId, customDefaults = null) {
    currentFilterId = filterId;
    const preset = filterCatalog.find((f) => f.id === filterId);
    const defs = customDefaults || preset?.defaults || {
      intensity: 1,
      exposure: 0,
      contrast: 0,
      warmth: 0,
      vignette: 0,
      fade: 0,
    };
    sliders.intensity.value = Math.round((defs.intensity ?? 1) * 100);
    sliders.exposure.value = Math.round(defs.exposure ?? 0);
    sliders.contrast.value = Math.round(defs.contrast ?? 0);
    sliders.warmth.value = Math.round(defs.warmth ?? 0);
    sliders.vignette.value = Math.round((defs.vignette ?? 0) * 100);
    sliders.fade.value = Math.round((defs.fade ?? 0) * 100);
    syncSliderLabels();
    renderPresetButtons();
    applyCurrentFilter();
  }

  async function applyCurrentFilter() {
    if (!state.activeImageId) return;
    filterEmpty.classList.add("hidden");
    filterWorkspace.classList.remove("hidden");
    compareBeforeImg.src = state.activeImageUrl;

    const payload = {
      image_id: state.activeImageId,
      filter_name: currentFilterId,
      intensity: Number(sliders.intensity.value) / 100,
      exposure: Number(sliders.exposure.value),
      contrast: Number(sliders.contrast.value),
      warmth: Number(sliders.warmth.value),
      vignette: Number(sliders.vignette.value) / 100,
      fade: Number(sliders.fade.value) / 100,
      session_id: state.currentSessionId,
    };

    try {
      const res = await apiRequest("/api/filters/apply", { method: "POST", body: payload });
      compareAfterImg.src = res.edited_url;
      lastEditedFilename = res.edited_filename;
      lastAppliedParams = payload;
      const presetName = filterCatalog.find((f) => f.id === currentFilterId)?.name || currentFilterId;
      activeFilterLabel.textContent = `After • ${presetName}`;
      downloadEditedBtn.href = res.download_url;
      downloadEditedBtn.classList.remove("hidden");
      saveToJournalBtn.classList.remove("hidden");
      refreshChallenges();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  function scheduleFilterApply() {
    syncSliderLabels();
    clearTimeout(filterDebounceTimer);
    filterDebounceTimer = setTimeout(applyCurrentFilter, 180);
  }

  Object.values(sliders).forEach((sl) => sl.addEventListener("input", scheduleFilterApply));
  document.getElementById("resetSlidersBtn").addEventListener("click", () => selectPreset(currentFilterId));
  document.getElementById("filterUploadBtn").addEventListener("click", helpers.triggerUpload);
  document.getElementById("filterEmptyUpload").addEventListener("click", helpers.triggerUpload);
  document.getElementById("filterEmptyCamera").addEventListener("click", helpers.openCamera);

  document.getElementById("saveRecipeBtn").addEventListener("click", async () => {
    const nameInput = document.getElementById("recipeNameInput");
    const name = nameInput.value.trim();
    if (!name) return showToast("Please enter a name for your editing recipe.", true);
    try {
      await apiRequest("/api/recipes", {
        method: "POST",
        body: {
          name,
          filter_name: currentFilterId,
          intensity: Number(sliders.intensity.value) / 100,
          exposure: Number(sliders.exposure.value),
          contrast: Number(sliders.contrast.value),
          warmth: Number(sliders.warmth.value),
          vignette: Number(sliders.vignette.value) / 100,
          fade: Number(sliders.fade.value) / 100,
        },
      });
      nameInput.value = "";
      showToast(`Saved recipe "${name}"!`);
      refreshJournal();
      refreshChallenges();
    } catch (err) {
      showToast(err.message, true);
    }
  });

  function openFilterWithPreset(filterId, customRecipe = null) {
    helpers.switchView("filters");
    if (!state.activeImageId) {
      showToast("Upload or capture a photo to preview this filter.", true);
      return;
    }
    selectPreset(filterId, customRecipe);
  }

  // ---------------- Outfit & Colour Stylist ----------------
  const stylistForm = document.getElementById("stylistForm");
  const stylistOutput = document.getElementById("stylistOutput");

  async function runStylist() {
    try {
      const data = await apiRequest("/api/stylist", {
        method: "POST",
        body: {
          category: document.getElementById("stylistCategory").value,
          background: document.getElementById("stylistBackground").value,
          skin_undertone: document.getElementById("stylistUndertone").value,
          mood: document.getElementById("stylistMood").value,
          occasion: document.getElementById("stylistOccasion").value,
        },
      });
      stylistOutput.innerHTML = `
        <div class="studio-card">
          <h3>${escapeHtml(data.headline)}</h3>
          <p style="color:var(--text-muted); margin:8px 0 14px; font-size:0.9rem;">${escapeHtml(data.background_coordination)}</p>
          <div style="display:grid; grid-template-columns:repeat(2,1fr); gap:10px; margin-bottom:14px;">
            ${data.colour_palette
              .map(
                (c) => `
              <div style="display:flex;align-items:center;gap:10px;background:var(--bg-soft);padding:8px 10px;border-radius:12px;">
                <span style="width:26px;height:26px;border-radius:8px;background:${escapeHtml(c.hex)};border:1px solid rgba(255,255,255,0.2)"></span>
                <div><div style="font-size:0.84rem;font-weight:600;">${escapeHtml(c.name)}</div><div style="font-size:0.72rem;color:var(--text-muted)">${escapeHtml(c.hex)}</div></div>
              </div>
            `
              )
              .join("")}
          </div>
          <div style="font-size:0.83rem;color:var(--lavender-soft);"><strong>Undertone Tip:</strong> ${escapeHtml(data.undertone_note)}</div>
          <div style="font-size:0.81rem;color:var(--text-muted);margin-top:6px;"><strong>Avoid:</strong> ${escapeHtml(data.avoid_note)}</div>
        </div>
        <div class="studio-card">
          <h4 style="color:var(--lavender);margin-bottom:8px;">Outfit Ideas</h4>
          <ul style="padding-left:18px;color:var(--text-muted);font-size:0.87rem;display:flex;flex-direction:column;gap:6px;margin-bottom:14px;">
            ${data.outfit_ideas.map((o) => `<li>${escapeHtml(o)}</li>`).join("")}
          </ul>
          <h4 style="color:var(--lavender);margin-bottom:8px;">Accessories &amp; Details</h4>
          <ul style="padding-left:18px;color:var(--text-muted);font-size:0.87rem;display:flex;flex-direction:column;gap:6px;margin-bottom:14px;">
            ${data.accessories.map((a) => `<li>${escapeHtml(a)}</li>`).join("")}
          </ul>
          <button class="btn btn-soft compact" id="stylistApplyFilterBtn">🎨 Try Recommended Filter</button>
        </div>
      `;
      document.getElementById("stylistApplyFilterBtn").addEventListener("click", () => {
        openFilterWithPreset(data.recommended_filter || "purple_aesthetic");
      });
    } catch (err) {
      showToast(err.message, true);
    }
  }

  stylistForm.addEventListener("submit", (e) => {
    e.preventDefault();
    runStylist();
  });

  // ---------------- Photo Idea Generator ----------------
  const ideaMoodPills = document.getElementById("ideaMoodPills");
  const ideasGrid = document.getElementById("ideasGrid");
  let activeIdeaPack = "dreamy_aesthetic";

  async function initIdeas() {
    try {
      const data = await apiRequest("/api/ideas");
      const packs = data.packs || [];
      ideaMoodPills.innerHTML = packs
        .map(
          (p) =>
            `<button class="mode-pill ${p.id === activeIdeaPack ? "active" : ""}" data-pack="${escapeHtml(p.id)}">${escapeHtml(p.label)}</button>`
        )
        .join("");
      ideaMoodPills.querySelectorAll(".mode-pill").forEach((btn) => {
        btn.addEventListener("click", () => loadIdeaPack(btn.dataset.pack));
      });
      renderIdeaConcepts(data.default);
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function loadIdeaPack(packId) {
    activeIdeaPack = packId;
    ideaMoodPills.querySelectorAll(".mode-pill").forEach((b) => b.classList.toggle("active", b.dataset.pack === packId));
    try {
      const data = await apiRequest("/api/ideas", {
        method: "POST",
        body: { mood_or_occasion: packId },
      });
      renderIdeaConcepts(data);
    } catch (err) {
      showToast(err.message, true);
    }
  }

  function renderIdeaConcepts(pack) {
    ideasGrid.innerHTML = (pack?.concepts || [])
      .map(
        (c) => `
      <article class="studio-card" style="display:flex;flex-direction:column;gap:10px;">
        <div class="eyebrow">${escapeHtml(pack.label)}</div>
        <h3>${escapeHtml(c.title)}</h3>
        <div style="font-size:0.85rem;color:var(--text-muted);"><strong>Pose:</strong> ${escapeHtml(c.pose)}</div>
        <div style="font-size:0.85rem;color:var(--text-muted);"><strong>Lighting:</strong> ${escapeHtml(c.lighting)}</div>
        <div style="font-size:0.85rem;color:var(--text-muted);"><strong>Background:</strong> ${escapeHtml(c.background)}</div>
        <div style="font-size:0.85rem;color:var(--lavender-soft);"><strong>Camera:</strong> ${escapeHtml(c.camera)}</div>
        <div style="display:flex;gap:8px;margin-top:auto;padding-top:8px;flex-wrap:wrap;">
          <button class="btn btn-soft compact idea-filter-btn" data-filter="${escapeHtml(c.editing?.filter_name || "natural_look")}">🎨 ${escapeHtml(c.editing?.label || "Try Filter")}</button>
          <button class="btn btn-primary compact idea-director-btn" data-title="${escapeHtml(c.title)}">🎬 Direct Shoot</button>
        </div>
      </article>
    `
      )
      .join("");
    ideasGrid.querySelectorAll(".idea-filter-btn").forEach((btn) => {
      btn.addEventListener("click", () => openFilterWithPreset(btn.dataset.filter));
    });
    ideasGrid.querySelectorAll(".idea-director-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        helpers.sendDirectorPrompt(`Build a complete photoshoot plan for "${btn.dataset.title}"`);
      });
    });
  }

  // ---------------- Challenges & Skill Tracker ----------------
  async function refreshChallenges() {
    try {
      const data = await apiRequest("/api/challenges");
      const today = data.today_challenge;
      const prog = data.progress;

      document.getElementById("todayChallengeCard").innerHTML = `
        <div class="eyebrow">Today's Spotlight Challenge • +${today.xp} XP</div>
        <h3 style="margin:6px 0 8px;">${escapeHtml(today.title)}</h3>
        <p style="color:var(--text-muted);font-size:0.9rem;line-height:1.5;">${escapeHtml(today.prompt)}</p>
        <div style="margin:12px 0;padding:10px 12px;border-radius:12px;background:var(--bg-soft);font-size:0.83rem;color:var(--lavender-soft);">
          <strong>Pro Tip:</strong> ${escapeHtml(today.tip)}
        </div>
        <button class="btn btn-primary compact complete-ch-btn" data-id="${escapeHtml(today.id)}">
          ${today.completed ? "✅ Completed Again (+XP)" : "🏁 Mark Today's Challenge Complete"}
        </button>
      `;

      document.getElementById("skillsTrackerCard").innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <div>
            <div class="eyebrow">Photography Skill Tracker</div>
            <h3>${escapeHtml(prog.studio_rank)}</h3>
          </div>
          <span class="badge-pill purple">${prog.total_xp} Total XP</span>
        </div>
        ${(prog.skills || [])
          .map((s) => {
            const pct = Math.min(100, ((s.xp % 50) / 50) * 100 || (s.xp > 0 ? 100 : 8));
            return `
            <div class="skill-bar-row">
              <div style="display:flex;justify-content:space-between;">
                <span>${escapeHtml(s.skill_name)} (Lv.${s.level})</span>
                <span style="color:var(--text-muted)">${s.xp} XP</span>
              </div>
              <div class="skill-bar-track"><div class="skill-bar-fill" style="width:${pct}%"></div></div>
            </div>`;
          })
          .join("")}
      `;

      document.getElementById("challengesGrid").innerHTML = (data.challenges || [])
        .map(
          (ch) => `
        <article class="studio-card" style="display:flex;flex-direction:column;gap:8px;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span class="badge-pill purple">${escapeHtml(ch.skill)} • +${ch.xp} XP</span>
            <span>${ch.completed ? "✅ Done" : "🎯 Open"}</span>
          </div>
          <h4>${escapeHtml(ch.title)}</h4>
          <p style="font-size:0.84rem;color:var(--text-muted);">${escapeHtml(ch.prompt)}</p>
          <button class="btn btn-soft compact complete-ch-btn" style="margin-top:auto;" data-id="${escapeHtml(ch.id)}">
            ${ch.completed ? "Log Another Shot" : "Complete Challenge"}
          </button>
        </article>
      `
        )
        .join("");

      document.getElementById("badgesGrid").innerHTML = (data.badges || [])
        .map(
          (b) => `
        <div class="badge-card ${b.unlocked ? "unlocked" : ""}">
          <div style="font-size:1.6rem;margin-bottom:6px;">${escapeHtml(b.icon)}</div>
          <div style="font-weight:700;font-size:0.9rem;">${escapeHtml(b.name)}</div>
          <div style="font-size:0.78rem;color:var(--text-muted);margin-top:3px;">${escapeHtml(b.desc)}</div>
        </div>
      `
        )
        .join("");

      document.querySelectorAll(".complete-ch-btn").forEach((btn) => {
        btn.addEventListener("click", () => completeChallenge(btn.dataset.id));
      });
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function completeChallenge(challengeId) {
    try {
      await apiRequest("/api/challenges/complete", {
        method: "POST",
        body: { challenge_id: challengeId, image_id: state.activeImageId || null, notes: "Completed in PhotoMate Studio" },
      });
      showToast("Challenge logged! XP & badges updated ✨");
      refreshChallenges();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  // ---------------- Personal Photo Journal & Recipes ----------------
  const journalModal = document.getElementById("journalModal");
  const journalForm = document.getElementById("journalForm");
  let activeAlbumFilter = "All";

  function openJournalModal() {
    journalModal.classList.remove("hidden");
  }
  function closeJournalModal() {
    journalModal.classList.add("hidden");
  }

  saveToJournalBtn.addEventListener("click", openJournalModal);
  document.getElementById("newJournalModalBtn").addEventListener("click", openJournalModal);
  document.getElementById("closeJournalModalBtn").addEventListener("click", closeJournalModal);
  document.getElementById("cancelJournalBtn").addEventListener("click", closeJournalModal);

  journalForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await apiRequest("/api/journal", {
        method: "POST",
        body: {
          title: document.getElementById("journalTitle").value,
          album_name: document.getElementById("journalAlbum").value || "Favorites",
          caption: document.getElementById("journalCaption").value,
          memory_note: document.getElementById("journalMemory").value,
          image_id: state.activeImageId || null,
          edited_filename: lastEditedFilename || null,
          recipe_json: lastAppliedParams || null,
        },
      });
      journalForm.reset();
      document.getElementById("journalAlbum").value = "Favorites";
      closeJournalModal();
      showToast("Saved to Personal Photo Journal ✨");
      refreshJournal();
      refreshChallenges();
    } catch (err) {
      showToast(err.message, true);
    }
  });

  async function refreshJournal() {
    try {
      const q = activeAlbumFilter && activeAlbumFilter !== "All" ? `?album=${encodeURIComponent(activeAlbumFilter)}` : "";
      const data = await apiRequest(`/api/journal${q}`);
      const albums = [{ album_name: "All", count: "" }, ...(data.albums || [])];

      document.getElementById("journalAlbumsBar").innerHTML = albums
        .map(
          (a) =>
            `<button class="mode-pill ${a.album_name === activeAlbumFilter ? "active" : ""}" data-album="${escapeHtml(a.album_name)}">${escapeHtml(a.album_name)}${a.count !== "" ? ` (${a.count})` : ""}</button>`
        )
        .join("");
      document.getElementById("journalAlbumsBar").querySelectorAll(".mode-pill").forEach((b) => {
        b.addEventListener("click", () => {
          activeAlbumFilter = b.dataset.album;
          refreshJournal();
        });
      });

      const entries = data.entries || [];
      document.getElementById("journalGrid").innerHTML = entries.length
        ? entries
            .map(
              (entry) => `
          <article class="studio-card journal-card">
            ${entry.image_path ? `<img src="${escapeHtml(entry.image_path)}" alt="${escapeHtml(entry.title)}" />` : ""}
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
              <span class="badge-pill purple">${escapeHtml(entry.album_name)}</span>
              <button class="session-del del-journal-btn" data-id="${escapeHtml(entry.id)}" title="Delete entry">🗑️</button>
            </div>
            <h4>${escapeHtml(entry.title)}</h4>
            ${entry.caption ? `<p style="font-size:0.86rem;color:var(--lavender-soft);margin-top:4px;">“${escapeHtml(entry.caption)}”</p>` : ""}
            ${entry.memory_note ? `<p style="font-size:0.82rem;color:var(--text-muted);margin-top:6px;">${escapeHtml(entry.memory_note)}</p>` : ""}
          </article>
        `
            )
            .join("")
        : `<div class="empty-studio-card" style="grid-column:1/-1;"><h3>Your Photo Journal is Empty</h3><p>Edit a photo in Filter Studio or click "+ Add Memory Entry" to save your favourite frames, captions, and memories.</p></div>`;

      document.querySelectorAll(".del-journal-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
          await apiRequest(`/api/journal/${btn.dataset.id}`, { method: "DELETE" });
          showToast("Entry removed.");
          refreshJournal();
        });
      });

      document.getElementById("recipesGrid").innerHTML = (data.recipes || [])
        .map(
          (r) => `
        <article class="studio-card" style="display:flex;flex-direction:column;gap:8px;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <strong>${escapeHtml(r.name)}</strong>
            <button class="session-del del-recipe-btn" data-id="${escapeHtml(r.id)}" title="Delete recipe">✕</button>
          </div>
          <div class="badge-pill" style="align-self:flex-start;">Base: ${escapeHtml(r.filter_name.replace("_", " "))}</div>
          <div style="font-size:0.8rem;color:var(--text-muted);">
            Intensity ${Math.round(r.intensity * 100)}% • Exp ${r.exposure} • Contrast ${r.contrast} • Warmth ${r.warmth}
          </div>
          <button class="btn btn-soft compact apply-recipe-btn" data-recipe='${escapeHtml(JSON.stringify(r))}'>🎨 Apply Recipe</button>
        </article>
      `
        )
        .join("");

      document.querySelectorAll(".apply-recipe-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          const r = JSON.parse(btn.dataset.recipe);
          openFilterWithPreset(r.filter_name, r);
        });
      });
      document.querySelectorAll(".del-recipe-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
          await apiRequest(`/api/recipes/${btn.dataset.id}`, { method: "DELETE" });
          refreshJournal();
        });
      });
    } catch (err) {
      showToast(err.message, true);
    }
  }

  // Initial loads
  loadFilterCatalog();
  runStylist();
  initIdeas();
  refreshChallenges();
  refreshJournal();

  return {
    onPhotoUpdated: (imageId, imageUrl, autoView = null) => {
      compareBeforeImg.src = imageUrl;
      if (autoView === "analysis") runAnalysis(imageId);
      if (autoView === "filters") applyCurrentFilter();
    },
    runAnalysis,
    applyCurrentFilter,
    openFilterWithPreset,
  };
}
