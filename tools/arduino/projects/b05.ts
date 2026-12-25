import { Builder, Project, RED, BLK, YEL, GRN, BLU, ORG, WHT } from "../lib";
// Başlangıç projesi: rgb-led (sitedeki tarifle aynı bağlantılar)
const p: Project = {
  id: "rgb-led",
  sketch: "bas_rgb_led",
  build(b: Builder) {
    b.plug("c10", { id: "rgb1", type: "rgbled", pin: "R" });
    [10, 12, 13].forEach((n, i) => b.plug(`e${n}`, { id: `r${i + 1}`, type: "resistor", pin: "A", props: { ohms: 220 }, rotation: 90 }));
    b.wire("uno.D9", "bb.j10", RED);
    b.wire("uno.D10", "bb.j12", GRN);
    b.wire("uno.D11", "bb.j13", BLU);
    b.wire("bb.a11", "uno.GND1", BLK);
  },
  sim: { runMs: 3000, sampleMs: 100 }, shoot: { actions: [{ wait: 800 }], settleMs: 100 },
};
export default p;
