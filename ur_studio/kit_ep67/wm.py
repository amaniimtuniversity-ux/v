import json, sys, time, subprocess, urllib.request, urllib.parse, os, re

UA = 'UnseenRealityStudio/1.0 (https://unseenreality.example.org; studio@example.org)'


def api(p):
    u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p)
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=90).read())


def search(queries, n=10):
    for q in queries:
        for attempt in range(3):
            try:
                d = api({'action': 'query', 'format': 'json', 'list': 'search',
                         'srnamespace': '6', 'srlimit': str(n), 'srsearch': q})
                print('###', q)
                for r in d['query']['search']:
                    print('   ', r['title'])
                break
            except Exception as e:
                time.sleep(4)
        time.sleep(4)


def get(listfile, outjson):
    """listfile lines: 'Title without File: prefix|outname.jpg'"""
    items = [l.strip().split('|') for l in open(listfile) if l.strip()]
    res = {}
    for t, out in items:
        try:
            d = api({'action': 'query', 'format': 'json', 'prop': 'imageinfo',
                     'iiprop': 'url|size|extmetadata', 'iiurlwidth': '2600',
                     'titles': 'File:' + t})
            p = list(d['query']['pages'].values())[0]
            if 'imageinfo' not in p:
                print('MISS', t); time.sleep(4); continue
            ii = p['imageinfo'][0]
            em = ii.get('extmetadata', {})
            art = re.sub('<[^>]+>', '', em.get('Artist', {}).get('value', '?'))[:90]
            lic = em.get('LicenseShortName', {}).get('value', '?')
            url = ii.get('thumburl') or ii['url']
            r = subprocess.run(['curl', '-sSL', '-A', UA, '-o', f'raw/{out}', '-w', '%{http_code}', url],
                               capture_output=True, text=True)
            sz = os.path.getsize(f'raw/{out}') if os.path.exists(f'raw/{out}') else 0
            print(out, r.stdout, sz, f'{ii["width"]}x{ii["height"]}', '|', lic, '|', art[:50])
            if r.stdout == '200' and sz > 20000:
                res[out] = {'title': t, 'lic': lic, 'artist': art, 'srcw': ii['width'],
                            'srch': ii['height'], 'url': ii['url']}
        except Exception as e:
            print('ERR', t, e)
        time.sleep(6)
    prev = {}
    if os.path.exists(outjson):
        prev = json.load(open(outjson))
    prev.update(res)
    json.dump(prev, open(outjson, 'w'), indent=1)


if __name__ == '__main__':
    if sys.argv[1] == 'search':
        search(sys.argv[2:])
    else:
        get(sys.argv[2], sys.argv[3])
