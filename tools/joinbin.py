"""joins several .bin files of parts into one. usage: joinbin.py out.bin in.bin..."""
import sys, json
hd, bl, off = {}, [], 0
for f in sys.argv[2:]:
    b = open(f, 'rb').read(); n = int.from_bytes(b[:4], 'little'); h = json.loads(b[4:4 + n]); d = b[4 + n:]
    for k, v in h.items(): s = v['v'] * 20 + v['i'] * 4; hd[k] = {**v, 'o': off}; bl.append(d[v['o']:v['o'] + s]); off += s
j = json.dumps(hd, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(sys.argv[1], 'wb').write(len(j).to_bytes(4, 'little') + j + b''.join(bl)); print(len(hd), 'parts', off)
