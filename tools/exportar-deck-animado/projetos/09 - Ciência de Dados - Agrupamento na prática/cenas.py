"""Cenas 3D (x-embed) do deck 09: capa, divisórias e encerramento.

Mesmo preâmbulo dos decks anteriores (câmera, névoa, `start`). Sem `<` nem `&` no JS.
"""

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
var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches,t0=performance.now();
function frame(now){var t=Math.max(0,(now-t0)/1000);g.clearRect(0,0,W,H);draw(t);requestAnimationFrame(frame);}
function start(still){if(reduce){g.clearRect(0,0,W,H);draw(still);}else requestAnimationFrame(frame);}
"""

# K-means de verdade, calculado no próprio embed: devolve o histórico de centróides
KM = """function near(p,C){var b=0,bd=1e9,k;for(k=0;C.length>k;k++){var s=0,j;for(j=0;p.length>j;j++){var e=p[j]-C[k][j];s+=e*e;}if(bd>s){bd=s;b=k;}}return b;}
function kmeans(pts,C){var HS=[C],it,i,k,j;for(it=0;25>it;it++){C=HS[HS.length-1];var S=[],N=[],M=[],mv=0;for(k=0;C.length>k;k++){S.push(C[k].map(function(){return 0;}));N.push(0);}
for(i=0;pts.length>i;i++){var a=near(pts[i],C);for(j=0;pts[i].length>j;j++)S[a][j]+=pts[i][j];N[a]++;}
for(k=0;C.length>k;k++){var m=C[k].slice();if(N[k])for(j=0;m.length>j;j++)m[j]=S[k][j]/N[k];for(j=0;m.length>j;j++)mv+=Math.abs(m[j]-C[k][j]);M.push(m);}
if(0.0005>mv)break;HS.push(M);}return HS;}
function lerp(a,b,k){return a.map(function(v,j){return v+(b[j]-v)*k;});}
"""


def embed(left, top, w, h, corpo, still=4):
    return (f'<x-embed style="position:absolute;left:{left}px;top:{top}px;width:{w}px;height:{h}px">'
            + PRE + corpo + f"\nstart({still});\n</script></x-embed>")


# ------------------------------------------------------------------ capa
CAPA = KM + """/* K-means em 3D: 160 clientes em quatro nuvens. Os quatro centróides (losangos) partem de clientes sorteados; a cada etapa, cada cliente pega a cor do centróide mais perto e o centróide vai para a média do seu grupo, até parar de mexer. Depois recomeça. */
var R=rnd(9),pts=[],i,k,C0=[[-1.7,0.9,-0.7],[1.6,1.1,0.7],[0.3,-0.9,1.7],[-0.2,-1.0,-1.6]];
for(i=0;160>i;i++){var o=C0[i%4];pts.push([o[0]+0.48*gauss(R),o[1]+0.48*gauss(R),o[2]+0.48*gauss(R)]);}
var HS=kmeans(pts,[pts[0].slice(),pts[4].slice(),pts[1].slice(),pts[2].slice()]),NS=HS.length,ST=1.9,T0=1.4,CYC=T0+NS*ST+3.2;
var COL=[[11,244,227],[255,255,255],[255,184,77],[160,174,255]],GR=[205,210,235];
cam.fov=36;cam.dist=9.2;cam.pitch=0.32;cam.cy=0.56;
function draw(t){cam.yaw=0.5+Math.sin(t*0.09)*0.6;var u=t%CYC,a0=cam.dist-3.5,b0=cam.dist+3.5,L=[],s=Math.floor((u-T0)/ST),f=0,q;
if(0>s)s=-1;if(s>NS-1)s=NS-1;if(s>=0)f=Math.min(1,((u-T0)-s*ST)/ST);
var C=s>=0?HS[s]:HS[0],CN=s>=0?HS[Math.min(s+1,NS-1)]:HS[0],mvk=sm((f-0.5)/0.4),CC=[];
for(k=0;4>k;k++)CC.push(lerp(C[k],CN[k],mvk));
var cin=s>=0?(s==0?sm(f/0.3):1):0,lin=s>=0?Math.max(0,1-Math.abs(f-0.25)/0.25):0;
for(i=0;pts.length>i;i++){var p=pts[i],a=near(p,C);q=P(p[0],p[1]+0.03*Math.sin(t*1.3+i),p[2]);if(q)L.push([q[2],0,q,mix(GR,COL[a],cin),P(CC[a][0],CC[a][1],CC[a][2])]);}
for(k=0;4>k;k++){q=P(CC[k][0],CC[k][1],CC[k][2]);if(q)L.push([q[2]-0.01,1,q,COL[k]]);}
L.sort(function(x,z){return z[0]-x[0];});
for(i=0;L.length>i;i++){var e=L[i],al=fog(e[0],a0,b0),r=Math.max(3,0.055*e[2][3]);
if(e[1]){var rr=r*2.6;g.fillStyle=rgba(e[3],1);g.strokeStyle='rgba(18,23,40,0.9)';g.lineWidth=4;g.beginPath();g.moveTo(e[2][0],e[2][1]-rr);g.lineTo(e[2][0]+rr,e[2][1]);g.lineTo(e[2][0],e[2][1]+rr);g.lineTo(e[2][0]-rr,e[2][1]);g.closePath();g.fill();g.stroke();}
else{if(lin>0.02){g.strokeStyle=rgba(e[3],al*0.35*lin);g.lineWidth=1.5;seg(e[2],e[4]);}g.fillStyle=rgba(e[3],al);g.beginPath();g.arc(e[2][0],e[2][1],r,0,6.2832);g.fill();}}
g.fillStyle='rgba(11,244,227,1)';g.font='600 34px Arial, sans-serif';
g.fillText(s>=0?'K-means: etapa '+(s+1)+' de '+NS:'K-means: 4 centróides sorteados',W*0.08,H*0.07);
g.fillStyle='rgba(220,225,255,0.85)';g.font='500 26px Arial, sans-serif';
g.fillText(s==NS-1?'os centróides pararam: convergiu':'cada cliente vai ao centróide mais perto',W*0.08,H*0.07+40);
}"""

# ------------------------------------------------------------------ 01 introdução
INTRO = """/* Sem rótulos: 120 clientes espalhados se juntam sozinhos em quatro grupos (cores) e depois se espalham de novo */
var R=rnd(4),pts=[],i,C0=[[-1.6,0.8,-0.9],[1.5,1.0,0.8],[0.4,-0.9,1.6],[-0.3,-1.0,-1.5]];
for(i=0;120>i;i++){var o=C0[i%4];pts.push({a:[-2.6+5.2*R(),-1.8+3.6*R(),-2.4+4.8*R()],b:[o[0]+0.42*gauss(R),o[1]+0.42*gauss(R),o[2]+0.42*gauss(R)],k:i%4,ph:R()*6.28});}
var COL=[[11,244,227],[255,255,255],[255,184,77],[160,174,255]],GR=[205,210,235];
cam.fov=36;cam.dist=9.6;cam.pitch=0.3;cam.cy=0.55;
function draw(t){cam.yaw=-0.4+Math.sin(t*0.08)*0.5;var u=t%11,m=sm((u-1.5)/2.6)*(1-sm((u-8)/2.4)),a0=cam.dist-3.5,b0=cam.dist+3.5,L=[],q,k;
for(i=0;pts.length>i;i++){var p=pts[i],x=lerp3(p.a,p.b,m);q=P(x[0],x[1]+0.04*Math.sin(t+p.ph),x[2]);if(q)L.push([q[2],q,mix(GR,COL[p.k],sm((m-0.5)/0.5))]);}
L.sort(function(x,z){return z[0]-x[0];});
for(k=0;L.length>k;k++){var e=L[k],al=fog(e[0],a0,b0),r=Math.max(3,0.06*e[1][3]);g.fillStyle=rgba(e[2],al);g.beginPath();g.arc(e[1][0],e[1][1],r,0,6.2832);g.fill();}
g.fillStyle='rgba(11,244,227,1)';g.font='600 34px Arial, sans-serif';g.fillText(m>0.9?'4 grupos, sem nenhum rótulo':'Quem se parece com quem?',W*0.06,H*0.08);
}
function lerp3(a,b,k){return [a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k];}"""

# ------------------------------------------------------------------ 02 k-means (chão com quiosques)
KMEANS = KM + """/* K-means no chão: 90 clientes na areia e 3 quiosques (hastes ciano). Cada cliente liga no quiosque mais perto; cada quiosque anda para o meio dos seus clientes, até parar */
var R=rnd(17),pts=[],i,k,C0=[[-1.9,-0.6],[1.6,-0.9],[0.1,1.3]];
for(i=0;90>i;i++){var o=C0[i%3];pts.push([o[0]+0.55*gauss(R),o[1]+0.5*gauss(R)]);}
var HS=kmeans(pts,[[-0.4,-1.4],[0.2,-1.2],[0.5,-1.6]]),NS=HS.length,ST=1.8,CYC=1+NS*ST+3;
var COL=[[11,244,227],[255,255,255],[255,184,77]];
cam.fov=36;cam.dist=9;cam.pitch=0.75;cam.cy=0.56;
function draw(t){cam.yaw=Math.sin(t*0.1)*0.35;var u=t%CYC,s=Math.floor((u-1)/ST),f=0,q,q2,a0=cam.dist-3.5,b0=cam.dist+3.5;
if(0>s)s=0;if(s>NS-1)s=NS-1;f=Math.min(1,Math.max(0,((u-1)-s*ST)/ST));
var C=HS[s],CN=HS[Math.min(s+1,NS-1)],mv=sm((f-0.5)/0.4),CC=[];for(k=0;3>k;k++)CC.push(lerp(C[k],CN[k],mv));
g.strokeStyle='rgba(255,255,255,0.12)';g.lineWidth=1.5;for(k=0;9>k;k++){seg(P(-3.2+k*0.8,0,-2.4),P(-3.2+k*0.8,0,2.4));}for(k=0;7>k;k++){seg(P(-3.2,0,-2.4+k*0.8),P(3.2,0,-2.4+k*0.8));}
for(i=0;pts.length>i;i++){var p=pts[i],a=near(p,C);q=P(p[0],0,p[1]);q2=P(CC[a][0],0,CC[a][1]);if(q){var al=fog(q[2],a0,b0);g.strokeStyle=rgba(COL[a],0.28*al);g.lineWidth=1.5;seg(q,q2);g.fillStyle=rgba(COL[a],al);g.beginPath();g.arc(q[0],q[1],Math.max(3,0.05*q[3]),0,6.2832);g.fill();}}
for(k=0;3>k;k++){q=P(CC[k][0],0,CC[k][1]);q2=P(CC[k][0],1.1+0.05*Math.sin(t*2+k),CC[k][1]);if(q)if(q2){g.strokeStyle=rgba(COL[k],1);g.lineWidth=5;seg(q,q2);var rr=0.09*q2[3];g.fillStyle=rgba(COL[k],1);g.strokeStyle='rgba(18,23,40,0.9)';g.lineWidth=4;g.beginPath();g.moveTo(q2[0],q2[1]-rr);g.lineTo(q2[0]+rr,q2[1]);g.lineTo(q2[0],q2[1]+rr);g.lineTo(q2[0]-rr,q2[1]);g.closePath();g.fill();g.stroke();}}
g.fillStyle='rgba(11,244,227,1)';g.font='600 34px Arial, sans-serif';g.fillText('Etapa '+(s+1)+' de '+NS+(s==NS-1?': parou, convergiu':''),W*0.06,H*0.08);
g.fillStyle='rgba(220,225,255,0.85)';g.font='500 26px Arial, sans-serif';g.fillText('atribuir ao mais perto, depois ir para o meio',W*0.06,H*0.08+40);
}"""

# ------------------------------------------------------------------ 03 outros algoritmos (dendrograma 3D)
def dendro(merges, folhas_x, folhas_cor):
    """merges: lista [a, b, altura] no formato do scipy; folhas_x: posição de cada folha."""
    import json
    return """/* Dendrograma em 3D: 16 clientes na base; a cada passo, os dois grupos mais parecidos se juntam (a altura é a distância). Com a árvore pronta, o plano ciano corta em 4 grupos. Depois recomeça */
var MG=""" + json.dumps(merges) + """,FX=""" + json.dumps(folhas_x) + """,FC=""" + json.dumps(folhas_cor) + """,i,k;
var COL=[[11,244,227],[255,255,255],[255,184,77],[160,174,255]],NL=FX.length,X=FX.slice(),Y=[],HM=MG[MG.length-1][2];
for(i=0;NL>i;i++)Y.push(0);for(i=0;MG.length>i;i++){X.push((X[MG[i][0]]+X[MG[i][1]])/2);Y.push(MG[i][2]);}
cam.fov=36;cam.dist=9.5;cam.pitch=0.22;cam.cy=0.62;
function hy(h){return 2.6*h/HM;}
function draw(t){cam.yaw=-0.55+Math.sin(t*0.1)*0.45;var u=t%(MG.length*0.7+6),n=Math.max(0,Math.min(MG.length,Math.floor((u-0.8)/0.7)+1)),q,q2,z;
var cut=sm((u-(MG.length*0.7+1.4))/0.8)*(1-sm((u-(MG.length*0.7+5))/0.6));
for(z=-0.6;0.7>z;z+=0.6){g.lineWidth=4;
for(i=0;n>i;i++){var a=MG[i][0],b=MG[i][1],h=hy(MG[i][2]);g.strokeStyle=rgba(i==n-1?COL[0]:[220,225,255],0.4+0.4*(z==0?1:0));
seg(P(X[a]-2.6,hy(Y[a]),z),P(X[a]-2.6,h,z));seg(P(X[b]-2.6,hy(Y[b]),z),P(X[b]-2.6,h,z));seg(P(X[a]-2.6,h,z),P(X[b]-2.6,h,z));}}
for(i=0;NL>i;i++){q=P(X[i]-2.6,0,0);if(q){g.fillStyle=rgba(COL[FC[i]],1);g.beginPath();g.arc(q[0],q[1],Math.max(5,0.09*q[3]),0,6.2832);g.fill();}}
if(cut>0.01){var hc=hy(MG[MG.length-4][2]*0.55+MG[MG.length-3][2]*0.45);g.fillStyle='rgba(11,244,227,'+(0.18*cut).toFixed(3)+')';
var c1=P(-3,hc,-1.2),c2=P(3,hc,-1.2),c3=P(3,hc,1.2),c4=P(-3,hc,1.2);if(c1)if(c2)if(c3)if(c4){g.beginPath();g.moveTo(c1[0],c1[1]);g.lineTo(c2[0],c2[1]);g.lineTo(c3[0],c3[1]);g.lineTo(c4[0],c4[1]);g.closePath();g.fill();g.strokeStyle='rgba(11,244,227,'+cut.toFixed(3)+')';g.lineWidth=3;g.stroke();}}
g.fillStyle='rgba(11,244,227,1)';g.font='600 34px Arial, sans-serif';g.fillText(cut>0.5?'O corte dá 4 grupos':(n>0?'Junção '+n+' de '+MG.length:NL+' clientes, cada um sozinho'),W*0.06,H*0.08);
g.fillStyle='rgba(220,225,255,0.85)';g.font='500 26px Arial, sans-serif';g.fillText('junta os dois grupos mais parecidos',W*0.06,H*0.08+40);
}"""


# ------------------------------------------------------------------ 04 na prática (silhueta em 3D)
def silhueta3d(valores):
    import json
    return """/* Silhueta em 3D, números da base da aula: uma coluna para cada k de 2 a 8. As colunas sobem na chegada; a de k = 4 (a maior) fica em ciano e pulsa */
var V=""" + json.dumps([round(v, 3) for v in valores]) + """,i;
cam.fov=36;cam.dist=10;cam.pitch=0.42;cam.cy=0.64;
var CY=[11,244,227],WH=[220,225,255];
function box(x,h,w,col,al){var p=[[x-w,0,-w],[x+w,0,-w],[x+w,0,w],[x-w,0,w]],f=[],k;
for(k=0;4>k;k++){f.push(P(p[k][0],0,p[k][2]));f.push(P(p[k][0],h,p[k][2]));}
for(k=0;8>k;k++)if(!f[k])return;
var faces=[[0,2,4,6],[1,3,5,7],[0,1,3,2],[2,3,5,4],[4,5,7,6],[6,7,1,0]],sh=[0.55,1,0.8,0.7,0.85,0.75];
for(k=0;6>k;k++){var F=faces[k];g.fillStyle=rgba(mix([18,30,120],col,sh[k]),al);g.beginPath();g.moveTo(f[F[0]][0],f[F[0]][1]);g.lineTo(f[F[1]][0],f[F[1]][1]);g.lineTo(f[F[2]][0],f[F[2]][1]);g.lineTo(f[F[3]][0],f[F[3]][1]);g.closePath();g.fill();}}
function draw(t){cam.yaw=-0.5+Math.sin(t*0.12)*0.4;var gr=sm((t-0.4)/1.6),k,q;
g.strokeStyle='rgba(255,255,255,0.14)';g.lineWidth=1.5;for(k=0;5>k;k++){seg(P(-3.3,k*0.7,-0.5),P(3.3,k*0.7,-0.5));}
var ord=[0,1,2,3,4,5,6];ord.sort(function(a,b){return Math.abs(b-3)-Math.abs(a-3);});
for(k=0;7>k;k++){i=ord[k];var x=-2.7+i*0.9,h=gr*V[i]*4.6*(i==2?1+0.03*Math.sin(t*2.4):1);box(x,h,0.3,i==2?CY:WH,i==2?1:0.85);
q=P(x,h+0.25,0);if(q){g.fillStyle=i==2?'rgba(11,244,227,1)':'rgba(220,225,255,0.9)';g.font=(i==2?'700 ':'600 ')+'26px Arial, sans-serif';g.textAlign='center';g.fillText(V[i].toFixed(3).replace('.',','),q[0],q[1]);}
q=P(x,-0.35,0.4);if(q){g.fillStyle='rgba(220,225,255,0.9)';g.font='600 26px Arial, sans-serif';g.fillText('k='+(i+2),q[0],q[1]);}}
g.textAlign='left';g.fillStyle='rgba(11,244,227,1)';g.font='600 34px Arial, sans-serif';g.fillText('Silhueta para k de 2 a 8',W*0.06,H*0.08);
g.fillStyle='rgba(220,225,255,0.85)';g.font='500 26px Arial, sans-serif';g.fillText('o pico é k = 4: quatro tipos de cliente',W*0.06,H*0.08+40);
}"""


# ------------------------------------------------------------------ 05 encerramento e obrigado (iguais ao deck 08)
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
