import re, sys
from html.parser import HTMLParser
class T(HTMLParser):
    def __init__(s): super().__init__(); s.out=[]; s.skip=0
    def handle_starttag(s,t,a):
        if t in('script','style','noscript','svg','head'): s.skip+=1
        if t in ('p','div','tr','li','h1','h2','h3','h4','br','table','section'): s.out.append('\n')
        if t in ('td','th'): s.out.append(' | ')
        if t=='li': s.out.append('- ')
    def handle_endtag(s,t):
        if t in('script','style','noscript','svg','head'): s.skip=max(0,s.skip-1)
    def handle_data(s,d):
        if not s.skip: s.out.append(d)
for fn in sys.argv[1:]:
    p=T(); p.feed(open(fn,encoding='utf-8',errors='replace').read())
    t=re.sub(r'[ \t]+',' ',''.join(p.out)); t=re.sub(r'\n\s*\n+','\n',t)
    open(fn.rsplit('.',1)[0]+'.txt','w').write(t); print(fn,len(t))
