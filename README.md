# JFET Curve Analyzer

Lab 5 · N-channel JFET Transfer Characteristic + DC Self-Bias · Python 3.12

## 🔗 ลิงก์สำหรับส่งงาน

- **เว็บที่เปิดได้เลย (GitHub Pages):** <https://noppadon007.github.io/jfet-analyzer/>
- **Repo ต้นทาง:** <https://github.com/Noppadon007/jfet-analyzer>
- **Branch:** `main`
- **ไฟล์หน้าเว็บ:** [`index.html`](index.html) (อยู่ที่ root ของ repo)
- **รายละเอียดการส่ง:** [`SUBMISSION.md`](SUBMISSION.md)

## ติดตั้ง

```bash
python --version
python -m pip install matplotlib
```

ถ้า Terminal ขึ้นว่าไม่พบ `python` ให้ปิดแล้วเปิดใหม่ หรือใช้พาธตรง:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" --version
```

## รัน Transfer Curve

```bash
python run_transfer.py --idss 8 --vp -4 --steps 11
```

ได้ตาราง `VGS (V) | ID (mA)` และไฟล์กราฟ `outputs/transfer_curve.png` (แกนมีหน่วย mA/V)

ระบุช่วง `VGS` ได้เอง เช่น:

```bash
python run_transfer.py --idss 8 --vp -4 --vgs-start -5 --vgs-stop 0 --steps 13
```

## รัน Self-Bias Q-Point

```bash
python run_self_bias.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
python run_self_bias.py --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

ตัวอย่างผล J4 (ปกติ):

```text
IDQ  = 2.0000 mA
VGSQ = -2.0000 V
VDSQ = 9.0000 V
Status: saturation (valid)
```

ตัวอย่างผล J5 (`VDD` ต่ำ):

```text
IDQ  = 2.0000 mA
VGSQ = -2.0000 V
VDSQ = 0.0000 V
Status: WARNING: model not applicable
```

## หน่วยที่ใช้

`ID` เป็น mA, `R` เป็น kΩ, แรงดันเป็น V — ดังนั้น `VGS = −ID·RS` อยู่ในหน่วย V โดยตรง (mA × kΩ = V) ห้ามผสมกับ A/Ω โดยไม่แปลง

## ทดสอบ

```bash
python -m unittest discover -s tests -v
```

ผลที่ได้: **11 tests OK**

## ไฟล์ในโปรเจกต์

- `SUBMISSION.md` — สรุปลิงก์/_commit สำหรับส่งงาน
- `index.html` — หน้าเว็บ GitHub Pages (ฟอร์ม + Pyodide)
- `docs/ideas.md` — แนวคิดก่อน AI + AI Review
- `docs/design.md` — Requirements, Input/Output, Architecture Diagram
- `docs/writing-plan.md` — แผนแบ่งงานสั้น ๆ
- `docs/validation.md` — ตรวจผลจริง 7 cases พร้อมคำนวณด้วยมือ
- `jfet_analyzer/transfer_model.py` — สมการ Shockley/triode, region, curve data
- `jfet_analyzer/self_bias.py` — หา Q-point ด้วย bisection + ตรวจ saturation
- `run_transfer.py`, `run_self_bias.py` — CLI แสดงผล
- `tests/` — unit test
- `outputs/transfer_curve.png` — กราฟที่รันจริง

## ขึ้นเว็บด้วย GitHub Pages

ไฟล์ `index.html` ที่ root เป็นหน้าเว็บที่ **คำนวณจริงได้** (มีฟอร์มรับค่า + ตาราง + กราฟ Canvas + Q-point) โดยใช้ Pyodide รันโมดูลเดิมใน `jfet_analyzer/` ในเบราว์เซอร์ ไม่เพิ่มโมดูล Python และไม่ต้องมีเซิร์ฟเวอร์แอป วิธีเปิดใช้งาน:

1. Push โค้ดขึ้น `main` ให้สำเร็จก่อน (ตอนนี้ค้างอยู่เพราะ credential ถูกยกเลิก — ดูด้านล่าง)
2. ไปที่ repo → **Settings → Pages**
3. **Build and deployment → Deploy from a branch**
4. เลือก **Branch: `main`** และ **folder: `/ (root)`** → **Save**
5. รอ 1–2 นาที แล้วเปิด `https://noppadon007.github.io/jfet-analyzer/`

ทดสอบในเครื่องก่อนได้ด้วย:

```bash
python -m http.server 8000
```

แล้วเปิด `http://localhost:8000/` — ต้องเปิดแบบ HTTP (หรือ GitHub Pages) เพราะหน้าเว็บใช้ `fetch()` โหลดไฟล์ `.py` ไม่ใช่เปิดไฟล์ `index.html` โดยตรง

หน้าเว็บมีช่องกรอก `IDSS, VP, จำนวนจุด, ช่วง VGS, VDD, RD, RS` แล้วกดปุ่มคำนวณได้เลย ผลที่ได้มาจาก `transfer_curve()` และ `solve_self_bias()` ตัวเดียวกับ CLI

ไฟล์ `.nojekyll` มีอยู่แล้วเพื่อให้ Pages เสิร์ฟ `index.html`, `outputs/transfer_curve.png` และ `.py` ตรง ๆ ไม่ต้องรอ Jekyll build

ถ้า `git push` ขึ้นว่า `credential helper 'manager' told us to quit` แสดงว่าหน้า login ถูกปิด/ยกเลิก ให้รันใหม่แล้วกด **Sign in with your browser** แล้วอนุญาตให้ Git จัดการ credential:

```powershell
$g = Join-Path $env:LOCALAPPDATA 'Programs\Git\cmd\git.exe'
& $g push -u origin main
```

## ข้อจำกัดของแบบจำลอง

- ใช้ได้เฉพาะ n-channel ที่ `VP = VGS(off) < 0`
- Transfer ใช้ Shockley เฉพาะ `VP ≤ VGS ≤ 0`; `VGS ≤ VP` คือ cutoff; `VGS > 0` ปฏิเสธ
- Self-bias เลือกรากทางฟิสิกส์ `VP ≤ VGS ≤ 0` และต้องผ่าน `VDS ≥ VGS − VP` มิฉะนั้นแสดง Warning แทนการอ้างผลที่ผิด
