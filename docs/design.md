# Design — JFET Curve Analyzer (Data Flow)

> หมายเหตุเครื่องมือ: ไม่พบ skill/tool `diagram-design` ในสภาพแวดล้อมนี้ จึงวาดเป็น Mermaid data-flow diagram ซึ่งแสดงผลเป็นภาพได้ใน Markdown viewer / browser โดยไม่ต้องติดตั้งอะไรเพิ่ม

## Architecture Diagram (Data Flow)

```mermaid
flowchart LR
    IN["Input"] --> VAL["Validation"]
    VAL -->|"valid parameters"| TM["Transfer Model"]
    VAL -->|"errors / out-of-range"| WARN["Warning"]
    TM -->|"ID, region, curve data"| SB["Self-Bias Solver"]
    TM -->|"cutoff / gate forward-bias"| WARN
    SB -->|"operating point"| PLOT["Plot"]
    TM -->|"transfer & output curves"| PLOT
```

## ตรวจ Diagram (review ก่อนอนุมัติ)

- นับโมดูลแล้วได้ **6 โมดูลตามที่ระบุพอดี** ไม่มีโมดูลเพิ่ม
- ทิศทางข้อมูลซ้ายไปขวาเดียว ไม่มี feedback loop ข้ามโมดูล (การ iterates ของ solver อยู่ภายในโมดูล ไม่ได้วาดเป็นเส้นย้อนกลับ)
- `Warning` เป็น terminal sink รับจาก `Validation` และ `Transfer Model` ไม่มีเส้นไปบล็อก `Plot`
- `Transfer Model` เป็นแหล่งเดียวของสมการ `ID` และ region ทั้ง curve และ solver จึงใช้สมการชุดเดียวกัน
- สิ่งที่แก้หลังตรวจร่างแรก:
  - ลบเส้น `Warning → Plot` เพราะทำให้ดูเหมือนคำเตือนจะหยุดการวาดกราฟ
  - ลบเส้น `Self-Bias Solver → Transfer Model` แบบย้อนกลับ เปลี่ยนให้ solver เรียกใช้โมดูลเดิมแทน
  - ลบโหนด `Load Line` ออกตามข้อกำหนด "Do not add extra features"

## หน้าที่แต่ละโมดูล

| โมดูล | หน้าที่ | รับ | ส่ง |
|---|---|---|---|
| **Input** | เก็บค่าดิบ `IDSS, VP, VGS, VDS` และ `RS` สำหรับ self-bias ยังไม่คำนวณหรือตัดสินอะไร | ค่าที่ผู้ใช้ป้อน | ค่าดิบ → `Validation` |
| **Validation** | ตรวจ `IDSS > 0`, `VP < 0`, `VDS ≥ 0`, เป็นตัวเลข และแยกเป็น error กับ warning (เช่น `VGS > 0`) | ค่าดิบจาก `Input` | ค่าใช้ได้ → `Transfer Model`, `Self-Bias Solver`; ข้อความผิด → `Warning` |
| **Transfer Model** | แหล่งเดียวของสมการ saturation/triode, การระบุ region (`cutoff / triode / saturation`) และการสร้างชุดข้อมูล transfer curve กับ output curve | ค่าที่ผ่าน validation | `ID`, region, curve data → `Self-Bias Solver` และ `Plot`; แจ้ง cutoff / gate forward-bias → `Warning` |
| **Self-Bias Solver** | หาจุดทำงาน self-bias จาก `VGS = −ID·RS` โดยเรียกใช้ `Transfer Model` เป็นตัวคำนวณ `ID` (ไม่มีสมการ `ID` ชุดที่สอง) | ค่าที่ผ่าน validation + `ID` จาก `Transfer Model` | จุดทำงาน `(VGS, ID)` → `Plot` |
| **Plot** | วาด transfer curve, output curve และทำเครื่องหมายจุดทำงานจาก solver ไม่คำนวณค่าใหม่ | curve data จาก `Transfer Model`, operating point จาก `Self-Bias Solver` | กราฟ |
| **Warning** | รวมข้อความจาก `Validation` และ `Transfer Model` แสดงเป็นข้อความเตือน/ข้อความผิด โดยไม่หยุดการทำงาน | error/warning message | ข้อความแจ้งผู้ใช้ |

> `Self-Bias Solver` ใส่ตามคำขอรอบนี้ แม้ `docs/ideas.md` เดิมเคยจัด self-bias ไว้ใน Out-of-Scope; ภาพนี้กำหนดเฉพาะหน้าที่และทิศทางข้อมูล ตัว solver ใช้ `VDD`, `RD`, `RS` ตาม Lab Step 6 เพื่อตรวจ `VDS ≥ VGS − VP` แต่ยังไม่เพิ่ม `gm`, `λ`, load line plot หรือ GUI

## Design reviewed and approved by me

**Design reviewed and approved by me**

ผู้ตรวจ: นพดล แพ่งฉิมพลี

### เหตุผลที่เลือกโครงสร้างนี้

1. **สมการมีแหล่งเดียว** — `Transfer Model` เป็นที่เดียวที่รู้สมการ saturation/triode และการแบ่ง region ทำให้กราฟกับจุดทำงานจาก solver ไม่มีทางคลาดเคลื่อนกัน
2. **ตรวจก่อนคำนวณ** — `Validation` อยู่ก่อน model เสมอ ค่าผิดเช่น `VP = 0` หรือ `IDSS ≤ 0` จะไม่ไปถึงตัวหาร
3. **แยก diagnostic ออกจาก computation** — `Warning` เป็น sink ปลายทาง จุด cutoff ยัง plot ได้และยังเห็นคำเตือนโดยไม่ต้องหยุดโปรแกรม
4. **Data flow ตรงไปข้างหน้า** — อ่านและทดสอบทีละโมดูลได้ง่าย ไม่มีสายย้อนกลับระหว่างโมดูล
5. **Plot เป็นตัวบริโภคข้อมูลสุดท้าย** — ไม่คำนวณซ้ำ จึงการันตีว่าตัวเลขที่แสดงตรงกับกราฟ
6. **ตรงตามขอบเขตพอดี** — มีเฉพาะ 6 โมดูลที่ระบุ ไม่เพิ่มฟีเจอร์อื่น
