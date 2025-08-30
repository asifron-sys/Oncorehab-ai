async function predict(payload){
  const res = await fetch('/predict', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
  if(!res.ok) throw new Error('API error');
  return await res.json();
}
function toBool(v){ return String(v)==='true'; }
function readForm(form){
  const fd=new FormData(form);
  return { age:Number(fd.get('age')), sex:fd.get('sex'), rt_dose_gy:Number(fd.get('rt_dose_gy')),
    days_since_rt:Number(fd.get('days_since_rt')), arch:fd.get('arch'), bone_type:fd.get('bone_type'),
    grafting:toBool(fd.get('grafting')), thread_design:fd.get('thread_design'), primary_site:fd.get('primary_site'),
    diabetes:toBool(fd.get('diabetes')), smoker:toBool(fd.get('smoker')) };
}
let chart;
function renderChart(months, survival){
  const ctx=document.getElementById('curve').getContext('2d');
  if(chart) chart.destroy();
  chart=new Chart(ctx,{type:'line',data:{labels:months,datasets:[{label:'Survival',data:survival.map(x=>(x*100).toFixed(1)),tension:0.25}]},
    options:{responsive:true,scales:{y:{beginAtZero:true,max:100,title:{display:true,text:'Probability (%)'}},
    x:{title:{display:true,text:'Months'}}},plugins:{legend:{display:false}}}});
}
function setMetric(id,p){ document.getElementById(id).textContent = `${(p*100).toFixed(1)}%`; }
function renderRiskTable(w){
  const tbody=document.querySelector('#risk-table tbody'); tbody.innerHTML='';
  Object.entries(w).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1])).forEach(([k,v])=>{
    const tr=document.createElement('tr'); const name=k.replaceAll('_',' ');
    tr.innerHTML=`<td>${name}</td><td>${v.toFixed(3)}</td>`; tbody.appendChild(tr);
  });
}
function renderRecs(recs){ const ul=document.getElementById('recs'); ul.innerHTML=''; recs.forEach(r=>{const li=document.createElement('li'); li.textContent=r; ul.appendChild(li);}); }
document.addEventListener('DOMContentLoaded',()=>{
  const form=document.getElementById('predict-form');
  form.addEventListener('submit', async (e)=>{
    e.preventDefault();
    const payload=readForm(form);
    try{
      const out=await predict(payload);
      setMetric('m12', out.p_12m); setMetric('m36', out.p_36m); setMetric('m60', out.p_60m);
      renderChart(out.curve_months, out.curve_survival); renderRiskTable(out.risk_factors); renderRecs(out.recommendations);
    }catch(err){ alert('Prediction failed'); console.error(err); }
  });
  const csvForm=document.getElementById('csv-form');
  csvForm.addEventListener('submit', async (e)=>{
    e.preventDefault();
    const fileInput=document.getElementById('csv-file');
    if(!fileInput.files.length) return alert('Choose a CSV file');
    const fd=new FormData(); fd.append('file', fileInput.files[0]);
    const res=await fetch('/batch_predict', { method:'POST', body:fd });
    const out=await res.json();
    const div=document.getElementById('csv-results');
    let html='<table><tr><th>#</th><th>Age</th><th>Sex</th><th>P12</th><th>P36</th><th>P60</th><th>Recs</th></tr>';
    out.results.forEach((r,i)=>{ html+=`<tr><td>${i+1}</td><td>${r.age}</td><td>${r.sex}</td><td>${r.p_12m}</td><td>${r.p_36m}</td><td>${r.p_60m}</td><td>${r.recommendations}</td></tr>`; });
    html+='</table>'; div.innerHTML=html;
  });
});