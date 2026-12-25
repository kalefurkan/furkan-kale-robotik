import { Builder, Project, RED, BLK, YEL, GRN, BLU, ORG, WHT } from "../lib";
// Başlangıç projesi: karasimsek (sitedeki tarifle aynı bağlantılar)
const p: Project = {
  id: "karasimsek",
  sketch: "bas_karasimsek",
  build(b: Builder) {
    [2, 5, 8, 11, 14, 17].forEach((n, i) => {
      b.plug(`c${n}`, { id: `led${i + 1}`, type: "led", pin: "A", props: { color: "red" } });
      b.wire(`uno.D${8 + i}`, `bb.a${n}`, YEL);
      b.wire(`bb.e${n + 1}`, `bb.B-${n + 1}`, BLK);
    });
    b.wire("bb.B-24", "bb.e24", BLK);
    b.plug("d24", { id: "r1", type: "resistor", pin: "A", props: { ohms: 220 } });
    b.wire("bb.e28", "uno.GND2", BLK);
  },
  sim: { runMs: 3000, sampleMs: 50 }, shoot: { actions: [{ wait: 700 }], settleMs: 50 },
};
export default p;
