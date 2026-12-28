const nf=(x,d=0)=>Number(x).toLocaleString('pt-BR',{maximumFractionDigits:d,minimumFractionDigits:0});
const sg=(x,d=0)=>(x>0?'+':x<0?'−':'')+nf(Math.abs(x),d);
const V=n=>`var(--${n})`;
function base(el,H,label){el.replaceChildren();const W=el.clientWidth;const svg=d3.select(el).append('svg').attr('role','img').attr('aria-label',label).attr('height',H).attr('viewBox',`0 0 ${W} ${H}`);
  const t=d3.select(el).append('div').attr('class','tip').style('display','none');
  const on=(ev,txt)=>{const [x,y]=d3.pointer(ev,el);t.style('display','block').text(txt);const w=t.node().offsetWidth;t.style('left',Math.max(0,Math.min(W-w,x+12))+'px').style('top',Math.max(0,y-40)+'px');};
  return {W,svg,on,off:()=>t.style('display','none')};}
// barras horizontais, com uma ou mais series; aceita valores negativos
function barras(el,rows,key,series,fmt,label,opt={}){const nar=el.clientWidth<480,bh=series.length>1?13:17,rh=(nar?17:0)+bh*series.length+(opt.gap??10),H=rows.length*rh+4,{W,svg,on,off}=base(el,H,label);if(!W)return;
  let L=0;if(!nar){const m=svg.append('g');rows.forEach(r=>L=Math.max(L,m.append('text').attr('class','f').text(r[key]).node().getComputedTextLength()));m.remove();L=Math.min(L+12,W*.48);}
  const vs=rows.flatMap(r=>series.map(s=>r[s.f]??0)),mn=Math.min(0,d3.min(vs)),mx=Math.max(0,opt.max??d3.max(vs)),pad=opt.pad??48,x=d3.scaleLinear([mn,mx||1],[L+(mn<0?pad:0),W-pad]);
  rows.forEach((r,i)=>{const y=i*rh+4,yb=y+(nar?17:0);svg.append('text').attr('class',opt.foco===r[key]?'f':null).attr('x',0).attr('y',nar?y+11:yb+bh*series.length/2+4).text(r[key]);
    series.forEach((s,j)=>{const v=r[s.f];if(v==null)return;const yy=yb+j*bh,cor=typeof s.c==='function'?s.c(v,r):s.c;
      svg.append('rect').attr('x',Math.min(x(0),x(v))).attr('y',yy).attr('width',Math.max(1,Math.abs(x(v)-x(0)))).attr('height',bh-2).attr('rx',2).style('fill',cor).on('pointermove',ev=>on(ev,`${r[key]}, ${s.n}: ${fmt(v,r)}`)).on('pointerleave',off);
      if(s.sub&&r[s.sub])svg.append('rect').attr('x',x(0)).attr('y',yy).attr('width',x(r[s.sub])-x(0)).attr('height',bh-2).attr('rx',2).style('fill',V('c2')).on('pointermove',ev=>on(ev,`${r[key]}: ${r[s.sub]} ${s.subn}`)).on('pointerleave',off);
      svg.append('text').attr('x',v<0?x(v)-5:x(v)+5).attr('text-anchor',v<0?'end':'start').attr('y',yy+bh/2+3).text(fmt(v,r));});});
  if(mn<0)svg.append('line').attr('x1',x(0)).attr('x2',x(0)).attr('y1',0).attr('y2',H).style('stroke',V('suave'));}
// linhas; opt.area pinta a primeira serie, opt.fim escreve o nome no fim da linha; opt.furos interrompe a linha onde nao ha dado
function linhas(el,rows,xs,series,ticks,label,opt={}){const H=opt.h??240,{W,svg,on,off}=base(el,H,label);if(!W)return;const m={t:12,r:opt.fim?opt.fim:14,b:26,l:opt.l??42},f=opt.fmt??nf;
  const x=d3.scalePoint(d3.range(rows.length),[m.l,W-m.r]),vs=rows.flatMap(r=>series.map(s=>r[s.f])).filter(v=>v!=null),lo=opt.min??Math.min(0,d3.min(vs)),y=d3.scaleLinear([lo,d3.max(vs)||1],[H-m.b,m.t]).nice(4);
  y.ticks(4).forEach(t=>{svg.append('line').attr('x1',m.l).attr('x2',W-m.r).attr('y1',y(t)).attr('y2',y(t)).style('stroke',t===0?V('suave'):V('linha'));svg.append('text').attr('x',m.l-6).attr('y',y(t)+4).attr('text-anchor','end').text(f(t));});
  const st=Math.max(1,Math.ceil(ticks.length*42/(W-m.l-m.r)));ticks.forEach((t,i)=>{if(i%st===0)svg.append('text').attr('x',x(t.i)).attr('y',H-7).attr('text-anchor',rows.length<8&&t.i===rows.length-1?'end':'middle').text(t.t);});
  if(opt.area)svg.append('path').datum(rows).attr('d',d3.area((r,i)=>x(i),y(Math.max(lo,0)),r=>y(r[series[0].f])).defined(r=>r[series[0].f]!=null)).style('fill',series[0].c).attr('opacity',.14);
  let ys=[];series.forEach(s=>{const d=rows.map((r,i)=>[i,r[s.f]]).filter(p=>p[1]!=null);svg.append('path').datum(opt.furos?rows.map((r,i)=>[i,r[s.f]]):d).attr('fill','none').style('stroke',s.c).attr('stroke-width',s.w??2).attr('d',d3.line(p=>x(p[0]),p=>y(p[1])).defined(p=>p[1]!=null));
    const u=d[d.length-1];if(!u)return;svg.append('circle').attr('cx',x(u[0])).attr('cy',y(u[1])).attr('r',3).style('fill',s.c);if(opt.fim)ys.push({n:s.n,x:x(u[0])+7,y:y(u[1])+4,f:s.w>2});});
  ys.sort((a,b)=>a.y-b.y);ys.forEach((p,i)=>{if(i&&p.y-ys[i-1].y<14)p.y=ys[i-1].y+14;svg.append('text').attr('class',p.f?'f':null).attr('x',p.x).attr('y',p.y).text(p.n);});
  const g=svg.append('line').attr('y1',m.t).attr('y2',H-m.b).style('stroke',V('suave')).style('display','none');
  svg.append('rect').attr('x',m.l).attr('width',Math.max(0,W-m.l-m.r)).attr('height',H-m.b).attr('fill','transparent').on('pointermove',ev=>{const i=Math.max(0,Math.min(rows.length-1,Math.round((d3.pointer(ev)[0]-m.l)/(x.step()||1))));g.style('display',null).attr('x1',x(i)).attr('x2',x(i));on(ev,`${xs(rows[i])}: `+series.filter(s=>rows[i][s.f]!=null).map(s=>`${s.n} ${f(rows[i][s.f])}`).join(', '));}).on('pointerleave',()=>{g.style('display','none');off();});}
function colunas(el,rows,xs,series,ticks,label){const H=270,{W,svg,on,off}=base(el,H,label);if(!W)return;const m={t:10,r:6,b:26,l:46},x=d3.scaleBand(d3.range(rows.length),[m.l,W-m.r]).padding(.18),tot=r=>d3.sum(series,s=>r[s.f]),y=d3.scaleLinear([0,d3.max(rows,tot)],[H-m.b,m.t]).nice(4);
  y.ticks(4).forEach(t=>{svg.append('line').attr('x1',m.l).attr('x2',W-m.r).attr('y1',y(t)).attr('y2',y(t)).style('stroke',V('linha'));svg.append('text').attr('x',m.l-6).attr('y',y(t)+4).attr('text-anchor','end').text(t>=1000?nf(t/1000)+' mil':nf(t));});
  rows.forEach((r,i)=>{let a=0;series.forEach(s=>{svg.append('rect').attr('x',x(i)).attr('width',x.bandwidth()).attr('y',y(a+r[s.f])).attr('height',Math.max(0,y(a)-y(a+r[s.f]))).style('fill',s.c);a+=r[s.f];});
    svg.append('rect').attr('x',x(i)-x.step()*.09).attr('width',x.step()).attr('y',m.t).attr('height',H-m.b-m.t).attr('fill','transparent').on('pointermove',ev=>on(ev,`${xs(r)}: `+series.map(s=>`${s.n} ${nf(r[s.f])}`).join(', '))).on('pointerleave',off);});
  ticks.forEach(t=>svg.append('text').attr('x',x(t.i)).attr('y',H-7).text(t.t));}
const mistura=p=>`color-mix(in oklab, var(--c1) ${Math.round(p*100)}%, var(--esc0))`;
function calor(el,rows,cols,label,fmt){const m={t:20,l:40},n=cols.length,W0=el.clientWidth,cw=(W0-m.l)/n,rh=Math.min(38,Math.max(26,cw)),{svg,on,off}=base(el,m.t+rows.length*rh+2,label),mx=d3.max(rows,r=>d3.max(r.v,v=>v??0));
  cols.forEach((c,j)=>svg.append('text').attr('x',m.l+(j+.5)*cw).attr('y',13).attr('text-anchor','middle').text(W0<420?c[0]:c));
  rows.forEach((r,i)=>{svg.append('text').attr('x',0).attr('y',m.t+(i+.5)*rh+4).text(r.n);r.v.forEach((v,j)=>{if(v==null)return;const p=v/mx;
    svg.append('rect').attr('x',m.l+j*cw+1).attr('y',m.t+i*rh+1).attr('width',cw-2).attr('height',rh-2).attr('rx',3).style('fill',mistura(p)).on('pointermove',ev=>on(ev,`${cols[j]}/${r.n}: ${fmt(v)}`)).on('pointerleave',off);
    if(cw>24)svg.append('text').attr('x',m.l+(j+.5)*cw).attr('y',m.t+(i+.5)*rh+4).attr('text-anchor','middle').style('pointer-events','none').style('fill',p>.55?V('papel'):V('tinta')).text(v);});});}
function mapa(el,shapes,val,fmt,label,foco,cat){const pts=shapes.flatMap(s=>s.p),k=Math.cos(30.5*Math.PI/180),xe=d3.extent(pts,p=>p[0]*k),ye=d3.extent(pts,p=>p[1]),W0=el.clientWidth,esc=W0/(xe[1]-xe[0]),H=(ye[1]-ye[0])*esc+4,{svg,on,off}=base(el,H,label);
  const P=p=>[(p[0]*k-xe[0])*esc,(ye[1]-p[1])*esc+2],mx=d3.max(shapes,s=>val[s.m]??0)||1,mn=d3.min(shapes,s=>val[s.m]??0),esc_=v=>.06+.94*Math.sqrt(Math.max(0,(v??0)-mn)/((mx-mn)||1));
  shapes.slice().sort((a,b)=>(a.m===foco)-(b.m===foco)).forEach(s=>{const v=val[s.m],q=s.p.map(P);svg.append('path').attr('d','M'+q.map(a=>a.map(n=>n.toFixed(1)).join()).join('L')+'Z').style('fill',cat?V('m'+v):mistura(esc_(v))).style('stroke',s.m===foco?V('c2'):V('papel')).attr('stroke-width',s.m===foco?2.5:1).on('pointermove',ev=>on(ev,`${s.m}: ${v==null?'sem dado':fmt(v)}`)).on('pointerleave',off);
    // rotulo na faixa horizontal mais larga do poligono, so quando cabe
    let mel=[0,0,0];const y0=d3.min(q,a=>a[1]),y1=d3.max(q,a=>a[1]);
    for(let t=.12;t<.9;t+=.04){const y=y0+(y1-y0)*t,cx=[];for(let i=0;i<q.length;i++){const a=q[i],b=q[(i+1)%q.length];if((a[1]>y)!==(b[1]>y))cx.push(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]));}cx.sort((a,b)=>a-b);for(let i=0;i+1<cx.length;i+=2)if(cx[i+1]-cx[i]>mel[0])mel=[cx[i+1]-cx[i],(cx[i]+cx[i+1])/2,y];}
    const nome=s.m.replace("Sant'Ana do ",''),tx=svg.append('text').attr('class',s.m===foco?'f':null).attr('x',mel[1]).attr('y',mel[2]+4).attr('text-anchor','middle').style('pointer-events','none').style('fill',(cat?v===1:esc_(v)>.5)?V('papel'):V('tinta')).text(nome);
    if(tx.node().getComputedTextLength()>mel[0]-4&&s.m!==foco)tx.remove();});}
// matriz cidades x segmentos: numero e o percentual; a cor compara dentro de cada segmento
function especial(el,rows,cols,tom,dica,d=0){const W0=el.clientWidth,l=150,cw=(W0-l)/cols.length,rh=26,top=44,{svg,on,off}=base(el,top+rows.length*rh+4,'Peso de cada segmento por município');
  cols.forEach((c,j)=>{const p=c.split(' '),m=Math.ceil(p.length/2),q=p.length>1?[p.slice(0,m).join(' '),p.slice(m).join(' ')]:['',c];q.forEach((x,k)=>svg.append('text').attr('x',l+(j+.5)*cw).attr('y',14+k*14).attr('text-anchor','middle').style('font-size','11px').text(x));});
  const mx=cols.map((_,j)=>d3.max(rows,r=>r.v[j])||1);
  rows.forEach((r,i)=>{svg.append('text').attr('x',0).attr('y',top+(i+.5)*rh+4).text(r.n);r.v.forEach((v,j)=>{const p=tom?tom(i,j):v/mx[j];svg.append('rect').attr('x',l+j*cw+1).attr('y',top+i*rh+1).attr('width',cw-2).attr('height',rh-2).attr('rx',3).style('fill',mistura(p)).on('pointermove',ev=>on(ev,dica?dica(i,j):`${r.n}, ${cols[j]}: ${nf(v,1)}%`)).on('pointerleave',off);
    svg.append('text').attr('x',l+(j+.5)*cw).attr('y',top+(i+.5)*rh+4).attr('text-anchor','middle').style('pointer-events','none').style('fill',p>.55?V('papel'):V('tinta')).text(nf(v,d));});});}
