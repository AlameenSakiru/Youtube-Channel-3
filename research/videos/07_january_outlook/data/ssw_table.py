"""Reads NOAA's table of major sudden stratospheric warmings cell by cell. Keeps events that ERA5 (or, if ERA5 has none, no other product) counts, so nothing is counted twice."""
import re,html,datetime as dt,os
H=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sources','csl-ssw-majorevents.html'),encoding='utf8',errors='replace').read()
T=max(re.findall(r'(?is)<table.*?</table>',H),key=len); rows=[[re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',c))).strip() for c in re.findall(r'(?is)<t[dh][^>]*>(.*?)</t[dh]>',r)] for r in re.findall(r'(?is)<tr.*?</tr>',T)]
head=next(r for r in rows if any('ERA5' in c for c in r)); k=head.index('ERA5'); e=next(i for i,c in enumerate(head) if c.startswith('ENSO')); EV=[]
for r in rows:
    if len(r)==len(head) and re.match(r'^[A-Z]{3} \d{4}$',r[0]):
        m=re.search(r'(\d+)-([A-Z][a-z]{2})-(\d\d)',r[k])
        if m:
            y=int(m[3]); y+=1900 if y>30 else 2000; EV.append((dt.datetime.strptime(f'{m[1]} {m[2]} {y}','%d %b %Y').date(),r[e]))
MID=[x for x in EV if x[0].month in(12,1,2)]
if __name__=='__main__':
    print(head); print('ERA5 events',len(EV),'| December to February',len(MID),'| first',MID[0][0],'last',MID[-1][0]); print([f'{d:%d %b %Y} {s}' for d,s in MID]); print('any in winter 1997-98?',[d for d,_ in EV if dt.date(1997,11,1)<=d<=dt.date(1998,4,1)]); print('rows where ERA5 has no date:',[r[0] for r in rows if len(r)==len(head) and re.match(r'^[A-Z]{3} \d{4}$',r[0]) and not re.search(r'\d+-[A-Z][a-z]{2}-\d\d',r[k])])
