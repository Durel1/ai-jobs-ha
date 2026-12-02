const params = () => new URLSearchParams(Object.entries({country:country.value,category:category.value,role:role.value}).filter(([,v])=>v));
const money = v => v == null ? '—' : new Intl.NumberFormat('fr-FR',{style:'currency',currency:'USD',maximumFractionDigits:0}).format(v);
const number = v => v == null ? '—' : new Intl.NumberFormat('fr-FR').format(v);
const escapeHtml = s => String(s ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let page=1;
function renderBars(el, data, formatter){
  const max=Math.max(1,...data.map(x=>x.value ?? x.count));
  el.innerHTML=data.map(x=>{const value=x.value ?? x.count;return `<div class="bar-row"><span class="bar-name" title="${escapeHtml(x.name)}">${escapeHtml(x.name)}</span><div class="bar-track"><div class="bar-fill" style="width:${Math.max(2,value/max*100)}%"></div></div><span class="bar-value">${formatter(value)}</span></div>`}).join('') || '<span class="chart-note">Aucune donnée pour ces filtres.</span>';
}
async function refresh(){
  const q=params();q.set('page',page);q.set('per_page',8);
  const [sr,jr]=await Promise.all([fetch(`/api/stats?${params()}`),fetch(`/api/jobs?${q}`)]);
  const s=await sr.json(),j=await jr.json();
  jobs.textContent=number(s.jobs);document.querySelector('#avg-salary').textContent=money(s.avg_salary);document.querySelector('#median-salary').textContent=money(s.median_salary);demand.textContent=s.avg_demand==null?'—':`${s.avg_demand}/100`;remote.textContent=s.remote_pct==null?'—':`${s.remote_pct}%`;
  renderBars(document.querySelector('#role-chart'),s.salary_by_role,x=>money(x));
  renderBars(document.querySelector('#country-chart'),s.countries,x=>number(x));
  const maxSkill=Math.max(1,...s.skills.map(x=>x.count));
  document.querySelector('#skills').innerHTML=s.skills.map(x=>`<div class="skill"><span class="skill-name">${escapeHtml(x.name)}</span><div class="skill-track"><div class="skill-fill" style="width:${x.count/maxSkill*100}%"></div></div><span class="skill-count">${x.count}</span></div>`).join('') || '<span class="chart-note">Aucune compétence à afficher.</span>';
  document.querySelector('#result-count').textContent=`${number(j.total)} résultats`;
  document.querySelector('#jobs-table').innerHTML=j.jobs.map(x=>`<tr><td>${escapeHtml(x.job_title)}</td><td>${escapeHtml(x.country)}</td><td>${money(x.annual_salary_usd)}</td><td>${number(x.demand_score)}</td><td><span class="tag">${x.is_llm_role?'LLM':'IA'}</span></td></tr>`).join('') || '<tr><td colspan="5">Aucun résultat.</td></tr>';
  document.querySelector('#page-label').textContent=`Page ${page}`;
  document.querySelector('#prev').disabled=page<=1;document.querySelector('#next').disabled=page*8>=j.total;
  document.querySelector('#served-by').textContent=`Réponse servie par ${s.pod} · nœud ${s.node}`;
}
for(const id of ['country','category','role'])document.getElementById(id).addEventListener('change',()=>{page=1;refresh()});
document.querySelector('#reset').addEventListener('click',()=>{country.value='';category.value='';role.value='';page=1;refresh()});
document.querySelector('#prev').addEventListener('click',()=>{if(page>1){page--;refresh()}});
document.querySelector('#next').addEventListener('click',()=>{page++;refresh()});
refresh().catch(error=>{document.querySelector('#served-by').textContent=`Erreur de chargement : ${error.message}`});
