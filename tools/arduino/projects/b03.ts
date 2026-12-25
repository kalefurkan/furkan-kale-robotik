import { Builder, Project, RED, BLK, YEL, GRN, BLU, ORG, WHT } from "../lib";
// Başlangıç projesi: trafik-lambasi (sitedeki tarifle aynı bağlantılar)
const p: Project = {
  id: "trafik-lambasi",
  sketch: "bas_trafik_lambasi",
  build(b: Builder) {
    b.wire("uno.GND2", "bb.B-1", BLK);
    ([[5, "red", "D8"], [12, "yellow", "D9"], [19, "green", "D10"]] as const).forEach(([n, color, pin], i) => {
      b.ledRes(`led${i + 1}`, n, color);
      b.wire(`uno.${pin}`, `bb.a${n}`, [RED, YEL, GRN][i]);
      b.wire(`bb.e${n + 5}`, `bb.B-${n + 5}`, BLK);
    });
  },
  sim: { runMs: 3000, sampleMs: 100 }, shoot: { actions: [{ wait: 600 }], settleMs: 100 },
};
export default p;
