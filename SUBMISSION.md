# SUBMISSION — Lab 05 JFET Project

## ลิงก์ที่ส่ง

| รายการ | ลิงก์ / ค่า |
|---|---|
| **เว็บที่เปิดได้เลย (GitHub Pages)** | <https://noppadon007.github.io/jfet-analyzer/> |
| **Repo ต้นทาง (PUBLIC)** | <https://github.com/Noppadon007/jfet-analyzer> |
| **Branch ที่ใช้** | `main` |
| **Commit ที่เปิด Pages สำเร็จ** | `8f5b23dda4105f45f2c117164972e8f14f9154eb` |
| **ดู commit ล่าสุด** | <https://github.com/Noppadon007/jfet-analyzer/commits/main> |

## เว็บอยู่ใน Git ตรงไหน

GitHub Pages สร้างจากไฟล์ใน repo นี้เอง (branch `main`, folder `/ (root)`) ไม่ได้อยู่คนละที่:

- [`index.html`](index.html) — หน้าเว็บหลัก มีฟอร์มรับค่า + ตาราง + กราฟ Canvas + Q-point (ใช้ Pyodide รันโมดูลเดิมในเบราว์เซอร์)
- [`.nojekyll`](.nojekyll) — ให้ Pages เสิร์ฟไฟล์ `.py` และ PNG ตรง ๆ
- [`outputs/transfer_curve.png`](outputs/transfer_curve.png) — กราฟตัวอย่าง
- [`jfet_analyzer/transfer_model.py`](jfet_analyzer/transfer_model.py) — สมการ Shockley / triode / region / curve
- [`jfet_analyzer/self_bias.py`](jfet_analyzer/self_bias.py) — หา Q-point ด้วย bisection + ตรวจ saturation

Setting ที่ใช้: repo → **Settings → Pages → Deploy from a branch → `main` / `(root)` → Save**

## สิ่งที่เว็บทำได้

- กรอก `IDSS (mA)`, `VP (V)`, จำนวนจุด, ช่วง `VGS` แล้วกด **คำนวณ Transfer Curve** → ได้ตาราง `VGS (V) | ID (mA)` และกราฟที่มีหน่วยครบ
- กรอก `VDD (V)`, `RD (kΩ)`, `RS (kΩ)` แล้วกด **คำนวณ Self-Bias Q-Point** → ได้ `IDQ`, `VGSQ`, `VDSQ`, `Status` (พร้อม Notice ถ้าแบบจำลองใช้ไม่ได้)
- ไม่ต้องติดตั้ง Python ในเครื่องที่เปิดเว็บ เพราะ Pyodide รันโค้ดจาก repo ในเบราว์เซอร์

## ผลตรวจที่แนบใน repo

- [`docs/validation.md`](docs/validation.md) — 7 cases พร้อม Expected / Observed / PASS-FAIL และคำนวณด้วยมือ
- [`docs/design.md`](docs/design.md) — สถาปัตยกรรม 6 โมดูล
- [`docs/writing-plan.md`](docs/writing-plan.md) — สถานะงานทั้งหมด
- Unit test: **11/11 ผ่าน** (`python -m unittest discover -s tests -v`)

## ตัวอย่างผลที่ตรวจบนเว็บจริง

```text
Transfer: -4.0000 V → 0.0000 mA | -2.0000 V → 2.0000 mA | 0.0000 V → 8.0000 mA (11 จุด)
Self-Bias J4: IDQ=2.0000 mA, VGSQ=-2.0000 V, VDSQ=+9.0000 V, Status: saturation (valid)
Self-Bias J5 (VDD=6 V): VDSQ=0.0000 V → WARNING: model not applicable
```
