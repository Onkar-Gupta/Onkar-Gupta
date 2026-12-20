from kit import *
E=94;G=140;GX=170
def sheet(fill,stroke,lc,cls,lcls):
    return (f'<rect class="{cls}" width="16" height="22" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="1.25"/>'
      +''.join(f'<rect class="{lcls}" x="3.5" y="{y}" width="{w}" height="1.8" fill="{lc}"/>' for y,w in((5,9),(9.5,9),(14,5.5))))
css=FADE+'.mv{animation-duration:9s;animation-iteration-count:infinite;animation-timing-function:ease-in-out}'
css+=kf('qa',[(0,'transform:scaleX(0)'),(.4,'transform:scaleX(0);animation-timing-function:steps(35)'),(1.8,'transform:scaleX(1)')])
css+=kf('qb',[(0,'transform:scaleX(0)'),(1.8,'transform:scaleX(0);animation-timing-function:steps(17)'),(2.5,'transform:scaleX(1)')])
css+=kf('se',[(0,'opacity:0;transform:translate(-168px,23px)'),(2.65,'opacity:0;transform:translate(-168px,23px)'),(2.7,'opacity:1;transform:translate(-168px,23px)'),(3.5,'transform:translate(-114px,0)'),(4.2,'transform:translate(-30px,0)'),(4.5,'transform:translate(-30px,0)'),(5.0,'opacity:1;transform:translate(0,0)')])
css+=kf('sg',[(0,'opacity:0;transform:translate(-132px,-23px)'),(2.65,'opacity:0;transform:translate(-132px,-23px)'),(2.7,'opacity:1;transform:translate(-132px,-23px)'),(3.5,'transform:translate(-78px,0)'),(4.3,'opacity:1;transform:translate(0,0)')])
css+=kf('fe',[(0,f'fill:{CARD};stroke:{MUTE}'),(4.2,f'fill:{CARD};stroke:{MUTE}'),(4.7,f'fill:{ORA};stroke:{ORA}')])
css+=kf('fl',[(0,f'fill:{MUTE}'),(4.2,f'fill:{MUTE}'),(4.7,f'fill:{PANEL}')])
css+=kf('ae',[(0,'opacity:0;transform:translateX(-10px)'),(5.0,'opacity:0;transform:translateX(-10px)'),(5.7,'opacity:1;transform:none')])
css+=kf('bar',[(0,'opacity:0;transform:scaleY(0)'),(4.2,'opacity:0;transform:scaleY(0)'),(4.3,'opacity:1;transform:scaleY(0)'),(4.8,'opacity:1;transform:scaleY(1)')])
css+=kf('ag',[(0,'opacity:0;transform:translateX(-10px)'),(4.9,'opacity:0;transform:translateX(-10px)'),(5.6,'opacity:1;transform:none')])
css+='.ca{animation:qa 9s linear infinite}.cb{animation:qb 9s linear infinite}.cl{transform-box:fill-box;transform-origin:left}'
css+='.se{animation:se 9s ease-in-out infinite}.sg{animation:sg 9s ease-in-out infinite}.fe{animation:fe 9s linear infinite}.fl{animation:fl 9s linear infinite}'
css+='.ae{animation:ae 9s ease-out infinite}.ag{animation:ag 9s ease-out infinite}.bar{animation:bar 9s ease-in-out infinite;transform-box:fill-box;transform-origin:center}'
q1='Which HTTP status code do throttled';q2='requests receive?'
w1=width(q1,'m4',13)+6;w2=width(q2,'m4',13)+6
defs=(f'<clipPath id="q1"><rect class="ca cl" x="18" y="12" width="{w1:.0f}" height="20"/></clipPath>'
      f'<clipPath id="q2"><rect class="cb cl" x="18" y="31" width="{w2:.0f}" height="20"/></clipPath>')
p=''
p+=f'<path d="M52 {E}H184" stroke="{LINE}" stroke-width="1.5"/><path d="M52 {G}H{GX}" stroke="{LINE}" stroke-width="1.5"/><path d="M{GX} {G}H200" stroke="{LINE}" stroke-width="1.5" stroke-dasharray="2 6" stroke-linecap="round"/>'
p+=T('eng',54,E-10,'m5',12.5,MUTE)+T('guest',54,G-10,'m5',12.5,MUTE)
p+=f'<path d="M{GX} 62V160" stroke="{MUTE}" stroke-width="1.5" opacity=".55"/>'
# stack
for dx,dy in((6,-6),(3,-3),(0,0)):
    p+=f'<rect x="{16+dx}" y="{106+dy}" width="16" height="22" rx="2" fill="{CARD}" stroke="{MUTE}" stroke-width="1.25"/>'
p+=''.join(f'<rect x="19.5" y="{106+y}" width="{w}" height="1.8" fill="{MUTE}" opacity=".7"/>' for y,w in((5,9),(9.5,9),(14,5.5)))
f=''
f+=f'<g fill="{CREAM}"><g clip-path="url(#q1)">{T(q1,20,27,"m4",13,CREAM)}</g><g clip-path="url(#q2)">{T(q2,20,46,"m4",13,CREAM)}</g></g>'
f+=f'<rect x="12" y="14" width="2" height="34" fill="{ORA}"/>'
f+=f'<g transform="translate(184 {E-11})"><g class="se">{sheet(ORA,ORA,PANEL,"fe","fl")}</g></g>'
f+=f'<g transform="translate({GX-22} {G-11})"><g class="sg">{sheet(CARD,MUTE,MUTE,"","")}</g></g>'
f+=f'<g class="ae">{T("429",212,E+5,"s7",14.5,ORAL)}{T(", with its source",212+width("429","s7",14.5),E+5,"s6",14,CREAM)}</g>'
f+=f'<rect class="bar" x="{GX-2.5}" y="{G-20}" width="5" height="40" rx="1" fill="{CREAM}"/>'
f+=f'<g class="ag">{T("No answer you can access",212,G+5,"s6",14,SOFT)}</g>'
p+=f'<g class="fade">{f}</g>'
print(card('rag','Secure document Q&A','0','forbidden passages retrieved in 480 test runs, down from 240',p,css,defs,'Secure document Q&A: 0 forbidden passages retrieved in 480 test runs, down from 240. A question reaches the eng lane and gets an answer, and the guest lane is stopped at the gate.'))
