from kit import *
S=lambda a,b:a
rows=[ # advert baseline, text lines, highlight top/bottom, json
 (30,['Machine Learning Engineer'],'s6',12.5,14,38),
 (74,['Location: Leeds'],'s4',13,59,81),
 (102,['Salary: £54k - £64k'],'s4',13,87,109),
 (130,None,'s4',13,115,153)]
vis=wrap('Visa support available for some roles.','s4',13,176)
print(vis,0)
T0,T1=1.0,6.0; Y0,Y1=12,158
ts=lambda y:T0+(y-Y0)/(Y1-Y0)*(T1-T0)
css=FADE
css+=kf('scan',[(0,'opacity:0;transform:translateY(0)'),(T0,'opacity:1;transform:translateY(0)'),(T1,'opacity:1;transform:translateY(%dpx)'%(Y1-Y0)),(T1+.01,'opacity:0;transform:translateY(%dpx)'%(Y1-Y0))])
css+='.scan{animation:scan 9s linear infinite}'
jb=[(30,['"title": "Machine','Learning Engineer"'],14,52),(74,['"location": "Leeds"'],58,82),(102,['"salary_min": 54000'],86,110),(130,['"sponsorship": "unclear"'],114,138)]
for i,(r,j) in enumerate(zip(rows,jb)):
    t=ts(r[4]+1)
    css+=kf(f'h{i}',[(0,'opacity:0'),(t,'opacity:0'),(t+.3,'opacity:1')])
    css+=kf(f't{i}',[(0,f'fill:{MUTE}'),(t,f'fill:{MUTE}'),(t+.3,f'fill:{CREAM}')])
    css+=kf(f'j{i}',[(0,'opacity:0;transform:translateX(26px)'),(t+.25,'opacity:0;transform:translateX(26px)'),(t+.95,'opacity:1;transform:none')])
    css+=f'.h{i}{{animation:h{i} 9s ease-out infinite}}.t{i}{{animation:t{i} 9s ease-out infinite}}.j{i}{{animation:j{i} 9s cubic-bezier(.2,.7,.2,1) infinite}}'
p=f'<rect x="8" y="8" width="190" height="152" rx="6" fill="{CARD}" stroke="{LINE}"/><path d="M202 14V154" stroke="{LINE}"/>'
a=''
for i,r in enumerate(rows):
    lines=r[1] or vis
    a+=f'<rect class="h{i}" x="12" y="{r[4]}" width="182" height="{r[5]-r[4]}" rx="3" fill="{ORA}" fill-opacity=".22"/>'
    for k,l in enumerate(lines): a+=T(l,16,r[0]+k*17,r[2],r[3],CREAM,extra=f'class="t{i}"')
for i,(y,ls,top,bot) in enumerate(jb):
    g=f'<rect x="206" y="{top}" width="202" height="{bot-top}" rx="5" fill="{CARD}" stroke="{LINE}"/>'
    for k,l in enumerate(ls):
        if ':' in l and k==0:
            key,val=l.split(': ',1); g+=T(key+': ',214,y+k*17,'m4',12.5,MUTE)+T(val,214+width(key+': ','m4',12.5),y+k*17,'m4',12.5,CREAM)
        else: g+=T(l,228,y+k*17,'m4',12.5,CREAM)
    a+=f'<g class="j{i}">{g}</g>'
a+=f'<rect class="scan" x="12" y="{Y0}" width="184" height="1.75" fill="{ORAL}" opacity="0"/>'
p+=f'<g class="fade">{a}</g>'
print(card('scout','Sponsor Scout','0.99','field accuracy after fine-tuning, up from 0.74 (50 synthetic adverts)',p,css,'','Sponsor Scout: 0.99 field accuracy after fine-tuning, up from 0.74 (50 synthetic adverts). A job advert is scanned line by line into JSON fields.'))
