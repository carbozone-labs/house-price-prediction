let allUsers=[], allPreds=[], currentPage=1;
let cityMiniInst=null, cityInst=null, typeInst=null, priceInst=null, algoInst=null;

window.onload = () => { loadDashboard(); loadUsers(); loadPredictions(1); };

function toggleDark(){
  const h=document.documentElement, dark=h.getAttribute("data-theme")==="dark";
  h.setAttribute("data-theme", dark?"light":"dark");
  document.querySelector(".dark-btn").textContent = dark?"🌙 Dark":"☀️ Light";
}

const pageTitles={
  dashboard:"📊 Dashboard Overview",
  users:"👥 All Users",
  predictions:"🔮 All Predictions",
  charts:"📈 Analytics & Charts"
};
function showPage(name, el){
  document.querySelectorAll(".page-content").forEach(p=>p.classList.remove("active"));
  document.querySelectorAll(".sb-item").forEach(b=>b.classList.remove("active"));
  document.getElementById("page-"+name).classList.add("active");
  el.classList.add("active");
  document.getElementById("topbarTitle").textContent = pageTitles[name];
  if(name==="charts") setTimeout(drawCharts, 100);
}

async function loadDashboard(){
  const res = await fetch("/api/stats");
  const d   = await res.json();
  document.getElementById("statGrid").innerHTML = `
    <div class="stat-card orange"><div class="stat-icon">👥</div><div class="stat-num">${d.total_users}</div><div class="stat-label">Total Users</div></div>
    <div class="stat-card green"><div class="stat-icon">🔮</div><div class="stat-num">${d.total_predictions}</div><div class="stat-label">Total Predictions</div></div>
    <div class="stat-card gold"><div class="stat-icon">💰</div><div class="stat-num">Rs.${d.avg_price.toFixed(0)}L</div><div class="stat-label">Avg Price</div><div class="stat-sub">Max: Rs.${d.max_price.toFixed(0)}L</div></div>
    <div class="stat-card navy"><div class="stat-icon">🏠</div><div class="stat-num">${d.total_houses}</div><div class="stat-label">Houses Analyzed</div><div class="stat-sub">Min: Rs.${d.min_price.toFixed(0)}L</div></div>
  `;
  if(!d.recent.length){
    document.getElementById("recentList").innerHTML='<div class="empty">Abhi tak koi prediction nahi</div>';
  } else {
    document.getElementById("recentList").innerHTML = d.recent.map(r=>`
      <div class="recent-item">
        <div class="ri-left">
          <div class="ri-avatar">${r.user[0].toUpperCase()}</div>
          <div><div class="ri-name">${r.user}</div><div class="ri-detail">${r.city} · ${r.type} · #${r.id}</div></div>
        </div>
        <div><div class="ri-price">Rs.${r.price.toFixed(0)}L</div><div class="ri-date">${r.date}</div></div>
      </div>`).join("");
  }
  if(cityMiniInst) cityMiniInst.destroy();
  if(d.city_counts.length){
    cityMiniInst = new Chart(document.getElementById("cityMiniChart").getContext("2d"),{
      type:"bar",
      data:{labels:d.city_counts.slice(0,8).map(x=>x.city),datasets:[{data:d.city_counts.slice(0,8).map(x=>x.count),backgroundColor:"#FF6B1A",borderRadius:6}]},
      options:{plugins:{legend:{display:false}},scales:{y:{ticks:{stepSize:1},grid:{color:"rgba(128,128,128,.08)"}},x:{grid:{display:false}}}}
    });
  }
  window._adminStats = d;
}

async function loadUsers(){
  const res = await fetch("/api/users");
  const d   = await res.json();
  allUsers  = d.users;
  renderUsers(allUsers);
}
function renderUsers(users){
  const tbody = document.getElementById("usersTbody");
  if(!users.length){tbody.innerHTML='<tr><td colspan="6"><div class="empty">Koi user nahi mila</div></td></tr>';return;}
  tbody.innerHTML = users.map(u=>`
    <tr>
      <td style="color:var(--muted)">#${u.user_id}</td>
      <td><strong>${u.name}</strong></td>
      <td style="color:var(--muted);font-size:.82rem">${u.email}</td>
      <td><span class="badge type">🔮 ${u.pred_count}</span></td>
      <td style="color:var(--muted);font-size:.82rem">${u.joined}</td>
      <td><button class="del-btn" onclick="deleteUser(${u.user_id},'${u.name}')">🗑 Delete</button></td>
    </tr>`).join("");
}
function filterUsers(){
  const q = document.getElementById("userSearch").value.toLowerCase();
  renderUsers(allUsers.filter(u=>u.name.toLowerCase().includes(q)||u.email.toLowerCase().includes(q)));
}
async function deleteUser(uid, name){
  if(!confirm(`"${name}" ko delete karna chahte ho? Unki saari predictions bhi delete ho jaayengi.`)) return;
  const res = await fetch(`/api/delete-user/${uid}`,{method:"DELETE"});
  const d   = await res.json();
  if(d.success){showToast("User deleted!");loadUsers();loadDashboard();}
  else showToast("Error: "+d.error);
}

async function loadPredictions(page=1){
  currentPage = page;
  const res = await fetch(`/api/predictions?page=${page}`);
  const d   = await res.json();
  allPreds  = d.predictions;
  renderPreds(allPreds);
  renderPagination(d.pages, page, d.total);
}
function renderPreds(preds){
  const tbody = document.getElementById("predsTbody");
  if(!preds.length){tbody.innerHTML='<tr><td colspan="9"><div class="empty">Koi prediction nahi mili</div></td></tr>';return;}
  tbody.innerHTML = preds.map(p=>`
    <tr>
      <td style="color:var(--muted)">#${p.prediction_id}</td>
      <td><strong>${p.user}</strong><br><span style="font-size:.72rem;color:var(--muted)">${p.email}</span></td>
      <td><span class="badge city">${p.city}</span></td>
      <td><span class="badge type">${p.type}</span></td>
      <td>${p.area} sqft</td>
      <td>${p.beds} BHK</td>
      <td class="price-cell">Rs.${p.price.toFixed(1)}L</td>
      <td style="color:var(--muted);font-size:.82rem">Rs.${p.crore}Cr</td>
      <td style="color:var(--muted);font-size:.78rem">${p.date}</td>
    </tr>`).join("");
}
function filterPreds(){
  const q = document.getElementById("predSearch").value.toLowerCase();
  renderPreds(allPreds.filter(p=>p.city.toLowerCase().includes(q)||p.user.toLowerCase().includes(q)||p.type.toLowerCase().includes(q)||p.email.toLowerCase().includes(q)));
}
function renderPagination(pages, current, total){
  const el = document.getElementById("predPagination");
  if(pages<=1){el.innerHTML="";return;}
  let html = `<span style="font-size:.8rem;color:var(--muted);align-self:center">Total: ${total}</span>`;
  for(let i=1;i<=pages;i++) html+=`<button class="pg-btn ${i===current?"active":""}" onclick="loadPredictions(${i})">${i}</button>`;
  el.innerHTML = html;
}

async function drawCharts(){
  if(!window._adminStats) await loadDashboard();
  const d = window._adminStats;

  // Algo comparison chart
  if(algoInst) algoInst.destroy();
  algoInst = new Chart(document.getElementById("algoChart").getContext("2d"),{
    type:"bar",
    data:{
      labels:["Linear Regression","Decision Tree","Random Forest","Gradient Boosting"],
      datasets:[{label:"R2 Score %",data:[85.40,93.12,97.21,98.14],backgroundColor:["#888","#FF6B1A","#D4AF37","#1A6B3C"],borderRadius:8}]
    },
    options:{plugins:{legend:{display:false}},scales:{y:{min:80,max:100,ticks:{callback:v=>v+"%"},grid:{color:"rgba(128,128,128,.08)"}},x:{grid:{display:false}}}}
  });

  if(cityInst) cityInst.destroy();
  if(d.city_counts.length){
    cityInst = new Chart(document.getElementById("cityChart").getContext("2d"),{
      type:"bar",
      data:{labels:d.city_counts.map(x=>x.city),datasets:[{label:"Predictions",data:d.city_counts.map(x=>x.count),backgroundColor:d.city_counts.map((_,i)=>i<3?"#FF6B1A":i<6?"#D4AF37":"#1A6B3C"),borderRadius:7}]},
      options:{plugins:{legend:{display:false}},scales:{y:{ticks:{stepSize:1},grid:{color:"rgba(128,128,128,.08)"}},x:{grid:{display:false},ticks:{maxRotation:40}}}}
    });
  }
  if(typeInst) typeInst.destroy();
  if(d.type_counts.length){
    typeInst = new Chart(document.getElementById("typeChart").getContext("2d"),{
      type:"doughnut",
      data:{labels:d.type_counts.map(x=>x.type),datasets:[{data:d.type_counts.map(x=>x.count),backgroundColor:["#FF6B1A","#D4AF37","#1A6B3C","#0F1B3D","#9FE1CB"],borderWidth:0}]},
      options:{plugins:{legend:{position:"bottom",labels:{font:{size:11}}}},cutout:"60%"}
    });
  }
  const prices = allPreds.map(p=>p.price);
  if(priceInst) priceInst.destroy();
  if(prices.length){
    const bins=["0-100","100-200","200-400","400-600","600-800","800-1000","1000+"];
    const counts=[0,0,0,0,0,0,0];
    prices.forEach(p=>{
      if(p<100)counts[0]++;else if(p<200)counts[1]++;else if(p<400)counts[2]++;
      else if(p<600)counts[3]++;else if(p<800)counts[4]++;else if(p<1000)counts[5]++;else counts[6]++;
    });
    priceInst = new Chart(document.getElementById("priceChart").getContext("2d"),{
      type:"bar",
      data:{labels:bins,datasets:[{label:"Predictions",data:counts,backgroundColor:"#1A6B3C",borderRadius:6}]},
      options:{plugins:{legend:{display:false}},scales:{y:{ticks:{stepSize:1},grid:{color:"rgba(128,128,128,.08)"}},x:{grid:{display:false}}}}
    });
  }
}

function showToast(msg){
  const t=document.getElementById("toast");t.textContent=msg;t.classList.add("show");
  setTimeout(()=>t.classList.remove("show"),3000);
}