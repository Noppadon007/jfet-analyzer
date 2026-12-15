# Writing Plan — JFET Curve Analyzer

> ไม่พบ skill `writing-plans` ในสภาพแวดล้อมนี้ จึงใช้รายการงานสั้น ๆ แบบเดียวกันแทน

## สมมติฐาน P0 ที่ใช้ (รอผู้ใช้ยืนยันทีหลัง)

- `VP` = `VGS(off)` ของ n-channel มีค่าติดลบ
- Transfer curve เป็น saturation-only ไม่ขึ้นกับ `VDS`
- เช็ค `cutoff` ก่อนเสมอ โดยใช้ `VGS ≤ VP`
- `VGS > 0` แจ้งเตือน; `VGS ≥ 0.5 V` หรือ `VGD = VGS − VDS > 0` แจ้งว่าสมการใช้ไม่ได้
- `VDS < 0` เป็น input ที่ใช้ไม่ได้ (รอโมดูล `Validation` จัดการ)
- หน่วย: `IDSS`/`ID` เป็น mA, แรงดันเป็น V

## งานสั้น ๆ

| # | งาน | ไฟล์ | สถานะ |
|---|---|---|---|
| 1 | เขียน plan นี้ | `docs/writing-plan.md` | ทำแล้ว |
| 2 | สร้าง **Transfer Model** ก่อนตาม `docs/design.md` — สมการ saturation/triode, region, transfer curve, output curve, notice | `jfet_analyzer/transfer_model.py` | ทำแล้ว |
| 3 | เปิด package ให้ import ได้ | `jfet_analyzer/__init__.py` | ทำแล้ว |
| 4 | ทดสอบสั้น ๆ 7 กรณี (saturation, boundary, triode, cutoff, endpoints, output curve, forward-bias) | `tests/test_transfer_model.py` | รันผ่าน 7/7 แล้ว |
| 5a | เพิ่ม CLI Step 5: แสดงตาราง + วาดกราฟ `ID (mA) vs VGS (V)` พร้อมหน่วย | `run_transfer.py` | ทำแล้ว |
| 5b | รันในเครื่องผู้ใช้แล้วเปิดไฟล์กราฟที่ได้ | `outputs/transfer_curve.png` | รันจริงแล้ว กราฟถูกบันทึกที่ `outputs/transfer_curve.png` |
| 6a | เพิ่ม Self-Bias Solver (bisection, เลือกราก `VP ≤ VGS ≤ 0`, ตรวจ `VDS ≥ VGS − VP`) | `jfet_analyzer/self_bias.py` | ทำแล้ว |
| 6b | เพิ่ม CLI แสดง `IDQ / VGSQ / VDSQ / Status` | `run_self_bias.py` | ทำแล้ว + รันจริงแล้ว |
| 6c | ทดสอบ J4/J5 และช่วงรากทางฟิสิกส์ | `tests/test_self_bias.py` | รันผ่าน 3/3 (รวม 10/10) |
| 7 | เขียน `docs/validation.md` อย่างน้อย 4 cases ตาม Lab Step 7 | `docs/validation.md` | ทำแล้ว 7/7 PASS; unit test 11/11 |
| 8a | เขียน README + .gitignore | `README.md`, `.gitignore` | ทำแล้ว |
| 8b | Commit บน branch `main` | — | ทำแล้ว SHA `7b22d2185ba0135075903ecdb0dabc7248bb08ba` |
| 8c | Push ไป `origin` แล้วส่ง URL + SHA | `https://github.com/Noppadon007/jfet-analyzer.git` | **สำเร็จแล้ว** — login ด้วย GitHub CLI สำเร็จ, push `7c83e7a..795acf7`, remote `main = 795acf774de918bc4da832eed12ef4ff04f33e38` |
| 9a | ทำหน้า GitHub Pages แบบสถิต (ไม่เพิ่มโมดูล Python) | `index.html`, `.nojekyll` | ทำแล้ว |
| 9b | อัปเดต README ด้วยขั้นตอนเปิด Pages | `README.md` | ทำแล้ว |
| 9c | เปิด Pages จาก `main` / root แล้วส่ง URL | `https://noppadon007.github.io/jfet-analyzer/` | **สำเร็จ** — เปลี่ยน repo เป็น PUBLIC แล้วเลือก `main / (root)` ใน Settings → Pages; ทดสอบหน้าเว็บจริง: Pyodide พร้อม, ปุ่มคำนวณได้ 11 จุด และ Q-point J4 ถูกต้อง |
| 9d | แก้ข้อ \"เว็บไม่มีช่องใส่ค่า\": เพิ่มฟอร์ม + Pyodide เรียกโมดูลเดิม + วาดกราฟ Canvas | `index.html` | ทำแล้ว |
| 9e | ทดสอบหน้าเว็บผ่าน `python -m http.server 8765` | `index.html` | ทดสอบจริงใน browser: Pyodide โหลดสำเร็จ, ไม่มี console error, กดคำนวณได้ 11 จุด และ Q-point J4 ถูกต้อง |
| 9f | เปลี่ยน visibility เป็น PUBLIC และเปิด Pages | GitHub repo | ทำแล้วตามที่ผู้ใช้ยืนยัน; `gh repo view` แสดง `PUBLIC` |

## Step 5 — คำสั่งรัน

จากโฟลเดอร์ `jfet-analyzer`:

```bash
python run_transfer.py --idss 8 --vp -4 --steps 11
```

ติดตั้ง Python 3.12.10 ผ่าน `winget` แล้วในเครื่องนี้ ปัญหาคือ Terminal ที่เปิดอยู่ยังไม่เห็น PATH ใหม่ ให้ปิดแล้วเปิด Terminal ใหม่ก่อนรันคำสั่งด้านบน ถ้ายังขึ้นว่าไม่พบ `python` ให้ใช้พาธตรง ๆ แทน:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" run_transfer.py --idss 8 --vp -4 --steps 11
```

ติดตั้ง matplotlib 3.11.2 สำเร็จแล้ว (คำสั่งเดิมคือ `python -m pip install matplotlib`) จึงรันกราฟได้จริงแล้ว

ผลที่คาดจากการคำนวณด้วยมือ (`IDSS = 8 mA`, `VP = −4 V`) ใช้ตรวจว่ากราฟ/ตารางที่รันได้ถูกต้อง:

| VGS (V) | ID (mA) |
|---|---|
| −4.00 | 0.0000 |
| −3.60 | 0.0800 |
| −3.20 | 0.3200 |
| −2.80 | 0.7200 |
| −2.40 | 1.2800 |
| −2.00 | 2.0000 |
| −1.60 | 2.8800 |
| −1.20 | 3.9200 |
| −0.80 | 5.1200 |
| −0.40 | 6.4800 |
| 0.00 | 8.0000 |

## ฟังก์ชันใน Step 5 (รับ → ส่ง)

| ฟังก์ชัน | รับ | คืน |
|---|---|---|
| `_linspace` | `start, stop, steps` | รายการแรงดันรวม endpoint |
| `classify_region` | `vgs, vds, vp` | `cutoff / triode / saturation` |
| `saturation_current` | `idss, vp, vgs` | `ID` (mA) |
| `triode_current` | `idss, vp, vgs, vds` | `ID` (mA) |
| `operating_point` | `idss, vp, vgs, vds` | `OperatingPoint` พร้อม `notices` |
| `transfer_curve` | `idss, vp, steps, vgs_start, vgs_stop` | ชุด `CurvePoint` |
| `output_curves` | `idss, vp, vgs_values, vds_max, ...` | generator `(vgs, points)` |
| `validate` (CLI) | `idss, vp, steps` | ไม่มีคืนค่า หรือ error ทันที |
| `print_table` (CLI) | `points` | ข้อความใน terminal |
| `plot` (CLI) | `points, output, idss, vp` | ไฟล์ PNG |

## Step 6 — ผลรันจริง

คำสั่ง J4:

```bash
python run_self_bias.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
```

ผลที่ได้:

```text
IDQ  = 2.0000 mA
VGSQ = -2.0000 V   (check -IDQ*RS = -2.0000 V)
VDSQ = 9.0000 V
Status: saturation (valid)
```

คำสั่ง J5 (เปลี่ยนเฉพาะ `VDD = 6 V`):

```bash
python run_self_bias.py --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

ผลที่ได้:

```text
IDQ  = 2.0000 mA
VGSQ = -2.0000 V
VDSQ = 0.0000 V
Status: WARNING: model not applicable
Notice: VDS 0.0000 V < VGS - VP 2.0000 V: Shockley saturation model not applicable
```

## หมายเหตุ

- ห้ามเพิ่มโมดูลนอกเหนือจาก 6 โมดูลใน `docs/design.md`
- `Transfer Model` เป็น pure data อย่างเดียว ไม่พิมพ์ข้อความ ไม่วาดกราฟ; ส่วน print/plot อยู่ใน CLI
- Step 5 ของ Lab ยังต้องการผลรันจริงจากเครื่องผู้ใช้ ก่อนถือว่าเสร็จ
