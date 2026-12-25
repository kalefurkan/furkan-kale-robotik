import { Builder, Project, RED, BLK, YEL, GRN, BLU, ORG, WHT } from "../lib";
// Başlangıç projesi: ntc-sicaklik (sitedeki tarifle aynı bağlantılar)
const p: Project = {
  id: "ntc-sicaklik",
  sketch: "bas_ntc_sicaklik",
  build(b: Builder) {
    b.wire("uno.GND2", "bb.B-1", BLK);
    b.plug("d20", { id: "r2", type: "resistor", pin: "A", props: { ohms: 10000 } });
    b.plug("c24", { id: "ntc1", type: "thermistor", pin: "A", props: { tempC: 31 } });
    b.wire("uno.5V", "bb.a20", RED);
    b.wire("uno.A0", "bb.e24", GRN);
    b.wire("bb.a25", "bb.B-25", BLK);
    b.ledRes("led1", 10, "red");
    b.wire("uno.D8", "bb.a10", YEL);
    b.wire("bb.e15", "bb.B-15", BLK);
  },
  sim: { runMs: 3000, sampleMs: 100 }, shoot: { actions: [{ wait: 600 }], settleMs: 100 },
};
export default p;
