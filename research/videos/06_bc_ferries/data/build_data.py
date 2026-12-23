"""BC Ferries cancellations: ships-only quarterly series (Commission quarterly reports, Section 3B) and annual by cause (BC Ferries MD&A).
Reads the text of the Commission PDFs saved in ../sources/primary/quarterly_txt; writes CSVs and checks that quarters add up to the published annual totals."""
import re, csv, glob, os
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); S=os.path.join(HERE,'..','sources','primary','quarterly_txt','')
COL=['crew','emergency','safety','terminal_dock','terminal_mech','vessel_maintenance','vessel_mechanical','weather','traffic','other','total']
rows=[]; route=[]
for f in sorted(glob.glob(S+'20*.txt')):
    q=os.path.basename(f)[:7]; L=open(f,errors='replace').read().split('\n')
    i=next((k for k,l in enumerate(L) if 'Section 3B - Quarter Ended' in l),None)
    if i is None: continue
    for l in L[i:i+80]:
        m=re.match(r'\s*((?:\d\d )?[A-Za-z][A-Za-z\- ]*?)\s{2,}([\d,. ]+)$',l)
        if not m: continue
        n=[int(float(x.replace(',',''))) for x in m.group(2).split()]
        if len(n)!=11: continue
        name=m.group(1).strip()
        d=dict(zip(COL,n))
        if q=='2024-06':   # this one report has an extra empty column before 'vessel mechanical'; values sit one place to the right
            d={**d,'vessel_mechanical':n[7],'weather':n[8],'traffic':0,'other':n[9]}
        r=dict(quarter_end=q,line=name,**d)
        (route if name!='Total' else rows).append(r)
        if name=='Total': break
def w(p,R):
    with open(p,'w',newline='') as h: c=csv.DictWriter(h,fieldnames=list(R[0])); c.writeheader(); c.writerows(R)
w('cancellations_by_quarter.csv',rows); w('cancellations_by_quarter_route.csv',route)
T={r['quarter_end']:r['vessel_mechanical'] for r in rows}
print('ships only by quarter:',T)
fy25=sum(T[k] for k in ('2024-06','2024-09','2024-12','2025-03')); fy26=sum(T[k] for k in ('2025-06','2025-09','2025-12','2026-03'))
print('FY2025',fy25,'published 973 ->',fy25==973,'| FY2026',fy26,'published 409 ->',fy26==409)
for r in rows: print(r['quarter_end'],'sum of columns ok' if sum(r[c] for c in COL[:-1])==r['total'] else ('CHECK',sum(r[c] for c in COL[:-1]),r['total']))
R1={r['quarter_end']:r['vessel_mechanical'] for r in route if r['line'].startswith('01 ')}; print('Route 1 ships only:',R1,'FY25',sum(R1[k] for k in ('2024-06','2024-09','2024-12','2025-03')),'(published 535)')
A=[('FY2020',167034,718,308,25,460,1511),('FY2021',162686,872,537,109,476,1994),('FY2022',169259,648,712,522,217,2099),('FY2023',177582,757,648,1163,318,2886),('FY2024',185187,843,660,655,173,2331),('FY2025',196465,1181,1237,189,202,2809),('FY2026',197809,463,715,110,144,1432)]
with open('cancellations_by_year.csv','w',newline='') as h:
    c=csv.writer(h); c.writerow(['fiscal_year_ending_31_march','sailings','weather','mechanical_ships_and_docks','crew','other','total_cancelled','pct_of_sailings']); 
    for a in A: assert sum(a[2:6])==a[6],a; c.writerow([*a,round(100*a[6]/a[1],2)])
print('annual table adds up')
