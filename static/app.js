const $ = (s) => document.querySelector(s);
let chart;
let subscriptions = [];

async function api(url, options={}) {
  const response = await fetch(url, {headers:{"Content-Type":"application/json"}, ...options});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}
function money(n){return new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR"}).format(Number(n)||0)}
function safe(text){return String(text ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
function render(){
  const active=subscriptions.filter(s=>s.status==="Active");
  const total=active.reduce((sum,s)=>sum+Number(s.amount),0);
  const today=new Date(); today.setHours(0,0,0,0);
  const upcoming=active.filter(s=>{const d=new Date(s.next_payment+"T00:00:00");return (d-today)/86400000>=0&&(d-today)/86400000<=7;});
  $("#activeCount").textContent=active.length;
  $("#totalAmount").textContent=money(total);
  $("#upcomingCount").textContent=upcoming.length;
  $("#recordCount").textContent=`${subscriptions.length} records`;
  const list=$("#subscriptionList");
  if(!subscriptions.length){list.innerHTML='<div class="empty-state">No subscriptions yet. Add your first service to get started.</div>';}
  else list.innerHTML=subscriptions.map(s=>`<div class="sub-row"><div class="sub-main"><div class="sub-icon">${safe((s.name||"?").slice(0,1).toUpperCase())}</div><div><div class="sub-name">${safe(s.name)}</div><div class="sub-meta">${safe(s.category)} · ${safe(s.billing_cycle)} · Due ${safe(s.next_payment)}</div></div></div><div class="sub-price">${money(s.amount)}<small>${safe(s.status)}</small></div><button class="delete-btn" title="Delete subscription" data-delete="${s.id}">×</button></div>`).join("");
  const groups={};active.forEach(s=>groups[s.category]=(groups[s.category]||0)+Number(s.amount));
  const labels=Object.keys(groups), values=Object.values(groups);
  if(chart) chart.destroy();
  chart=new Chart($("#categoryChart"),{type:"doughnut",data:{labels,datasets:[{data:values,backgroundColor:["#6de0d8","#a995ff","#f5bd79","#7da8ff","#ef8eae","#85d6a8"],borderColor:"#142137",borderWidth:4,hoverOffset:7}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{position:"bottom",labels:{color:"#aab8ce",boxWidth:9,padding:15,font:{size:10}}}}}});
}
async function refresh(){subscriptions=await api("/api/subscriptions");render();}
function openModal(){$("#modalBackdrop").classList.add("show");$("#formError").textContent="";}
function closeModal(){$("#modalBackdrop").classList.remove("show");}
$("#openAdd").addEventListener("click",openModal);$("#closeModal").addEventListener("click",closeModal);
$("#modalBackdrop").addEventListener("click",e=>{if(e.target.id==="modalBackdrop")closeModal();});
$("#subscriptionForm").addEventListener("submit",async e=>{
  e.preventDefault();const form=new FormData(e.currentTarget);const data=Object.fromEntries(form.entries());
  try{await api("/api/subscriptions",{method:"POST",body:JSON.stringify(data)});e.currentTarget.reset();closeModal();await refresh();}
  catch(err){$("#formError").textContent=err.message;}
});
$("#subscriptionList").addEventListener("click",async e=>{
  const btn=e.target.closest("[data-delete]");if(!btn)return;
  if(!confirm("Delete this subscription?"))return;
  try{await api(`/api/subscriptions/${btn.dataset.delete}`,{method:"DELETE"});await refresh();}catch(err){alert(err.message);}
});
document.querySelectorAll("[data-agent]").forEach(btn=>btn.addEventListener("click",async()=>{
  $("#agentOutput").textContent="Agent is working...";
  try{const data=await api(`/api/agent/${btn.dataset.agent}`,{method:"POST",body:"{}"});$("#agentOutput").textContent=data.result;}
  catch(err){$("#agentOutput").textContent=err.message;}
}));
function addMessage(text,who){const el=document.createElement("div");el.className=`message ${who}`;el.textContent=text;$("#chatMessages").appendChild(el);$("#chatMessages").scrollTop=$("#chatMessages").scrollHeight;}
$("#chatForm").addEventListener("submit",async e=>{
  e.preventDefault();const input=$("#chatInput"),question=input.value.trim();if(!question)return;
  addMessage(question,"user");input.value="";const wait=document.createElement("div");wait.className="message bot";wait.textContent="Thinking...";$("#chatMessages").appendChild(wait);
  try{const data=await api("/api/assistant",{method:"POST",body:JSON.stringify({question})});wait.textContent=data.answer;if(data.notice)wait.textContent+="\n\n"+data.notice;}
  catch(err){wait.textContent=err.message;}
});
refresh().catch(err=>{$("#subscriptionList").textContent=err.message;});
