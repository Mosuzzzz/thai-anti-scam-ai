![Thai Rule-based Anti-Scam AI — Research Project](docs/assets/ban.png)

# Thai Rule-based Anti-Scam AI

โครงการจบที่ศึกษาการพัฒนา AI ภาษาไทยแบบใช้กฎ เพื่อจำแนกเจตนาอย่างอธิบายได้และวางพื้นฐานสำหรับการประเมินความเสี่ยงในอนาคต

**V0.1 เป็นต้นแบบสนทนาภาษาไทยที่ยังตรวจจับการหลอกลวงไม่ได้**

[![CI on main](https://github.com/siwakon8285/thai-anti-scam-ai/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/siwakon8285/thai-anti-scam-ai/actions/workflows/ci.yml?query=branch%3Amain)

[ความสามารถ](#current-capabilities) · [ติดตั้งและเปิดแชต](#getting-started) · [ส่ง Feedback](#ส่ง-feedback-โดยสมัครใจ) · [ทดสอบและผลประเมิน](#testing-and-evaluation) · [แผนพัฒนา](#capability-roadmap)

## Current Capabilities

- **Engine V0.1** จำแนกข้อความไทยครั้งละหนึ่งรายการเป็นหนึ่งใน 8 Intent ตามวลีและบริบทที่รองรับ เช่น การทักทาย ถามชื่อหรือความสามารถ และขอความช่วยเหลือทั่วไป
- **ผลที่ตรวจย้อนกลับได้** `process_text()` คืน Intent ข้อความตอบ และ Rule ID เมื่อมีกฎชนะ ส่วน `decide()` แสดงเหตุผลและหลักฐานของการเลือกหรือการใช้คำตอบสำรอง
- **Name Memory** Python Session API จำชื่อเรียกหนึ่งค่าต่อ Session และรองรับการถาม ยืนยัน และแก้ชื่อในกรอบที่กำหนด
- **Terminal Chat** สนทนาแบบข้อความเดี่ยว ดู Debug หรือ Unicode Trace และเลือกส่งออก Feedback หลังตรวจตัวอย่าง การเชื่อม Session Memory อยู่ในแผน

### System Architecture

Core ใน `thai_ai/` ใช้ Python Standard Library ตรวจ Raw Input และสร้าง Matching Text ก่อนจับคู่ ตรวจบริบท เลือก Intent และเลือกคำตอบจาก Template ที่อนุมัติ Terminal Chat และเครื่องมือประเมินเรียก Engine ผ่าน API แยกกัน [Behavioral Specification](docs/v0.1-behavior.md) · [Engine Integration Contract](DESIGN.md#54-engine-integration-contract-v01)

## Getting Started

หาก Clone แล้ว ให้เปิดเทอร์มินัลที่ Repository Root ซึ่งมี `run_chat.py` และ `requirements-chat.txt`

```bash
git clone https://github.com/siwakon8285/thai-anti-scam-ai.git
cd thai-anti-scam-ai
```

### ติดตั้ง Python

**CPython 3.14.8** เป็นรุ่นอ้างอิงที่โครงการทดสอบ ช่องทางติดตั้งตามระบบอาจให้ Python 3.14 คนละ patch ซึ่งยังไม่มีผลทดสอบของโครงการสำหรับ patch นั้น หากมี Python 3.14.8 อยู่แล้ว ให้ข้ามไปที่ [Terminal Chat](#terminal-chat) และตรวจเวอร์ชันก่อนสร้าง Virtual Environment [ดาวน์โหลด Python 3.14.8](https://www.python.org/downloads/release/python-3148/)

**macOS** ใช้ตัวติดตั้ง macOS จากหน้า Python 3.14.8 เพื่อตรงกับรุ่นอ้างอิง หรือถ้ามี Homebrew ให้ติดตั้ง Python สาย 3.14 ด้วยคำสั่งด้านล่าง Homebrew เลือก patch ตาม Formula [Homebrew Formula](https://formulae.brew.sh/formula/python@3.14)

```bash
brew install python@3.14
```

**Windows (PowerShell)** ติดตั้ง Python install manager ตามเอกสารทางการ เปิด PowerShell ใหม่ แล้วใช้คำสั่งด้านล่างเพื่อติดตั้ง Python สาย 3.14 หากต้องการ 3.14.8 ให้เลือก Windows installer ที่ตรงกับสถาปัตยกรรมจากหน้า Python 3.14.8 [คู่มือ Python บน Windows](https://docs.python.org/3.14/using/windows.html)

```powershell
pymanager install 3.14
```

**Linux** แพ็กเกจและเวอร์ชันขึ้นกับดิสโทรและคลังที่เปิดใช้ ตัวอย่างสำหรับ Ubuntu ที่มีแพ็กเกจทั้งสองนี้ [คู่มือ APT](https://ubuntu.com/server/docs/how-to/software/package-management/) · [คลังแพ็กเกจ Python 3.14 ของ Ubuntu](https://archive.ubuntu.com/ubuntu/pool/universe/p/python3.14/)

```bash
sudo apt update
sudo apt install python3.14 python3.14-venv
```

หากคลังของดิสโทรไม่มีรุ่นที่ต้องการ ให้ใช้ source จากหน้า Python 3.14.8 และทำตามคู่มือ build โดยใช้ `make altinstall` เพื่อให้ได้คำสั่ง `python3.14` แยกจาก Python ของระบบ [คู่มือ Python บน Unix](https://docs.python.org/3.14/using/unix.html#building-python)

### Terminal Chat

Terminal Chat ใช้ dependency เสริม `prompt_toolkit==3.0.53` และ `wcwidth==0.9.5` ส่วนการเรียก Core ผ่าน Python ใช้ Standard Library [Version pins](requirements-chat.txt)

ตรวจผล `--version` จากบรรทัดแรกก่อนสร้าง `.venv` ผล `Python 3.14.8` ตรงกับรุ่นอ้างอิง หากยังเรียก Python สาย 3.14 ไม่ได้ ให้กลับไปที่ [ขั้นตอนติดตั้ง](#ติดตั้ง-python) หลังสร้าง `.venv` ให้เรียก Python ในโฟลเดอร์นั้นโดยตรง [คู่มือ venv](https://docs.python.org/3.14/library/venv.html)

**macOS และ Linux (Bash หรือ Zsh)**

```bash
python3.14 --version
python3.14 -B -m venv .venv
./.venv/bin/python -B -m pip install -r requirements-chat.txt
./.venv/bin/python -B run_chat.py
```

**Windows PowerShell**

```powershell
py -3.14 --version
py -3.14 -B -m venv .venv
.\.venv\Scripts\python.exe -B -m pip install -r requirements-chat.txt
.\.venv\Scripts\python.exe -B run_chat.py
```

หากไม่มี `py` ให้ใช้ `python --version` ตรวจว่า `python` เรียกเวอร์ชันที่ต้องการ แล้วใช้ `python -B -m venv .venv` แทนบรรทัดสร้าง environment

เปิดแชตแบบโมดูลได้โดยเปลี่ยน `run_chat.py` ในบรรทัดสุดท้ายเป็น `-m run_chat` หากโปรแกรมแจ้งว่าขาด dependency ให้รันบรรทัด `-m pip install` ซ้ำด้วย Python ใน `.venv` แล้วตรวจด้วย `-m pip check` หาก Linux แจ้งว่าขาด `venv` หรือ `ensurepip` ให้ตรวจว่าได้ติดตั้งแพ็กเกจ venv ของ Python รุ่นที่เลือกแล้ว

**ผลตรวจ Terminal Chat** มีหลักฐานบน macOS arm64 ผ่าน PTY และ Owner ทดลองสนทนากับส่งออก Feedback Owner รายงานว่าใช้งานได้บนอีกเครื่องหนึ่ง โดยยังรอรายละเอียด OS และสภาพแวดล้อม สถานะ Linux และ Windows ยัง `NOT_TESTED` การแสดงสี Banner บน Dark/Light Theme ยังรอ Owner ตรวจ [Development History](DESIGN.md#h-069--researchpybot-capability-gap--task-017-r5)

### คำสั่ง CLI

เปิดจากเทอร์มินัลแบบโต้ตอบ พิมพ์หรือวาง “สวัสดีครับ” ที่พรอมต์ `คุณ:` แล้วกด Enter พิมพ์ `/` ที่ต้นบรรทัดเพื่อดูเมนู Command Completion และใช้ Tab เลือกคำสั่ง

| คำสั่ง | ผล |
| --- | --- |
| `/help` | แสดงรายการคำสั่ง |
| `/debug` | เปิดหรือปิดการแสดง Intent และ Rule ID ของคำตอบ |
| `/trace` | เปิดหรือปิดการแสดง Raw Input แบบ escaped, code points และจำนวน code points เมื่อเปิดจะแสดงเวอร์ชันและพาธ Python กับพาธ Engine |
| `/report` | เลือกคู่ข้อความและคำตอบเพื่อตรวจตัวอย่างและยืนยันส่งออก Feedback |
| `/reset` | ล้างหน้าจอและวาด Banner ใหม่ โดยคง Debug, Trace และ Feedback History ของรอบเดิม |
| `/exit` | ออกจากโปรแกรม ใช้ `Ctrl+C` ที่พรอมต์แชต หรือ `Ctrl+D` เมื่อพรอมต์แชตว่างได้เช่นกัน |

### ส่ง Feedback โดยสมัครใจ

1. พิมพ์ `/report` กด Enter เพื่อเลือกคู่ล่าสุด หรือพิมพ์หมายเลขคั่นด้วยจุลภาค เช่น `1,3` โดย `1` คือคู่ล่าสุด
2. ให้คะแนนแต่ละคู่ด้วย `1` เมื่อตรงเจตนา หรือ `2` เมื่อไม่ตรงเจตนา ช่องเจตนาและความคิดเห็นข้ามได้ด้วย Enter และรับได้ช่องละ 1,000 Unicode code points
3. ตรวจ JSON Preview ทุกช่องก่อนส่งออก หากพบชื่อจริง เบอร์โทร IP พาธเครื่อง หรือข้อมูลส่วนตัว ให้ยกเลิกแล้วเลือกข้อความอื่น ระหว่างทำรายงาน ใช้ `/cancel` หรือ `Ctrl+C` เพื่อยกเลิก หรือใช้ `Ctrl+D` เมื่อพรอมต์ว่าง
4. ที่พรอมต์ `ยืนยัน (y/n):` ใช้ `y` หรือ `Y` เพื่อบันทึก หรือ `n` หรือ `N` เพื่อยกเลิก Enter เปล่าหรือค่าอื่นจะถามใหม่ เมื่อบันทึกสำเร็จ โปรแกรมแสดงตำแหน่งไฟล์ `feedback/report-*.json` ส่งไฟล์ที่ตรวจแล้วให้ Owner ด้วยตนเองผ่านช่องทางส่วนตัวที่ตกลงกัน

**Feedback History** เก็บใน RAM สูงสุด **10 คู่ล่าสุดที่เข้าเกณฑ์** สำหรับ `/report` และปุ่มลูกศรขึ้น ข้อความที่เก็บได้ยาวไม่เกิน 2,048 และคำตอบไม่เกิน 4,096 Unicode code points เกณฑ์นี้ใช้เฉพาะการเก็บประวัติ

Terminal Chat ประมวลผลในเครื่องโดยไม่มี telemetry และเขียน JSON หลังได้รับ Consent เมื่อออกจากแชต คู่ที่ยังไม่ได้ส่งออกจะหายไป รายงาน UTF-8 เก็บข้อความเดิม ผลจาก Engine หมวด Feedback และหลักฐานการยินยอม [Feedback Schema v1](docs/feedback-schema-v1.json) · [Source fingerprint](DESIGN.md#55-terminal-chat-และ-feedback)

`raw_input` คงข้อความที่ผู้ทดลองพิมพ์หรือวาง หากปกปิดข้อมูลในสำเนาให้ระบุว่าข้อความถูกแก้ไข ทีมวิจัยเก็บไฟล์ดิบไว้นอก Repository และให้คนทบทวนก่อนใช้ปรับกฎ Feedback แบบสมัครใจใช้ค้นหากรณีศึกษาได้ การวัด Accuracy ต้องใช้ชุดประเมินที่แยกจากข้อความที่ใช้พัฒนากฎ

### เรียก Engine จาก Python

```python
from thai_ai.engine import process_text

result = process_text("สวัสดีครับ คุณคือใคร")
assert result.intent == "BOT_IDENTITY"
assert result.rule_id == "identity.direct"
print(result.response)
```

### Name Memory ผ่าน Session API

`thai_ai.session` คืน immutable snapshot ให้ผู้เรียกเก็บใน RAM ชื่อหลายช่วงในกรอบเขียนต้องคร่อมด้วย `"` เมื่อชื่อใหม่ขัดกับชื่อเดิม ระบบคงชื่อเดิมและขอประโยคแก้ไขเต็ม

```python
from thai_ai.session import new_session, transition

state = new_session(session_id="demo")
first = transition("ผมชื่อเมฆครับ", state, session_id="demo", turn_id="t1")
assert first.base == state.version
state = first.next_state
recall = transition("ผมชื่ออะไรนะ", state, session_id="demo", turn_id="t2")
assert recall.result.response == "คุณบอกให้ผมเรียกคุณว่า เมฆ ครับ"
assert recall.next_state == state
```

ตัวอย่างเป็น Caller แบบลำดับเดียว แอปที่รับหลายคำขอต้องตรวจ Session ID, generation และ revision ก่อน commit และเผยแพร่ผล ใช้ `reset_session()` เพื่อสร้าง snapshot ว่างใน generation ใหม่ [Session lifecycle](docs/v0.1-name-memory-contract.md#atomic-transition-และ-lifecycle) · [ขอบเขตพฤติกรรม](docs/v0.1-name-memory-contract.md#amendment-r51)

## Testing and Evaluation

ใช้ Python 3.14.8 จาก Root ของ Git Checkout เพื่อให้ชุด Development Runner ตรวจ source ได้ ชุด `unittest` รันได้ด้วย Standard Library บน PowerShell ใช้ `py -3.14` หรือ `.\.venv\Scripts\python.exe` ที่ตรวจเวอร์ชันแล้วแทน `python3.14` ได้ [CI Workflow](.github/workflows/ci.yml)

```bash
python3.14 -B -m scripts.run_tests
```

Owner ยืนยันว่า TASK-018 ผ่าน Full Suite **229/229** ใน Checkout จริง และผ่าน Remote CI กับ Merge แล้ว CI badge ด้านบนแสดงสถานะของ `main` [ผลตรวจจาก Owner](DESIGN.md#task-018--หลักฐานจาก-owner)

`-B` ป้องกันการเขียน bytecode cache ใหม่ขณะ import หากพบ `Cached bytecode prevents source verification` ให้ Owner เก็บผลเดิมและรันซ้ำใน Checkout ที่ source ตรงกับ revision และไม่มี cache ใต้ `thai_ai/` [Python command-line options](https://docs.python.org/3.14/using/cmdline.html#cmdoption-B)

### Evaluation Architecture

Baseline ใช้ตัวจำแนก Always-UNKNOWN ส่วน Development Evaluator ตรวจ Engine สองรอบ ตรวจหลักฐานและบันทึกผลราย Sample ID [Development Evaluation Plan](docs/v0.1-development-evaluation-plan.md)

| หลักฐานบน Development Set 32 ตัวอย่าง | ผลที่บันทึก |
| --- | --- |
| [Reference Baseline](reports/baseline-v0.1.json) | Always-UNKNOWN ตรง Intent 4/32 (12.5%) |
| [รายงาน TASK-012](reports/v0.1-development-evaluation.md) | Engine ณ รอบที่รายงานตรง Intent 32/32 และผ่านการตรวจ Contract อัตโนมัติ 32/32 |
| [Manual Review](reports/v0.1-development-evaluation.json) | ยัง Pending 32/32 รายการ |

Development Set เป็นข้อความสมมติที่ใช้พัฒนากฎ ตัวเลขนี้อธิบายพฤติกรรมบนชุดดังกล่าว การประเมินอิสระต้องใช้ชุดข้อมูลแยกและผลที่รายงานนี้ยังไม่ครอบคลุมการตรวจจับการหลอกลวง

## Capability Roadmap

ข้อเสนองานถัดไปคือศึกษาบริบทของคำถามต่อเนื่องและความหลากหลายของคำตอบ Python V0.1 ใช้เป็น Reference Implementation สำหรับการศึกษา Core ข้ามแพลตฟอร์ม [Adaptive Roadmap](DESIGN.md#7-roadmap-ตาม-branch-adaptive-roadmap) · [Cross-platform Feasibility](docs/cross-platform-feasibility.md)

## Documentation

- [Behavioral Specification](docs/v0.1-behavior.md) และ [Regression Specification](docs/v0.1-regression-spec.md) สำหรับสัญญาและผลคาดหวัง
- [Name Memory Contract](docs/v0.1-name-memory-contract.md) และ [ผลประเมิน Name Memory](docs/v0.1-name-memory-evaluation.md) สำหรับพฤติกรรมและข้อจำกัดของ Session API
- [แผนที่เอกสาร](DESIGN.md#65-แผนที่เอกสาร) รวมงานวิจัยภาษาไทย การศึกษา PyBot และรายงานการทดลอง

## Attribution

Terminal Chat ใช้ `prompt_toolkit 3.0.53` (BSD 3-Clause) และ `wcwidth 0.9.5` (MIT) [prompt_toolkit บน PyPI](https://pypi.org/project/prompt-toolkit/3.0.53/) · [wcwidth บน PyPI](https://pypi.org/project/wcwidth/0.9.5/)

Banner ใช้ ASCII Art จาก FIGlet `slant.flf` ของ Glenn Chappell โดย Paul Burton ปรับข้อมูล layout ของฟอนต์ในปี 1996 ทั้งแบบเต็มและแบบย่อใช้สีตัวอักษรเริ่มต้นของ Terminal Theme รวมถึง Theme ที่ผู้ใช้กำหนดเอง ที่ความกว้างต่ำกว่า 100 คอลัมน์จะแสดงเฉพาะชื่อ เวอร์ชันและเมนู [Slant font และ attribution](https://www.figlet.org/fonts/slant.flf) · [FIGlet License](https://raw.githubusercontent.com/cmatsuoka/figlet/master/LICENSE)
