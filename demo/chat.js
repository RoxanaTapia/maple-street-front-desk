(function () {
  var thread = document.getElementById("thread");
  var form = document.getElementById("composer");
  var box = document.getElementById("message");
  var button = document.getElementById("send");
  var phone = document.querySelector(".phone");
  var empty = document.getElementById("empty");
  var resetButton = document.getElementById("reset-demo");
  var composing = false;
  var waiting = false;
  var lang = "en";
  var OFF_TOPIC = "I can help with Maple Street Plumbing. What do you need help with?";
  var URGENT_START = "This sounds urgent.";
  var STRINGS = {
    en: {
      skip: "Skip to the message",
      langLabel: "Language",
      themeAuto: "Auto",
      themeAutoHint: "Same as this device",
      themeLight: "Light",
      themeDark: "Dark",
      backPortfolio: "Back to portfolio",
      disclaimer: "Portfolio demo · fictional business · sample data",
      heroAlt: "A quiet desk with a plant, a clipboard, a phone showing a chat, and a mug, with a city skyline behind.",
      subtitle: "AI Front Desk · Fictional demo business",
      hero: "Customer questions answered, even after hours.",
      shell: "This portfolio demo is built by Roxana Tapia for Maple Street Plumbing, a fictional business created for this walkthrough.",
      intro: "The front desk answers only from its pages and price list, and sends urgent cases straight to a call.",
      problemLabel: "The problem",
      problem: "After hours, a customer still asks about hours, a price, or a leak. A guessed answer is worse than a clear request to call.",
      doesLabel: "What the app does",
      does1: "Answers only from Maple Street Plumbing's pages and price list.",
      does2: "Sends urgent cases straight to a call.",
      does3: "Says when a question is not about this plumbing business.",
      techLabel: "Tech",
      hostedAi: "Hosted AI API",
      testsChip: "Automated tests",
      trust: "During development I work with mock or anonymized files, keep model training turned off on my tools, and review every change myself before it ships.",
      handoff: "You get the full setup to run on your own server, with no vendor lock-in.",
      howBuilt: "How it's built",
      wantThis: "Want this for your business?",
      bookCall: "Book a call",
      chatLabel: "Maple Street Plumbing",
      demoLine: "Demo for a fictional plumbing business. It only answers from Maple Street Plumbing's pages.",
      reset: "Reset demo",
      greeting: "Hi, I'm the Maple Street front desk.",
      help: "How can I help?",
      tryAnother: "Try another scenario",
      chipLeak: "It's Saturday night and my sink is leaking",
      chipDrain: "How much is drain cleaning?",
      chipHeater: "Water heater price?",
      chipPizza: "Do you sell pizza?",
      messageLabel: "Message",
      placeholder: "Ask about hours, prices, or an urgent leak...",
      send: "Send",
      enterHint: "Press Enter to send. Shift+Enter adds a new line.",
      findMe: "Find me on",
      roleTitle: "Senior AI Engineer · AI engineering for documents · Ex-Zalando · M.Sc. TU Berlin",
      checking: "Checking Maple Street's pages...",
      enReplies: "",
      urgentRule: "Urgent rule · no AI needed",
      answeredIn: "Answered in ",
      answeredUnder: "Answered in under 0.1s",
      urgentPill: "Urgent",
      offTopicPill: "Off topic",
      callNow: "Call 030 0000 0000",
      behind: "Behind this reply",
      typing: "Typing",
      tryAgain: "Please try again."
    },
    de: {
      skip: "Zur Nachricht",
      langLabel: "Sprache",
      themeAuto: "Auto",
      themeAutoHint: "Wie dieses Gerät",
      themeLight: "Hell",
      themeDark: "Dunkel",
      backPortfolio: "Zurück zum Portfolio",
      disclaimer: "Portfolio-Demo · fiktives Unternehmen · Beispieldaten",
      heroAlt: "Ein ruhiger Schreibtisch mit Pflanze, Klemmbrett, einem Telefon mit Chat und einer Tasse vor einer Stadtsilhouette.",
      subtitle: "KI-Empfang · Fiktives Demo-Unternehmen",
      hero: "Kundenfragen beantwortet, auch nach Feierabend.",
      shell: "Diese Portfolio-Demo wurde von Roxana Tapia für Maple Street Plumbing erstellt, ein fiktives Unternehmen für diesen Rundgang.",
      intro: "Der Empfang antwortet nur aus dessen Seiten und Preisliste und leitet dringende Fälle direkt an einen Anruf weiter.",
      problemLabel: "Das Problem",
      problem: "Nach Feierabend fragt ein Kunde weiter nach Zeiten, einem Preis oder einem Leck. Eine geratene Antwort ist schlechter als die klare Bitte anzurufen.",
      doesLabel: "Was die App macht",
      does1: "Antwortet nur aus den Seiten und der Preisliste von Maple Street Plumbing.",
      does2: "Leitet dringende Fälle direkt an einen Anruf weiter.",
      does3: "Sagt, wenn eine Frage nicht zu diesem Sanitärbetrieb gehört.",
      techLabel: "Technik",
      hostedAi: "Gehostete KI-API",
      testsChip: "Automatisierte Tests",
      trust: "Während der Entwicklung arbeite ich mit Beispiel- oder anonymisierten Dateien, halte Modelltraining in meinen Tools deaktiviert und prüfe jede Änderung selbst vor der Auslieferung.",
      handoff: "Sie erhalten das komplette Setup für Ihren eigenen Server, ohne Anbieterbindung.",
      howBuilt: "So ist es gebaut",
      wantThis: "Möchten Sie das für Ihr Unternehmen?",
      bookCall: "Gespräch buchen",
      chatLabel: "Maple Street Plumbing",
      demoLine: "Demo für einen fiktiven Sanitärbetrieb. Antworten kommen nur aus den Seiten von Maple Street Plumbing.",
      reset: "Zurücksetzen",
      greeting: "Hallo, ich bin der Maple Street Empfang.",
      help: "Womit kann ich helfen?",
      tryAnother: "Anderes Beispiel testen",
      chipLeak: "Es ist Samstagnacht und mein Waschbecken läuft aus",
      chipDrain: "Was kostet eine Abflussreinigung?",
      chipHeater: "Preis für einen Warmwasserbereiter?",
      chipPizza: "Verkaufen Sie Pizza?",
      messageLabel: "Nachricht",
      placeholder: "Fragen Sie nach Öffnungszeiten, Preisen oder einem Notfall...",
      send: "Senden",
      enterHint: "Enter sendet. Umschalt+Enter fügt eine neue Zeile ein.",
      findMe: "Finden Sie mich auf",
      roleTitle: "Senior AI Engineer · KI-Lösungen für Dokumente · Ex-Zalando · M.Sc. TU Berlin",
      checking: "Maple Streets Seiten werden geprüft...",
      enReplies: "Der Live-Chat antwortet auf Englisch.",
      urgentRule: "Notfall-Regel · ohne KI",
      answeredIn: "Antwort in ",
      answeredUnder: "Antwort unter 0,1 s",
      urgentPill: "Dringend",
      offTopicPill: "Anderes Thema",
      callNow: "030 0000 0000 anrufen",
      behind: "Hinter dieser Antwort",
      typing: "Schreibt",
      tryAgain: "Bitte versuchen Sie es erneut."
    }
  };

  function t(key) {
    var table = STRINGS[lang] || STRINGS.en;
    return table[key] != null ? table[key] : STRINGS.en[key] || "";
  }

  function chips() {
    return document.querySelectorAll("#chips button");
  }

  function applyLang(next) {
    lang = next === "de" ? "de" : "en";
    document.documentElement.lang = lang;
    try {
      localStorage.setItem("rt_lang", lang);
    } catch (error) {}
    Array.prototype.forEach.call(document.querySelectorAll("[data-i18n]"), function (el) {
      el.textContent = t(el.getAttribute("data-i18n"));
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-i18n-placeholder]"), function (el) {
      el.setAttribute("placeholder", t(el.getAttribute("data-i18n-placeholder")));
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-i18n-aria]"), function (el) {
      el.setAttribute("aria-label", t(el.getAttribute("data-i18n-aria")));
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-i18n-alt]"), function (el) {
      el.setAttribute("alt", t(el.getAttribute("data-i18n-alt")));
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-set-lang]"), function (el) {
      el.setAttribute("aria-pressed", el.getAttribute("data-set-lang") === lang ? "true" : "false");
    });
    var note = document.getElementById("en-replies-note");
    if (note) {
      note.hidden = lang !== "de";
    }
    refreshReplyMeta();
    growBox();
  }

  function savedLang() {
    try {
      return localStorage.getItem("rt_lang") === "de" ? "de" : "en";
    } catch (error) {
      return "en";
    }
  }

  Array.prototype.forEach.call(document.querySelectorAll("[data-set-lang]"), function (el) {
    el.addEventListener("click", function () {
      applyLang(el.getAttribute("data-set-lang"));
    });
  });

  box.addEventListener("compositionstart", function () {
    composing = true;
  });
  box.addEventListener("compositionend", function () {
    composing = false;
  });
  box.addEventListener("keydown", function (event) {
    if (event.key !== "Enter" || event.shiftKey) {
      return;
    }
    if (composing || event.isComposing || event.keyCode === 229) {
      return;
    }
    event.preventDefault();
    if (!box.value.trim()) {
      return;
    }
    form.requestSubmit();
  });
  box.addEventListener("input", growBox);

  Array.prototype.forEach.call(chips(), function (chip) {
    chip.addEventListener("click", function () {
      send(chip.getAttribute("data-message") || "");
    });
  });

  if (resetButton) {
    resetButton.addEventListener("click", resetDemo);
  }

  function reducedMotion() {
    try {
      return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    } catch (error) {
      return false;
    }
  }

  function answeredIn(ms) {
    var seconds = ms / 1000;
    if (!(seconds >= 0)) {
      seconds = 0;
    }
    if (seconds < 0.05) {
      return t("answeredUnder");
    }
    if (lang === "de") {
      return t("answeredIn") + seconds.toFixed(1).replace(".", ",") + " s";
    }
    return t("answeredIn") + seconds.toFixed(1) + "s";
  }

  function shownTag(raw) {
    if (raw === "Urgent rule · no AI needed") {
      return t("urgentRule");
    }
    return raw;
  }

  function refreshReplyMeta() {
    Array.prototype.forEach.call(document.querySelectorAll(".reply-block.is-urgent .status-pill"), function (el) {
      el.textContent = t("urgentPill");
    });
    Array.prototype.forEach.call(
      document.querySelectorAll(".reply-block.is-offtopic .status-pill"),
      function (el) {
        el.textContent = t("offTopicPill");
      }
    );
    Array.prototype.forEach.call(document.querySelectorAll(".reply-block .call-cta"), function (el) {
      el.textContent = t("callNow");
    });
    Array.prototype.forEach.call(document.querySelectorAll(".reply-block .behind summary"), function (el) {
      el.textContent = t("behind");
    });
    Array.prototype.forEach.call(document.querySelectorAll(".reply-block .tag"), function (el) {
      var raw = el.getAttribute("data-tag");
      if (raw) {
        el.textContent = shownTag(raw);
      }
    });
    Array.prototype.forEach.call(document.querySelectorAll(".reply-block .elapsed"), function (el) {
      var raw = el.getAttribute("data-ms");
      if (raw != null && raw !== "") {
        el.textContent = answeredIn(Number(raw));
      }
    });
  }

  function scrollThread() {
    thread.scrollTop = thread.scrollHeight;
  }

  function growBox() {
    box.style.height = "auto";
    var max = 120;
    box.style.height = Math.min(box.scrollHeight, max) + "px";
  }

  function addCustomer(text) {
    var line = document.createElement("p");
    line.className = "customer dk-enter";
    line.textContent = text;
    thread.appendChild(line);
    scrollThread();
  }

  function setWaiting(state) {
    waiting = state;
    box.disabled = state;
    button.disabled = state;
    Array.prototype.forEach.call(chips(), function (chip) {
      chip.disabled = state;
    });
    if (resetButton) {
      resetButton.disabled = state;
    }
  }

  function showTyping() {
    var line = document.createElement("p");
    line.className = "reply typing";
    line.setAttribute("role", "status");
    if (reducedMotion()) {
      line.className += " is-static";
      line.textContent = t("checking");
    } else {
      var label = document.createElement("span");
      label.className = "visually-hidden";
      label.textContent = t("typing");
      line.appendChild(label);
      var dot;
      for (dot = 0; dot < 3; dot += 1) {
        var mark = document.createElement("span");
        mark.className = "dot";
        mark.setAttribute("aria-hidden", "true");
        line.appendChild(mark);
      }
    }
    thread.appendChild(line);
    scrollThread();
    return line;
  }

  function validSource(source) {
    return source && typeof source.label === "string" && source.label &&
      typeof source.excerpt === "string" && source.excerpt;
  }

  function addSource(block, source) {
    var list = block.querySelector(".source-chips");
    if (!list) {
      list = document.createElement("ul");
      list.className = "dk-chips source-chips";
      block.appendChild(list);
    }
    var item = document.createElement("li");
    var opener = document.createElement("button");
    opener.type = "button";
    opener.textContent = source.label;
    opener.setAttribute("aria-expanded", "false");
    var excerpt = document.createElement("p");
    excerpt.className = "excerpt dk-source";
    excerpt.hidden = true;
    excerpt.textContent = source.excerpt;
    opener.addEventListener("click", function () {
      var open = excerpt.hidden;
      excerpt.hidden = !open;
      opener.setAttribute("aria-expanded", open ? "true" : "false");
      if (open && window.DemoKit && typeof window.DemoKit.highlight === "function") {
        window.DemoKit.highlight(excerpt);
      }
    });
    item.appendChild(opener);
    list.appendChild(item);
    block.appendChild(excerpt);
  }

  function replyKind(data) {
    var reply = data.reply || "";
    var tag = data.tag || "";
    if (tag.indexOf("Urgent rule") === 0 || reply.indexOf(URGENT_START) === 0) {
      return "urgent";
    }
    if (reply === OFF_TOPIC) {
      return "offtopic";
    }
    return "plain";
  }

  function addReply(data, ms) {
    var kind = replyKind(data);
    var block = document.createElement("div");
    block.className = "reply-block dk-enter";
    if (kind === "urgent") {
      block.className += " is-urgent";
      var pill = document.createElement("p");
      pill.className = "status-pill";
      pill.textContent = t("urgentPill");
      block.appendChild(pill);
    } else if (kind === "offtopic") {
      block.className += " is-offtopic";
      var offPill = document.createElement("p");
      offPill.className = "status-pill";
      offPill.textContent = t("offTopicPill");
      block.appendChild(offPill);
    }
    var line = document.createElement("p");
    line.className = "reply";
    line.textContent = data.reply;
    block.appendChild(line);
    if (kind === "urgent") {
      var call = document.createElement("a");
      call.className = "call-cta";
      call.href = "tel:03000000000";
      call.textContent = t("callNow");
      block.appendChild(call);
    }
    if (data.tag) {
      var tag = document.createElement("p");
      tag.className = "tag";
      tag.setAttribute("data-tag", data.tag);
      tag.textContent = shownTag(data.tag);
      block.appendChild(tag);
    }
    var elapsed = document.createElement("p");
    elapsed.className = "elapsed";
    elapsed.setAttribute("data-ms", String(ms));
    elapsed.textContent = answeredIn(ms);
    block.appendChild(elapsed);
    (data.sources || []).forEach(function (source) {
      if (validSource(source)) {
        addSource(block, source);
      }
    });
    if (data.checks && data.checks.length) {
      var drawer = document.createElement("details");
      drawer.className = "behind";
      var summary = document.createElement("summary");
      summary.textContent = t("behind");
      drawer.appendChild(summary);
      var list = document.createElement("ul");
      data.checks.forEach(function (check) {
        if (typeof check !== "string" || !check) {
          return;
        }
        var item = document.createElement("li");
        item.textContent = check;
        list.appendChild(item);
      });
      drawer.appendChild(list);
      block.appendChild(drawer);
    }
    thread.appendChild(block);
    scrollThread();
  }

  function clearEmpty() {
    if (empty) {
      empty.hidden = true;
    }
    if (phone) {
      phone.classList.add("is-live");
    }
  }

  function resetDemo() {
    if (waiting) {
      return;
    }
    Array.prototype.slice.call(thread.children).forEach(function (child) {
      if (child !== empty) {
        thread.removeChild(child);
      }
    });
    if (empty) {
      empty.hidden = false;
    }
    if (phone) {
      phone.classList.remove("is-live");
    }
    box.value = "";
    growBox();
    box.focus();
  }

  function send(message) {
    var text = (message || "").trim();
    if (!text || waiting) {
      return;
    }
    clearEmpty();
    addCustomer(text);
    box.value = "";
    growBox();
    setWaiting(true);
    var started = window.performance && window.performance.now ? window.performance.now() : Date.now();
    var typing = null;
    var typingTimer = window.setTimeout(function () {
      typing = showTyping();
    }, reducedMotion() ? 0 : 120);
    fetch("/reply", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, trace: true })
    })
      .then(function (response) {
        return response.json().then(function (data) {
          return { ok: response.ok, data: data };
        });
      })
      .then(function (result) {
        var now = window.performance && window.performance.now ? window.performance.now() : Date.now();
        var payload = result.data || {};
        var reply = typeof payload.reply === "string" ? payload.reply : "";
        addReply({
          reply: result.ok && reply ? reply : t("tryAgain"),
          tag: typeof payload.tag === "string" ? payload.tag : "",
          checks: Array.isArray(payload.checks) ? payload.checks : [],
          sources: Array.isArray(payload.sources) ? payload.sources : []
        }, now - started);
      })
      .catch(function () {
        var now = window.performance && window.performance.now ? window.performance.now() : Date.now();
        addReply({ reply: t("tryAgain"), tag: "", checks: [], sources: [] }, now - started);
      })
      .then(function () {
        if (typingTimer) {
          window.clearTimeout(typingTimer);
        }
        if (typing && typing.parentNode) {
          typing.parentNode.removeChild(typing);
        }
        setWaiting(false);
        box.focus();
      });
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    send(box.value);
  });

  applyLang(savedLang());
  growBox();
})();
