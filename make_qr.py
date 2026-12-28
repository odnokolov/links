"""Generate PNG assets when adding aliases. Requires qrcode 8.x, no Pillow."""
import json, struct, zlib
from pathlib import Path
import qrcode

def chunk(tag, data):
    return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))

def png(url):
    qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, border=4)
    qr.add_data(url)
    rows=qr.get_matrix()
    scale=24
    size=len(rows)*scale
    pixels=b''.join((b'\0'+b''.join((b'\0' if bit else b'\xff')*scale for bit in row))*scale for row in rows)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,0,0,0,0))
            +chunk(b'IDAT',zlib.compress(pixels,9))+chunk(b'IEND',b''))

folder=Path('dist/qr')
folder.mkdir(exist_ok=True)
for key in [*json.loads(Path('site/short.json').read_text()),'links']:
    (folder/(key+'.png')).write_bytes(png('https://odnokolov.com/'+key+'/'))
