# JFET Curve Analyzer

Lab 5 · N-channel JFET Transfer Characteristic + DC Self-Bias · Python 3.12

## ติดตั้ง

```bash
python --version
python -m pip install matplotlib
```

ถ้า `python` ไม่ถูกKnown ให้ปิด Terminal แล้วเปิดใหม่ หรือใช้พาธตรง:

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

- `docs/ideas.md` — แนวคิดก่อน AI + AI Review
- `docs/design.md` — Requirements, Input/Output, Architecture Diagram
- `docs/writing-plan.md` — แผนแบ่งงานสั้น ๆ
- `docs/validation.md` — ตรวจผลจริง 7 cases พร้อมคำนวณด้วยมือ
- `jfet_analyzer/transfer_model.py` — สมการ Shockley/triode, region, curve data
- `jfet_analyzer/self_bias.py` — หา Q-point ด้วย bisection + ตรวจ saturation
- `run_transfer.py`, `run_self_bias.py` — CLI แสดงผล
- `tests/` — unit test
- `outputs/transfer_curve.png` — กราฟที่รันจริง

## ข้อจำกัดของแบบจำลอง

- ใช้ได้เฉพาะ n-channel ที่ `VP = VGS(off) < 0`
- Transfer ใช้ Shockley เฉพาะ `VP ≤ VGS ≤ 0`; `VGS ≤ VP` คือ cutoff; `VGS > 0` ปฏิเสธ
- Self-bias เลือกรากทางฟิสิกส์ `VP ≤ VGS ≤ 0` และต้องผ่าน `VDS ≥ VGS − VP` มิฉะนั้นแสดง Warning แทนการอ้างผลที่ผิด
