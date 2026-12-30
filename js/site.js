/* ASH Real Estate — site script */
{
  /* Leads go to Remedi only: the Remedi script (before </body>) captures each
     submission, and Remedi sends the notification email to info@. This file just
     checks required fields first and shows the visitor a thank-you. */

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

  /* Pre-select the inquiry type from ?interest=… (e.g. /contact?interest=selling) */
  try {
    const interest = new URLSearchParams(location.search).get("interest");
    const sel = document.querySelector("select[name=interest]");
    if (interest && sel && [...sel.options].some(o => o.value === interest)) sel.value = interest;
  } catch (e) {}

  /* IDX Broker pages (they share this script through the wrapper) */
  if (location.hostname.indexOf("search.") === 0) {
    /* Map Search opens on a map of active homes in Lee County (IDX's own map search page can't default to Active) */
    const ACTIVE_MAP = "https://search.ashrealestatehome.com/idx/results/listings?idxID=e279&pt=1&ccz=county&county[]=1408&a_propStatus[]=Active&srt=newest";
    document.querySelectorAll('a[href$="/idx/map/mapsearch"]').forEach(a => { a.href = ACTIVE_MAP; });
    const here = location.href.split(/[?#]/)[0];
    /* MLS disclaimer: tag it so it can be set small and light */
    const tagDisclaimer = () => document.querySelectorAll("#IDX-main div, #IDX-main p").forEach(el => {
      if (el.classList.contains("ash-disclaimer")) return;
      const own = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(" ");
      if (/MLS/.test(own) && /reliable but not guaranteed|All rights reserved/i.test(own)) el.classList.add("ash-disclaimer");
    });
    tagDisclaimer(); setTimeout(tagDisclaimer, 1500);
    /* Contact details beside IDX lead forms: the brokerage, not one agent (leads come to ASH) */
    document.querySelectorAll("#IDX-main .IDX-contactInfo").forEach(box => {
      box.innerHTML = '<div class="IDX-contact__name">ASH Real Estate</div>' +
        '<a class="ash-ci" href="tel:+13342461646">(334) 246-1646</a>' +
        '<a class="ash-ci" href="mailto:info@ashrealestatehome.com">info@ashrealestatehome.com</a>' +
        '<span class="ash-ci">326 N. College Street<br>Auburn, AL 36830</span>';
    });
    document.querySelectorAll("#IDX-main nav a[href], #IDX-main a[href$=\"/idx/search/advanced\"], #IDX-main a[href$=\"/idx/map/mapsearch\"], #IDX-main a[href$=\"/idx/search/address\"], #IDX-main a[href$=\"/idx/search/listingid\"]").forEach(a => {
      if (a.href.split(/[?#]/)[0] === here) a.setAttribute("aria-current", "page");
    });
    const fixPrivacy = () => document.querySelectorAll('a[href$="/privacy.html"]').forEach(a => { a.href = a.href.replace(/\.html$/, ""); });
    fixPrivacy(); setTimeout(fixPrivacy, 1500);
    const idxMain = document.getElementById("IDX-main");
    const ready = fn => (document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", fn) : fn());
    if (idxMain && idxMain.classList.contains("IDX-page-listing")) ready(() => { try { ashListing(idxMain); } catch (e) {} });
    if (idxMain && idxMain.classList.contains("IDX-page-moreinfo")) {
      const h = document.getElementById("IDX-moreinfoHeader");
      if (h && h.firstChild && h.firstChild.nodeType === 3) h.firstChild.textContent = "Request Information ";
      const street = document.querySelector(".IDX-PIH__street");
      const msg = idxMain.querySelector(".IDX-contactForm textarea");
      if (street && msg && !msg.value) msg.value = "I'd like more information about " + street.textContent.trim() + ".";
    }
  }

  /* IDX listing page: photo mosaic across the top, price and key stats, full description, tidy links,
     similar homes, and the contact form moved to the bottom (Listed by courtesy kept under the photos) */
  function ashListing(m) {
    const q = s => m.querySelector(s);
    const text = s => { const el = q(s); return el ? el.textContent.trim() : ""; };
    const titleCase = t => t.toLowerCase().replace(/(^|[\s\-\/'])([a-z])/g, (x, a, b) => a + b.toUpperCase());
    const photo = q("#IDX-primaryPhoto");
    const header = q("#IDX-detailsHeader");
    const street = q("#IDX-detailsAddressStreet");
    const streetText = street ? street.textContent.replace(/\s+/g, " ").trim() : "";
    if (street) street.querySelectorAll("span").forEach(sp => { sp.textContent = titleCase(sp.textContent); });

    /* Listed by: kept (MLS rule), as a small line under the photos */
    let courtesy = "";
    if (photo) [...photo.childNodes].forEach(n => { if (n.nodeType === 3 && /listed by/i.test(n.textContent)) { courtesy = n.textContent.trim(); n.textContent = ""; } });
    if (!courtesy) courtesy = text(".IDX-mlsSelectorRulesCourtesy .IDX-selectorText");

    /* photos */
    const hero = document.createElement("div");
    hero.className = "ash-hero";
    m.insertBefore(hero, m.firstChild);
    const srcs = photo ? [...photo.querySelectorAll(".swiper-slide img")].map(i => i.getAttribute("data-src") || i.getAttribute("src") || "").filter(s => s && !/^data:/.test(s)) : [];
    if (photo && srcs.length) {
      hero.classList.add("ash-mosaic", "ash-n" + Math.min(srcs.length, 5));
      const gal = document.createElement("div");
      gal.className = "ash-gallery"; gal.hidden = true;
      gal.setAttribute("role", "dialog"); gal.setAttribute("aria-modal", "true"); gal.setAttribute("aria-label", "Photos of " + titleCase(streetText));
      gal.innerHTML = '<div class="ash-gallery-bar"><p></p><button type="button" class="ash-gallery-close">Close Photos</button></div>';
      gal.querySelector("p").textContent = titleCase(streetText);
      gal.append(photo);
      document.body.append(gal);
      const close = gal.querySelector(".ash-gallery-close");
      let opener = null;
      const sw = () => (photo.querySelector(".swiper") || {}).swiper;
      const open = (i, btn) => {
        opener = btn; gal.hidden = false;
        document.documentElement.classList.add("ash-noscroll");
        const s = sw();
        setTimeout(() => { window.dispatchEvent(new Event("resize")); if (s) { s.update(); s.slideTo(i, 0); } }, 30);
        close.focus();
      };
      const shut = () => { gal.hidden = true; document.documentElement.classList.remove("ash-noscroll"); if (opener) opener.focus(); };
      close.addEventListener("click", shut);
      gal.addEventListener("keydown", e => {
        const s = sw();
        if (e.key === "Escape") shut();
        else if (e.key === "ArrowRight" && s) s.slideNext();
        else if (e.key === "ArrowLeft" && s) s.slidePrev();
      });
      srcs.slice(0, 5).forEach((src, i) => {
        const b = document.createElement("button");
        b.type = "button"; b.className = "ash-tile";
        b.setAttribute("aria-label", "Open photo " + (i + 1) + " of " + srcs.length);
        const img = document.createElement("img");
        img.alt = ""; img.src = src; if (i) img.loading = "lazy";
        b.append(img);
        b.addEventListener("click", () => open(i, b));
        hero.append(b);
      });
      const all = document.createElement("button");
      all.type = "button"; all.className = "ash-allphotos";
      all.textContent = "View All " + srcs.length + " Photos";
      all.addEventListener("click", () => open(0, all));
      hero.append(all);
    } else if (photo) {
      hero.append(photo);
      setTimeout(() => window.dispatchEvent(new Event("resize")), 50);
    }
    if (courtesy) {
      const c = document.createElement("p");
      c.className = "ash-courtesy"; c.textContent = courtesy;
      hero.after(c);
    }

    /* price, status and key stats under the address */
    const field = id => text(".IDX-field-" + id + " .IDX-text");
    const addr = q("#IDX-detailsAddress");
    if (addr && field("listingPrice")) {
      const p = document.createElement("div");
      p.className = "ash-price";
      p.textContent = field("listingPrice");
      if (field("propStatus")) { const st = document.createElement("span"); st.className = "ash-status"; st.textContent = field("propStatus"); p.append(st); }
      addr.append(p);
    }
    const stats = [["bedrooms", "Beds"], ["totalBaths", "Baths"], ["sqFt", "Sq Ft"], ["acres", "Acres"], ["yearBuilt", "Year Built"]].filter(([id]) => field(id));
    if (header && stats.length) {
      const dl = document.createElement("dl");
      dl.className = "ash-stats";
      stats.forEach(([id, label]) => {
        const d = document.createElement("div");
        const dt = document.createElement("dt"); dt.textContent = label;
        const dd = document.createElement("dd"); dd.textContent = field(id);
        d.append(dt, dd); dl.append(d);
      });
      header.append(dl);
    }

    /* full description, clear links */
    const exp = q("#expanded"); if (exp) exp.checked = true;
    const desc = q(".IDX-clamp__target"); if (desc) desc.classList.remove("clamped");
    const more = q("#IDX-detailsDescriptionActionsMoreInfo"); if (more) more.textContent = "Request Information";

    /* similar homes, then the contact form at the very bottom */
    const container = q("#IDX-detailsPageContainer");
    const wrapper = q("#IDX-detailsWrapper");
    const similar = q("#IDX-detailsSimilar");
    const contact = q("#IDX-detailsContact");
    const aside = q("#IDX-detailsAside");
    if (container && wrapper) {
      if (similar) wrapper.after(similar);
      if (contact) {
        const band = document.createElement("section");
        band.className = "ash-contact-band";
        band.setAttribute("aria-label", "Ask about this home");
        band.append(contact);
        (similar || wrapper).after(band);
        const h = contact.querySelector("#IDX-listingHeader");
        if (h && h.firstChild && h.firstChild.nodeType === 3) h.firstChild.textContent = "Interested in This Home? ";
        if (h && !contact.querySelector(".ash-contact-lede")) {
          const t = document.createElement("h2"); t.className = "ash-contact-title"; t.textContent = "Interested in This Home?";
          const p = document.createElement("p"); p.className = "ash-contact-lede"; p.textContent = "Ask a question or request a private showing, and we'll be in touch.";
          h.after(t, p); h.style.display = "none";
        }
        const msg = contact.querySelector("textarea");
        if (msg && !msg.value && streetText) msg.value = "I'd like more information about " + titleCase(streetText) + ".";
      }
      if (aside && !aside.querySelector("form, .IDX-similar-listings")) aside.style.display = "none";
    }
  }

  /* Property search forms: send the filters to the live IDX Broker results */
  const IDX_RES = "https://search.ashrealestatehome.com/idx/results/listings?idxID=e279";
  const PLACES = [
    [/smith/, "ccz=city&city[]=57686"],
    [/opelika/, "ccz=city&city[]=34561"],
    [/auburn/, "ccz=city&city[]=2007"],
    [/dawson/, "a_subdivision[]=DAWSON+CORNER+VILLAS"],
    [/dickson/, "a_subdivision[]=DICKSON+PLACE"],
    [/swann/, "a_subdivision[]=SWANN%27S+BRIDGE"],
  ];
  document.querySelectorAll('form[role=search][action="/search"]').forEach(form => {
    form.addEventListener("submit", (ev) => {
      ev.preventDefault();
      const f = form.elements, val = (n) => (f[n] && f[n].value || "").trim();
      const type = val("type").toLowerCase();
      if (type === "for lease") { location.href = "/contact?interest=renting"; return; }
      const q = [type.startsWith("land") ? "pt=7" : "pt=1"];
      const loc = val("location").toLowerCase();
      const zip = loc.match(/\b(3\d{4})\b/);
      const place = PLACES.find(([re]) => re.test(loc));
      q.push(zip ? "ccz=zipcode&zipcode[]=" + zip[1] : place ? place[1] : "ccz=county&county[]=1408");
      const nums = val("price").replace(/,/g, "").match(/\d+/g) || [];
      if (/under/i.test(val("price")) && nums[0]) q.push("hp=" + nums[0]);
      else { if (nums[0]) q.push("lp=" + nums[0]); if (nums[1]) q.push("hp=" + nums[1]); }
      const beds = parseInt(val("beds"), 10), baths = parseInt(val("baths"), 10);
      if (beds) q.push("bd=" + beds);
      if (baths) q.push("tb=" + baths);
      q.push("srt=newest");
      location.href = IDX_RES + "&" + q.join("&");
    });
  });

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
    form.addEventListener("submit", (ev) => {
      ev.preventDefault();
      let firstBad = null;
      form.querySelectorAll("[required]").forEach(el => {
        const bad = el.type === "checkbox" ? !el.checked : !el.value.trim() || (el.type === "email" && !/^\S+@\S+\.\S+$/.test(el.value));
        el.setAttribute("aria-invalid", bad ? "true" : "false");
        if (bad && !firstBad) firstBad = el;
      });
      if (firstBad) { say("Please complete the highlighted fields."); firstBad.focus(); return; }

      try {
        if (typeof window.gtag === "function") window.gtag("event", "generate_lead", { form_name: form.dataset.crmForm });
        (window.dataLayer = window.dataLayer || []).push({ event: "generate_lead", form_name: form.dataset.crmForm });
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
      } catch (e) {}
    });
  });


  /* Featured listings: draggable scroll bar under the cards */
  const setupCarousel = (car, track) => {
    const bar = car.querySelector(".car-bar");
    const thumb = car.querySelector(".car-thumb");
    const count = car.querySelector("[data-car-count]");
    if (!track || !bar || !thumb) return;
    const cards = track.children.length;
    if (!track.id) track.id = "car-track-" + Math.random().toString(36).slice(2, 8);
    bar.setAttribute("aria-controls", track.id);
    bar.setAttribute("aria-valuemin", "0");
    bar.setAttribute("aria-valuemax", "100");
    const update = () => {
      const max = track.scrollWidth - track.clientWidth;
      const frac = track.clientWidth / track.scrollWidth;
      const w = Math.max(frac, 0.08) * 100;
      const pos = max > 0 ? track.scrollLeft / max : 0;
      thumb.style.width = w + "%";
      thumb.style.left = pos * (100 - w) + "%";
      bar.setAttribute("aria-valuenow", String(Math.round(pos * 100)));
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
  };
  document.querySelectorAll("[data-carousel]").forEach(car => setupCarousel(car, car.querySelector(".car-track")));

  /* IDX Showcase widgets (homepage featured, search grid): add a View Home button to each card,
     and turn the homepage row into the draggable carousel once the widget has drawn it */
  const decorateCards = box => {
    box.querySelectorAll(".IDX-showcaseContainer").forEach(c => {
      if (c.querySelector(".ash-view")) return;
      const link = c.querySelector("a.IDX-showcaseLink");
      if (!link) return;
      const addr = (c.querySelector(".IDX-showcaseAddress")?.textContent || "").trim();
      const a = document.createElement("a");
      a.className = "ash-view"; a.href = link.href; a.textContent = "View Home";
      if (addr) a.setAttribute("aria-label", "View " + addr);
      c.appendChild(a);
    });
  };
  document.querySelectorAll(".idx-cards").forEach(box => {
    const car = box.closest("[data-idx-carousel]");
    const ready = () => {
      const row = box.querySelector(".IDX-showcaseRow");
      if (!row) return false;
      decorateCards(box);
      if (!box.querySelector(".ash-grid")) {
        /* gather every card into one simple container (the widget nests them in table rows):
           a sideways track for the homepage carousel, a grid on the search page */
        const grid = document.createElement("div");
        grid.className = car ? "ash-grid ash-track" : "ash-grid";
        box.querySelectorAll(".IDX-showcaseCell").forEach(cell => grid.appendChild(cell));
        const gal = box.querySelector('[id^="IDX-showcaseGallery"]');
        if (gal) { gal.after(grid); gal.hidden = true; } else box.appendChild(grid);
        if (car && !car.dataset.on) { car.dataset.on = "1"; setupCarousel(car, grid); }
      }
      box.classList.add("loaded");
      return true;
    };
    if (ready()) return;
    const mo = new MutationObserver(() => { if (ready()) mo.disconnect(); });
    mo.observe(box, { childList: true, subtree: true });
    setTimeout(() => mo.disconnect(), 20000);
  });

  /* Search page: area chips, heading and "see every listing" follow ?area= */
  const areaChips = document.querySelector(".area-chips");
  if (areaChips) {
    let key = new URLSearchParams(location.search).get("area") || "all";
    if (key === "lee-county") key = "all";
    const chip = areaChips.querySelector('[data-area="' + key + '"]') || areaChips.querySelector('[data-area="all"]');
    chip.setAttribute("aria-current", "page");
    const AREA = {
      all: ["Homes for Sale in Lee County", "https://search.ashrealestatehome.com/idx/results/listings?idxID=e279&pt=1&ccz=county&county[]=1408&srt=newest"],
      auburn: ["Homes for Sale in Auburn", "https://search.ashrealestatehome.com/idx/results/listings?idxID=e279&pt=1&ccz=city&city[]=2007&srt=newest"],
      opelika: ["Homes for Sale in Opelika", "https://search.ashrealestatehome.com/idx/results/listings?idxID=e279&pt=1&ccz=city&city[]=34561&srt=newest"],
      "new-construction": ["New Construction Homes", "https://search.ashrealestatehome.com/idx/results/listings?idxID=e279&pt=1&a_subdivision[]=DAWSON+CORNER+VILLAS&a_subdivision[]=DICKSON+PLACE&a_subdivision[]=SWANN%27S+BRIDGE&srt=newest"],
    }[chip.dataset.area];
    const t = document.querySelector("[data-area-title]"); if (t && AREA) t.textContent = AREA[0];
    const all = document.querySelector("[data-area-all]"); if (all && AREA) all.href = AREA[1];
  }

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

  /* Search page: browse by area (deep-linkable, e.g. /search#opelika) */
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
