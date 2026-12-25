/**
 * Devre belgesi üretici yardımcıları (MakersHub Studio simülatörü için).
 * Bu dosya esbuild ile paketlenip node'da çalışır (bkz. build.mjs); MakerLab kaynağını yalnızca OKUR.
 */
import { CATALOG, pinWorld, rotatePoint, pinDef } from "MAKERLAB/circuit/catalog";

export const RED = "#ff4d4d", BLK = "#3d3d3d", BLU = "#4da3ff", YEL = "#ffd23f", GRN = "#5ecb8f", ORG = "#ff8a30", WHT = "#e8e8e8";

export interface PlugSpec { id: string; type: string; pin: string; props?: Record<string, any>; rotation?: 0 | 90 | 180 | 270 }

/** Referans biçimi: "uno.D13", "bb.a10", "led1.A" */
/** Gerçek pin sırasına geçilen modüllerin ESKİ (simülatörün önceki) pin sırası. */
const OLD_ORDER: Record<string, string[]> = {
  rc522: ["3V3", "RST", "GND", "MISO", "MOSI", "SCK", "SDA"], ds3231: ["VCC", "GND", "SCL", "SDA"], neo6m: ["VCC", "GND", "TX", "RX"],
  hc05: ["VCC", "GND", "TXD", "RXD"], hmc5883l: ["VCC", "GND", "SCL", "SDA"], mpu6050: ["VCC", "GND", "SCL", "SDA", "AD0"],
  hx711: ["VCC", "GND", "DT", "SCK"], mq2: ["VCC", "GND", "AO", "DO"], mq135: ["VCC", "GND", "AO", "DO"], rainsensor: ["VCC", "GND", "AO", "DO"],
  flame: ["VCC", "GND", "AO", "DO"], servo: ["SIG", "VCC", "GND"], dht22: ["VCC", "DATA", "GND"], soundsensor: ["VCC", "GND", "AO", "DO"], pn532: ["VCC", "GND", "SDA", "SCL", "IRQ", "RST"], as608: ["VCC", "GND", "TX", "RX"],
};

const KEEP_LEFT = new Set(["dht22", "soundsensor"]);
/** Kablosuyla breadboard üstüne kaldırılan parçalar: gövde kutusu (ilk pine göre sol/sağ), pin sırası, kablo renkleri. */
const LIFT: Record<string, { l: number; r: number; pins: string[]; colors: string[] }> = {
  servo: { l: -65, r: 88, pins: ["SIG", "VCC", "GND"], colors: [ORG, RED, BLK] },
  hcsr04: { l: -91, r: 126, pins: ["VCC", "TRIG", "ECHO", "GND"], colors: [RED, YEL, GRN, BLK] },
};

export class Builder {
  comps: any[] = [];
  wires: any[] = [];
  private wn = 0;
  readonly bbc: any;
  constructor(opts: { bbX?: number; noUno?: boolean } = {}) {
    if (!opts.noUno) this.comps.push(this.raw("uno", "uno", 24, 24));
    this.bbc = this.raw("bb", "breadboard", opts.bbX ?? 360, 24);
    this.comps.push(this.bbc);
  }
  raw(id: string, type: string, x: number, y: number, props: any = {}, rotation = 0) {
    return { id, type, x, y, rotation, props: { ...(CATALOG as any)[type].defaultProps, ...props } };
  }
  /** Bileşeni serbest (breadboard dışı) bir konuma koyar */
  free(id: string, type: string, x: number, y: number, props: any = {}, rotation = 0) {
    this.comps.push(this.raw(id, type, x, y, props, rotation));
  }
  /** 2×4 başlıklı modül (nRF24L01, ESP-01) breadboard'a takılamaz: kartı deliklerin üstünde serbest bırakır ve eski
   *  tek sıra yerleşimdeki her pini kendi deliğine (a satırı) dişi-erkek kabloyla bağlar. */
  /** Servo ve HC-SR04 gerçek boyda çizilir, breadboard'da komşularının üstüne biner: gövde breadboard'un üstünde durur,
   *  kablolar eski deliklere gider (pin sırası korunur). Kaldırılan parçalar üst üste binmesin diye sağa kaydırılır. */
  private lifted: [number, number][] = [];
  liftCable(hole: string, c: PlugSpec) {
    const L = LIFT[c.type];
    const hx = pinWorld(this.bbc, hole)![0] - pinDef(c.type as any, c.pin)!.dx;
    let x = hx;
    for (let hit; (hit = this.lifted.find(([l, r]) => x + L.l < r + 14 && x + L.r + 14 > l)); ) x = hit[1] + 14 - L.l;
    this.lifted.push([x + L.l, x + L.r]);
    // yukarı satırdan (a) ölçülür: hangi satıra takılı olursa olsun gövde breadboard'un üstünde kalır
    const dy = -150 - (pinWorld(this.bbc, hole)![1] - pinWorld(this.bbc, "a1")![1]);
    this.offboard(hole, c, L.pins, dy, L.colors, x - hx);
  }
  offboard(hole: string, c: PlugSpec, oldOrder: string[], dy = -78, color: string | string[] = WHT, dx = 0) {
    const hm = /^([a-j])(\d+)$/.exec(hole)!; const h0 = +hm[2];
    const h = pinWorld(this.bbc, hole)!;
    const d = pinDef(c.type as any, c.pin)!;
    this.comps.push({ id: c.id, type: c.type, x: h[0] - d.dx + dx, y: h[1] + dy - d.dy, rotation: 0, props: { ...(CATALOG as any)[c.type].defaultProps, ...c.props } });
    oldOrder.forEach((pin, k) => this.wire(`${c.id}.${pin}`, `bb.${hm[1]}${h0 + k - oldOrder.indexOf(c.pin)}`, Array.isArray(color) ? color[k] : color));
  }
  /** Bileşenin `pin` ucunu breadboard deliğine (örn. "c10") oturtur. */
  /** Gerçek modül pin sırasına geçişte eski proje delik numaralarını yeni pin yerlerine taşır (sütun eşlemesi). */
  remaps: { id: string; type: string; half: string; map: Record<number, number> }[] = [];
  private remapHole(ref: string) {
    const m = /^bb\.([a-j])(\d+)$/.exec(ref);
    if (!m) return ref;
    const half = m[1] <= "e" ? "top" : "bot";
    let col = +m[2];
    for (const r of this.remaps) if (r.half === half && r.map[col] !== undefined) { col = r.map[col]; break; }
    return `bb.${m[1]}${col}`;
  }
  plug(hole: string, c: PlugSpec) {
    if (LIFT[c.type]) return this.liftCable(hole, c);
    const old = OLD_ORDER[c.type];
    if (old) {
      if (c.rotation) throw new Error(`döndürülmüş ${c.type} eşlenemez`);
      const hm = /^([a-j])(\d+)$/.exec(hole)!; const h0 = +hm[2];
      const ni = (id: string) => pinDef(c.type as any, id)!.dx / 12;
      const map: Record<number, number> = {};
      // Wokwi çizimine geçenler: kapladığı ilk sütun aynı kalır (komşu parçalarla çakışmasın), yalnızca sıra değişir.
      const keep = KEEP_LEFT.has(c.type), left = h0 - old.indexOf(c.pin);
      for (const id of old) { const oc = h0 + old.indexOf(id) - old.indexOf(c.pin), nc = keep ? left + ni(id) : h0 + ni(id) - ni(c.pin); if (oc !== nc) map[oc] = nc; }
      if (keep) hole = `${hm[1]}${left + ni(c.pin)}`;
      const r = { id: c.id, type: c.type, half: hm[1] <= "e" ? "top" : "bot", map };
      this.remaps.push(r);
      // önceden çekilmiş kabloları da taşı
      for (const w of this.wires) for (const end of [w.from, w.to]) if (end.componentId === "bb") { const n = this.remapOne(r, end.pinId); end.pinId = n; }
    }
    const h = pinWorld(this.bbc, hole);
    if (!h) throw new Error(`delik yok: ${hole}`);
    const rotation = c.rotation ?? 0;
    const d = pinDef(c.type as any, c.pin);
    if (!d) throw new Error(`pin yok: ${c.type}.${c.pin}`);
    const [rx, ry] = rotatePoint(d.dx, d.dy, rotation);
    this.comps.push({ id: c.id, type: c.type, x: h[0] - rx, y: h[1] - ry, rotation, props: { ...(CATALOG as any)[c.type].defaultProps, ...c.props } });
  }
  private remapOne(r: { half: string; map: Record<number, number> }, pinId: string) {
    const m = /^([a-j])(\d+)$/.exec(pinId);
    if (!m || (m[1] <= "e" ? "top" : "bot") !== r.half || r.map[+m[2]] === undefined) return pinId;
    return `${m[1]}${r.map[+m[2]]}`;
  }
  wire(a: string, b: string, color = YEL) {
    a = this.remapHole(a); b = this.remapHole(b);
    const r = (s: string) => { const i = s.indexOf("."); return { componentId: s.slice(0, i), pinId: s.slice(i + 1) }; };
    this.wires.push({ id: `w${++this.wn}`, from: r(a), to: r(b), color });
  }
  /** LED + 220 Ω: LED c{col}/c{col+1}, direnç d{col+1}→d{col+5} (yatay). Anot deliği: a{col}, direnç çıkışı: a{col+5} */
  ledRes(id: string, col: number, color: string, ohms = 220, rid = "r" + id.replace(/\D/g, "")) {
    this.plug(`c${col}`, { id, type: "led", pin: "A", props: { color } });
    this.plug(`d${col + 1}`, { id: rid, type: "resistor", pin: "A", props: { ohms } });
  }
  doc(sketch: string) {
    return { schemaVersion: 1, circuit: { schemaVersion: 1, components: this.comps, wires: this.wires }, sketch };
  }
}

export type Action =
  | { wait: number }
  | { press: string; hold?: number }
  | { down: string }
  | { up: string }
  | { presses: { id: string; n: number; hold?: number; gap?: number } }
  | { waitText: string; timeout?: number }
  | { keys: { id: string; seq: string; hold?: number; gap?: number } }
  | { waitLcd: number }
  | { select: string }
  | { slider: { value: number; index?: number } }
  | { fill: { placeholder: string; text: string } }
  | { clickText: string }
  | { clickCss: string }
  | { clickLabel: string; exact?: boolean };

export interface Project {
  /** index.json'daki kimlik */
  id: string;
  /** sketches/ altındaki .ino dosyası (uzantısız ad) */
  sketch: string;
  /** Builder seçenekleri (örn. breadboard x konumu) */
  builder?: { bbX?: number; noUno?: boolean };
  /** ESP32 ailesi projeleri: simülatörde çalıştırılamaz. Devre görüntüsü + pin/güç denetimi yapılır; doc.sketch yerine boş bir kısa taslak konur, `sketch` sitedeki ESP32 kodudur. */
  esp32?: boolean;
  build(b: Builder): void;
  /** node tarafı doğrulama: sanal süre ve zamanlı girdi değişiklikleri */
  sim: { runMs: number; events?: { t: number; set: Record<string, Record<string, any>> }[]; sampleMs?: number };
  /** tarayıcı tarafı: ekran görüntüsünden önce yapılacak etkileşimler */
  shoot?: { actions: Action[]; settleMs?: number; startWaitMs?: number };
}

/**
 * 16x2 LCD bloğu (p20 ile aynı yerleşim): LCD a2..a13, arka ışık direnci d12->d16 (A -> 220 Ω -> 5V),
 * 5V -> B+1, GND2 -> B-1 rayları; VSS/V0/RW/K -> GND, VDD/direnç ucu -> 5V; RS/E/D4..D7 Arduino'ya.
 * Uno'nun 5V ve GND2 pinleri bu blokla kullanılmış olur (14 kablo).
 */
export function lcdBlock(b: Builder, pins: { rs: string; e: string; d: [string, string, string, string] } = { rs: "D12", e: "D11", d: ["D5", "D4", "D3", "D2"] }, id = "lcd1", at: [number, number] = [72, 300]) {
  // Gerçek 1602 LCD (80×36 mm) breadboard'a sığmaz: kart Uno'nun altında serbest durur, 16 pinlik başlığına dişi-erkek kablo takılır.
  // Pin sırası: 1 VSS, 2 VDD, 3 V0, 4 RS, 5 RW, 6 E, 7-10 D0-D3 (4 bit modda boş), 11-14 D4-D7, 15 A, 16 K
  b.free(id, "lcd16x2", at[0], at[1]);
  b.plug("h8", { id: "rlcd", type: "resistor", pin: "A", props: { ohms: 220 } }); // arka ışık direnci h8 -> h12
  b.wire("uno.5V", "bb.B+1", RED);
  b.wire("uno.GND2", "bb.B-1", BLK);
  b.wire(`${id}.VSS`, "bb.B-2", BLK);  // 1 VSS -> GND
  b.wire(`${id}.VDD`, "bb.B+3", RED);  // 2 VDD -> 5V
  b.wire(`${id}.V0`, "bb.B-4", BLK);   // 3 V0 -> GND (tam kontrast)
  b.wire(`${id}.RW`, "bb.B-6", BLK);   // 5 RW -> GND
  b.wire(`${id}.K`, "bb.B-13", BLK);   // 16 K -> GND
  b.wire(`${id}.A`, "bb.j8", RED);     // 15 A -> direnç
  b.wire("bb.j12", "bb.B+14", RED);    // direnç -> 5V
  b.wire(`uno.${pins.rs}`, `${id}.RS`, YEL);
  b.wire(`uno.${pins.e}`, `${id}.E`, GRN);
  b.wire(`uno.${pins.d[0]}`, `${id}.D4`, BLU);
  b.wire(`uno.${pins.d[1]}`, `${id}.D5`, ORG);
  b.wire(`uno.${pins.d[2]}`, `${id}.D6`, WHT);
  b.wire(`uno.${pins.d[3]}`, `${id}.D7`, YEL);
}

/** Tuş takımına zamanlı tuş basışları: her tuş `hold` ms basılı kalır, aralarında `gap` ms olur. */
export function typeKeys(id: string, seq: string, start: number, hold = 100, gap = 300) {
  return [...seq].flatMap((k, i) => [
    { t: start + i * (hold + gap), set: { [id]: { key: k } } },
    { t: start + i * (hold + gap) + hold, set: { [id]: { key: "" } } },
  ]);
}

/**
 * L298N robot sürücü bloğu (p42 ile aynı yerleşim): L298N a4..a16 (12V GND 5V ENA IN1 IN2 IN3 IN4 ENB OUT1..OUT4),
 * 6 V güç kaynağı + iki DC motor breadboard dışında, GND ortak (e5 <- PSU -, d5 -> eksi ray), mantık 5V: e6 -> artı ray.
 * Arduino: ENA D5, IN1 D7, IN2 D8, IN3 D9, IN4 D10, ENB D6. 16 kablo.
 */
export function l298Block(b: Builder, volts = 6, motor: "dcmotor" | "encmotor" = "dcmotor") {
  b.wire("uno.5V", "bb.B+1", RED);
  b.wire("uno.GND2", "bb.B-1", BLK);
  b.plug("a4", { id: "drv1", type: "l298n", pin: "V12" });
  b.free("psu1", "psu", 330, 330, { volts });
  b.free("m1", motor, 560, 330);
  b.free("m2", motor, 700, 330);
  b.wire("bb.e4", "psu1.P", ORG);
  b.wire("bb.e5", "psu1.N", BLK);
  b.wire("bb.d5", "bb.B-5", BLK);
  b.wire("bb.e6", "bb.B+4", RED);
  b.wire("uno.D5", "bb.e7", GRN);
  b.wire("uno.D7", "bb.e8", YEL);
  b.wire("uno.D8", "bb.e9", BLU);
  b.wire("uno.D9", "bb.e10", WHT);
  b.wire("uno.D10", "bb.e11", ORG);
  b.wire("uno.D6", "bb.e12", GRN);
  const [pa, pb] = motor === "encmotor" ? ["M1", "M2"] : ["A", "B"];
  b.wire("bb.e13", `m1.${pa}`, YEL);
  b.wire("bb.e14", `m1.${pb}`, BLK);
  b.wire("bb.e15", `m2.${pa}`, YEL);
  b.wire("bb.e16", `m2.${pb}`, BLK);
}
