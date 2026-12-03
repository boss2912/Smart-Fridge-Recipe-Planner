// วงกลม 5 ขั้นของโครงงาน — เนื้อหามาจาก docs/ROADMAP.md และ docs/TEAM_AND_WORKFLOW.md
(function () {
  "use strict";

  var STEPS = [
    { n: 1, color: "#27a05b", title: ["Proposal"],
      what: "เลือกหัวข้อและส่งแบบฟอร์มให้อาจารย์",
      who: "บอส (ประสานงาน)",
      out: "หัวข้อ Smart Fridge & Recipe Planner" },
    { n: 2, color: "#2f95e0", title: ["ER +", "Schema"],
      what: "วาด ER Diagram แล้วแปลงเป็นตาราง กำหนด PK / FK และทำ Normalization 1NF–3NF",
      who: "ER: ภูมิ · แบงค์ · บอส · ภีม  |  Schema: ไอน์ · กก",
      out: "รูป ER, ตารางพร้อมคีย์, รายงาน Normalization" },
    { n: 3, color: "#2b3e5c", title: ["SQL"],
      what: "ทุกคนเขียนตารางของตัวเองคนละ 1 เรื่อง (สร้างตาราง + ข้อมูลตัวอย่าง + query) แล้วรวมเป็นชุดเดียว และทำ query ตามกฎ: เตือนใกล้หมดอายุ · แนะนำเมนู · หักของ · บันทึกการทิ้ง",
      who: "ทุกคน · เจตน์ รวมไฟล์และตรวจ",
      out: "SQL script ที่รันบน PostgreSQL ผ่านทั้งชุด" },
    { n: 4, color: "#f0502a", title: ["เว็บแอป"],
      what: "ทำเว็บที่ใช้งานได้จริง: Nginx เป็นทางเข้า, frontend (HTML / CSS / JS), backend Flask ต่อ PostgreSQL ทั้งหมดรันด้วย Docker Compose",
      who: "ทีม Nginx · frontend · backend",
      out: "เว็บที่เดโมได้ 2 เครื่อง" },
    { n: 5, color: "#e08a00", title: ["รายงาน +", "นำเสนอ"],
      what: "รวมรายงานและสไลด์ด้วย Word ทุกคนเขียนส่วนของตัวเอง นำเสนอ 15–20 นาที",
      who: "ทุกคน",
      out: "รายงานฉบับสมบูรณ์ + สไลด์" }
  ];

  var NS = "http://www.w3.org/2000/svg";
  var CX = 300, CY = 300, R_OUT = 255, R_IN = 128, STEP = 72, START = -90;
  var svg = document.getElementById("wheel");
  var detail = document.getElementById("detail");

  var angle = 0;     // มุมหมุนสะสมของวงแหวน (องศา)
  var selected = 0;  // ช่องที่เลือก (0–4)

  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  function pt(r, deg) {
    var a = deg * Math.PI / 180;
    return [CX + r * Math.cos(a), CY + r * Math.sin(a)];
  }

  function ringPath(a0, a1) {
    var p0 = pt(R_OUT, a0), p1 = pt(R_OUT, a1), p2 = pt(R_IN, a1), p3 = pt(R_IN, a0);
    return "M" + p0 + " A" + R_OUT + "," + R_OUT + " 0 0 1 " + p1 +
           " L" + p2 + " A" + R_IN + "," + R_IN + " 0 0 0 " + p3 + " Z";
  }

  var ring = el("g", { "class": "ring" }, svg);
  var segs = [], labels = [];

  STEPS.forEach(function (s, i) {
    var a0 = START + i * STEP, a1 = a0 + STEP, mid = a0 + STEP / 2;
    var g = el("g", { "class": "seg", tabindex: "0", role: "button",
      "aria-label": "ขั้นที่ " + s.n + " " + s.title.join(" ") }, ring);
    el("path", { d: ringPath(a0, a1), fill: s.color }, g);

    var c = pt((R_OUT + R_IN) / 2, mid);
    var lab = el("g", { "class": "label" }, g);
    el("text", { "class": "num", x: c[0], y: c[1] - (s.title.length > 1 ? 14 : 6), "text-anchor": "middle" }, lab).textContent = s.n;
    s.title.forEach(function (line, j) {
      el("text", { "class": "txt", x: c[0], y: c[1] + 16 + j * 20 - (s.title.length > 1 ? 6 : 0), "text-anchor": "middle" }, lab).textContent = line;
    });

    g.addEventListener("click", function () { select(i); });
    g.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); select(i); }
    });
    segs.push(g); labels.push(lab);
  });

  // วงกลมตรงกลาง = ลิงก์ไปหน้าสอง
  var hub = el("a", { "class": "hub", href: "plan.html", "aria-label": "เปิดหน้าแผนรายสัปดาห์" }, svg);
  el("circle", { "class": "face", cx: CX, cy: CY, r: R_IN - 12 }, hub);
  el("text", { "class": "t1", x: CX, y: CY - 6, "text-anchor": "middle" }, hub).textContent = "วิธีทำงาน";
  el("text", { "class": "t2", x: CX, y: CY + 22, "text-anchor": "middle" }, hub).textContent = "กดเพื่อดู";
  el("text", { "class": "t3", x: CX, y: CY + 44, "text-anchor": "middle" }, hub).textContent = "แผนรายสัปดาห์ ›";

  function render() {
    ring.style.transform = "rotate(" + angle + "deg)";
    labels.forEach(function (l) { l.style.transform = "rotate(" + (-angle) + "deg)"; });
    segs.forEach(function (g, i) { g.classList.toggle("sel", i === selected); });

    var s = STEPS[selected];
    detail.style.borderLeftColor = s.color;
    detail.innerHTML = "";
    var h = document.createElement("h2");
    h.textContent = "ขั้นที่ " + s.n + " · " + s.title.join(" ");
    var dl = document.createElement("dl");
    [["ทำอะไร", s.what], ["ใครทำ", s.who], ["ได้อะไร", s.out]].forEach(function (r) {
      var dt = document.createElement("dt"), dd = document.createElement("dd");
      dt.textContent = r[0]; dd.textContent = r[1];
      dl.appendChild(dt); dl.appendChild(dd);
    });
    detail.appendChild(h); detail.appendChild(dl);
  }

  // หมุนให้ช่องที่เลือกมาอยู่ตำแหน่งบนขวา (ตำแหน่งของช่อง 1) ไปทางที่สั้นที่สุด
  function select(i) {
    var target = -i * STEP;
    var diff = ((target - angle) % 360 + 540) % 360 - 180;
    angle += diff;
    selected = i;
    render();
  }

  document.getElementById("next").addEventListener("click", function () { select((selected + 1) % 5); });
  document.getElementById("prev").addEventListener("click", function () { select((selected + 4) % 5); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "ArrowRight") select((selected + 1) % 5);
    if (e.key === "ArrowLeft") select((selected + 4) % 5);
  });

  render();
})();
