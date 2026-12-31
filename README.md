# BeanCheck

DIT323 · 6703492

BeanCheck ช่วยผู้รวบรวมถั่วแห้งตรวจสายพันธุ์จากค่ารูปร่างของเมล็ด ใช้ได้ทั้งทีละเมล็ดและทั้งล็อตผ่านหน้าเว็บ เบื้องหลังคือ FastAPI ที่โหลด Pipeline จาก `artifacts/beans.joblib` โดยตรง

## เริ่มใช้งาน

```bash
python -m pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

- `/` แบบฟอร์มทดสอบทีละเมล็ด
- `/docs` ทดสอบ JSON Input และ Output ของ `POST /predict`
- `/batch` ตรวจล็อตจาก CSV หรือกดทดสอบล็อตตัวอย่าง หน้าเว็บเรียก `POST /predict/batch`
- `/model` ดูผลวัดโมเดลและตัวอย่างค่าที่หยิบจากชุดทดสอบ

ตัวอย่าง CSV อยู่ที่ `data/sample-lot.csv` รับ 1–100 แถว โดยใช้หัวคอลัมน์ Area, Perimeter, MajorAxisLength, MinorAxisLength, Eccentricity และ Roundness ทุกแถวต้องเป็นตัวเลข

## การฝึกโมเดลและผลทดสอบ

ใช้ HistGradientBoostingClassifier กับคุณลักษณะ 6 ค่า แบ่งข้อมูลแบบ stratified 80/20 โดยกำหนด random_state=42 ชุดฝึกมี 10,888 แถว และชุดทดสอบ 2,723 แถว Accuracy 90.93% และ Macro F1 91.97% บนชุดทดสอบ รัน `python train.py` เพื่อสร้าง Artifact ใหม่จากไฟล์ข้อมูลที่แนบ

หน้าตรวจล็อตนับสัดส่วนตามผลทำนายและให้ตรวจซ้ำเมื่อความมั่นใจต่ำกว่า 80% ตัวเลขนี้เป็นเกณฑ์คัดกรองของต้นแบบ คะแนนความมั่นใจเป็นค่าจากโมเดลและอาจไม่เท่ากับโอกาสที่จะทายถูกในข้อมูลภาคสนาม

## แหล่งข้อมูล

Koklu, M., & Ozkan, I. A. (2020). Dry Bean [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C50S4B (CC BY 4.0)

## ภาพสาธิตจากการรันจริง

![ภาพหน้าเว็บขณะเรียกใช้ API](demo/project-batch-demo.png)
