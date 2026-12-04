/* ASH Real Estate — site script */
{
  /* ---------------------------------------------------------------
     CRM CONNECTION
     Every lead form on the site carries data-crm-form="<type>".
     When the CRM is chosen, set CRM.endpoint to its form/webhook URL
     (e.g. Follow Up Boss, Lofty, kvCORE, HubSpot or a Zapier hook).
     The payload is JSON: { form, page, submittedAt, ...fields }.
     Until then, forms validate and tell the visitor they are not yet
     connected; nothing is sent anywhere.
  ---------------------------------------------------------------- */
  /* Leads are emailed to info@ashrealestatehome.com through FormSubmit (formsubmit.co).
     The first submission sends a one-time activation email to that inbox; click
     "Activate Form" in it, and every lead after that arrives as an email. */
  const CRM = {
    endpoint: "https://formsubmit.co/ajax/info@ashrealestatehome.com",
    headers: { "Content-Type": "application/json", "Accept": "application/json" },
    source: "ashrealestatehome.com",
    subjects: { "contact": "New Website Lead: Contact Form", "listing-alerts": "New Website Lead: Listing Alerts Sign-Up" }
  };

  const root = document.documentElement;
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!still) root.classList.add("motion");
  /* Runs fn once, the first time el scrolls into view */
  const onView = (el, fn, threshold = 0.25) => {
    if (!("IntersectionObserver" in window)) { fn(); return; }
    const watcher = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { fn(); watcher.disconnect(); } }, { threshold });
    watcher.observe(el);
  };

  /* Mobile navigation */
  const menuBtn = document.querySelector(".menu-btn");
  if (menuBtn) {
    menuBtn.addEventListener("click", () => {
      const open = root.classList.toggle("nav-open");
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.querySelectorAll(".nav a").forEach(a =>
      a.addEventListener("click", () => { root.classList.remove("nav-open"); menuBtn.setAttribute("aria-expanded", "false"); })
    );
  }

  const closeNav = () => { root.classList.remove("nav-open"); menuBtn?.setAttribute("aria-expanded", "false"); };
  document.querySelector(".nav-scrim")?.addEventListener("click", closeNav);
  document.addEventListener("keydown", e => { if (e.key === "Escape") closeNav(); });

  /* Services tabs */
  document.querySelectorAll("[data-tabs]").forEach(box => {
    const tabs = [...box.querySelectorAll("[role=tab]")];
    const select = (t) => {
      tabs.forEach(x => {
        const on = x === t;
        x.setAttribute("aria-selected", on ? "true" : "false");
        x.tabIndex = on ? 0 : -1;
        box.querySelector("#" + x.getAttribute("aria-controls")).hidden = !on;
        box.querySelector('[data-media="' + x.id + '"]')?.classList.toggle("on", on);
      });
    };
    tabs.forEach((t, i) => {
      t.addEventListener("click", () => select(t));
      t.addEventListener("keydown", e => {
        if (e.key === "ArrowDown" || e.key === "ArrowRight") { e.preventDefault(); const n = tabs[(i + 1) % tabs.length]; select(n); n.focus(); }
        if (e.key === "ArrowUp" || e.key === "ArrowLeft") { e.preventDefault(); const n = tabs[(i - 1 + tabs.length) % tabs.length]; select(n); n.focus(); }
      });
    });
    const byHash = () => {
      const t = tabs.find(x => "#" + x.dataset.hash === location.hash);
      if (t) { select(t); if (location.hash !== "#buying") box.closest("section").scrollIntoView(); }
    };
    byHash();
    window.addEventListener("hashchange", byHash);
  });

  /* Services menu: underline the section in view */
  document.querySelectorAll("[data-spy]").forEach(nav => {
    const links = [...nav.querySelectorAll("a[href^='#']")];
    const secs = links.map(a => document.querySelector(a.getAttribute("href"))).filter(Boolean);
    const mark = () => {
      const y = window.scrollY + window.innerHeight * 0.35;
      let cur = null;
      secs.forEach(s => { if (s.offsetTop <= y) cur = s; });
      links.forEach(a => a.setAttribute("aria-current", cur && a.getAttribute("href") === "#" + cur.id ? "true" : "false"));
    };
    mark(); window.addEventListener("scroll", mark, { passive: true });
  });

  /* Photo slots: show the image once it exists, otherwise keep the art-direction note */
  document.querySelectorAll(".ph img").forEach(img => {
    const slot = img.closest(".ph");
    const ok = () => slot.classList.add("has-img");
    const fail = () => img.remove();
    if (img.complete) { img.naturalWidth > 0 ? ok() : fail(); }
    else { img.addEventListener("load", ok); img.addEventListener("error", fail); }
  });

  /* Agent roster filter */
  const roster = document.querySelector("[data-roster]");
  if (roster) {
    const buttons = [...document.querySelectorAll("[data-filter]")];
    const search = document.querySelector("[data-roster-search]");
    const empty = document.querySelector("[data-roster-empty]");
    let current = "all";
    const apply = () => {
      const q = (search?.value || "").trim().toLowerCase();
      let shown = 0;
      roster.querySelectorAll(".agent").forEach(card => {
        const tags = card.dataset.tags.split(",");
        const hit = (current === "all" || tags.includes(current)) && (!q || card.textContent.toLowerCase().includes(q));
        card.hidden = !hit; if (hit) shown++;
      });
      if (empty) empty.style.display = shown ? "none" : "block";
    };
    buttons.forEach(b => b.addEventListener("click", () => {
      current = b.dataset.filter;
      buttons.forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
      apply();
    }));
    search?.addEventListener("input", apply);
  }

  /* Pre-select the inquiry type from ?interest=… (e.g. contact.html?interest=selling) */
  try {
    const interest = new URLSearchParams(location.search).get("interest");
    const sel = document.querySelector("select[name=interest]");
    if (interest && sel && [...sel.options].some(o => o.value === interest)) sel.value = interest;
  } catch (e) {}

  /* Lead forms: check required fields first, in the capture phase on the document,
     so an incomplete form never reaches the CRM script (it also listens for submit). */
  document.addEventListener("submit", (ev) => {
    const form = ev.target;
    if (!form.matches || !form.matches("form[data-crm-form]")) return;
    let firstBad = null;
    form.querySelectorAll("[required]").forEach(el => {
      const bad = el.type === "checkbox" ? !el.checked : !el.value.trim() || (el.type === "email" && !/^\S+@\S+\.\S+$/.test(el.value));
      el.setAttribute("aria-invalid", bad ? "true" : "false");
      if (bad && !firstBad) firstBad = el;
    });
    if (firstBad) {
      ev.preventDefault(); ev.stopPropagation();
      const st = form.querySelector(".form-status");
      if (st) { st.textContent = "Please complete the highlighted fields."; st.classList.add("show"); }
      firstBad.focus();
    }
  }, true);

  /* Lead forms */
  document.querySelectorAll("form[data-crm-form]").forEach(form => {
    const status = form.querySelector(".form-status");
    const say = (msg) => { if (status) { status.textContent = msg; status.classList.add("show"); } };
    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      let firstBad = null;
      form.querySelectorAll("[required]").forEach(el => {
        const bad = el.type === "checkbox" ? !el.checked : !el.value.trim() || (el.type === "email" && !/^\S+@\S+\.\S+$/.test(el.value));
        el.setAttribute("aria-invalid", bad ? "true" : "false");
        if (bad && !firstBad) firstBad = el;
      });
      if (firstBad) { say("Please complete the highlighted fields."); firstBad.focus(); return; }

      /* Readable labels for the lead email: each field's label, and the chosen option's text */
      const data = {};
      new FormData(form).forEach((val, key) => {
        if (key === "consent" || key.indexOf("_remedi") === 0) return;
        const el = form.elements[key];
        const lab = el && el.id ? form.querySelector(`label[for="${el.id}"]`) : null;
        const name = lab ? lab.textContent.trim().replace(/\s*\*$/, "") : key;
        const shown = el && el.tagName === "SELECT" ? el.options[el.selectedIndex].text : val;
        data[name] = shown;
      });
      const formNames = { "contact": "Contact Form", "listing-alerts": "Listing Alerts Sign-Up" };
      const payload = { _subject: (CRM.subjects[form.dataset.crmForm] || "New Website Lead"), _template: "table", _captcha: "false",
        ...(form.elements.email && form.elements.email.value ? { _replyto: form.elements.email.value } : {}),
        "Form": formNames[form.dataset.crmForm] || form.dataset.crmForm,
        "Submitted": new Date().toLocaleString("en-US", { timeZone: "America/Chicago", dateStyle: "medium", timeStyle: "short" }) + " CT",
        ...data,
        "Consent to contact": form.elements.consent && form.elements.consent.checked ? "Yes" : "No",
        "Page": location.href.split("?")[0] };

      if (!CRM.endpoint) { say("This form isn't connected yet."); return; }
      const btn = form.querySelector("[type=submit]");
      const label = btn ? btn.textContent : "";
      if (btn) { btn.disabled = true; btn.textContent = "Sending…"; }
      if (status) status.classList.remove("show");
      try {
        const res = await fetch(CRM.endpoint, { method: "POST", headers: CRM.headers, body: JSON.stringify(payload) });
        const out = await res.json().catch(() => ({}));
        if (!res.ok || out.success === "false" || out.success === false) throw new Error(res.status);
        if (typeof window.gtag === "function") window.gtag("event", "generate_lead", { form_name: form.dataset.crmForm });
        /* Replace the form with a clear thank-you */
        const done = document.createElement("div");
        done.className = "form-done";
        done.setAttribute("role", "status");
        done.tabIndex = -1;
        const first = ((form.elements.first_name && form.elements.first_name.value) || (form.elements.name && form.elements.name.value) || "").trim().split(/\s+/)[0];
        done.innerHTML = form.dataset.crmForm === "listing-alerts"
          ? `<h3>You're on the List</h3><p>Thank you${first ? ", " + first.replace(/[<>&"]/g, "") : ""}. We'll send new listings that match your search as they come to market.</p>`
          : `<h3>Thank You${first ? ", " + first.replace(/[<>&"]/g, "") : ""}</h3><p>Your message has been sent. A member of our team will be in touch within one business day. If it's urgent, call us at <a href="tel:+13342461646">(334) 246-1646</a>.</p>`;
        form.replaceWith(done);
        done.scrollIntoView({ behavior: still ? "auto" : "smooth", block: "center" });
        done.focus({ preventScroll: true });
      } catch (e) {
        say("Your message didn't send. Please try again, or call us at (334) 246-1646.");
        if (btn) { btn.disabled = false; btn.textContent = label; }
      }
    });
  });


  /* Featured listings: draggable scroll bar under the cards */
  document.querySelectorAll("[data-carousel]").forEach(car => {
    const track = car.querySelector(".car-track");
    const bar = car.querySelector(".car-bar");
    const thumb = car.querySelector(".car-thumb");
    const count = car.querySelector("[data-car-count]");
    if (!track || !bar || !thumb) return;
    const cards = track.children.length;
    const update = () => {
      const max = track.scrollWidth - track.clientWidth;
      const frac = track.clientWidth / track.scrollWidth;
      const w = Math.max(frac, 0.08) * 100;
      const pos = max > 0 ? track.scrollLeft / max : 0;
      thumb.style.width = w + "%";
      thumb.style.left = pos * (100 - w) + "%";
      bar.style.display = max > 1 ? "" : "none";
      if (count) {
        const per = Math.max(1, Math.round(frac * cards));
        const first = Math.min(cards - per, Math.round(pos * (cards - per)));
        count.textContent = (first + 1) + "–" + (first + per) + " of " + cards;
      }
    };
    let target = null, raf = 0;
    const glide = () => {
      if (target === null) { raf = 0; return; }
      const d = target - track.scrollLeft;
      if (Math.abs(d) < 0.5) { track.scrollLeft = target; target = null; raf = 0; return; }
      track.scrollLeft += d * 0.16;
      raf = requestAnimationFrame(glide);
    };
    const seek = (clientX) => {
      const r = bar.getBoundingClientRect();
      const w = thumb.getBoundingClientRect().width;
      const p = Math.min(1, Math.max(0, (clientX - r.left - w / 2) / (r.width - w)));
      target = p * (track.scrollWidth - track.clientWidth);
      if (!raf) raf = requestAnimationFrame(glide);
    };
    bar.addEventListener("pointerdown", e => { bar.setPointerCapture(e.pointerId); bar.classList.add("drag"); seek(e.clientX); });
    bar.addEventListener("pointermove", e => { if (bar.classList.contains("drag")) seek(e.clientX); });
    const stop = () => { bar.classList.remove("drag"); };
    bar.addEventListener("pointerup", stop); bar.addEventListener("pointercancel", stop);
    bar.addEventListener("keydown", e => {
      const step = track.firstElementChild ? track.firstElementChild.getBoundingClientRect().width : 300;
      const max = track.scrollWidth - track.clientWidth;
      if (e.key === "ArrowRight") { target = Math.min(max, (target ?? track.scrollLeft) + step); if (!raf) raf = requestAnimationFrame(glide); e.preventDefault(); }
      if (e.key === "ArrowLeft") { target = Math.max(0, (target ?? track.scrollLeft) - step); if (!raf) raf = requestAnimationFrame(glide); e.preventDefault(); }
    });
    track.addEventListener("scroll", update, { passive: true });
    const ro = new ResizeObserver(update); ro.observe(track);
    update();
  });

  /* Hero video: respect reduced-motion preferences */
  const vid = document.querySelector(".hero video");
  if (vid) {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    const apply = () => { if (mq.matches) { vid.pause(); vid.removeAttribute("autoplay"); } else { vid.play().catch(() => {}); } };
    apply(); mq.addEventListener?.("change", apply);
  }

  /* Homepage: header floats over the video, turns navy once the page scrolls */
  if (document.body.classList.contains("home")) {
    const hdr = document.querySelector(".site-header");
    const onScroll = () => hdr.classList.toggle("scrolled", window.scrollY > 40);
    onScroll(); window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* Opening animation (homepage, once per session): logo on navy, then it travels into the header */
  const intro = document.querySelector(".ash-intro");
  if (intro && root.classList.contains("intro-on")) {
    const logo = intro.querySelector("img");
    const target = document.querySelector(".site-header .brand .logo-light");
    let finished = false;
    const finish = () => {
      if (finished) return; finished = true;
      root.classList.add("intro-reveal");
      root.classList.remove("intro-on");
      intro.remove();
      try { sessionStorage.setItem("ashIntro", "1"); } catch (e) {}
    };
    const travel = () => {
      if (finished) return;
      if (!logo.animate) { finish(); return; }
      /* the logo fades gently where it is, then the navy screen fades away to reveal the video */
      logo.animate([{ opacity: 1, transform: "none" }, { opacity: 0, transform: "translateY(-14px) scale(1.03)" }],
        { duration: 700, easing: "cubic-bezier(.4,0,.2,1)", fill: "forwards" });
      setTimeout(() => root.classList.add("intro-reveal"), 450);
      intro.animate([{ opacity: 1 }, { opacity: 0 }],
        { duration: 1000, delay: 450, easing: "ease-in-out", fill: "forwards" }).onfinish = finish;
      setTimeout(finish, 1900);
    };
    const timer = setTimeout(travel, 1500);
    intro.addEventListener("click", () => { clearTimeout(timer); travel(); });
    window.addEventListener("keydown", () => { clearTimeout(timer); travel(); }, { once: true });
  }

  /* Hero button scrolls to the search section and puts the cursor in it */
  document.querySelectorAll('a[href="#home-search"]').forEach(a => a.addEventListener("click", e => {
    const t = document.getElementById("home-search");
    if (!t) return;
    e.preventDefault();
    t.scrollIntoView({ behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    setTimeout(() => document.getElementById("q-loc")?.focus({ preventScroll: true }), 700);
  }));

  /* Explore the area: list and map pins select each other; the county outline draws in once */
  document.querySelectorAll("[data-areas]").forEach(box => {
    const items = [...box.querySelectorAll(".area")];
    const pins = [...box.querySelectorAll(".pin")];
    const select = key => {
      items.forEach(i => { const on = i.dataset.area === key; i.classList.toggle("on", on); i.querySelector("button").setAttribute("aria-expanded", on); });
      pins.forEach(p => p.classList.toggle("on", p.dataset.area === key));
    };
    items.forEach(i => i.querySelector("button").addEventListener("click", () => select(i.dataset.area)));
    pins.forEach(p => { p.addEventListener("click", () => select(p.dataset.area)); p.addEventListener("mouseenter", () => select(p.dataset.area)); });
    select(items[0]?.dataset.area);

    const map = box.querySelector(".lee-map");
    if (map && !still && "IntersectionObserver" in window) {
      map.classList.add("pre");
      const seen = new IntersectionObserver(es => { if (es[0].isIntersecting) { map.classList.add("drawn"); seen.disconnect(); } }, { threshold: 0.3 });
      seen.observe(map);
    }

  });

  /* Image curtain reveal for section photos */
  if (!still) {
    document.querySelectorAll(".split > .ph, .tile .ph, .tab-media, .agent .ph, .life-grid .ph").forEach(el => {
      const target = el.classList.contains("tab-media") ? el.querySelectorAll(".ph") : [el];
      target.forEach(ph => ph.classList.add("rv"));
      onView(el.classList.contains("tab-media") ? el : el.parentElement, () => target.forEach(ph => ph.classList.add("in")), 0.15);
    });
  }

  /* A sliding indicator under a set of tabs */
  const slideInd = (ind, btn) => { if (ind && btn) { ind.style.width = btn.offsetWidth + "px"; ind.style.transform = `translateX(${btn.offsetLeft - (ind.dataset.inset ? 4 : 0)}px)`; } };
  const tabKeys = (tabs, go) => tabs.forEach((t, i) => t.addEventListener("keydown", e => {
    const d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    if (d) { e.preventDefault(); const n = tabs[(i + d + tabs.length) % tabs.length]; go(n); n.focus(); }
  }));

  /* How We Work: Buying / Selling */
  document.querySelectorAll("[data-process]").forEach(box => {
    const tabs = [...box.querySelectorAll(".seg [role=tab]")], ind = box.querySelector(".seg-ind");
    ind.dataset.inset = "1";
    const go = t => {
      tabs.forEach(x => { const on = x === t; x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1;
        const panel = document.getElementById(x.getAttribute("aria-controls")); panel.hidden = !on;
        if (on && !still) { panel.classList.remove("swap"); void panel.offsetWidth; panel.classList.add("swap"); } });
      slideInd(ind, t);
    };
    tabs.forEach(t => t.addEventListener("click", () => go(t)));
    tabKeys(tabs, go);
    slideInd(ind, tabs[0]);
    window.addEventListener("resize", () => slideInd(ind, tabs.find(t => t.getAttribute("aria-selected") === "true")));
    const wrap = box.querySelector(".hw-wrap");
    if (!still) { wrap.classList.add("pre"); onView(wrap, () => wrap.classList.add("in"), 0.3); }
  });

  /* Search page: browse by area (deep-linkable, e.g. search.html#opelika) */
  document.querySelectorAll("[data-btabs]").forEach(box => {
    const tabs = [...box.querySelectorAll("[role=tab]")], ind = box.querySelector(".btab-ind");
    const go = (t, push) => {
      tabs.forEach(x => { const on = x === t; x.setAttribute("aria-selected", on); x.tabIndex = on ? 0 : -1;
        document.getElementById(x.getAttribute("aria-controls")).hidden = !on; });
      slideInd(ind, t);
      if (push) history.replaceState(null, "", "#" + t.dataset.hash);
    };
    tabs.forEach(t => t.addEventListener("click", () => go(t, true)));
    tabKeys(tabs, t => go(t, true));
    const fromHash = () => { const t = tabs.find(x => "#" + x.dataset.hash === location.hash); if (t) { go(t); box.closest("section").scrollIntoView(); } };
    go(tabs[0]); fromHash();
    window.addEventListener("hashchange", fromHash);
    window.addEventListener("resize", () => slideInd(ind, tabs.find(t => t.getAttribute("aria-selected") === "true")));
  });

  /* About: the mission statement brightens word by word as it scrolls up the screen */
  document.querySelectorAll("[data-words]").forEach(p => {
    if (still) return;
    p.innerHTML = p.textContent.trim().split(/\s+/).map(w => `<span class="w">${w}</span>`).join(" ");
    p.classList.add("pre");
    const words = [...p.querySelectorAll(".w")];
    const paint = () => {
      const r = p.getBoundingClientRect(), vh = window.innerHeight;
      const prog = Math.min(1, Math.max(0, (vh * 0.85 - r.top) / (r.height + vh * 0.35)));
      const n = Math.round(prog * words.length);
      words.forEach((w, i) => w.classList.toggle("lit", i < n));
    };
    paint(); window.addEventListener("scroll", paint, { passive: true });
  });

  /* Contact: reason buttons set the form's "How can we help?" field */
  document.querySelectorAll("[data-picker]").forEach(box => {
    const sel = document.querySelector("select[name=interest]");
    const picks = [...box.querySelectorAll(".pick")];
    const mark = v => picks.forEach(b => b.setAttribute("aria-pressed", b.dataset.interest === v));
    picks.forEach(b => b.addEventListener("click", () => {
      if (sel) sel.value = b.dataset.interest;
      mark(b.dataset.interest);
      document.getElementById("c-first")?.focus({ preventScroll: true });
      box.closest("section").querySelector(".contact-grid")?.scrollIntoView({ behavior: still ? "auto" : "smooth", block: "start" });
    }));
    sel?.addEventListener("change", () => mark(sel.value));
    if (sel && new URLSearchParams(location.search).get("interest")) setTimeout(() => mark(sel.value), 0);
  });

  /* About values and Contact picker: items arrive one at a time */
  if (!still) document.querySelectorAll("[data-stagger], [data-picker]").forEach(el => {
    el.classList.add("pre"); onView(el, () => el.classList.add("in"), 0.2);
  });


  /* Life in Lee County filmstrip: the open photo moves along on its own;
     hovering or tapping a strip opens it, and the automatic movement waits while the pointer is over it. */
  document.querySelectorAll("[data-filmstrip]").forEach(box => {
    const strips = [...box.querySelectorAll(".fs-strip")];
    let i = strips.findIndex(s => s.classList.contains("on")), hover = false, timer;
    const open = n => {
      i = (n + strips.length) % strips.length;
      for (let tries = 0; strips[i].offsetParent === null && tries < strips.length; tries++) i = (i + 1) % strips.length;
      strips.forEach((s, k) => { s.classList.toggle("on", k === i); s.setAttribute("aria-pressed", k === i); });
    };
    const restart = () => { clearInterval(timer); if (!still) timer = setInterval(() => { if (!hover && !document.hidden) open(i + 1); }, 2000); };
    strips.forEach((s, k) => {
      s.addEventListener("mouseenter", () => { if (matchMedia("(hover: hover)").matches) open(k); });
      s.addEventListener("click", () => { open(k); restart(); });
      s.addEventListener("focus", () => open(k));
    });
    box.addEventListener("mouseenter", () => hover = true);
    box.addEventListener("mouseleave", () => { hover = false; restart(); });
    restart();
  });

  /* Footer year */
  document.querySelectorAll("[data-year]").forEach(el => el.textContent = new Date().getFullYear());
}
