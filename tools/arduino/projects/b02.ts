import { Builder, Project, RED, BLK, YEL, GRN, BLU, ORG, WHT } from "../lib";
// Başlangıç projesi: buton-led (sitedeki tarifle aynı bağlantılar)
const p: Project = {
  id: "buton-led",
  sketch: "bas_buton_led",
  build(b: Builder) {
    b.wire("uno.GND2", "bb.B-1", BLK);
    b.ledRes("led1", 10, "red");
    b.wire("uno.D8", "bb.a10", YEL);
    b.wire("bb.e15", "bb.B-15", BLK);
    b.plug("c20", { id: "btn1", type: "button", pin: "A" });
    b.wire("uno.D2", "bb.a20", BLU);
    b.wire("bb.e22", "bb.B-22", BLK);
  },
  sim: { runMs: 3000, sampleMs: 100, events: [{ t: 1000, set: { btn1: { pressed: true } } }, { t: 2000, set: { btn1: { pressed: false } } }] }, shoot: { actions: [{ down: "btn1" }, { wait: 400 }], settleMs: 100 },
};
export default p;
