"""Official pages for the January outlook video. One request per page, 1 s apart; saves HTML and plain text."""
import subprocess,re,html,time,os,sys
UA='DocumentaryResearch/1.0 (one-off document lookup for a documentary; polite, low volume)'
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sources'))
U={'eccc-2026-12-08-winter-outlook':'https://www.canada.ca/en/environment-climate-change/news/2026/12/environment-and-climate-change-canada-presents-winter-seasonal-outlook-very-strong-el-nino-likely-to-bring-milder-temperatures-and-more-climate-ext.html',
'eccc-seasonal-prob':'https://weather.gc.ca/saisons/prob_e.html','eccc-seasonal-index':'https://weather.gc.ca/saisons/index_e.html',
'cpc-enso-disc':'https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml',
'cpc-30day-disc':'https://www.cpc.ncep.noaa.gov/products/predictions/long_range/fxus07.html','cpc-90day-disc':'https://www.cpc.ncep.noaa.gov/products/predictions/long_range/fxus05.html',
'cpc-oni':'https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/ensostuff/ONI_v5.php','cpc-roni':'https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt',
'climategov-pv-blog':'https://www.climate.gov/news-features/blogs/polar-vortex','csl-ssw-majorevents':'https://csl.noaa.gov/groups/csl8/sswcompendium/majorevents.html',
'eccc-winter-2024-bulletin':'https://www.canada.ca/en/environment-climate-change/services/climate-change/science-research-data/climate-trends-variability/trends-variations/winter-2024-bulletin.html'}
def text(t):
    t=re.sub(r'(?is)<(script|style|noscript|svg).*?</\1>',' ',t); t=re.sub(r'(?i)</(p|h\d|li|div|tr|td|th)>|<br ?/?>','\n',t); t=html.unescape(re.sub(r'<[^>]+>',' ',t)); return '\n'.join(x for x in (re.sub(r'\s+',' ',l).strip() for l in t.split('\n')) if x)
for n,u in U.items():
    if len(sys.argv)>1 and sys.argv[1] not in n: continue
    cmd=['curl','-sSL','-m','25','-A',UA,'-o',n+'.html','-w','%{http_code} %{size_download}',u]; r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode==92: r=subprocess.run(cmd[:1]+['--http1.1']+cmd[1:],capture_output=True,text=True)   # one plain HTTP/1.1 try when HTTP/2 breaks
    if not os.path.exists(n+'.html'): print(n,'NOT SAVED',r.stderr[:150],flush=True); continue
    t=text(open(n+'.html',encoding='utf8',errors='replace').read()); open(n+'.txt','w').write(t); print(n,r.stdout,len(t),r.stderr[:120],flush=True); time.sleep(1)
