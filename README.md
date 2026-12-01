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
- **Terminal Chat** สนทนาผ่านเทอร์มินัล ดู Debug หรือ Unicode Trace และเลือกส่งออก Feedback หลังตรวจตัวอย่าง

### System Architecture

Core ใน `thai_ai/` ใช้ Python Standard Library ตรวจ Raw Input และสร้าง Matching Text ก่อนจับคู่ ตรวจบริบท เลือก Intent และเลือกคำตอบจาก Template ที่อนุมัติ Terminal Chat และเครื่องมือประเมินเรียก Engine ผ่าน API แยกกัน [Behavioral Specification](docs/v0.1-behavior.md) · [Engine Integration Contract](DESIGN.md#54-engine-integration-contract-v01)

## Getting Started

ใช้ **CPython 3.14.8** ซึ่งเป็นรุ่นอ้างอิงที่ทดสอบ รันคำสั่งจาก Repository Root ใน Checkout ที่มี `run_chat.py` และ `requirements-chat.txt` [Python 3.14.8](https://www.python.org/downloads/release/python-3148/)

```bash
git clone https://github.com/siwakon8285/thai-anti-scam-ai.git
cd thai-anti-scam-ai
```

### Terminal Chat

Terminal Chat ใช้ dependency เสริม `prompt_toolkit==3.0.53` และ `wcwidth==0.9.5` ส่วนการเรียก Core ผ่าน Python ใช้ Standard Library [Version pins](requirements-chat.txt)

**macOS และ Linux** ใช้ Bash หรือ Zsh ตรวจว่า `python3 --version` ได้ `Python 3.14.8` แล้วรัน

```bash
python3 --version
python3 -B -m venv .venv
source .venv/bin/activate
python3 -B -m pip install -r requirements-chat.txt
python3 -B run_chat.py
```

ใช้ `python3 -B -m run_chat` เปิดแบบโมดูลได้เช่นกัน เมื่อเปิดเทอร์มินัลใหม่ให้ activate `.venv` อีกครั้ง

**Windows PowerShell** ใช้ Python จาก Virtual Environment โดยตรง ตรวจว่า `py -3.14 --version` ได้ `Python 3.14.8` แล้วรัน

```powershell
py -3.14 --version
py -3.14 -B -m venv .venv
.\.venv\Scripts\python.exe -B -m pip install -r requirements-chat.txt
.\.venv\Scripts\python.exe -B run_chat.py
```

ใช้ `.\.venv\Scripts\python.exe -B -m run_chat` เปิดแบบโมดูลได้ หากไม่มี `py` ให้ตรวจด้วย `python --version` แล้วใช้ `python -B -m venv .venv` เมื่อได้ 3.14.8

**หลักฐานการใช้งาน Terminal Chat** บน macOS arm64 มีผล PTY และ Owner ทดลองสนทนาและส่งออก Feedback ในเทอร์มินัลจริง ส่วนคู่มือ Linux และ Windows PowerShell เป็นขั้นตอนให้ทดลองและยัง `NOT_TESTED` การปรับสี Banner ใน TASK-017-R5 ตรวจ style และ ANSI ผ่าน macOS PTY ส่วนการยืนยันสีที่มองเห็นบน Dark/Light Theme รอ Owner ตรวจ [Development History](DESIGN.md#h-069--researchpybot-capability-gap--task-017-r5)

**เมื่อโปรแกรมแจ้งว่าขาด dependency** ให้ติดตั้งซ้ำด้วย Python จาก Virtual Environment บน macOS/Linux ให้รัน `source .venv/bin/activate` แล้วตรวจว่า `command -v python3` ชี้เข้า `.venv/bin/` หลังติดตั้งตามคู่มือ ให้ตรวจด้วย `python3 -B -m pip check` หรือ `.\.venv\Scripts\python.exe -B -m pip check` บน PowerShell หาก Linux แจ้งว่าขาด `venv` หรือ `ensurepip` ให้ตรวจวิธีเปิดใช้ส่วนนี้ของ Python ตามดิสโทร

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

**Feedback History** อยู่ในหน่วยความจำระหว่างเปิดแชต เก็บสูงสุด **10 คู่ล่าสุดที่เข้าเกณฑ์** สำหรับ `/report` และการเรียกข้อความเดิมด้วยปุ่มลูกศรขึ้น ข้อความที่เก็บได้ยาวไม่เกิน 2,048 และคำตอบไม่เกิน 4,096 Unicode code points เกณฑ์นี้ใช้กับการเก็บคู่ข้อความ ส่วน Engine ยังรับข้อความตามสัญญาเดิม **Terminal Chat** ใช้ `process_text()` ทีละข้อความและยังไม่ได้เชื่อม Session Memory

Terminal Chat ประมวลผลในเครื่องโดยไม่มี telemetry โปรแกรมเขียน JSON หลังได้รับ Consent เมื่อออกจากแชต คู่ที่ยังไม่ได้ส่งออกจะหายไป รายงาน UTF-8 เก็บข้อความเดิม ผลจาก Engine หมวด Feedback และ `consent` ค่า `engine.source_sha256` ระบุ fingerprint ของ source บนดิสก์เมื่อสร้าง Preview และ `engine.commit` เป็น `null` [Feedback Schema v1](docs/feedback-schema-v1.json)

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

`thai_ai.session` เก็บชื่อที่ผู้ใช้ระบุให้เรียกหนึ่งค่าใน snapshot แบบ immutable รองรับการบอกชื่อ เรียกคืน ยืนยัน และแก้ไขโดยระบุการแก้ชื่อชัดเจน ชื่อหลายช่วงในกรอบเขียนต้องคร่อมด้วย `"`. เมื่อชื่อใหม่ขัดกับชื่อเดิม ระบบคงชื่อเดิมและขอประโยคแก้ไขเต็ม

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

ตัวอย่างเป็น Caller แบบลำดับเดียว แอปที่รับหลายคำขอต้องตรวจ Session ID, generation และ revision ก่อน commit และก่อนเผยแพร่ผล ใช้ `reset_session()` เพื่อเสนอ snapshot ว่างใน generation ใหม่ ระบบเก็บข้อมูลใน RAM การถอนเฉพาะชื่อยังไม่รองรับ เมื่อพบคำท้ายกำกวมในกรอบที่ตรวจได้ เช่น «ค้าบ» ระบบขอให้ขีดขอบชื่อและคง State. ข้อความ «ใช่» ที่ไม่มีเรื่องอ้างถึงจะได้รับคำถามกลับ ส่วนการบอกชื่อเพื่อนที่ชัดเจนจะได้รับคำตอบรับโดยไม่เก็บชื่อเพื่อน [สัญญาและข้อจำกัด](docs/v0.1-name-memory-contract.md#amendment-r51) · [ผลตรวจซ้ำ](docs/v0.1-name-memory-evaluation.md#การตรวจซ้ำ-task-018-r51)

## Testing and Evaluation

ใช้ Python 3.14.8 จาก Root ของ Git Checkout เพื่อให้ชุด Development Runner ตรวจ source ได้ ชุด `unittest` รันได้ด้วย Standard Library บน PowerShell ใช้ `.\.venv\Scripts\python.exe` แทน `python3` ได้ [CI Workflow](.github/workflows/ci.yml)

```bash
python3 -B -m scripts.run_tests
```

Owner ยืนยันว่า TASK-017 ผ่าน CI และ Merge แล้ว พร้อมรายงาน Full Suite ก่อน Merge **191/191 ใน 2.449 วินาที** ผลนี้เป็น Baseline ของ TASK-018 R5.1 ผ่าน **217 test methods / 1,433 subtests** แบบไม่เรียก Git รวม Session Tests **38/38** และ regression เดิม **179/179**. Full Suite ของ Checkout คาด **229 methods** และรอ Owner รัน CI badge ด้านบนอ้างถึง `main` [ผลประเมิน R5](docs/v0.1-name-memory-evaluation.md)

`-B` ป้องกันการเขียน bytecode cache ใหม่เมื่อ import และ cache เดิมยังอยู่ หากพบ `Cached bytecode prevents source verification` ให้เก็บผลเดิมไว้ แล้วย้าย `__pycache__` ใต้ `thai_ai/` ไปไว้นอก Repository ด้วยตนเอง หรือใช้ Checkout ที่ source ตรงกันและไม่มี cache ก่อนรันชุดทดสอบอีกครั้ง [Python command-line options](https://docs.python.org/3.14/using/cmdline.html#cmdoption-B)

### Evaluation Architecture

Baseline ใช้ตัวจำแนก Always-UNKNOWN ส่วน Development Evaluator ตรวจ Engine สองรอบ ตรวจหลักฐานและบันทึกผลราย Sample ID [Development Evaluation Plan](docs/v0.1-development-evaluation-plan.md)

| หลักฐานบน Development Set 32 ตัวอย่าง | ผลที่บันทึก |
| --- | --- |
| [Reference Baseline](reports/baseline-v0.1.json) | Always-UNKNOWN ตรง Intent 4/32 (12.5%) |
| [รายงาน TASK-012](reports/v0.1-development-evaluation.md) | Engine ณ รอบที่รายงานตรง Intent 32/32 และผ่านการตรวจ Contract อัตโนมัติ 32/32 |
| [Manual Review](reports/v0.1-development-evaluation.json) | ยัง Pending 32/32 รายการ |

Development Set เป็นข้อความสมมติที่ใช้พัฒนากฎ ตัวเลขนี้อธิบายพฤติกรรมบนชุดดังกล่าว การประเมินอิสระต้องใช้ชุดข้อมูลแยกและผลที่รายงานนี้ยังไม่ครอบคลุมการตรวจจับการหลอกลวง

## Capability Roadmap

Python V0.1 เป็น Reference Implementation เป้าหมายระยะยาวคือแชร์ Core ข้าม Desktop, Android, iOS และ Web สถานะปัจจุบันอยู่ในขั้น Feasibility Research ส่วน Native PoC, Benchmark และการเลือกภาษา Production ยังรอหลักฐาน แผนถัดไปศึกษาบริบทสำหรับคำถามต่อเนื่องและ Response Diversity ก่อนพิจารณา Scam Detection [Cross-platform Feasibility](docs/cross-platform-feasibility.md) · [Adaptive Roadmap](DESIGN.md#7-roadmap-ตาม-branch-adaptive-roadmap)

## Documentation

- [Behavioral Specification](docs/v0.1-behavior.md) และ [Regression Specification](docs/v0.1-regression-spec.md) สำหรับสัญญาและผลคาดหวัง
- [Development Evaluation Plan](docs/v0.1-development-evaluation-plan.md) สำหรับเกณฑ์ประเมินและที่มาของรายงาน
- [PyBot Capability Gap Analysis](docs/pybot-capability-gap-analysis.md) สำหรับผลศึกษาแบบ static และข้อเสนอด้าน Thai NLU, Session และการประเมินหลายข้อความที่รอ Owner Review
- [PyBot Repository Architecture](docs/pybot-repository-architecture.md) สำหรับบัญชีซอร์สและกลไกที่ตรวจแบบ static เพื่อใช้เป็นกรณีศึกษาในการออกแบบ
- [Session Behavioral Contract](docs/v0.1-multi-turn-behavior-design.md#task-017-r3--session-behavioral-contract) สำหรับประวัติการออกแบบขอบเขต Name Memory ขั้นแรก
- [Thai Name Memory Research](docs/v0.1-name-memory-research.md) สำหรับผลตรวจ PyBot แบบ static และข้อเสนอพฤติกรรมภาษาไทย
- [Thai Name Memory Contract](docs/v0.1-name-memory-contract.md) สำหรับข้อกำหนด Name Memory และพฤติกรรมสนทนาใน Session. การคำนวณข้ามข้อความยังอยู่นอกขอบเขต
- [DESIGN.md](DESIGN.md) สำหรับแผนที่เอกสาร สถาปัตยกรรม และประวัติการพัฒนา

## Attribution

Terminal Chat ใช้ `prompt_toolkit 3.0.53` (BSD 3-Clause) และ `wcwidth 0.9.5` (MIT) [prompt_toolkit บน PyPI](https://pypi.org/project/prompt-toolkit/3.0.53/) · [wcwidth บน PyPI](https://pypi.org/project/wcwidth/0.9.5/)

Banner ใช้ ASCII Art จาก FIGlet `slant.flf` ของ Glenn Chappell โดย Paul Burton ปรับข้อมูล layout ของฟอนต์ในปี 1996 ทั้งแบบเต็มและแบบย่อใช้สีตัวอักษรเริ่มต้นของ Terminal Theme รวมถึง Theme ที่ผู้ใช้กำหนดเอง ที่ความกว้างต่ำกว่า 100 คอลัมน์จะแสดงเฉพาะชื่อ เวอร์ชันและเมนู [Slant font และ attribution](https://www.figlet.org/fonts/slant.flf) · [FIGlet License](https://raw.githubusercontent.com/cmatsuoka/figlet/master/LICENSE)
