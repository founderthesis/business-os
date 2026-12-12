"""Usage: python3 -I tools/notion_photo.py <eval_page_id> <photo_url>
Downloads the photo, resizes to 200px, uploads it to Notion, and puts it in a
left column beside the page's first callout (the verdict). Idempotent: skips if
the first block is already a column_list."""
import json, sys, io, urllib.request, uuid
from PIL import Image
PAGE, URL = sys.argv[1].replace('-', ''), sys.argv[2]
H = {'Authorization': 'Bearer dummy', 'Notion-Version': '2022-06-28'}
def call(method, path, body=None):
    h = dict(H, **({'Content-Type': 'application/json'} if body is not None else {}))
    req = urllib.request.Request('https://api.notion.com/v1/' + path, method=method, headers=h,
                                 data=json.dumps(body).encode() if body is not None else None)
    return json.load(urllib.request.urlopen(req))
kids = call('GET', f'blocks/{PAGE}/children?page_size=5')['results']
if kids and kids[0]['type'] == 'column_list':
    print('already has photo column; skipped'); sys.exit(0)
cal = kids[0]
if cal['type'] != 'callout':
    sys.exit('first block is not the verdict callout: ' + cal['type'])
raw = urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})).read()
im = Image.open(io.BytesIO(raw)).convert('RGB')
w, h = im.size; s = min(w, h)
im = im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((200, 200), Image.LANCZOS)
buf = io.BytesIO(); im.save(buf, 'JPEG', quality=90); data = buf.getvalue()
up = call('POST', 'file_uploads', {'filename': 'guest.jpg', 'content_type': 'image/jpeg'})
b = uuid.uuid4().hex
body = (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="guest.jpg"\r\n'
        f'Content-Type: image/jpeg\r\n\r\n').encode() + data + f'\r\n--{b}--\r\n'.encode()
req = urllib.request.Request(f"https://api.notion.com/v1/file_uploads/{up['id']}/send", method='POST',
                             headers=dict(H, **{'Content-Type': f'multipart/form-data; boundary={b}'}), data=body)
assert json.load(urllib.request.urlopen(req))['status'] == 'uploaded'
c = cal['callout']
cl = {'type': 'column_list', 'column_list': {'children': [
    {'type': 'column', 'column': {'width_ratio': 0.22, 'children': [
        {'type': 'image', 'image': {'type': 'file_upload', 'file_upload': {'id': up['id']}}}]}},
    {'type': 'column', 'column': {'width_ratio': 0.78, 'children': [
        {'type': 'callout', 'callout': {'rich_text': c['rich_text'], 'icon': c['icon'], 'color': c['color']}}]}}]}}
call('PATCH', f'blocks/{PAGE}/children', {'children': [cl], 'after': cal['id']})
call('DELETE', f"blocks/{cal['id']}")
print('photo placed')
