"""Replace the placeholder domain in index.html, sitemap.xml and robots.txt.
Usage: python3 set_domain.py https://your-domain.com"""
import sys,os
u=sys.argv[1].rstrip('/'); d=os.path.dirname(os.path.abspath(__file__))
for f in ['index.html','sitemap.xml','robots.txt']:
    p=os.path.join(d,f); s=open(p,encoding='utf8').read().replace('https://YOUR-DOMAIN',u); open(p,'w',encoding='utf8').write(s)
print('Domain set to',u)
