/**
 * GrabityMan Active-Word Captions & Story Clarity HUD
 * Built for both Short-Form (9:16) and Long-Form (16:9) with high-contrast legibility
 * and safe-zone margins so captions never collide with faces or platform UI.
 */

function clamp(x, a, b) {
  return Math.max(a, Math.min(b, x));
}

function escapeHtml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

export function createOverlayUI(container, opts = {}) {
  const format = opts.format || "16:9";
  const isVertical = format === "9:16";
  const captionStyle = opts.captionStyle || "viral_clean";
  const isViralClean = captionStyle === "viral_clean";
  const maxWordsPerBeat = opts.wordsPerBeat || (isVertical ? 1 : 2);
  const speakerMeta = opts.speakers || {
    narrator: { label: "", hi: "#38bdf8", border: "rgba(56,189,248,0.48)" },
    hero: { label: "HERO", hi: "#fbbf24", border: "rgba(251,191,36,0.52)" },
    sidekick: { label: "FRIEND", hi: "#2dd4bf", border: "rgba(45,212,191,0.50)" },
    rival: { label: "RIVAL", hi: "#f87171", border: "rgba(248,113,113,0.55)" },
  };

  const wrap = document.createElement("div");
  wrap.setAttribute("data-layout-allow-overflow", "");
  wrap.style.cssText =
    "position:absolute;inset:0;pointer-events:none;font-family:'Arial Black','Outfit','Montserrat',system-ui,sans-serif;overflow:hidden;z-index:10;";

  // Safe-zone caption bar: viral_clean (default on ALL modes & formats — zero box, bold white + thick black outline: 1 word on 9:16, 1-2 words on 16:9) OR opt-in studio box
  const subRow = document.createElement("div");
  subRow.setAttribute("data-layout-allow-overflow", "");
  subRow.style.cssText = isViralClean
    ? (isVertical
        ? "position:absolute;left:48px;right:48px;bottom:485px;display:flex;justify-content:center;pointer-events:none;"
        : "position:absolute;left:96px;right:96px;bottom:86px;display:flex;justify-content:center;pointer-events:none;")
    : (isVertical
        ? "position:absolute;left:48px;right:48px;bottom:340px;display:flex;justify-content:center;pointer-events:none;"
        : "position:absolute;left:96px;right:96px;bottom:46px;display:flex;justify-content:center;pointer-events:none;");

  const subBox = document.createElement("div");
  subBox.setAttribute("data-layout-allow-overflow", "");
  subBox.style.cssText = isViralClean
    ? (isVertical
        ? "max-width:92%;padding:0 12px;background:transparent;text-align:center;color:#ffffff;" +
          "font-family:'Arial Black','Impact','Outfit',sans-serif;font-weight:900;font-size:78px;line-height:1.08;letter-spacing:-0.015em;" +
          "-webkit-text-stroke:17px #0b0b0f;paint-order:stroke fill;" +
          "filter:drop-shadow(0 6px 14px rgba(0,0,0,0.68));opacity:0;transform-origin:center center;"
        : "max-width:86%;padding:0 12px;background:transparent;text-align:center;color:#ffffff;" +
          "font-family:'Arial Black','Impact','Outfit',sans-serif;font-weight:900;font-size:62px;line-height:1.10;letter-spacing:-0.015em;" +
          "-webkit-text-stroke:14px #0b0b0f;paint-order:stroke fill;" +
          "filter:drop-shadow(0 5px 12px rgba(0,0,0,0.66));opacity:0;transform-origin:center center;")
    : (isVertical
        ? "max-width:92%;padding:14px 26px;background:rgba(8,11,22,0.84);border-radius:16px;text-align:center;" +
          "color:#f8fafc;font-weight:900;font-size:48px;line-height:1.18;letter-spacing:-0.01em;" +
          "text-shadow:0 4px 12px rgba(0,0,0,0.94);border:2px solid rgba(251,191,36,0.42);" +
          "box-shadow:0 14px 36px rgba(0,0,0,0.55);opacity:0;"
        : "max-width:78%;padding:12px 30px;background:rgba(8,11,22,0.84);border-radius:14px;text-align:center;" +
          "color:#f8fafc;font-weight:900;font-size:36px;line-height:1.25;letter-spacing:-0.01em;" +
          "text-shadow:0 3px 10px rgba(0,0,0,0.92);border:1.5px solid rgba(251,191,36,0.36);" +
          "box-shadow:0 12px 32px rgba(0,0,0,0.52);opacity:0;");
  subRow.appendChild(subBox);

  // Clean chapter / act stinger card (full border, zero one-sided accent bar anti-pattern)
  const titleCard = document.createElement("div");
  titleCard.setAttribute("data-layout-allow-overflow", "");
  titleCard.style.cssText = isVertical
    ? "position:absolute;left:48px;top:110px;padding:12px 22px;border:1.5px solid rgba(251,191,36,0.55);" +
      "background:rgba(8,12,24,0.86);color:#f8fafc;border-radius:12px;box-shadow:0 12px 28px rgba(0,0,0,0.45);opacity:0;"
    : "position:absolute;left:56px;top:48px;padding:12px 22px;border:1.5px solid rgba(251,191,36,0.55);" +
      "background:rgba(8,12,24,0.86);color:#f8fafc;border-radius:12px;box-shadow:0 12px 28px rgba(0,0,0,0.45);opacity:0;";

  // Dynamic HUD badge (countdown / score / clue)
  const hudBadge = document.createElement("div");
  hudBadge.setAttribute("data-layout-allow-overflow", "");
  hudBadge.style.cssText = isVertical
    ? "position:absolute;right:48px;top:110px;padding:10px 20px;border-radius:12px;text-align:right;" +
      "background:rgba(8,12,24,0.86);border:2px solid rgba(251,191,36,0.80);font-variant-numeric:tabular-nums;opacity:0;"
    : "position:absolute;right:56px;top:48px;padding:10px 22px;border-radius:12px;text-align:right;" +
      "background:rgba(8,12,24,0.86);border:2px solid rgba(251,191,36,0.80);font-variant-numeric:tabular-nums;opacity:0;";

  const fadeCurtain = document.createElement("div");
  fadeCurtain.setAttribute("data-layout-allow-overflow", "");
  fadeCurtain.style.cssText = "position:absolute;inset:0;background:#000000;opacity:0;";

  const flashCurtain = document.createElement("div");
  flashCurtain.setAttribute("data-layout-allow-overflow", "");
  flashCurtain.style.cssText = "position:absolute;inset:0;background:#fff4d2;opacity:0;";

  wrap.append(subRow, titleCard, hudBadge, fadeCurtain, flashCurtain);
  container.appendChild(wrap);

  return {
    setSubtitle(line, tScene = 0, sceneWords = null) {
      if (!line) {
        subBox.style.opacity = "0";
        return;
      }
      const meta = speakerMeta[line.speaker] || { label: "", hi: "#fbbf24", border: "rgba(251,191,36,0.48)" };
      subBox.style.borderColor = meta.border;
      const tokens = String(line.text || "").split(/\s+/).filter(Boolean);
      const dur = Math.max(0.2, (line.end ?? 1) - (line.start ?? 0));
      const frac = clamp((tScene - (line.start ?? 0)) / dur, 0, 0.999);

      let activeIdx = Math.floor(frac * tokens.length);
      if (Array.isArray(sceneWords) && sceneWords.length > 0) {
        const segWords = sceneWords.filter((w) => w.end >= line.start - 0.12 && w.start <= line.end + 0.12);
        if (segWords.length > 0) {
          let wIdx = 0;
          for (let i = 0; i < segWords.length; i++) {
            if (tScene >= segWords[i].start - 0.04) wIdx = i;
          }
          activeIdx = Math.min(
            tokens.length - 1,
            Math.round((wIdx / Math.max(1, segWords.length - 1)) * Math.max(0, tokens.length - 1))
          );
        }
      }

      // Viral Clean mode: bold white outlined words (zero card box — 1 word only on 9:16 Shorts, 1-2 words on 16:9 Long-Form)
      if (isViralClean) {
        const cleanTokens = tokens.filter((tk) => tk !== "—" && tk !== "-");
        if (!cleanTokens.length) {
          subBox.style.opacity = "0";
          return;
        }
        let wIdx = Math.floor(frac * cleanTokens.length);
        let wordAge = 0.2;
        if (Array.isArray(sceneWords) && sceneWords.length > 0) {
          const segWords = sceneWords.filter(
            (w) => w.end >= line.start - 0.12 && w.start <= line.end + 0.12 && w.word !== "—" && w.word !== "-"
          );
          if (segWords.length > 0) {
            let best = 0;
            for (let i = 0; i < segWords.length; i++) {
              if (tScene >= segWords[i].start - 0.03) best = i;
            }
            wIdx = clamp(best, 0, cleanTokens.length - 1);
            wordAge = Math.max(0, tScene - segWords[Math.min(best, segWords.length - 1)].start);
          }
        }
        // Short-Form (9:16): strictly 1 word at a time. Long-Form (16:9): tight 1-2 word beats.
        const chunks = [];
        for (let i = 0; i < cleanTokens.length; ) {
          const cur = cleanTokens[i];
          const nxt = cleanTokens[i + 1];
          const solo =
            maxWordsPerBeat <= 1 ||
            cur.length >= 7 ||
            /[!?.,]$/.test(cur) ||
            !nxt ||
            cur.length + nxt.length > 12;
          if (solo) {
            chunks.push({ start: i, end: i + 1, text: cur });
            i += 1;
          } else {
            chunks.push({ start: i, end: i + 2, text: `${cur} ${nxt}` });
            i += 2;
          }
        }
        const activeChunk = chunks.find((ch) => wIdx >= ch.start && wIdx < ch.end) || chunks[chunks.length - 1];
        const pop = wordAge < 0.12 ? 1.0 + Math.sin((wordAge / 0.12) * Math.PI) * 0.09 : 1.0;
        subBox.innerHTML = escapeHtml(activeChunk.text);
        subBox.style.transform = `scale(${pop.toFixed(3)})`;
        subBox.style.opacity = "1";
        return;
      }

      // On vertical 9:16 box mode, show a punchy 4-6 word rolling chunk so captions stay crisp and huge
      let startTok = 0;
      let endTok = tokens.length;
      if (isVertical && tokens.length > 6) {
        const chunk = 5;
        startTok = Math.floor(activeIdx / chunk) * chunk;
        endTok = Math.min(tokens.length, startTok + chunk);
      }

      const rendered = tokens
        .slice(startTok, endTok)
        .map((tok, offset) => {
          const i = startTok + offset;
          const safe = escapeHtml(tok);
          if (i === activeIdx) {
            return `<span style="color:${meta.hi};text-shadow:0 0 14px ${meta.hi}66,0 3px 8px #000;">${safe}</span>`;
          }
          return i < activeIdx
            ? `<span style="color:#ffffff;">${safe}</span>`
            : `<span style="color:#cbd5e1;">${safe}</span>`;
        })
        .join(" ");

      const tagHtml =
        !isVertical && meta.label
          ? `<span style="color:${meta.hi};font-size:21px;margin-right:12px;letter-spacing:1.2px;vertical-align:middle;">${escapeHtml(meta.label)}:</span>`
          : "";
      subBox.innerHTML = tagHtml + rendered;
      subBox.style.opacity = "1";
    },
    setChapter(actTitle, sceneTitle, alpha) {
      if (alpha <= 0.01) {
        titleCard.style.opacity = "0";
        return;
      }
      titleCard.innerHTML =
        `<div style="font-size:14px;font-weight:700;letter-spacing:1.8px;color:#fbbf24;">${escapeHtml(actTitle)}</div>` +
        `<div style="font-size:26px;font-weight:900;letter-spacing:-0.01em;color:#ffffff;margin-top:2px;">${escapeHtml(sceneTitle)}</div>`;
      titleCard.style.opacity = String(clamp(alpha, 0, 1));
    },
    setHudBadge(label, value, alpha = 1.0, urgent = false) {
      if (alpha <= 0.01 || !value) {
        hudBadge.style.opacity = "0";
        return;
      }
      hudBadge.style.borderColor = urgent ? "rgba(239,68,68,0.92)" : "rgba(251,191,36,0.85)";
      const valCol = urgent ? "#f87171" : "#fde047";
      hudBadge.innerHTML =
        `<div style="font-size:13px;font-weight:800;letter-spacing:1.6px;color:#cbd5e1;">${escapeHtml(label)}</div>` +
        `<div style="font-size:32px;font-weight:900;letter-spacing:0.02em;color:${valCol};margin-top:1px;">${escapeHtml(value)}</div>`;
      hudBadge.style.opacity = String(clamp(alpha, 0, 1));
    },
    setFadeBlack(alpha) {
      fadeCurtain.style.opacity = String(clamp(alpha, 0, 1));
    },
    setFlash(alpha, color = "#fff4d2") {
      flashCurtain.style.background = color;
      flashCurtain.style.opacity = String(clamp(alpha, 0, 1));
    },
    layer: wrap,
  };
}
