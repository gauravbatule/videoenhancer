/**
 * Synthrex Edit — Application Logic
 * Flow-based step UI with async video processing
 */

// ═══════════════════════════════════════════════════════════
// State
// ═══════════════════════════════════════════════════════════

const S = {
    jobId: null,
    inputPath: null,
    filename: null,
    videoInfo: null,
    preset: "auto",
    outputFile: null,
    pollTimer: null,
};

const $ = (s) => document.querySelector(s);

// ═══════════════════════════════════════════════════════════
// Helpers
// ═══════════════════════════════════════════════════════════

const fmtBytes = (b) => {
    if (!b) return "0 B";
    const u = ["B","KB","MB","GB"];
    const i = Math.floor(Math.log(b)/Math.log(1024));
    return (b/Math.pow(1024,i)).toFixed(1) + " " + u[i];
};

const fmtDur = (s) => {
    const h = Math.floor(s/3600), m = Math.floor((s%3600)/60), sec = Math.floor(s%60);
    return h > 0 ? `${h}h ${m}m ${sec}s` : m > 0 ? `${m}m ${sec}s` : `${sec}s`;
};

const fmtBps = (b) => {
    if (!b) return "—";
    const m = b / 1e6;
    return m >= 1 ? m.toFixed(1) + " Mbps" : (b/1e3).toFixed(0) + " Kbps";
};

// ═══════════════════════════════════════════════════════════
// Steps Controller
// ═══════════════════════════════════════════════════════════

function showSteps(...ids) {
    document.querySelectorAll(".step").forEach(el => el.classList.remove("step-active"));
    ids.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.classList.add("step-active");
    });
}

function setStatus(text, color) {
    const dot = $(".status-indicator");
    const txt = $(".status-text");
    if (dot) { dot.style.background = color; dot.style.boxShadow = `0 0 6px ${color}`; }
    if (txt) txt.textContent = text;
}

// ═══════════════════════════════════════════════════════════
// Toasts
// ═══════════════════════════════════════════════════════════

function toast(msg, type="info", dur=3500) {
    const el = document.createElement("div");
    el.className = "toast";
    el.textContent = msg;
    el.style.borderColor = type === "error" ? "rgba(239,68,68,0.3)" :
                            type === "success" ? "rgba(34,197,94,0.3)" :
                            "rgba(245,158,11,0.3)";
    $("#toasts").appendChild(el);
    setTimeout(() => { el.classList.add("toast-exit"); setTimeout(() => el.remove(), 300); }, dur);
}

// ═══════════════════════════════════════════════════════════
// Upload
// ═══════════════════════════════════════════════════════════

function initUpload() {
    const zone = $("#dropzone");
    const input = $("#fileInput");

    zone.addEventListener("click", () => input.click());
    zone.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); input.click(); } });
    input.addEventListener("change", e => { if (e.target.files[0]) handleFile(e.target.files[0]); });

    zone.addEventListener("dragover", e => { e.preventDefault(); zone.classList.add("dragging"); });
    zone.addEventListener("dragleave", () => zone.classList.remove("dragging"));
    zone.addEventListener("drop", e => { e.preventDefault(); zone.classList.remove("dragging"); if (e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0]); });
}

async function handleFile(file) {
    const ext = file.name.split(".").pop().toLowerCase();
    const ok = ["mp4","avi","mkv","mov","wmv","flv","webm","mpg","mpeg","m4v","3gp","ts","mts"];
    if (!ok.includes(ext)) { toast("Unsupported format", "error"); return; }

    const zone = $("#dropzone");
    zone.classList.add("uploading");
    zone.querySelector(".dropzone-inner").innerHTML = `
        <div class="dropzone-icon" style="color:var(--a)">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>
            </svg>
        </div>
        <p class="dropzone-label">Uploading <strong>${file.name}</strong></p>
        <div class="upload-bar"><div class="upload-fill" id="upFill"></div></div>
        <p class="upload-pct" id="upPct">0%</p>
    `;

    setStatus("Uploading...", "var(--a)");

    const fd = new FormData();
    fd.append("video", file);

    try {
        const res = await xhrUpload("/api/upload", fd, pct => {
            const f = document.getElementById("upFill");
            const t = document.getElementById("upPct");
            if (f) f.style.width = pct + "%";
            if (t) t.textContent = Math.round(pct) + "%";
        });

        if (res.error) { toast(res.error, "error"); resetUpload(); return; }

        S.jobId = res.job_id;
        S.inputPath = res.input_path;
        S.filename = res.filename;
        S.videoInfo = res.info;

        toast("Video analyzed", "success");
        showAnalysis();
        loadPresets();

    } catch(e) {
        toast("Upload failed: " + e.message, "error");
        resetUpload();
    }
}

function xhrUpload(url, fd, onProgress) {
    return new Promise((resolve, reject) => {
        const x = new XMLHttpRequest();
        x.open("POST", url);
        x.upload.addEventListener("progress", e => { if (e.lengthComputable) onProgress((e.loaded/e.total)*100); });
        x.addEventListener("load", () => { try { resolve(JSON.parse(x.responseText)); } catch { reject(new Error("Bad response")); } });
        x.addEventListener("error", () => reject(new Error("Network error")));
        x.send(fd);
    });
}

function resetUpload() {
    const zone = $("#dropzone");
    zone.classList.remove("uploading", "dragging");
    zone.querySelector(".dropzone-inner").innerHTML = `
        <div class="dropzone-icon">
            <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>
            </svg>
        </div>
        <p class="dropzone-label">Drag & drop or <span class="dropzone-browse">browse files</span></p>
        <p class="dropzone-hint">MP4 · MKV · AVI · MOV · WEBM · up to 2 GB</p>
    `;
    $("#fileInput").value = "";
}

// ═══════════════════════════════════════════════════════════
// Analysis
// ═══════════════════════════════════════════════════════════

function showAnalysis() {
    const v = S.videoInfo;
    $("#fileName").textContent = S.filename;
    $("#fileSize").textContent = fmtBytes(v.file_size);
    $("#mRes").textContent = `${v.width}×${v.height}`;
    $("#mDur").textContent = fmtDur(v.duration);
    $("#mFps").textContent = v.fps + " fps";
    $("#mCodec").textContent = v.codec.toUpperCase();
    $("#mBitrate").textContent = fmtBps(v.bitrate);
    $("#mColor").textContent = v.pixel_format || "yuv420p";

    showSteps("stepUpload", "stepAnalyze", "stepPreset");
    // Hide upload step content, show collapsed
    $("#stepUpload").style.display = "none";
    setStatus("Ready", "#22c55e");
}

// ═══════════════════════════════════════════════════════════
// Presets
// ═══════════════════════════════════════════════════════════

async function loadPresets() {
    try {
        const r = await fetch("/api/presets");
        const data = await r.json();
        renderPresets(data);
    } catch { toast("Failed to load presets", "error"); }
}

function renderPresets(presets) {
    const c = $("#presetsContainer");
    c.innerHTML = "";

    for (const [key, p] of Object.entries(presets)) {
        const el = document.createElement("div");
        el.className = `preset${key === S.preset ? " selected" : ""}`;
        el.dataset.key = key;
        el.tabIndex = 0;
        el.setAttribute("role", "radio");
        el.setAttribute("aria-checked", key === S.preset);

        const tags = (p.tags || []).map(t => `<span class="preset-tag">${t}</span>`).join("");

        el.innerHTML = `
            <div class="preset-radio"></div>
            <div class="preset-body">
                <div class="preset-name">${p.name}</div>
                <p class="preset-desc">${p.description}</p>
                <div class="preset-tags">${tags}</div>
            </div>
        `;

        el.addEventListener("click", () => selectPreset(key));
        el.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); selectPreset(key); } });
        c.appendChild(el);
    }

    // Show CTA
    $("#ctaBar").classList.add("visible");
}

function selectPreset(key) {
    S.preset = key;
    document.querySelectorAll(".preset").forEach(el => {
        const sel = el.dataset.key === key;
        el.classList.toggle("selected", sel);
        el.setAttribute("aria-checked", sel);
    });
}

// ═══════════════════════════════════════════════════════════
// Enhancement
// ═══════════════════════════════════════════════════════════

async function startEnhance() {
    if (!S.jobId) { toast("Upload a video first", "error"); return; }

    showSteps("stepProcess");
    $("#ctaBar").classList.remove("visible");
    setStatus("Processing...", "var(--a)");

    $("#progressBar").style.width = "0%";
    $("#progressPct").textContent = "0%";
    $("#progressEta").textContent = "Estimating...";
    $("#processStage").textContent = "Initializing...";

    try {
        const r = await fetch("/api/enhance", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ job_id: S.jobId, input_path: S.inputPath, preset: S.preset }),
        });
        const d = await r.json();
        if (d.error) { toast(d.error, "error"); goBack(); return; }
        S.outputFile = d.output_filename;
        pollProgress();
    } catch(e) { toast("Failed: " + e.message, "error"); goBack(); }
}

function pollProgress() {
    const t0 = Date.now();
    S.pollTimer = setInterval(async () => {
        try {
            const r = await fetch(`/api/progress/${S.jobId}`);
            const p = await r.json();

            if (p.status === "processing") {
                const pct = p.percent || 0;
                $("#progressBar").style.width = pct + "%";
                $("#progressPct").textContent = pct.toFixed(1) + "%";
                if (p.stage) $("#processStage").textContent = p.stage;

                if (p.eta && p.eta > 0) {
                    $("#progressEta").textContent = `~${fmtDur(p.eta)} remaining`;
                } else {
                    const elapsed = (Date.now() - t0) / 1000;
                    $("#progressEta").textContent = `Elapsed: ${fmtDur(elapsed)}`;
                }
            } else if (p.status === "complete") {
                clearInterval(S.pollTimer);
                $("#progressBar").style.width = "100%";
                $("#progressPct").textContent = "100%";
                setTimeout(() => showComplete(p), 400);
            } else if (p.status === "error") {
                clearInterval(S.pollTimer);
                toast("Error: " + (p.error || "Unknown"), "error", 6000);
                goBack();
            }
        } catch {}
    }, 800);
}

// ═══════════════════════════════════════════════════════════
// Complete
// ═══════════════════════════════════════════════════════════

function showComplete(p) {
    showSteps("stepComplete");
    setStatus("Complete", "#22c55e");
    toast("Enhancement complete!", "success");

    const elapsed = p.elapsed_time || 0;
    const presetNames = {
        auto: "Auto (Recommended)",
        cinematic: "Cinematic Film",
        iphone_pro: "iPhone Cinema",
        vivid_hdr: "Vivid HDR+",
        moody_noir: "Moody Noir",
        broadcast: "Broadcast Studio",
        master_grade: "Master Grade",
    };
    $("#completeMeta").textContent = `Processed in ${fmtDur(elapsed)} · ${presetNames[S.preset] || S.preset}`;

    const inp = p.input_info || S.videoInfo;
    const out = p.output_info || {};

    $("#resultOriginal").innerHTML = `
        <p>${inp.width}×${inp.height}</p>
        <p>${inp.codec.toUpperCase()} · ${fmtBps(inp.bitrate)}</p>
        <p>${fmtBytes(inp.file_size)}</p>
    `;

    $("#resultEnhanced").innerHTML = `
        <p>${out.width||inp.width}×${out.height||inp.height}</p>
        <p>H.264 HIGH · ${fmtBps(out.bitrate||0)}</p>
        <p>${fmtBytes(out.file_size||0)}</p>
    `;
}

// ═══════════════════════════════════════════════════════════
// Navigation
// ═══════════════════════════════════════════════════════════

function goBack() {
    showSteps("stepAnalyze", "stepPreset");
    $("#ctaBar").classList.add("visible");
    setStatus("Ready", "#22c55e");
}

function fullReset() {
    S.jobId = null; S.inputPath = null; S.filename = null;
    S.videoInfo = null; S.preset = "cinematic"; S.outputFile = null;
    if (S.pollTimer) { clearInterval(S.pollTimer); S.pollTimer = null; }

    showSteps("stepUpload");
    $("#stepUpload").style.display = "";
    $("#ctaBar").classList.remove("visible");
    resetUpload();
    setStatus("Ready", "#22c55e");
}

// ═══════════════════════════════════════════════════════════
// Init
// ═══════════════════════════════════════════════════════════

document.addEventListener("DOMContentLoaded", () => {
    initUpload();
    $("#btnEnhance").addEventListener("click", startEnhance);
    $("#btnRemove").addEventListener("click", fullReset);
    $("#btnDownload").addEventListener("click", () => { if (S.outputFile) window.location.href = `/api/download/${S.outputFile}`; });
    $("#btnNew").addEventListener("click", fullReset);

    // Server check
    fetch("/api/status").then(r => r.json()).then(d => {
        if (!d.ffmpeg) toast("FFmpeg downloading...", "info", 5000);
    }).catch(() => toast("Server unreachable", "error"));
});
