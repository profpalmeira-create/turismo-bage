const nf=(x,d=0)=>Number(x).toLocaleString('pt-BR',{maximumFractionDigits:d});
const sg=(x,d=0)=>(x>0?'+':x<0?'−':'')+nf(Math.abs(x),d);
function tip(el){const t=d3.select(el).append('div').attr('class','bt-tip').style('display','none');
 return {on(ev,txt){const [x,y]=d3.pointer(ev,el);t.style('display','block').text(txt);const w=t.node().offsetWidth;t.style('left',Math.max(0,Math.min(el.clientWidth-w,x+10))+'px').style('top',Math.max(0,y-36)+'px');},off(){t.style('display','none');}};}
function hbars(el,rows,key,series,fmt,label){el.replaceChildren();const W=el.clientWidth;if(!W)return;
 const svg=d3.select(el).append('svg').attr('role','img').attr('aria-label',label);const T=tip(el);
 const narrow=W<520,bh=series.length>1?13:18,rh=(narrow?18:0)+bh*series.length+12,H=rows.length*rh;svg.attr('height',H).attr('viewBox',`0 0 ${W} ${H}`);
 let L=0;if(!narrow){const m=svg.append('g');rows.forEach(r=>{const t=m.append('text').text(r[key]);L=Math.max(L,t.node().getComputedTextLength());});m.remove();L+=12;}
 const all=rows.flatMap(r=>series.map(s=>r[s.f]));const mn=Math.min(0,d3.min(all)),mx=Math.max(0,d3.max(all));const pad=52;
 const x=d3.scaleLinear([mn,mx],[L+(mn<0?pad:0),W-pad]);
 rows.forEach((r,i)=>{const y=i*rh+6,yb=y+(narrow?18:0);svg.append('text').attr('x',0).attr('y',narrow?y+11:yb+bh*series.length/2+4).text(r[key]);
  series.forEach((s,j)=>{const v=r[s.f],yy=yb+j*bh;svg.append('rect').attr('x',Math.min(x(0),x(v))).attr('y',yy).attr('width',Math.max(1,Math.abs(x(v)-x(0)))).attr('height',bh-2).attr('rx',2).style('fill',s.c(v)).on('pointermove',ev=>T.on(ev,`${r[key]}, ${s.n}: ${fmt(v)}`)).on('pointerleave',T.off);
   svg.append('text').attr('x',v<0?x(v)-5:x(v)+5).attr('text-anchor',v<0?'end':'start').attr('y',yy+bh/2+3).text(fmt(v));});});
 if(mn<0)svg.append('line').attr('x1',x(0)).attr('x2',x(0)).attr('y1',0).attr('y2',H).style('stroke','var(--cds-chart-axis)');}
function lines(el,rows,xs,series,ticks,label){el.replaceChildren();const W=el.clientWidth;if(!W)return;const H=240,m={t:10,r:12,b:26,l:38};
 const svg=d3.select(el).append('svg').attr('role','img').attr('aria-label',label).attr('height',H).attr('viewBox',`0 0 ${W} ${H}`);const T=tip(el);
 const x=d3.scalePoint(d3.range(rows.length),[m.l,W-m.r]),y=d3.scaleLinear([0,d3.max(rows,r=>d3.max(series,s=>r[s.f]))||1],[H-m.b,m.t]).nice(4);
 y.ticks(4).filter(Number.isInteger).forEach(t=>{svg.append('line').attr('x1',m.l).attr('x2',W-m.r).attr('y1',y(t)).attr('y2',y(t)).style('stroke','var(--cds-chart-grid)');svg.append('text').attr('x',m.l-6).attr('y',y(t)+4).attr('text-anchor','end').text(nf(t));});
 const st=Math.max(1,Math.ceil(ticks.length*46/(W-m.l-m.r)));ticks.forEach((t,i)=>{if(i%st===0)svg.append('text').attr('x',x(t.i)).attr('y',H-7).attr('text-anchor','middle').text(t.t);});
 series.forEach(s=>{svg.append('path').datum(rows).attr('fill','none').style('stroke',s.c).attr('stroke-width',2).attr('d',d3.line((r,i)=>x(i),r=>y(r[s.f])));if(rows.length<20)svg.append('g').selectAll('circle').data(rows).join('circle').attr('cx',(r,i)=>x(i)).attr('cy',r=>y(r[s.f])).attr('r',3).style('fill',s.c);});
 const g=svg.append('line').attr('y1',m.t).attr('y2',H-m.b).style('stroke','var(--cds-chart-reference)').style('display','none');
 svg.append('rect').attr('x',m.l).attr('y',0).attr('width',Math.max(0,W-m.l-m.r)).attr('height',H-m.b).attr('fill','transparent').on('pointermove',ev=>{const i=Math.max(0,Math.min(rows.length-1,Math.round((d3.pointer(ev)[0]-m.l)/(x.step()||1))));g.style('display',null).attr('x1',x(i)).attr('x2',x(i));T.on(ev,`${xs(rows[i])}: `+series.map(s=>`${s.n} ${nf(rows[i][s.f])}`).join(', '));}).on('pointerleave',()=>{g.style('display','none');T.off();});}
