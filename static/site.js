const featureNames = ['Area', 'Perimeter', 'MajorAxisLength', 'MinorAxisLength', 'Eccentricity', 'Roundness'];
const one = document.querySelector('#single');
const batch = document.querySelector('#batch');
const errorBox = document.querySelector('#error');
const output = document.querySelector('#result');
const empty = document.querySelector('#empty');
const batchMode = location.pathname === '/batch';

document.querySelector('#fields').innerHTML = featureNames.map(name =>
  `<div><label for="${name}">${name}</label><input id="${name}" name="${name}" type="number" step="any" min="0" required></div>`
).join('');

if (batchMode) {
  one.hidden = true;
  batch.hidden = false;
  document.querySelector('#page-title').textContent = 'ตรวจสายพันธุ์ถั่วทั้งล็อต';
  document.querySelector('#description').textContent = 'สำหรับผู้รวบรวมถั่วที่ต้องการดูสัดส่วนสายพันธุ์และตรวจเมล็ดที่ผลทำนายไม่ชัดเจนจากไฟล์ค่าที่วัดได้';
}

async function examples() {
  const answer = await fetch('/model');
  if (!answer.ok) throw new Error('โหลดข้อมูลตัวอย่างไม่สำเร็จ');
  return (await answer.json()).examples;
}

async function predict(endpoint, data) {
  const answer = await fetch(endpoint, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data)
  });
  if (!answer.ok) throw new Error('API รับข้อมูลไม่สำเร็จ กรุณาตรวจค่าตัวเลขและจำนวนแถว');
  return answer.json();
}

function showResult(content) {
  output.innerHTML = content;
  output.hidden = false;
  empty.hidden = true;
}

function run(action) {
  errorBox.textContent = '';
  return action().catch(error => { errorBox.textContent = error.message; });
}

document.querySelector('#sample').addEventListener('click', () => run(async () => {
  const {DERMASON} = await examples();
  featureNames.forEach(name => { one.elements.namedItem(name).value = DERMASON[name]; });
}));

one.addEventListener('submit', event => {
  event.preventDefault();
  run(async () => {
    const bean = Object.fromEntries(featureNames.map(name => [name, one.elements.namedItem(name).valueAsNumber]));
    const result = await predict('/predict', bean);
    showResult(`<h3>${result.variety}</h3><p>ความมั่นใจของโมเดล ${(result.confidence * 100).toFixed(1)}%</p>`);
  });
});

async function analyze(beans) {
  const results = await predict('/predict/batch', {beans});
  const totals = {};
  for (const {variety} of results) totals[variety] = (totals[variety] || 0) + 1;
  const review = results.filter(row => row.confidence < .8).length;
  const lines = Object.entries(totals).sort((a, b) => b[1] - a[1]).map(([label, count]) =>
    `<tr><td>${label}</td><td>${count}</td><td>${(count * 100 / results.length).toFixed(1)}%</td></tr>`
  ).join('');
  showResult(`<h3>${results.length} เมล็ด</h3><p>ควรตรวจซ้ำ ${review} เมล็ด (ความมั่นใจต่ำกว่า 80%)</p>
    <table><thead><tr><th>สายพันธุ์</th><th>จำนวน</th><th>สัดส่วน</th></tr></thead><tbody>${lines}</tbody></table>`);
}

document.querySelector('#batch-sample').addEventListener('click', () => run(async () => {
  const sample = await examples();
  await analyze([sample.DERMASON, sample.DERMASON, sample.BOMBAY, sample.CALI]);
}));

batch.addEventListener('submit', event => {
  event.preventDefault();
  run(async () => {
    const file = document.querySelector('#csv').files[0];
    if (file.size > 100_000) throw new Error('ไฟล์ต้องมีขนาดไม่เกิน 100 KB');
    const [header, ...lines] = (await file.text()).trim().split(/\r?\n/).filter(line => line.trim());
    const columns = header?.split(',').map(value => value.trim()) ?? [];
    if (columns.length !== 6 || !featureNames.every(name => columns.includes(name)) || !lines.length || lines.length > 100) {
      throw new Error('หัวคอลัมน์ไม่ตรงหรือจำนวนแถวไม่อยู่ระหว่าง 1–100');
    }
    const beans = lines.map(line => {
      const values = line.split(',').map(value => value.trim());
      if (values.length !== columns.length || values.some(value => !value || !Number.isFinite(Number(value)))) {
        throw new Error('ทุกช่องของ CSV ต้องเป็นตัวเลข');
      }
      return Object.fromEntries(columns.map((name, index) => [name, Number(values[index])]));
    });
    await analyze(beans);
  });
});
