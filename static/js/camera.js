/** WebRTC Studio Camera Modal with Grid, Mirror, 3s Timer, and Permission Handling. */

import { showToast } from "./api.js";

export function initCameraModal(onCaptureFile) {
  const modal = document.getElementById("cameraModal");
  const video = document.getElementById("cameraVideo");
  const canvas = document.getElementById("cameraCanvas");
  const gridOverlay = document.getElementById("cameraGridOverlay");
  const countdownEl = document.getElementById("cameraCountdown");
  const errorEl = document.getElementById("cameraError");

  const closeBtn = document.getElementById("closeCameraModalBtn");
  const gridBtn = document.getElementById("toggleGridBtn");
  const mirrorBtn = document.getElementById("toggleMirrorBtn");
  const timerBtn = document.getElementById("timerCaptureBtn");
  const snapBtn = document.getElementById("snapPhotoBtn");

  let stream = null;
  let mirrored = true;
  let gridOn = false;

  video.classList.add("mirrored");

  async function openCamera() {
    modal.classList.remove("hidden");
    errorEl.classList.add("hidden");
    errorEl.textContent = "";

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      errorEl.textContent =
        "Camera API is unavailable in this browser context. Please upload a photo file instead or open on localhost/HTTPS.";
      errorEl.classList.remove("hidden");
      return;
    }

    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "user", width: { ideal: 1280 }, height: { ideal: 960 } },
        audio: false,
      });
      video.srcObject = stream;
      await video.play();
    } catch (err) {
      const msg =
        err && err.name === "NotAllowedError"
          ? "Camera permission was denied. Allow camera access in your browser bar and try again."
          : `Unable to start camera (${err?.message || "no camera device detected"}). You can still upload any photo!`;
      errorEl.textContent = msg;
      errorEl.classList.remove("hidden");
      showToast(msg, true);
    }
  }

  function closeCamera() {
    if (stream) {
      stream.getTracks().forEach((t) => t.stop());
      stream = null;
    }
    video.srcObject = null;
    countdownEl.classList.add("hidden");
    modal.classList.add("hidden");
  }

  function captureNow() {
    if (!stream || !video.videoWidth) {
      showToast("Camera stream is not ready yet.", true);
      return;
    }
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext("2d");
    ctx.save();
    if (mirrored) {
      ctx.translate(canvas.width, 0);
      ctx.scale(-1, 1);
    }
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    ctx.restore();

    canvas.toBlob(
      async (blob) => {
        if (!blob) {
          showToast("Failed to capture photo.", true);
          return;
        }
        const file = new File([blob], `camera_${Date.now()}.jpg`, { type: "image/jpeg" });
        closeCamera();
        await onCaptureFile(file);
      },
      "image/jpeg",
      0.93
    );
  }

  gridBtn.addEventListener("click", () => {
    gridOn = !gridOn;
    gridOverlay.classList.toggle("hidden", !gridOn);
    gridBtn.textContent = `Grid: ${gridOn ? "On" : "Off"}`;
  });

  mirrorBtn.addEventListener("click", () => {
    mirrored = !mirrored;
    video.classList.toggle("mirrored", mirrored);
    mirrorBtn.textContent = `Mirror: ${mirrored ? "On" : "Off"}`;
  });

  snapBtn.addEventListener("click", captureNow);

  timerBtn.addEventListener("click", () => {
    if (!stream) {
      showToast("Camera is not active.", true);
      return;
    }
    let count = 3;
    countdownEl.textContent = String(count);
    countdownEl.classList.remove("hidden");
    const iv = setInterval(() => {
      count -= 1;
      if (count <= 0) {
        clearInterval(iv);
        countdownEl.classList.add("hidden");
        captureNow();
      } else {
        countdownEl.textContent = String(count);
      }
    }, 1000);
  });

  closeBtn.addEventListener("click", closeCamera);
  modal.addEventListener("click", (e) => {
    if (e.target === modal) closeCamera();
  });

  return { openCamera, closeCamera };
}
