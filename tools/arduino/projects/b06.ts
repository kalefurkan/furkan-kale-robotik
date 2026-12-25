import { Builder, Project, RED, BLK, YEL, GRN, BLU, ORG, WHT } from "../lib";
// Başlangıç projesi: pot-led (sitedeki tarifle aynı bağlantılar)
const p: Project = {
  id: "pot-led",
  sketch: "bas_pot_led",
  build(b: Builder) {
    b.wire("uno.GND2", "bb.B-1", BLK);
    b.plug("c20", { id: "pot1", type: "pot", pin: "A", props: { position: 0.7 } });
    b.wire("uno.5V", "bb.a20", RED);
    b.wire("uno.A0", "bb.a21", GRN);
    b.wire("bb.a22", "bb.B-22", BLK);
    b.ledRes("led1", 10, "red");
    b.wire("uno.D9", "bb.a10", YEL);
    b.wire("bb.e15", "bb.B-15", BLK);
  },
  sim: { runMs: 3000, sampleMs: 100 }, shoot: { actions: [{ wait: 600 }], settleMs: 100 },
};
export default p;
