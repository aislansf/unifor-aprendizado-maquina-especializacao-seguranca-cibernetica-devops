"""Cenas 3D (x-embed) do deck 10: capa, divisórias e encerramento.

Mesmo preâmbulo dos decks anteriores (câmera, névoa, `start`). Sem `<` nem `&` no JS.
"""
import json

PRE = """<style>html,body{margin:0;width:100%;height:100%;overflow:hidden;background:transparent}canvas{display:block;width:100%;height:100%}</style><canvas id="c"></canvas><script>var c=document.getElementById('c'),g=c.getContext('2d'),W=0,H=0,D=1;
function rs(){D=Math.min(window.devicePixelRatio||1,2);W=c.clientWidth;H=c.clientHeight;c.width=Math.round(W*D);c.height=Math.round(H*D);g.setTransform(D,0,0,D,0,0);}
window.addEventListener('resize',rs);rs();
var cam={fov:40,dist:7,yaw:0,pitch:0.3,cx:0.5,cy:0.5};
function P(x,y,z){var cy=Math.cos(cam.yaw),sy=Math.sin(cam.yaw),X=x*cy+z*sy,Z=-x*sy+z*cy;var cp=Math.cos(cam.pitch),sp=Math.sin(cam.pitch),Y=y*cp-Z*sp;Z=y*sp+Z*cp;var d=cam.dist-Z;if(0.2>d)return null;var f=(H*0.5)/Math.tan(cam.fov*Math.PI/360)/d;return [W*cam.cx+X*f,H*cam.cy-Y*f,d,f];}
function rnd(s){return function(){s=s+0x6D2B79F5|0;var t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
function gauss(R){var u=R()||1e-6,v=R();return Math.sqrt(-2*Math.log(u))*Math.cos(6.2832*v);}
function fog(d,a,b){var k=(d-a)/(b-a);k=Math.max(0,Math.min(1,k));return 1-0.78*k;}
function rgba(cl,a){return 'rgba('+cl[0]+','+cl[1]+','+cl[2]+','+a.toFixed(3)+')';}
function mix(a,b,k){return [Math.round(a[0]+(b[0]-a[0])*k),Math.round(a[1]+(b[1]-a[1])*k),Math.round(a[2]+(b[2]-a[2])*k)];}
function sm(x){x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);}
function seg(a,b){if(a)if(b){g.beginPath();g.moveTo(a[0],a[1]);g.lineTo(b[0],b[1]);g.stroke();}}
function poly(L){var i,o=0;g.beginPath();for(i=0;L.length>i;i++){var q=L[i];if(!q){o=0;continue;}if(o)g.lineTo(q[0],q[1]);else{g.moveTo(q[0],q[1]);o=1;}}g.stroke();}
function dot(q,r,cl){g.fillStyle=cl;g.beginPath();g.arc(q[0],q[1],r,0,6.2832);g.fill();}
function txt(a,b){g.textAlign='left';g.fillStyle='rgba(11,244,227,1)';g.font='600 34px Arial, sans-serif';g.fillText(a,W*0.06,H*0.08);g.fillStyle='rgba(220,225,255,0.85)';g.font='500 26px Arial, sans-serif';g.fillText(b,W*0.06,H*0.08+40);}
var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches,t0=performance.now();
function frame(now){var t=Math.max(0,(now-t0)/1000);g.clearRect(0,0,W,H);draw(t);requestAnimationFrame(frame);}
function start(still){if(reduce){g.clearRect(0,0,W,H);draw(still);}else requestAnimationFrame(frame);}
"""


def embed(left, top, w, h, corpo, still=4):
    return (f'<x-embed style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px">'
            + PRE + corpo + f"\nstart({still});\n</script></x-embed>")


# ------------------------------------------------------------------ capa: a elipse em 3D
CAPA = """/* 170 pedidos normais em três nuvens e 10 pedidos estranhos. Uma elipse (o Elliptic Envelope) se forma em volta dos normais; quem fica fora dela acende em ciano. Depois recomeça. */
var R=rnd(5),pts=[],i,k,C0=[[-1.1,0.35,0.1],[0.95,-0.25,0.55],[0.15,0.55,-0.85]];
for(i=0;170>i;i++){var o=C0[i%3];pts.push([o[0]+0.42*gauss(R),o[1]+0.36*gauss(R),o[2]+0.4*gauss(R)]);}
for(i=0;10>i;i++){var a=R()*6.28,b=(R()-0.5)*2.2,r=3.0+0.6*R();pts.push([r*Math.cos(a)*Math.cos(b),0.8*r*Math.sin(b),r*Math.sin(a)*Math.cos(b)]);}
var EA=[2.45,1.55,2.05],WH=[220,225,255],CY=[11,244,227];
function fora(p){var s=p[0]*p[0]/EA[0]/EA[0]+p[1]*p[1]/EA[1]/EA[1]+p[2]*p[2]/EA[2]/EA[2];return s>1;}
cam.fov=36;cam.dist=9.4;cam.pitch=0.3;cam.cy=0.55;
function draw(t){cam.yaw=0.4+t*0.12;var u=t%13,el=sm((u-2.5)/1.5)*(1-sm((u-11.6)/1))	,hi=sm((u-4.5)/1)*(1-sm((u-11.6)/1)),a0=cam.dist-3.5,b0=cam.dist+3.5,L=[],q,n=0;
for(i=0;pts.length>i;i++){var p=pts[i],f=fora(p);if(f)n++;q=P(p[0],p[1]+0.03*Math.sin(t*1.2+i),p[2]);if(q)L.push([q[2],q,f]);}
if(el>0.01){g.lineWidth=2.5;var s,w;for(s=0;3>s;s++){var R2=[];for(w=0;64>=w;w++){var th=w*6.2832/64,x=0,y=0,z=0;
if(s==0){x=EA[0]*Math.cos(th);z=EA[2]*Math.sin(th);}if(s==1){x=EA[0]*Math.cos(th);y=EA[1]*Math.sin(th);}if(s==2){y=EA[1]*Math.cos(th);z=EA[2]*Math.sin(th);}R2.push(P(x,y,z));}
g.strokeStyle=rgba(CY,0.55*el);poly(R2);}}
L.sort(function(x,z){return z[0]-x[0];});
for(k=0;L.length>k;k++){var e=L[k],al=fog(e[0],a0,b0),rr=Math.max(3,0.055*e[1][3]);
if(e[2]){var pul=0.5+0.5*Math.sin(t*4+k);if(hi>0.01){g.strokeStyle=rgba(CY,hi*(0.35+0.4*pul));g.lineWidth=3;g.beginPath();g.arc(e[1][0],e[1][1],rr*(2.2+0.6*pul),0,6.2832);g.stroke();}
dot(e[1],rr*1.3,rgba(mix(WH,CY,hi),1));}else dot(e[1],rr,rgba(WH,al*0.9));}
txt(hi>0.5?'Elliptic Envelope: '+n+' pedidos fora da elipse':'2.000 pedidos: quem foge do padrão?',hi>0.5?'a elipse aprende o normal; fora dela, suspeito':'nenhum pedido diz se é anômalo');
}"""

# ------------------------------------------------------------------ 01 introdução: o fluxo e quem vai contra ele
INTRO = """/* Um fluxo de 110 pedidos anda numa faixa, todos no mesmo sentido. Um pedido sai da faixa e anda ao contrário: acende em ciano, com um anel. */
var R=rnd(8),pts=[],i;for(i=0;110>i;i++)pts.push([R()*7-3.5,0.25*gauss(R),(R()-0.5)*1.6,0.4+0.5*R(),R()*6.28]);
var WH=[220,225,255],CY=[11,244,227];
cam.fov=36;cam.dist=9;cam.pitch=0.42;cam.cy=0.56;
function draw(t){cam.yaw=-0.35+Math.sin(t*0.09)*0.35;var a0=cam.dist-3.5,b0=cam.dist+3.5,L=[],q,k;
g.strokeStyle='rgba(255,255,255,0.12)';g.lineWidth=1.5;for(k=0;9>k;k++){seg(P(-3.6+k*0.9,-0.6,-1),P(-3.6+k*0.9,-0.6,1));}seg(P(-3.6,-0.6,-1),P(3.6,-0.6,-1));seg(P(-3.6,-0.6,1),P(3.6,-0.6,1));
for(i=0;pts.length>i;i++){var p=pts[i],x=((p[0]+t*p[3]+3.5)%7+7)%7-3.5;q=P(x,p[1]+0.35*Math.sin(x*0.9+p[4]),p[2]);if(q)L.push([q[2],q,0]);}
var u=t%10,x2=2.6-u*0.55,y2=0.9+0.25*Math.sin(t*2),z2=0.2;q=P(x2,y2,z2);if(q)L.push([q[2],q,1]);
L.sort(function(x,z){return z[0]-x[0];});
for(k=0;L.length>k;k++){var e=L[k],rr=Math.max(3,0.06*e[1][3]);if(e[2]){var pu=0.5+0.5*Math.sin(t*4);g.strokeStyle=rgba(CY,0.4+0.4*pu);g.lineWidth=3;g.beginPath();g.arc(e[1][0],e[1][1],rr*(2.4+0.7*pu),0,6.2832);g.stroke();dot(e[1],rr*1.4,rgba(CY,1));}
else dot(e[1],rr,rgba(WH,fog(e[0],a0,b0)*0.85));}
txt('Quem foge do padrão?','todos seguem o fluxo; um vai ao contrário');
}"""

# ------------------------------------------------------------------ 02 estatística: o sino e os anéis de 1, 2 e 3 desvios
ESTAT = """/* Um sino (a distribuição normal) em malha de pontos. No chão, os anéis de 1, 2 e 3 desvios. Os pedidos além do terceiro anel acendem em ciano. */
var R=rnd(12),pts=[],i,j;for(i=0;150>i;i++){pts.push([0.55*gauss(R),0.55*gauss(R)]);}
pts.push([2.0,0.4]);pts.push([-1.4,-1.5]);pts.push([0.3,2.05]);pts.push([-1.95,0.9]);
var S=0.55,WH=[220,225,255],CY=[11,244,227],BL=[150,165,255];
cam.fov=36;cam.dist=8.6;cam.pitch=0.5;cam.cy=0.6;
function draw(t){cam.yaw=t*0.1;var a0=cam.dist-4,b0=cam.dist+4,q,k,gr=sm((t-0.3)/1.5);
for(j=0;26>j;j++){for(i=0;26>i;i++){var x=-2.5+i*0.2,z=-2.5+j*0.2,y=gr*2.2*Math.exp(-(x*x+z*z)/2/S/S);q=P(x,y,z);if(q)dot(q,Math.max(1.5,0.018*q[3]),rgba(mix(BL,WH,y/2.2),fog(q[2],a0,b0)*0.75));}}
for(k=1;4>k;k++){var L=[];for(i=0;64>=i;i++){var th=i*6.2832/64;L.push(P(k*S*Math.cos(th),0,k*S*Math.sin(th)));}g.strokeStyle=rgba(k==3?CY:WH,k==3?0.9:0.35);g.lineWidth=k==3?3:1.5;poly(L);}
for(i=0;pts.length>i;i++){var p=pts[i],r=Math.sqrt(p[0]*p[0]+p[1]*p[1]),f=r>3*S;q=P(p[0],0.02,p[1]);if(!q)continue;var rr=Math.max(3,0.05*q[3]);
if(f){var pu=0.5+0.5*Math.sin(t*3.5+i);g.strokeStyle=rgba(CY,0.35+0.45*pu);g.lineWidth=3;g.beginPath();g.arc(q[0],q[1],rr*(2.4+0.6*pu),0,6.2832);g.stroke();dot(q,rr*1.3,rgba(CY,1));}else dot(q,rr,rgba(WH,0.8));}
txt('Além de 3 desvios: suspeito','os anéis no chão marcam 1, 2 e 3 desvios');
}"""

# ------------------------------------------------------------------ 03 aprendizado de máquina: cortes do Isolation Forest
IFOREST = """/* Isolation Forest em 3D: 70 pedidos numa caixa e um pedido estranho. A cada etapa, um plano corta a caixa numa coluna sorteada; fica só o lado do pedido estranho. Quando ele fica sozinho, a contagem de cortes aparece e tudo recomeça com outro sorteio. */
var R=rnd(31),pts=[],i,k;for(i=0;70>i;i++)pts.push([0.6*gauss(R)-0.3,0.55*gauss(R)-0.2,0.6*gauss(R)+0.2]);pts.push([1.75,1.45,-1.55]);var A=pts.length-1;
var WH=[220,225,255],CY=[11,244,227],ST=1.5,run=-1,CUTS=[],BOX=[];
function plano(semente){var r2=rnd(semente),box=[[-2,2],[-2,2],[-2,2]],vivos=[],j,cs=[],bs=[];for(j=0;pts.length>j;j++)vivos.push(j);bs.push(JSON.parse(JSON.stringify(box)));
while(vivos.length>1){if(cs.length>30)break;var e=Math.floor(r2()*3),lo=9,hi=-9;for(j=0;vivos.length>j;j++){var v=pts[vivos[j]][e];if(lo>v)lo=v;if(v>hi)hi=v;}if(1e-6>hi-lo)continue;
var cv=lo+(hi-lo)*r2(),lado=cv>pts[A][e],nv=[];for(j=0;vivos.length>j;j++){if((cv>pts[vivos[j]][e])==lado)nv.push(vivos[j]);}vivos=nv;cs.push([e,cv,nv.length]);
if(lado)box[e][1]=cv;else box[e][0]=cv;bs.push(JSON.parse(JSON.stringify(box)));}CUTS=cs;BOX=bs;}
cam.fov=36;cam.dist=9.2;cam.pitch=0.38;cam.cy=0.56;
function cubo(b,cl,al){var x0=b[0][0],x1=b[0][1],y0=b[1][0],y1=b[1][1],z0=b[2][0],z1=b[2][1],V=[[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],E=[[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]],j;
g.strokeStyle=rgba(cl,al);for(j=0;12>j;j++){var a=V[E[j][0]],b2=V[E[j][1]];seg(P(a[0],a[1],a[2]),P(b2[0],b2[1],b2[2]));}}
function draw(t){cam.yaw=-0.6+Math.sin(t*0.1)*0.5;var NC=CUTS.length,cyc=(NC+3)*ST,r0=Math.floor(t/Math.max(cyc,1));
if(r0!=run){run=r0;plano(7+r0*13);NC=CUTS.length;cyc=(NC+3)*ST;}var u=t-run*cyc,s=Math.min(NC,Math.max(0,Math.floor(u/ST))),q,j;
g.lineWidth=1.5;cubo([[-2,2],[-2,2],[-2,2]],WH,0.18);g.lineWidth=3;cubo(BOX[s],CY,0.85);
if(s>0){var c2=CUTS[s-1],b=BOX[s-1],e=c2[0],P4=[],w;for(w=0;4>w;w++){var p=[0,0,0],o1=(e+1)%3,o2=(e+2)%3;p[e]=c2[1];p[o1]=b[o1][w==1||w==2?1:0];p[o2]=b[o2][w>=2?1:0];P4.push(P(p[0],p[1],p[2]));}
if(P4[0])if(P4[1])if(P4[2])if(P4[3]){g.fillStyle='rgba(11,244,227,0.16)';g.beginPath();g.moveTo(P4[0][0],P4[0][1]);for(w=1;4>w;w++)g.lineTo(P4[w][0],P4[w][1]);g.closePath();g.fill();}}
var bx=BOX[s];for(i=0;pts.length>i;i++){var p2=pts[i],dentro=1;for(j=0;3>j;j++){if(bx[j][0]>p2[j]||p2[j]>bx[j][1])dentro=0;}q=P(p2[0],p2[1],p2[2]);if(!q)continue;var rr=Math.max(3,0.05*q[3]);
if(i==A){dot(q,rr*1.6,rgba(CY,1));}else dot(q,rr,rgba(WH,dentro?0.9:0.22));}
txt(s==NC?'Isolado em '+NC+' cortes':'Corte '+s+': restam '+(s?CUTS[s-1][2]:pts.length)+' pedidos','poucos cortes até ficar sozinho = anômalo');
}"""


def barras3d(valores, nomes, ivenc, titulo, sub):
    """Uma coluna por detector; a do vencedor em ciano e pulsando."""
    return """/* Colunas em 3D, números da base da aula: uma por detector. Sobem na chegada; a do vencedor fica em ciano e pulsa. */
var V=""" + json.dumps([round(v, 3) for v in valores]) + """,N=""" + json.dumps(nomes, ensure_ascii=False) + """,IV=""" + str(ivenc) + """,i,n=V.length;
cam.fov=36;cam.dist=10.5;cam.pitch=0.42;cam.cy=0.64;
var CY=[11,244,227],WH=[220,225,255];
function box(x,h,w,col,al){var p=[[x-w,0,-w],[x+w,0,-w],[x+w,0,w],[x-w,0,w]],f=[],k;
for(k=0;4>k;k++){f.push(P(p[k][0],0,p[k][2]));f.push(P(p[k][0],h,p[k][2]));}
for(k=0;8>k;k++)if(!f[k])return;
var faces=[[0,2,4,6],[1,3,5,7],[0,1,3,2],[2,3,5,4],[4,5,7,6],[6,7,1,0]],sh=[0.55,1,0.8,0.7,0.85,0.75];
for(k=0;6>k;k++){var F=faces[k];g.fillStyle=rgba(mix([18,30,120],col,sh[k]),al);g.beginPath();g.moveTo(f[F[0]][0],f[F[0]][1]);g.lineTo(f[F[1]][0],f[F[1]][1]);g.lineTo(f[F[2]][0],f[F[2]][1]);g.lineTo(f[F[3]][0],f[F[3]][1]);g.closePath();g.fill();}}
function draw(t){cam.yaw=-0.5+Math.sin(t*0.12)*0.4;var gr=sm((t-0.4)/1.6),k,q,ord=[];
g.strokeStyle='rgba(255,255,255,0.14)';g.lineWidth=1.5;for(k=0;5>k;k++){seg(P(-3.6,k*0.9,-0.5),P(3.6,k*0.9,-0.5));}
for(k=0;n>k;k++)ord.push(k);ord.sort(function(a,b){return Math.abs(b-IV)-Math.abs(a-IV);});
for(k=0;n>k;k++){i=ord[k];var x=-3.0+i*1.0,h=gr*V[i]*4.4*(i==IV?1+0.03*Math.sin(t*2.4):1);box(x,h,0.32,i==IV?CY:WH,i==IV?1:0.85);
q=P(x,h+0.28,0);if(q){g.fillStyle=i==IV?'rgba(11,244,227,1)':'rgba(220,225,255,0.9)';g.font=(i==IV?'700 ':'600 ')+'26px Arial, sans-serif';g.textAlign='center';g.fillText(V[i].toFixed(3).replace('.',','),q[0],q[1]);}
q=P(x,-0.4,0.45);if(q){g.fillStyle='rgba(220,225,255,0.9)';g.font='600 24px Arial, sans-serif';g.fillText(N[i],q[0],q[1]);}}
txt(""" + json.dumps(titulo, ensure_ascii=False) + """,""" + json.dumps(sub, ensure_ascii=False) + """);
}"""


# ------------------------------------------------------------------ 05 encerramento e obrigado (iguais aos decks 08 e 09)
ENCERRAMENTO = """/* Gráfico de linhas em 3D: cinco séries em profundidade ondulam enquanto a câmera passeia */
var COL=[[150,165,255],[190,200,255],[255,255,255],[120,240,232],[11,244,227]],i,k;
cam.fov=36;cam.dist=9;cam.pitch=0.4;cam.cy=0.56;
function draw(t){cam.yaw=-0.45+Math.sin(t*0.12)*0.45;var a0=cam.dist-4,b0=cam.dist+4,q,q2;
g.strokeStyle='rgba(255,255,255,0.16)';g.lineWidth=1.5;
for(k=0;7>k;k++){q=P(-3,0,-2.4+k*0.8);q2=P(3,0,-2.4+k*0.8);if(q)if(q2){g.beginPath();g.moveTo(q[0],q[1]);g.lineTo(q2[0],q2[1]);g.stroke();}}
for(k=0;5>k;k++){var z=-2+k,first=1;g.beginPath();
for(i=0;60>=i;i++){var x=-3+i*0.1,y=0.6+0.45*Math.sin(x*1.3+t*0.9+k*0.8)+0.2*Math.sin(x*3.1-t*0.6+k);q=P(x,y,z);if(!q)continue;if(first){g.moveTo(q[0],q[1]);first=0;}else g.lineTo(q[0],q[1]);}
q=P(0,0.6,z);g.strokeStyle=rgba(COL[k],q?fog(q[2],a0,b0):0.5);g.lineWidth=5;g.stroke();}
}"""

OBRIGADO = """/* Superfície em onda: malha de pontos com altura senoidal, cor por altura */
var BLUE=[150,165,255],CYAN=[11,244,227],NX=72,NZ=34,i,j;
cam.fov=38;cam.dist=7.5;cam.pitch=0.42;cam.cy=0.7;
function draw(t){
cam.yaw=Math.sin(t*0.05)*0.25;var a0=cam.dist-4,b0=cam.dist+5;
for(j=0;NZ>j;j++){var z=-3.4+j*(6.8/(NZ-1));for(i=0;NX>i;i++){var x=-6.4+i*(12.8/(NX-1));
var y=0.32*Math.sin(x*0.8+t*0.7)+0.22*Math.cos(z*1.25+t*0.55)+0.12*Math.sin((x+z)*1.6-t*0.9);
var q=P(x,y,z);if(!q)continue;var k=Math.max(0,Math.min(1,(y+0.45)/0.7)),al=fog(q[2],a0,b0);
g.fillStyle=rgba(mix(BLUE,CYAN,k),al);g.beginPath();g.arc(q[0],q[1],0.03*q[3],0,6.2832);g.fill();}}
}"""
