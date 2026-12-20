import base64, json, os, sys, time, urllib.request, urllib.error

REPO = os.environ.get('GITHUB_REPOSITORY', 'OncoDocAcademy/Jobs_Adds')
TOKEN = os.environ.get('GITHUB_TOKEN', '')
BOT = os.environ.get('TELEGRAM_BOT_TOKEN', '')
CHAT = os.environ.get('TELEGRAM_CHAT', '@Jobs_adds')

if not BOT:
    print('TELEGRAM_BOT_TOKEN secret is missing'); sys.exit(1)

data = json.load(open('posts.json'))
if isinstance(data, dict):
    posts = data.get('posts', [])
else:
    posts = data; data = {'channel': CHAT, 'posts': posts}

entry = next((p for p in posts if not p.get('posted')), None)
if not entry:
    print('no pending job'); sys.exit(0)
print('picked', entry.get('id'))

text = entry.get('text') or entry.get('caption') or ''
if not text:
    print('entry has no text'); sys.exit(1)

payload = json.dumps({'chat_id': CHAT, 'text': text, 'disable_web_page_preview': False}).encode()
req = urllib.request.Request('https://api.telegram.org/bot' + BOT + '/sendMessage', data=payload,
                             headers={'Content-Type': 'application/json'})
try:
    resp = json.load(urllib.request.urlopen(req, timeout=60))
except urllib.error.HTTPError as e:
    print('telegram error', e.code, e.read().decode()[:500]); sys.exit(1)
print('telegram:', resp.get('ok'), resp.get('result', {}).get('message_id') if resp.get('ok') else resp)
if not resp.get('ok'):
    sys.exit(1)

entry['posted'] = True
entry['posted_at'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
entry['message_id'] = resp['result'].get('message_id')

text_out = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
info = json.load(urllib.request.urlopen(urllib.request.Request(
    'https://api.github.com/repos/' + REPO + '/contents/posts.json',
    headers={'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/vnd.github+json'})))
put = json.dumps({'message': 'Mark job posted: ' + entry.get('id', ''),
                  'content': base64.b64encode(text_out.encode()).decode(), 'sha': info['sha']}).encode()
req = urllib.request.Request('https://api.github.com/repos/' + REPO + '/contents/posts.json', data=put, method='PUT',
                             headers={'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/vnd.github+json',
                                      'Content-Type': 'application/json'})
print('state updated', json.load(urllib.request.urlopen(req)).get('commit', {}).get('sha', '')[:10])
