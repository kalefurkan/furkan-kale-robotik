import { Builder, Project, RED, BLK, YEL, GRN, BLU, ORG, WHT } from "../lib";
// Başlangıç projesi: led-yakma (sitedeki tarifle aynı bağlantılar)
const p: Project = {
  id: "led-yakma",
  sketch: "bas_led_yakma",
  build(b: Builder) {
    b.ledRes("led1", 10, "red");
    b.wire("uno.D13", "bb.a10", YEL);
    b.wire("bb.e15", "uno.GND1", BLK);
  },
  sim: { runMs: 3000, sampleMs: 100 }, shoot: { actions: [{ wait: 400 }], settleMs: 100 },
};
export default p;
