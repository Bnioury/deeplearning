import urllib.request, json, sys
thread_id = sys.argv[1]
url = f'http://127.0.0.1:8000/consultation/{thread_id}/report'
try:
    resp = urllib.request.urlopen(url)
    print(resp.read().decode())
except Exception as e:
    print('Error:', e)
    if hasattr(e, 'read'):
        try:
            print(e.read().decode())
        except Exception:
            pass
