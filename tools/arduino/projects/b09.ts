import { Builder, Project, RED, BLK, YEL, GRN, BLU, ORG, WHT } from "../lib";
// Başlangıç projesi: akilli-lamba (sitedeki tarifle aynı bağlantılar)
const p: Project = {
  id: "akilli-lamba",
  sketch: "bas_akilli_lamba",
  build(b: Builder) {
    b.wire("uno.GND2", "bb.B-1", BLK);
    b.plug("c20", { id: "ldr1", type: "ldr", pin: "A", props: { light: 0.15 } });
    b.plug("d21", { id: "r2", type: "resistor", pin: "A", props: { ohms: 10000 } });
    b.wire("uno.5V", "bb.a20", RED);
    b.wire("uno.A0", "bb.e21", GRN);
    b.wire("bb.e25", "bb.B-25", BLK);
    b.ledRes("led1", 10, "red");
    b.wire("uno.D9", "bb.a10", YEL);
    b.wire("bb.e15", "bb.B-15", BLK);
  },
  sim: { runMs: 3000, sampleMs: 100 }, shoot: { actions: [{ wait: 600 }], settleMs: 100 },
};
export default p;
