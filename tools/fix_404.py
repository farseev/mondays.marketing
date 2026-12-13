#!/usr/bin/env python3
"""Add (or refresh) a redirect in 404.html that rescues broken blog URLs.

Why: related-article links are relative ("../<slug>/index.html"). When a blog page is
opened at a URL without its trailing slash (translation proxies, link previews, some
crawlers), those links resolve to /<lang>/<slug>/ instead of /<lang>/blog/<slug>/ and
the visitor lands on the 404 page. This script embeds the site's current blog slugs and
language codes in 404.html, and sends such visitors to the right article before GA4
records a 404 page view.

Run from the site root after adding or renaming articles:  python3 tools/fix_404.py
"""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
START, END = "<!--404-rescue-->", "<!--/404-rescue-->"

def main():
    blog = os.path.join(ROOT, "blog")
    slugs = sorted(d for d in os.listdir(blog)
                   if os.path.isfile(os.path.join(blog, d, "index.html")))
    langs = sorted(d for d in os.listdir(ROOT)
                   if os.path.isfile(os.path.join(ROOT, d, "blog", "index.html")))
    js = (
        "(function(){var L=%s,S=%s;"
        "var p=location.pathname,s=p.toLowerCase().replace(/\\/index\\.html?$/,'').replace(/\\.html?$/,'');"
        "var g=s.split('/').filter(Boolean),l='';"
        "if(g.length&&L.indexOf(g[0])>-1)l=g.shift()+'/';"
        "var t=null,k=g.length?g[g.length-1]:'';"
        "if(S.indexOf(k)>-1)t='/'+l+'blog/'+k+'/';"
        "else if(g[0]==='blog'||g[0]==='blogs'||g[0]==='insights'||g[0]==='articles')t='/'+l+'blog/';"
        "else if(l&&g.length===0)t='/'+l;"
        "if(t&&t!==p){document.documentElement.style.visibility='hidden';"
        "location.replace(t+location.search+location.hash);}"
        "})();"
    ) % (json.dumps(langs), json.dumps(slugs))
    snippet = "%s<script>%s</script>%s" % (START, js, END)

    path = os.path.join(ROOT, "404.html")
    src = open(path, encoding="utf-8").read()
    if START in src:
        src = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda m: snippet, src, flags=re.S)
    else:
        # Insert right after <meta charset>, before the GA4 tag, so a rescued visit
        # is never counted as a 404.
        src, n = re.subn(r'(<meta charset="utf-8">)', lambda m: m.group(1) + "\n" + snippet, src, count=1)
        if not n:
            sys.exit("404.html: <meta charset> not found")
    open(path, "w", encoding="utf-8").write(src)
    print("404.html: %d slugs, %d languages" % (len(slugs), len(langs)))

if __name__ == "__main__":
    main()
