// ตะกร้าแบบตู้สั่งอาหาร (#9) ใช้ 2 หน้า: fridge_add.html (ของเข้าตู้) · recipe_cook.html (เครื่องปรุงเพิ่มเติม)
// เป็น JavaScript ส่วนเดียวของหน้าเว็บ เพราะเพิ่มแถวในฟอร์มโดยไม่โหลดหน้าใหม่ต้องใช้ JS (ADR-009)

// 1) ปุ่มที่มี data-template: กดแล้วคัดลอกแถวจาก <template id="..."> ไปต่อท้าย <tbody id="data-target">
document.querySelectorAll("button[data-template]").forEach(function (button) {
  button.addEventListener("click", function () {
    var template = document.getElementById(button.dataset.template);
    var row = template.content.firstElementChild.cloneNode(true);  // true = คัดลอกของข้างในด้วย
    row.querySelector(".name").textContent = button.dataset.name;
    row.querySelector(".unit").textContent = button.dataset.unit;
    row.querySelector("input[type=hidden]").value = button.dataset.id;  // id ที่ส่งไป backend
    document.getElementById(button.dataset.target).appendChild(row);
  });
});

// 2) ปุ่ม "เอาออก" ในแถว · ฟังที่ document เพราะแถวถูกสร้างทีหลังตอนกดปุ่มในข้อ 1
document.addEventListener("click", function (event) {
  if (event.target.classList.contains("remove-row")) {
    event.target.closest("tr").remove();
  }
});

// 3) ฟอร์มที่มี data-need-rows: ห้ามส่งถ้าตารางที่ระบุยังไม่มีแถว
document.querySelectorAll("form[data-need-rows]").forEach(function (form) {
  form.addEventListener("submit", function (event) {
    if (document.getElementById(form.dataset.needRows).children.length === 0) {
      event.preventDefault();
      alert("ตะกร้ายังว่าง กดเลือกวัตถุดิบก่อน");
    }
  });
});
