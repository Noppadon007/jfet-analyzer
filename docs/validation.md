# Validation — Lab 5 Step 7

หน่วยที่ใช้ตลอดไฟล์นี้: `ID` เป็น mA, `R` เป็น kΩ, แรงดันเป็น V (mA × kΩ = V โดยตรง ห้ามผสมกับ A/Ω)

ผล Observed ด้านล่างมาจากการรันจริงบน Python 3.12.10 ไม่ใช่การคาดเดา

## คำสั่งที่รัน

```bash
python run_transfer.py --idss 8 --vp -4 --steps 11
python run_self_bias.py --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
python run_self_bias.py --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
python run_transfer.py --idss 8 --vp 4 --steps 5
python run_transfer.py --idss 8 --vp -4 --vgs-stop 0.6 --steps 3
python -m unittest discover -s tests -v
```

## ตารางตรวจสอบผล

| Case | Input / เงื่อนไข | Expected | Observed | PASS/FAIL |
|---|---|---|---|---|
| **J1** | `IDSS=8 mA, VP=−4 V, VGS=0 V` | `ID = IDSS = 8 mA` | `+0.00 V → 8.0000 mA` | **PASS** |
| **J2** | `IDSS=8 mA, VP=−4 V, VGS=VP` | `ID → 0` (cutoff) | `−4.00 V → 0.0000 mA` | **PASS** |
| **J3** | `IDSS=8 mA, VP=−4 V, VGS=−2 V` | `ID = 8(1−0.5)² = 2.0 mA` | `−2.00 V → 2.0000 mA` | **PASS** |
| **J4** | `VDD=15 V, RD=2 kΩ, RS=1 kΩ, IDSS=8 mA, VP=−4 V` | `IDQ=2 mA, VGSQ=−2 V, VDSQ=9 V`, อยู่ saturation | `IDQ=2.0000 mA, VGSQ=−2.0000 V, VDSQ=9.0000 V, Status: saturation (valid)` | **PASS** |
| **J5** | เหมือน J4 แต่ `VDD=6 V` | `IDQ/VGSQ` เท่าเดิม แต่ `VDSQ=0 V < VGS−VP=2 V` → ต้องเตือน | `IDQ=2.0000 mA, VGSQ=−2.0000 V, VDSQ=0.0000 V, Status: WARNING: model not applicable` | **PASS** |
| **J6a** | `VP=+4 V` (n-channel ใช้ไม่ได้) | Reject พร้อม error message | `ValueError: VP must be < 0 V for an n-channel JFET` | **PASS** |
| **J6b** | `--vgs-stop 0.6 V` | แจ้งว่าอยู่นอกขอบเขต Lab | `ValueError: VGS > 0 is outside the scope of this lab` | **PASS** |

## การคำนวณอ้างอิงด้วยมือ

### Transfer — กรณี J3

สมการ Shockley:

```text
ID = IDSS (1 − VGS/VP)²
   = 8 (1 − (−2)/(−4))²
   = 8 (1 − 0.5)²
   = 8 × 0.25
   = 2.0 mA
```

โปรแกรมให้ `2.0000 mA` ที่ `VGS = −2.00 V` → ตรงกัน

### Self-Bias — กรณี J4

เงื่อนไข self-bias: `VGS = −ID·RS = −ID×1 = −ID` (V)

แทนใน Shockley:

```text
ID = 8 (1 − (−ID)/(−4))² = 8 (1 − ID/4)²
```

ลอง `ID = 2 mA` → `8(1 − 0.5)² = 2 mA` → สอดคล้อง จึงเป็นรากที่ถูกต้อง

```text
VGSQ = −2×1 = −2.0000 V
VDSQ = VDD − ID(RD+RS) = 15 − 2(2+1) = 9.0000 V
VGSQ − VP = −2 − (−4) = 2.0000 V
```

ตรวจเงื่อนไขแบบจำลอง: `VDSQ = 9 V ≥ 2 V` → ใช้ Shockley ได้ จึงรายงาน Status เป็น `saturation (valid)`

การเลือกราก: โปรแกรมจำกัด `ID ∈ [0, min(IDSS, −VP/RS)] = [0, 4] mA` ซึ่งทำให้ `VGS ∈ [−4, 0] V` เสมอ ไม่ได้เลือกจากสมการกำลังสองแล้วเดาเอา

### กรณี J5 (Warning)

`VDD` ไม่ปรากฏในสมการ `ID = 8(1 − ID/4)²` จึงได้ `IDQ/VGSQ` เท่า J4 แต่:

```text
VDSQ = 6 − 2(2+1) = 0.0000 V
VGSQ − VP = 2.0000 V
0 V < 2 V → ไม่ผ่านเงื่อนไข saturation
```

โปรแกรมจึงแจ้ง `WARNING: model not applicable` แทนการอ้างผลว่าเป็น Q-point ที่เชื่อถือได้

## สรุป

- ตารางมี **7 cases** (เกณฑ์ Lab อย่างน้อย 4) ครบทั้ง Transfer, Self-Bias ปกติ, กรณี Warning และ Input Validation
- มีการแทนค่าด้วยมืออย่างน้อย 1 กรณี Transfer (J3) และ 1 กรณี Self-Bias (J4)
- ผลรันจริงตรงกับที่คำนวณด้วยมือทุกกรณี → **PASS 7/7**
- กราฟที่ได้: `outputs/transfer_curve.png` (แกนมีหน่วย `VGS (V)` และ `ID (mA)`)
- Unit test รันผ่าน **11/11**
