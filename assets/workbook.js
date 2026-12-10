/* Weekly Workbook behaviour (To-Do 4.3).
   - Answers stay in this browser (saved as you type) until you choose to submit.
   - Summary, save as PDF, copy.
   - Optional submission with two separate consents (Constitution Part IV, Article 37.3). */
(function(){
  var root=document.querySelector('[data-workbook]');
  if(!root)return;
  var ID=root.dataset.workbook, KEY='ma-wb-'+ID;
  /* Submissions go to the Google Form "MA · Workbook submissions" (responses in its Sheet; Google emails Jai).
     Never edit that form: the entry numbers below are fixed. */
  var URL_='https://docs.google.com/forms/d/e/1FAIpQLSc4nk5wp9ZrLAfhjXFEyNPdYtcxjgBUhhrmIh7LVcQp3tFeiQ/formResponse';
  var GF={workbook:1058232191,reply:1152493456,name:1020922651,email:1740864834,consent_read:908989576,consent_anonymised:2039097688,answers:1754862707,sent_at:899454382};
  var fields=[].slice.call(root.querySelectorAll('[data-q]'));
  var store={get:function(){try{return JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){return {}}},
             set:function(v){try{localStorage.setItem(KEY,JSON.stringify(v))}catch(e){}},
             clear:function(){try{localStorage.removeItem(KEY)}catch(e){}}};
  var saved=document.getElementById('wb-saved');

  function value(el){
    if(el.dataset.type==='choice'){var c=el.querySelector('input:checked');return c?c.value:''}
    return el.value.trim();
  }
  function collect(){var o={};fields.forEach(function(el){o[el.dataset.q]=value(el)});return o}
  function restore(){
    var o=store.get();
    fields.forEach(function(el){var v=o[el.dataset.q];if(!v)return;
      if(el.dataset.type==='choice'){var i=el.querySelector('input[value="'+CSS.escape(v)+'"]');if(i)i.checked=true}
      else el.value=v});
  }
  var t;
  function onChange(){clearTimeout(t);t=setTimeout(function(){store.set(collect());if(saved)saved.textContent='Saved on this device';render()},300)}
  fields.forEach(function(el){el.addEventListener('input',onChange);el.addEventListener('change',onChange)});

  /* summary */
  var sum=document.getElementById('wb-summary');
  function esc(s){return s.replace(/[&<>]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;'}[c]})}
  function render(){
    if(!sum)return;
    var o=collect();
    var rows=fields.filter(function(el){return o[el.dataset.q]}).map(function(el){
      return '<dt>'+esc(el.dataset.label)+'</dt><dd>'+esc(o[el.dataset.q])+'</dd>'}).join('');
    sum.innerHTML=rows||'<dd class="empty">Nothing written yet. Your answers will appear here as you write.</dd>';
    updateSteps();
  }
  function asText(){var o=collect();return document.title+'\n\n'+fields.filter(function(el){return o[el.dataset.q]}).map(function(el){return el.dataset.label+'\n'+o[el.dataset.q]}).join('\n\n')}

  /* progress steps */
  var links=[].slice.call(document.querySelectorAll('.wb-steps a'));
  function updateSteps(){
    links.forEach(function(a){var sec=document.querySelector(a.getAttribute('href'));if(!sec)return;
      var qs=[].slice.call(sec.querySelectorAll('[data-q]'));
      a.classList.toggle('done',qs.length>0&&qs.every(function(q){return value(q)}))});
  }
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){links.forEach(function(a){a.classList.toggle('here',a.getAttribute('href')==='#'+e.target.id)})}})},{rootMargin:'-40% 0px -55% 0px'});
    document.querySelectorAll('.wb-sec').forEach(function(s){io.observe(s)});
  }

  /* actions */
  var pdf=document.getElementById('wb-pdf');if(pdf)pdf.onclick=function(){window.print()};
  var cp=document.getElementById('wb-copy');if(cp)cp.onclick=function(){
    var txt=asText();
    (navigator.clipboard?navigator.clipboard.writeText(txt):Promise.reject()).then(function(){cp.textContent='Copied'},function(){
      var ta=document.createElement('textarea');ta.value=txt;document.body.appendChild(ta);ta.select();try{document.execCommand('copy');cp.textContent='Copied'}catch(e){}ta.remove()});
    setTimeout(function(){cp.textContent='Copy my reflection'},2500)};
  var clr=document.getElementById('wb-clear');if(clr)clr.onclick=function(){
    store.clear();fields.forEach(function(el){if(el.dataset.type==='choice')el.querySelectorAll('input').forEach(function(i){i.checked=false});else el.value=''});
    if(saved)saved.textContent='';render()};

  /* optional submission */
  var form=document.getElementById('wb-submit');
  if(form){
    var reply=form.querySelector('[name=reply]'),who=form.querySelector('.who'),st=form.querySelector('.status');
    function sync(){who.hidden=!reply.checked;who.querySelectorAll('input').forEach(function(i){i.required=reply.checked})}
    reply.addEventListener('change',sync);sync();
    form.addEventListener('submit',function(e){
      e.preventDefault();
      if(!form.querySelector('[name=consent_read]').checked){st.className='status err';st.textContent='Please tick the first box so Mind Anchor may read what you send.';return}
      if(form.querySelector('[name=website]')&&form.querySelector('[name=website]').value){st.className='status ok';st.textContent='Sent. Thank you.';return}
      var text=fields.map(function(el){return (el.dataset.label||el.dataset.q)+'\n'+(value(el)||'(left blank)')}).join('\n\n');
      var v={workbook:ID,reply:reply.checked?'Yes':'No',name:reply.checked?form.name.value:'',email:reply.checked?form.email.value:'',
        consent_read:'Yes',consent_anonymised:form.querySelector('[name=consent_anon]').checked?'Yes':'No',answers:text,
        sent_at:new Date().toLocaleString('en-GB',{timeZone:'Asia/Kolkata',dateStyle:'medium',timeStyle:'short'})+' IST'};
      var data=new URLSearchParams();Object.keys(GF).forEach(function(k){data.append('entry.'+GF[k],v[k])});
      st.className='status';st.textContent='Sending…';
      fetch(URL_,{method:'POST',mode:'no-cors',body:data}).then(function(){
        st.className='status ok';st.textContent='Sent. Thank you. '+(reply.checked?'Mind Anchor will reply by email.':'No reply will be sent, as you chose.');
        form.querySelector('[type=submit]').disabled=true;
      }).catch(function(){st.className='status err';st.textContent='It could not be sent. Please check your connection and try again; your answers are still here.'});
    });
  }

  restore();render();
})();
