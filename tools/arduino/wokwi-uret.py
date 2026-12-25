import json, re, math
D = json.load(open('/private/tmp/claude-501/s/638696524125/scratchpad/wokwi/dump.json'))
S = 1.25  # wokwi px (96 dpi) -> bizim px (2,54 mm = 12 px)
CFG = {  # bizim tip: (wokwi etiketi, {bizim pin: wokwi pin}, ayna serbest mi)
 "servo": ("servo", {"SIG":"PWM","VCC":"V+","GND":"GND"}, False),
 "buzzer": ("buzzer", {"P":"2","N":"1"}, True),
 "passivebuzzer": ("buzzer", {"P":"2","N":"1"}, True),
 "hcsr04": ("hc-sr04", {"VCC":"VCC","TRIG":"TRIG","ECHO":"ECHO","GND":"GND"}, False),
 "dht22": ("dht22", {"VCC":"VCC","DATA":"SDA","NC":"NC","GND":"GND"}, False),
 "led": ("led", {"A":"A","K":"C"}, True),
 "pot": ("potentiometer", {"A":"GND","W":"SIG","B":"VCC"}, False),
 "pir": ("pir-motion-sensor", {"VCC":"VCC","OUT":"OUT","GND":"GND"}, False),
 "mpu6050": ("mpu6050", {p:p for p in ["VCC","GND","SCL","SDA","XDA","XCL","AD0","INT"]}, False),
 "hx711": ("hx711", {p:p for p in ["GND","DT","SCK","VCC"]}, False),
 "flame": ("flame-sensor", {"VCC":"VCC","GND":"GND","DO":"DOUT","AO":"AOUT"}, False),
 "mq2": ("gas-sensor", {"VCC":"VCC","GND":"GND","DO":"DOUT","AO":"AOUT"}, False),
 "mq135": ("gas-sensor", {"VCC":"VCC","GND":"GND","DO":"DOUT","AO":"AOUT"}, False),
 "soundsensor": ("big-sound-sensor", {"VCC":"VCC","GND":"GND","AO":"AOUT","DO":"DOUT"}, False),
}
def num(v):
    m = re.match(r'([\d.]+)(mm)?', v); return float(m.group(1)) * (96/25.4 if m.group(2) else 1)
TR = [(a, m) for m in (False, True) for a in (0, 90, 180, 270)]
def tf(x, y, a, m):
    if m: x = -x
    r = math.radians(a); return (x*math.cos(r) - y*math.sin(r), x*math.sin(r) + y*math.cos(r))
out = {}; report = []
for t, (tag, pm, mirror_ok) in CFG.items():
    d = D[tag]; svg = d['svg']; pins = {p['name']: (p['x']*S, p['y']*S) for p in d['pinInfo']}
    root = re.match(r'<svg[^>]*>', svg, re.S).group(0)
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', root).group(1).replace(',', ' ').split()]
    W = num(re.search(r'\swidth="([^"]+)"', root).group(1)) if re.search(r'\swidth="', root) else d['off'][2]
    H = num(re.search(r'\sheight="([^"]+)"', root).group(1)) if re.search(r'\sheight="', root) else d['off'][3]
    k = W / vb[2]
    best = None
    for a, m in TR:
        if m and not mirror_ok: continue
        P = {o: tf(*pins[w], a, m) for o, w in pm.items()}
        ys = [p[1] for p in P.values()]
        if max(ys) - min(ys) > 1.5: continue
        # gövde pinlerin üstünde mi: svg köşelerinin ortalaması
        cx, cy = tf(W*S/2, H*S/2, a, m)
        if cy > ys[0] - 4: continue
        order = sorted(P, key=lambda o: P[o][0]); xs = [P[o][0] for o in order]
        steps = [(xs[i+1]-xs[i])/12 for i in range(len(xs)-1)]
        err = max(abs(s - round(s)) for s in steps) if steps else 0
        cand = (order != list(pm), m, err, a, order, P)
        if best is None or cand[:3] < best[:3]: best = cand
    if not best or best[2] > 0.2:
        report.append((t, 'UYMADI', best[2] if best else None)); continue
    _, m, err, a, order, P = best
    x0, y0 = P[order[0]]
    newpins = [(o, round((P[o][0]-x0)/12)*12) for o in order]
    # svg iç içeriği: viewBox -> wokwi px -> ölçek -> dönüş/ayna -> ilk pin (0,0)
    inner = svg[len(root):svg.rindex('</svg>')]
    ids = set(re.findall(r'\sid="([^"]+)"', inner))
    for i in ids:
        inner = re.sub(rf'(\sid=")({re.escape(i)})(")', rf'\1wk{t}-\2\3', inner)
        inner = inner.replace(f'#{i}"', f'#wk{t}-{i}"').replace(f'#{i})', f'#wk{t}-{i})')
    fa = ''.join(f' {k2}="{v}"' for k2, v in re.findall(r'\s(font-family|font-size|text-anchor|fill-rule|clip-rule)="([^"]+)"', root))
    g = f'<g transform="translate({-x0:.2f} {-y0:.2f}) rotate({a}) scale({"-" if m else ""}{S*k:.5f} {S*k:.5f}) translate({-vb[0]} {-vb[1]})"{fa}>{inner}</g>'
    cs = [tf(x*S, y*S, a, m) for x, y in ((0,0),(W,0),(0,H),(W,H))]
    xs_ = [c[0]-x0 for c in cs]+[0,newpins[-1][1]]; ys_ = [c[1]-y0 for c in cs]+[0]
    box = {"x": round(min(xs_))-2, "y": round(min(ys_))-2, "w": round(max(xs_)-min(xs_))+4, "h": round(max(ys_)-min(ys_))+6}
    out[t] = {"svg": g, "pins": newpins, "box": box}
    report.append((t, a, 'ayna' if m else '', [p[0] for p in newpins], [p[1] for p in newpins], round(err, 2)))
json.dump(out, open('/private/tmp/claude-501/s/638696524125/scratchpad/wk/parts.json', 'w'))
for r in report: print(*r)
