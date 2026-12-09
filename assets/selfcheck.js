/* Self-check behaviour (To-Do 4.4).
   Five statements on one scale; three result bands; nothing about the person is collected.
   Only if the person ticks the box, their five answers (numbers only, no name, no email, no device details)
   are added to Mind Anchor's anonymous totals (Constitution Part IV, Article 37.2). */
(function(){
  var el=document.getElementById('sc-data');if(!el)return;
  var C=JSON.parse(el.textContent);
  var S=C.statements,SCALE=C.scale,i=0,ans=[];
  var q=document.getElementById('sc-q'),res=document.getElementById('sc-r'),stmt=document.getElementById('sc-stmt'),
      count=document.getElementById('sc-count'),bar=document.getElementById('sc-bar'),back=document.getElementById('sc-back'),
      btns=[].slice.call(document.querySelectorAll('.sc-scale button'));

  function show(){
    stmt.textContent=S[i].text;count.textContent=(i+1)+' of '+S.length;bar.style.width=(i/S.length*100)+'%';
    btns.forEach(function(b,v){b.setAttribute('aria-pressed',ans[i]===v)});
    back.disabled=i===0;if(ans.length)stmt.focus({preventScroll:true});
  }
  btns.forEach(function(b,v){b.addEventListener('click',function(){ans[i]=v;if(i<S.length-1){i++;show()}else done()})});
  back.addEventListener('click',function(){if(i>0){i--;show()}});

  function score(){return ans.reduce(function(t,v,k){return t+(S[k].reverse?SCALE.length-1-v:v)},0)}
  function done(){
    bar.style.width='100%';
    var s=score(),b=0;while(b<C.bands.length-1&&s>C.bands[b].max)b++;
    var B=C.bands[b];
    q.hidden=true;res.style.display='block';
    res.querySelector('.band').textContent=B.name;
    res.querySelectorAll('.sc-gauge span').forEach(function(x,k){x.classList.toggle('on',k<=b)});
    res.querySelector('.reading').textContent=B.reading;
    res.querySelector('.sc-obs p').textContent=B.observe;
    var nx=res.querySelector('.next');nx.textContent=B.next.label;nx.href=B.next.url;
    document.getElementById('sc-mine').innerHTML=S.map(function(st,k){return '<li>'+esc(st.text)+' <b>'+esc(SCALE[ans[k]])+'</b></li>'}).join('');
    document.getElementById('sc-wrapmine').hidden=false;
    res.querySelector('.band').focus({preventScroll:false});
    lastBand=B.name;lastScore=s;
  }
  var lastBand='',lastScore=0;
  function esc(t){return String(t).replace(/[&<>]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;'}[c]})}

  document.getElementById('sc-again').addEventListener('click',function(){
    i=0;ans=[];res.style.display='none';q.hidden=false;document.getElementById('sc-wrapmine').hidden=true;
    var st=document.getElementById('sc-tstatus');if(st)st.textContent='';var tb=document.getElementById('sc-tbtn');if(tb)tb.disabled=false;show()});
  var pr=document.getElementById('sc-print');if(pr)pr.onclick=function(){window.print()};

  /* optional anonymous totals */
  var tb=document.getElementById('sc-tbtn');
  if(tb){
    if(!C.submit_url){tb.closest('.sc-totals').hidden=true}
    tb.addEventListener('click',function(){
      var d=new URLSearchParams();d.append('kind','selfcheck');d.append('selfcheck',C.id);
      d.append('answers',ans.join(','));d.append('score',lastScore);d.append('band',lastBand);
      var st=document.getElementById('sc-tstatus');st.textContent='Adding…';
      fetch(C.submit_url,{method:'POST',mode:'no-cors',body:d}).then(function(){st.textContent='Added. Thank you.';tb.disabled=true},function(){st.textContent='It could not be added. Nothing else is affected.'});
    });
  }
  show();
})();
