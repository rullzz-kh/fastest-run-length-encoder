import os

inp = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
outp = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
name = os.listdir(inp)[0]
with open(inp + '/' + name, 'rb') as f:
    data = f.read()
if data[-1:] == b'\n':
    data = data[:-1]
    if data[-1:] == b'\r':
        data = data[:-1]

n = len(data)
result = None
if n >= 20000:
    sample = data[:8192]
    x = int.from_bytes(sample, 'little')
    zeros = (x ^ (x >> 8)).to_bytes(len(sample), 'little')[:-1].count(0)
    density = zeros / (len(sample) - 1)
    if density > 0.97:
        from itertools import groupby
        out = bytearray()
        append = out.append
        for ch, g in groupby(data):
            append(ch)
            c = len(list(g))
            if c < 10:
                append(48 + c)
            else:
                out += str(c).encode()
        result = bytes(out)
    elif density < 0.10:
        out = bytearray(2 * n)
        out[0::2] = data
        out[1::2] = b'1' * n
        x = int.from_bytes(data, 'little')
        diff = (x ^ (x >> 8)).to_bytes(n, 'little')
        find = diff.find
        i = find(0)
        if i == -1 or i >= n - 1:
            result = bytes(out)
        else:
            parts = []
            append = parts.append
            mv = memoryview(out)
            pos = 0
            while i < n - 1:
                j = i
                while j + 1 < n - 1 and diff[j + 1] == 0:
                    j += 1
                append(mv[pos:2 * i])
                append(data[i:i + 1] + str(j + 2 - i).encode())
                pos = 2 * (j + 2)
                i = find(0, j + 1)
                if i == -1:
                    break
            append(mv[pos:])
            result = b''.join(parts)

if result is None:
    if not data:
        result = b''
    else:
        out = bytearray()
        append = out.append
        prev = data[0]
        c = 1
        for ch in data[1:]:
            if ch == prev:
                c += 1
            else:
                append(prev)
                if c < 10:
                    append(48 + c)
                else:
                    out += str(c).encode()
                prev = ch
                c = 1
        append(prev)
        if c < 10:
            append(48 + c)
        else:
            out += str(c).encode()
        result = bytes(out)

with open(outp + '/' + name.rsplit('.', 1)[0] + '.out', 'wb') as f:
    f.write(result + b'\n')
