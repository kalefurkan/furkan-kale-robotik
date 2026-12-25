import { Builder, Project, RED, BLK, YEL, GRN, BLU, ORG, WHT } from "../lib";
// Başlangıç projesi: servo-pot (sitedeki tarifle aynı bağlantılar)
const p: Project = {
  id: "servo-pot",
  sketch: "bas_servo_pot",
  build(b: Builder) {
    b.wire("uno.5V", "bb.B+1", RED);
    b.plug("c20", { id: "pot1", type: "pot", pin: "A", props: { position: 0.75 } });
    b.wire("bb.B+20", "bb.a20", RED);
    b.wire("uno.A0", "bb.a21", GRN);
    b.wire("uno.GND1", "bb.a22", BLK);
    b.free("sv1", "servo", 620, 520);
    b.wire("bb.B+12", "sv1.VCC", RED);
    b.wire("uno.GND2", "sv1.GND", BLK);
    b.wire("uno.D9", "sv1.SIG", ORG);
  },
  sim: { runMs: 3000, sampleMs: 100 }, shoot: { actions: [{ wait: 1200 }], settleMs: 100 },
};
export default p;
