const CS = {
  Mumbai:       {mean:998,  sqft:18000, emoji:"🌊"},
  Delhi:        {mean:748,  sqft:13500, emoji:"🏛️"},
  Bangalore:    {mean:625,  sqft:11000, emoji:"🌿"},
  Pune:         {mean:374,  sqft:7000,  emoji:"🎓"},
  Hyderabad:    {mean:426,  sqft:7800,  emoji:"💎"},
  Chennai:      {mean:437,  sqft:8000,  emoji:"🎭"},
  Kolkata:      {mean:312,  sqft:5500,  emoji:"🌸"},
  Ahmedabad:    {mean:244,  sqft:4500,  emoji:"🏺"},
  Jaipur:       {mean:203,  sqft:3800,  emoji:"🌹"},
  Surat:        {mean:185,  sqft:3500,  emoji:"💰"},
  Lucknow:      {mean:173,  sqft:3200,  emoji:"🎪"},
  Noida:        {mean:452,  sqft:8500,  emoji:"🏗️"},
  Gurugram:     {mean:686,  sqft:12500, emoji:"🏢"},
  "Navi Mumbai":{mean:520,  sqft:9500,  emoji:"⚓"},
  Chandigarh:   {mean:339,  sqft:6200,  emoji:"🌳"},
};

let isLoggedIn   = false;
let userName     = "";
let compareList  = [];
let pendingPredict = false;
let lastPredData = null;

document.addEventListener("DOMContentLoaded", () => {
  checkAuth();
  initSliders();
  updateCityStats();
  setTimeout(() => {
    document.getElementById("mbar").style.width = "98.1%";
    document.querySelectorAll(".fi-b").forEach(b =>
      b.style.width = Math.min((parseFloat(b.dataset.pct) / 45) * 100, 100) + "%"
    );
  }, 500);
  document.getElementById("authModal").addEventListener("click", function(e) {
    if (e.target === this) closeModal();
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") closeModal();
    if (e.key === "Enter") {
      if (document.getElementById("form-login").classList.contains("active")) doLogin();
      if (document.getElementById("form-register").classList.contains("active")) doRegister();
    }
  });
});

async function checkAuth() {
  try {
    const res  = await fetch("/my-predictions");
    const data = await res.json();
    if (data.success) {
      isLoggedIn = true;
      userName   = data.user_name || "User";
      showUserChip();
      if (pendingPredict) { pendingPredict = false; doPredictNow(); }
    }
  } catch(e) {}
}

function showUserChip() {
  const chip     = document.getElementById("userChip");
  const loginBtn = document.getElementById("loginHeaderBtn");
  const logoutBtn= document.getElementById("logoutBtn");
  document.getElementById("uAvatar").textContent = userName[0].toUpperCase();
  document.getElementById("uName").textContent   = userName;
  if (chip) {
    chip.classList.add("visible");
    chip.style.cursor = "pointer";
    chip.onclick = () => {
      const btn = document.querySelector(".tab-btn[onclick*=\"profile\"]");
      if (btn) btn.click();
    };
  }
  if (loginBtn)  loginBtn.style.display  = "none";
  if (logoutBtn) logoutBtn.style.display = "block";
}

function toggleDark() {
  const h = document.documentElement;
  const dark = h.getAttribute("data-theme") === "dark";
  h.setAttribute("data-theme", dark ? "light" : "dark");
  document.querySelector(".dark-btn").textContent = dark ? "🌙 Dark" : "☀️ Light";
}

function switchTab(n, btn) {
  document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach(b  => b.classList.remove("active"));
  document.getElementById("tab-" + n).classList.add("active");
  btn.classList.add("active");
  if (n === "history") loadHistory();
  if (n === "profile") {
    if (!isLoggedIn) { openModal("login"); return; }
    loadProfile();
  }
}

function initSliders() {
  document.querySelectorAll("input[type=range]").forEach(r =>
    r.style.setProperty("--pct", ((r.value - r.min) / (r.max - r.min)) * 100 + "%")
  );
}
function sR(el, id, u) {
  document.getElementById(id).textContent = el.value + (u ? " " + u : "");
  el.style.setProperty("--pct", ((el.value - el.min) / (el.max - el.min)) * 100 + "%");
}
function sF(el) {
  const o = ["Ground","1st","2nd","3rd","4th","5th","6th","7th","8th","9th","10th"];
  const v = +el.value;
  document.getElementById("floor-val").textContent = v < o.length ? o[v] : v + "th";
  el.style.setProperty("--pct", ((v - el.min) / (el.max - el.min)) * 100 + "%");
}
function tA(el) {
  el.classList.toggle("on");
  document.getElementById(el.dataset.id).value = el.classList.contains("on") ? "1" : "0";
}
function updateCityStats() {
  const city = document.getElementById("city").value;
  const cs   = CS[city]; if (!cs) return;
  document.getElementById("cityAvgLabel").textContent = city + " Average";
  document.getElementById("cityAvgVal").textContent   = "Rs." + cs.mean.toLocaleString("en-IN") + "L";
  document.getElementById("cityAvgSqft").textContent  = "Rs." + cs.sqft.toLocaleString("en-IN");
}

function openModal(tab) {
  document.getElementById("authModal").classList.add("open");
  switchModalTab(tab || "login");
  clearModalErrors();
}
function closeModal() {
  document.getElementById("authModal").classList.remove("open");
}
function switchModalTab(tab) {
  document.querySelectorAll(".modal-tab").forEach(t => t.classList.remove("active"));
  document.querySelectorAll(".modal-form").forEach(f => f.classList.remove("active"));
  document.querySelector(`[data-tab="${tab}"]`).classList.add("active");
  document.getElementById("form-" + tab).classList.add("active");
  clearModalErrors();
}
function clearModalErrors() {
  document.querySelectorAll(".merr,.msuc").forEach(e => e.classList.remove("show"));
}
function showModalErr(msg) {
  const el = document.querySelector(".modal-form.active .merr");
  if (el) { el.textContent = msg; el.classList.add("show"); }
}
function showModalSuc(msg) {
  const el = document.querySelector(".modal-form.active .msuc");
  if (el) { el.textContent = msg; el.classList.add("show"); }
}

async function doLogin() {
  const btn   = document.getElementById("loginSubmitBtn");
  const email = document.getElementById("loginEmail").value.trim();
  const pwd   = document.getElementById("loginPwd").value;
  clearModalErrors();
  if (!email || !pwd) { showModalErr("Email aur password dono bharein"); return; }
  btn.disabled = true; btn.textContent = "Login ho raha hai...";
  try {
    const res  = await fetch("/login", {
      method: "POST", headers: {"Content-Type":"application/json"},
      body: JSON.stringify({email, password: pwd})
    });
    const data = await res.json();
    if (data.success) {
      isLoggedIn = true;
      userName   = data.user_name || email.split("@")[0];
      showModalSuc("Login successful!");
      showUserChip();
      setTimeout(() => {
        closeModal();
        if (pendingPredict) { pendingPredict = false; doPredictNow(); }
      }, 700);
    } else {
      showModalErr(data.error || "Login failed");
      btn.disabled = false; btn.textContent = "Login Karo";
    }
  } catch(e) {
    showModalErr("Server se connection nahi. App chal raha hai?");
    btn.disabled = false; btn.textContent = "Login Karo";
  }
}

async function doRegister() {
  const btn   = document.getElementById("regSubmitBtn");
  const name  = document.getElementById("regName").value.trim();
  const email = document.getElementById("regEmail").value.trim();
  const pwd   = document.getElementById("regPwd").value;
  clearModalErrors();
  if (!name || !email || !pwd) { showModalErr("Saare fields bharein"); return; }
  if (pwd.length < 6) { showModalErr("Password kam se kam 6 characters ka hona chahiye"); return; }
  btn.disabled = true; btn.textContent = "Account ban raha hai...";
  try {
    const res  = await fetch("/register", {
      method: "POST", headers: {"Content-Type":"application/json"},
      body: JSON.stringify({name, email, password: pwd})
    });
    const data = await res.json();
    if (data.success) {
      isLoggedIn = true; userName = name;
      showModalSuc("Account ban gaya! Welcome " + name + "!");
      showUserChip();
      setTimeout(() => {
        closeModal();
        if (pendingPredict) { pendingPredict = false; doPredictNow(); }
      }, 800);
    } else {
      showModalErr(data.error || "Registration failed");
      btn.disabled = false; btn.textContent = "Account Banao";
    }
  } catch(e) {
    showModalErr("Server se connection nahi. App chal raha hai?");
    btn.disabled = false; btn.textContent = "Account Banao";
  }
}

function predict() {
  if (!isLoggedIn) { pendingPredict = true; openModal("login"); return; }
  doPredictNow();
}

async function doPredictNow() {
  const btn  = document.getElementById("pBtn");
  btn.classList.add("loading");
  const area = +document.getElementById("area_sqft").value;
  const city = document.getElementById("city").value;
  const payload = {
    city,
    property_type:   document.getElementById("property_type").value,
    locality_type:   document.getElementById("locality_type").value,
    furnishing:      document.getElementById("furnishing").value,
    area_sqft:       area,
    bedrooms:        +document.getElementById("bedrooms").value,
    bathrooms:       +document.getElementById("bathrooms").value,
    age_years:       +document.getElementById("age_years").value,
    floor:           +document.getElementById("floor").value,
    total_floors:    +document.getElementById("total_floors").value,
    parking:         +document.getElementById("parking").value,
    lift:            +document.getElementById("lift").value,
    gym:             +document.getElementById("gym").value,
    security:        +document.getElementById("security").value,
    power_backup:    +document.getElementById("power_backup").value,
    vastu_compliant: +document.getElementById("vastu_compliant").value,
  };
  try {
    const res  = await fetch("/predict", {
      method: "POST", headers: {"Content-Type":"application/json"},
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (data.redirect) { window.location.href = data.redirect; return; }
    if (!data.success) throw new Error(data.error || "Prediction failed");
    lastPredData = {...payload, ...data, user_name: userName};
    animC("priceVal", data.price_lakhs);
    document.getElementById("croreVal").textContent  = "approx Rs." + data.price_crore.toFixed(3) + " Crore";
    document.getElementById("lowVal").textContent    = fL(data.low);
    document.getElementById("highVal").textContent   = fL(data.high);
    document.getElementById("bandEl").style.display  = "grid";
    document.getElementById("sqftVal").textContent   = fI(Math.round((data.price_lakhs * 100000) / area));
    document.getElementById("sqftRow").style.display = "flex";
    document.getElementById("priceCard").classList.add("show");
    document.getElementById("pdfBtn").style.display  = "flex";
    showToast("Price predicted and saved! 📧 Email bheja gaya.");
  } catch(e) {
    showToast("Error: " + e.message);
  } finally {
    btn.classList.remove("loading");
  }
}

function animC(id, target) {
  const el = document.getElementById(id), dur = 900; let t0 = null;
  requestAnimationFrame(function step(ts) {
    if (!t0) t0 = ts;
    const p = Math.min((ts - t0) / dur, 1);
    el.textContent = fL(((1 - Math.pow(1 - p, 3)) * target).toFixed(1));
    if (p < 1) requestAnimationFrame(step);
  });
}

async function loadHistory() {
  const el = document.getElementById("histList");
  if (!isLoggedIn) {
    el.innerHTML = '<div class="empty">Pehle login karo phir apni predictions dekho!</div>';
    return;
  }
  el.innerHTML = '<div class="empty">Loading...</div>';
  try {
    const res  = await fetch("/my-predictions");
    const data = await res.json();
    if (!data.success || !data.predictions.length) {
      el.innerHTML = '<div class="empty">Abhi tak koi prediction nahi ki. Predict tab mein jaao!</div>';
      return;
    }
    el.innerHTML = data.predictions.map(p => `
      <div class="hcard">
        <div>
          <div class="hcity">${CS[p.city]?.emoji || "🏙️"} ${p.city} — ${p.property_type}</div>
          <div class="hdet">${p.area_sqft} sqft · ${p.bedrooms}BHK · ${p.locality_type} · ${p.furnishing}</div>
          <div class="htime">${p.date} · #${p.prediction_id}</div>
        </div>
        <div style="text-align:right">
          <div class="hpr">Rs.${fL(p.predicted_price)}L</div>
          <div class="htime">Rs.${p.price_crore} Cr</div>
        </div>
      </div>`).join("");
  } catch(e) {
    el.innerHTML = '<div class="empty">Load nahi ho pa raha.</div>';
  }
}

function addCmp() {
  const pv = document.getElementById("priceVal").textContent;
  if (pv === "-") { showToast("Pehle ek prediction karo!"); return; }
  if (compareList.length >= 3) { showToast("Max 3 properties compare kar sakte ho!"); return; }
  compareList.push({
    city:     document.getElementById("city").value,
    type:     document.getElementById("property_type").value,
    area:     document.getElementById("area_sqft").value,
    beds:     document.getElementById("bedrooms").value,
    locality: document.getElementById("locality_type").value,
    furnish:  document.getElementById("furnishing").value,
    price:    pv,
    time:     new Date().toLocaleTimeString(),
  });
  renderCmp(); showToast("Compare list mein add hua!");
}
function renderCmp() {
  const g = document.getElementById("cmpGrid"), e = document.getElementById("cmp-empty");
  if (!compareList.length) { g.style.display = "none"; e.style.display = "block"; return; }
  e.style.display = "none"; g.style.display = "grid";
  const prices = compareList.map(c => parseFloat(c.price.replace(/,/g, "")));
  const minP   = Math.min(...prices);
  g.innerHTML   = compareList.map((c, i) => {
    const best = parseFloat(c.price.replace(/,/g, "")) === minP;
    return `<div class="cmp-card ${best ? "best" : ""}">
      ${best ? '<div class="best-badge">Best Value</div>' : ""}
      <div class="cmp-l">${CS[c.city]?.emoji || "🏙️"} ${c.city} · ${c.locality}</div>
      <div class="cmp-n">Rs.${c.price}L</div>
      <div class="cmp-d">${c.type}<br>${c.area} sqft · ${c.beds}BHK<br>${c.furnish}</div>
      <button class="cmp-btn" onclick="compareList.splice(${i},1);renderCmp()">Remove</button>
    </div>`;
  }).join("");
}

// ── PDF REPORT ────────────────────────────────────────────────────────────────
function downloadPDF() {
  if (!lastPredData) { showToast("Pehle prediction karo!"); return; }
  const d  = lastPredData;
  const dt = new Date().toLocaleString("en-IN");
  const html = `<!DOCTYPE html><html><head><meta charset="UTF-8"/>
  <title>GharMol - Price Report</title>
  <style>
    body{font-family:Arial,sans-serif;margin:0;padding:0;color:#1A1208;background:#fff}
    .header{background:linear-gradient(135deg,#0F1B3D,#1a2d5a);color:#fff;padding:2rem;text-align:center}
    .logo{font-size:2rem;font-weight:900;margin-bottom:.3rem}
    .logo span{color:#FF6B1A}
    .sub{font-size:.9rem;opacity:.7}
    .price-box{background:linear-gradient(135deg,#FF6B1A,#e55000);color:#fff;margin:1.5rem;border-radius:14px;padding:1.5rem;text-align:center}
    .price-lbl{font-size:.8rem;text-transform:uppercase;letter-spacing:.1em;opacity:.8;margin-bottom:.4rem}
    .price-main{font-size:3rem;font-weight:900;line-height:1}
    .price-sub{font-size:.9rem;opacity:.7;margin-top:.3rem}
    .section{margin:1.5rem;background:#f9f7f2;border-radius:12px;padding:1.2rem}
    .section h3{font-size:1rem;color:#0F1B3D;margin-bottom:.8rem;padding-bottom:.4rem;border-bottom:2px solid #FF6B1A}
    table{width:100%;border-collapse:collapse}
    td{padding:.5rem .7rem;font-size:.88rem;border-bottom:1px solid #e8d8b8}
    td:first-child{font-weight:600;color:#7A6A4F;width:45%}
    td:last-child{color:#1A1208}
    .range-row{display:flex;justify-content:space-between;background:#D4F0E4;border-radius:8px;padding:.7rem 1rem;margin-top:.5rem}
    .range-item{text-align:center}
    .range-val{font-size:1.1rem;font-weight:700;color:#1A6B3C}
    .range-lbl{font-size:.7rem;color:#1A6B3C;opacity:.7;text-transform:uppercase}
    .footer{text-align:center;padding:1.5rem;color:#7A6A4F;font-size:.8rem;border-top:1px solid #e8d8b8;margin-top:1rem}
    .badge{display:inline-block;background:#FF6B1A;color:#fff;padding:.2rem .7rem;border-radius:99px;font-size:.72rem;margin:.2rem}
    @media print{body{margin:0}}
  </style></head><body>
  <div class="header">
    <div class="logo">Ghar<span>Mol</span></div>
    <div class="sub">Indian House Price Prediction Report</div>
    <div style="font-size:.78rem;opacity:.5;margin-top:.3rem">${dt}</div>
  </div>
  <div class="price-box">
    <div class="price-lbl">Estimated Market Price</div>
    <div class="price-main">Rs.${fL(d.price_lakhs)} Lakhs</div>
    <div class="price-sub">approx Rs.${d.price_crore} Crore</div>
  </div>
  <div style="margin:0 1.5rem">
    <div class="range-row">
      <div class="range-item"><div class="range-val">Rs.${fL(d.low)}L</div><div class="range-lbl">Low Range</div></div>
      <div style="color:#1A6B3C;font-size:1.2rem;align-self:center">⟷</div>
      <div class="range-item"><div class="range-val">Rs.${fL(d.high)}L</div><div class="range-lbl">High Range</div></div>
    </div>
  </div>
  <div class="section">
    <h3>🏠 Property Details</h3>
    <table>
      <tr><td>City</td><td>${CS[d.city]?.emoji || "🏙️"} ${d.city}</td></tr>
      <tr><td>Property Type</td><td>${d.property_type}</td></tr>
      <tr><td>Locality</td><td>${d.locality_type}</td></tr>
      <tr><td>Furnishing</td><td>${d.furnishing}</td></tr>
      <tr><td>Area</td><td>${d.area_sqft} sq ft</td></tr>
      <tr><td>Bedrooms</td><td>${d.bedrooms} BHK</td></tr>
      <tr><td>Bathrooms</td><td>${d.bathrooms}</td></tr>
      <tr><td>Floor</td><td>${d.floor} / ${d.total_floors}</td></tr>
      <tr><td>Property Age</td><td>${d.age_years} years</td></tr>
      <tr><td>Parking</td><td>${d.parking} spots</td></tr>
    </table>
  </div>
  <div class="section">
    <h3>✨ Amenities</h3>
    <div>
      ${d.lift=="1"?'<span class="badge">🛗 Lift</span>':''}
      ${d.gym=="1"?'<span class="badge">💪 Gym</span>':''}
      ${d.security=="1"?'<span class="badge">🔐 Security</span>':''}
      ${d.power_backup=="1"?'<span class="badge">⚡ Power Backup</span>':''}
      ${d.vastu_compliant=="1"?'<span class="badge">🪔 Vastu</span>':''}
    </div>
  </div>
  <div class="section">
    <h3>🤖 Model Information</h3>
    <table>
      <tr><td>Algorithm Used</td><td>Gradient Boosting Regressor</td></tr>
      <tr><td>Model Accuracy</td><td>98.14% (R² = 0.9814)</td></tr>
      <tr><td>Training Data</td><td>8,000 Indian properties</td></tr>
      <tr><td>Predicted By</td><td>${d.user_name || "GharMol User"}</td></tr>
      <tr><td>Report Generated</td><td>${dt}</td></tr>
    </table>
  </div>
  <div class="footer">
    <strong>GharMol</strong> — India ka AI-powered House Price Predictor<br>
    Yeh estimate machine learning model pe based hai. Actual prices vary ho sakti hain.
  </div>
  <script>window.onload=()=>{window.print()}</script>
  </body></html>`;
  const w = window.open("", "_blank");
  w.document.write(html);
  w.document.close();
}

// ── PROFILE ───────────────────────────────────────────────────────────────────
async function loadProfile() {
  try {
    const res  = await fetch("/profile");
    const data = await res.json();
    if (!data.success) { showToast("Profile load nahi hua. Login karo!"); return; }
    document.getElementById("profileAvatar").textContent   = data.name[0].toUpperCase();
    document.getElementById("profileName").textContent     = data.name;
    document.getElementById("profileEmail").textContent    = data.email;
    document.getElementById("profileJoined").textContent   = "Joined: " + data.joined;
    document.getElementById("profilePredCount").textContent= data.pred_count;
    document.getElementById("newName").value = data.name;
  } catch(e) { showToast("Profile load error!"); }
}
async function doUpdateName() {
  const name = document.getElementById("newName").value.trim();
  const msg  = document.getElementById("nameMsg");
  if (!name) { showMsg(msg, "Naam daalo!", "red"); return; }
  const res  = await fetch("/profile/update-name", {
    method: "POST", headers: {"Content-Type":"application/json"},
    body: JSON.stringify({name})
  });
  const data = await res.json();
  if (data.success) {
    showMsg(msg, "✅ " + data.message, "green");
    document.getElementById("profileName").textContent   = name;
    document.getElementById("profileAvatar").textContent = name[0].toUpperCase();
    document.getElementById("uName").textContent         = name;
    userName = name;
  } else { showMsg(msg, "❌ " + data.error, "red"); }
}
async function doUpdatePassword() {
  const oldPwd = document.getElementById("oldPwd").value;
  const newPwd = document.getElementById("newPwd").value;
  const newPwd2= document.getElementById("newPwd2").value;
  const msg    = document.getElementById("pwdMsg");
  if (!oldPwd || !newPwd || !newPwd2) { showMsg(msg, "Saare fields bharein!", "red"); return; }
  if (newPwd !== newPwd2) { showMsg(msg, "Naye passwords match nahi kar rahe!", "red"); return; }
  if (newPwd.length < 6) { showMsg(msg, "Password kam se kam 6 characters ka hona chahiye!", "red"); return; }
  const res  = await fetch("/profile/update-password", {
    method: "POST", headers: {"Content-Type":"application/json"},
    body: JSON.stringify({old_password: oldPwd, new_password: newPwd})
  });
  const data = await res.json();
  if (data.success) {
    showMsg(msg, "✅ " + data.message, "green");
    ["oldPwd","newPwd","newPwd2"].forEach(id => document.getElementById(id).value = "");
  } else { showMsg(msg, "❌ " + data.error, "red"); }
}
async function doDeleteAccount() {
  const msg = document.getElementById("delMsg");
  if (!confirm("Pakka? Aapka account aur saari predictions delete ho jayengi!")) return;
  const res  = await fetch("/profile/delete", {method: "DELETE"});
  const data = await res.json();
  if (data.success) {
    showMsg(msg, "✅ Account delete ho gaya. Redirect ho raha hai...", "green");
    setTimeout(() => window.location.href = "/", 2000);
  } else { showMsg(msg, "❌ " + data.error, "red"); }
}
function showMsg(el, msg, color) {
  el.textContent   = msg;
  el.style.color   = color === "green" ? "#1A6B3C" : "#c0392b";
  el.style.display = "block";
  setTimeout(() => el.style.display = "none", 4000);
}

function fL(n) { return Number(n).toLocaleString("en-IN", {maximumFractionDigits:1}); }
function fI(n) { return "Rs." + Number(Math.round(n)).toLocaleString("en-IN"); }
function showToast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg; t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 3200);
}