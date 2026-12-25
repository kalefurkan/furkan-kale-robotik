import { Builder, Project, lcdBlock, RED, BLU, YEL, GRN, ORG, BLK, WHT } from "../lib";
// 20 - Mini Elektronik Sayaç: LCD 16 pin Uno altında serbest, 16 pin (lcdBlock); wire'lar e satırından. Topraklar B-, 5V B+ rayına. Buton c20/c22.
const p: Project = {
  id: "mini-elektronik-sayac",
  sketch: "sayac",
  build(b: Builder) {
    lcdBlock(b);
    b.plug("c20", { id: "btn1", type: "button", pin: "A" });
    // buton
    b.wire("uno.D7", "bb.e20", BLU);
    b.wire("bb.e22", "bb.B-20", BLK);
  },
  sim: { runMs: 3000, sampleMs: 50, events: [0, 1, 2, 3, 4].flatMap((i) => [{ t: 500 + i * 400, set: { btn1: { pressed: true } } }, { t: 650 + i * 400, set: { btn1: { pressed: false } } }]) },
  shoot: { actions: [{ presses: { id: "btn1", n: 7, hold: 90, gap: 200 } }], settleMs: 400 },
};
export default p;
