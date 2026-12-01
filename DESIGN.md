# DESIGN — Thai Rule-based Anti-Scam AI

> เอกสารกลางสำหรับการออกแบบ แผนพัฒนา และประวัติการทดลองของโครงการจบ
>
> - ฉบับเอกสาร 0.2 (ปรับสถานะและ Adaptive Roadmap) | วันที่ 30 พฤศจิกายน 2569 (2026-11-30)
> - V0.1 มี Engine แบบข้อความเดี่ยว Name Memory ผ่าน Python Session API และ Terminal Chat พร้อม Feedback Export ที่ Owner ทดลองบน macOS ผลประเมินชุดพัฒนาที่เผยแพร่มาจาก TASK-012 ซึ่งยังรอ Manual Review การประเมินอิสระและ Scam Detection อยู่ในแผน
> - Repository: `thai-anti-scam-ai` (ชื่อที่เจ้าของโครงการเลือก); ชื่อทางการของงานวิจัยยังไม่สรุป

## Development Progress

รายการนี้ติ๊กเมื่อมีบันทึกว่า Owner ยืนยัน Merge แล้ว หลักฐานการเริ่มโครงการบน `main` อยู่ใน [H-004](#h-004--main--repository-initialization)

- [x] TASK-002 — `chore/project-foundation` — วางโครงสร้างโครงการ [H-007](#h-007--choreproject-foundation--ปิด-task-002)
- [x] TASK-003 — `ci/github-actions` — เพิ่ม Local Runner และ CI [H-010](#h-010--cigithub-actions--ปิด-task-003-และ-task-003-r1)
- [x] TASK-004 — `test/v0.1-baseline` — ชุดพัฒนาและ baseline [H-020](#h-020--testv01-baseline--ปิด-task-004-และ-readme-refinement)
- [x] TASK-005 — `design/v0.1-behavioral-contract` — สัญญาภาษาและ Regression V0.1 [H-030](#h-030--designv01-behavioral-contract--ปิด-task-005)
- [x] TASK-006 — `feat/v0.1-runtime-foundation` — Validation, NFC และ Result [H-033](#h-033--featv01-runtime-foundation--ปิด-task-006-และ-task-006-r1)
- [x] TASK-007 — `feat/v0.1-rule-matching-guards` — Matcher, Guards และ Candidates [H-035](#h-035--featv01-rule-matching-guards--ปิด-task-007)
- [ ] TASK-008 — `design/v0.1-candidate-resolver` — ออกแบบ Resolver และ Decision Evidence · Pending Confirmation [H-037](#h-037--designv01-candidate-resolver--task-008-r1)
- [ ] TASK-009 — `feat/v0.1-candidate-resolver` — พัฒนา Resolver · Pending Confirmation [H-039](#h-039--featv01-response-selection--task-010)
- [ ] TASK-010 — `feat/v0.1-response-selection` — เลือก Response Template · Pending Confirmation [H-039](#h-039--featv01-response-selection--task-010)
- [ ] TASK-011 — `feat/v0.1-engine-integration` — ประกอบ Stateless Engine · Pending Confirmation [H-040](#h-040--featv01-engine-integration--task-011)
- [ ] TASK-012 — `eval/v0.1-development-evaluation` — ประเมิน Development Set · Pending Confirmation [H-045](#h-045--evalv01-development-evaluation--task-012-r2)
- [x] TASK-013 — `feat/v0.1-conversational-coverage` — เพิ่มความครอบคลุมบทสนทนา [H-051](#h-051--featv01-thai-language-analysis--task-014-r1)
- [x] TASK-014 — `feat/v0.1-thai-language-analysis` — วิเคราะห์และเพิ่มกรอบภาษาไทย [H-055](#h-055--featv01-thai-conversation-quality--task-015-r1)
- [x] TASK-015 — `feat/v0.1-thai-conversation-quality` — ปรับความหมายและถ้อยคำตอบ [H-059](#h-059--featv01-interactive-terminal-chat--task-016-r1)
- [x] TASK-016 — `feat/v0.1-interactive-terminal-chat` — Terminal Chat และ Feedback [H-065](#h-065--researchpybot-capability-gap--task-017-r1)
- [x] TASK-017 — `research/pybot-capability-gap` — ศึกษาช่องว่าง PyBot และออกแบบ Session [H-070](#h-070--featv01-session-memory--task-018-r1)
- [ ] TASK-018 — `feat/v0.1-session-memory` — In Progress
  - R1 ศึกษากลไกชื่อเทียบ PyBot · R2 และ R2.1 ร่างและปรับสัญญาที่ Owner อนุมัติสำหรับ Test-first ใน R3 · R3 ทำ State Foundation และเทสต์ · R4 เพิ่ม Name Memory และตรวจผ่านชุดเป้าหมาย
  - R5 ประเมิน 32 ข้อความบนสอง State และบทสนทนา 15 Turn · R5.1 แก้กรณีเขียนชื่อผิดที่พบและทดสอบซ้ำ · คงรายการเปิดไว้จน Owner รัน Full Suite และยืนยัน Merge

งานในอนาคตอยู่ใน [Adaptive Roadmap](#7-roadmap-ตาม-branch-adaptive-roadmap) และเพิ่มเข้ารายการนี้เมื่อเริ่มงานจริง อัปเดตสถานะเมื่อมีหลักฐานใหม่

## 1. วัตถุประสงค์และขอบเขต

พัฒนา Rule-based AI ภาษาไทยด้วย Python ขึ้นเอง เพื่อจำแนกเจตนา ทำความเข้าใจบริบท ตรวจจับสัญญาณความเสี่ยงจากการหลอกลวง อธิบายเหตุผล และแนะนำวิธีป้องกัน โดยไม่ใช้ LLM เป็นแกนประมวลผลขณะทำงาน ใช้ Codex เป็นเครื่องมือช่วยพัฒนาเท่านั้น

โครงการมีสองส่วน: (1) AI Engine เป็นผลงานหลัก (2) Application ที่นำ AI ไปใช้งานจริงเมื่อผ่านเกณฑ์ที่ตกลงกับอาจารย์แล้ว รูปแบบผลิตภัณฑ์ยังไม่กำหนด

คำถามวิจัยเบื้องต้น: การปรับปรุงกฎและการประมวลผลภาษาไทยแบบวนซ้ำเพิ่มความถูกต้องในการจำแนกเจตนาและความเสี่ยงได้เพียงใด ภายใต้ข้อจำกัดด้านทรัพยากรและความสามารถในการอธิบายผล

| ประเด็น | สถานะ |
| --- | --- |
| แนวคิดพัฒนา AI เองเพื่อป้องกันการหลอกลวง | ได้รับความเห็นชอบจากอาจารย์ 27 พ.ย. 2569 |
| Python, Rule-based, Terminal, Automated Test, Codex, ศึกษา PyBot | แนวทางโครงการตาม PROJECT_CONTEXT.md |
| Git โดยเจ้าของโครงการเท่านั้น และพัฒนาทีละ Branch | ข้อตกลงการทำงานกับเจ้าของโครงการ |
| DESIGN.md ภาษาไทย ยกเว้นศัพท์เทคนิค และบันทึก History ตาม Branch | ข้อตกลงการทำงานกับเจ้าของโครงการ |
| โครงสร้าง Branch, สถาปัตยกรรมย่อย, Acceptance Criteria ในเอกสารนี้ | ข้อเสนอเพื่อทบทวน ไม่ใช่สิ่งที่อาจารย์อนุมัติทั้งหมด |
| ชื่อทางการของงานวิจัย ประเภทภัย เกณฑ์เชิงตัวเลข ผลิตภัณฑ์ NLP/OCR/Speech-to-Text | ยังไม่ตัดสินใจ |

ไม่เริ่ม Frontend, Backend API, Database, Docker, Cloud LLM, Deployment หรือ ML Framework ในต้นแบบแรก เริ่มจาก Python Standard Library และเพิ่ม Dependency เฉพาะเมื่อมีหลักฐานว่าจำเป็นและได้รับอนุมัติ ไม่สร้างฟังก์ชันหลอกลวงคนจริง

## 2. หลักฐานและเอกสารต้นทาง

- `PROJECT_CONTEXT.md` ฉบับ 27 พ.ย. 2569: บริบทโครงการหลัก ขอบเขตและ Roadmap เดิม (ควรเก็บสำเนาใน Repository เมื่อเริ่มงาน หากเจ้าของโครงการอนุญาต)
- ผล Terminal ที่เจ้าของโครงการส่งในบทสนทนา: Environment Inspection สองชุด วันที่ 27 พ.ย. 2569
- `TASK 001 — รายงานสถาปัตยกรรม Hugging Face PyBot`: รายงานที่ Codex ส่งกลับในไฟล์ข้อความแนบ วันที่ 27 พ.ย. 2569; เสนอให้เก็บรายงานฉบับเต็มไว้ใน `docs/research/pybot-study.md` พร้อมแหล่งอ้างอิงเมื่อสร้าง Repository โดยไม่เก็บข้อมูลส่วนตัว
- ข้อตกลงการทำงานล่าสุดในบทสนทนา: ผู้ใช้จัดการ Git เอง ChatGPT เขียน Prompt และ Codex ดำเนินงานตามขอบเขต

ข้อมูลเกี่ยวกับ PyBot ในเอกสารนี้สรุปจากรายงาน Codex ไม่ใช่การตรวจสอบซอร์สทุกบรรทัดซ้ำโดย ChatGPT ไม่ได้รัน PyBot ในการศึกษา TASK-001 และไม่มีการรับรองตัวเลข Benchmark ของ PyBot หรือของ AI เรา

## 3. ผลการตรวจสอบสภาพแวดล้อม (Phase 1)

| รายการ | ผลที่รายงานจาก Terminal |
| --- | --- |
| macOS | 27.2.1 (26B131) |
| สถาปัตยกรรม / CPU | arm64 / Apple M4 |
| RAM | 16 GiB |
| Python | 3.14.8 (`/opt/homebrew/bin/python3`) |
| Pip | 26.2.1 |
| Git | 2.54.0 (Apple Git-157) |
| Codex CLI | 0.172.0 |
| Authentication | Logged in using ChatGPT |
| Workspace | `~/Project` มีอยู่แล้ว |
| Standard Library | Import `sys`, `re`, `json`, `unittest`, `venv`, `unicodedata` สำเร็จ |
| Pseudo Terminal | ผ่านการทดสอบด้วย `zsh -f` |
| พื้นที่จัดเก็บ | ว่าง 7.7 GiB, Capacity 97% ตาม `df -h` ณ เวลาตรวจ |

ข้อจำกัด: พื้นที่เหลือน้อย แต่ต้นแบบ Standard Library ขนาดเล็กเริ่มได้ ควรตรวจพื้นที่ก่อนสร้างไฟล์จำนวนมาก คำเตือนเดิมของ Zsh/Spaceship มีแนวโน้มเกี่ยวข้องกับการตั้งค่า Shell แต่ยังไม่ทราบสาเหตุแน่ชัด ไม่ต้องลบไฟล์หรือแก้ Shell ตอนนี้ ผล Import ไม่ใช่การยืนยันว่าโปรแกรมทุกส่วนทำงานแล้ว

## 4. กรณีศึกษา PyBot (Phase 2 / TASK-001)

Repository: https://github.com/huggingface/pybot\
Revision ที่ Codex รายงานว่าตรวจ: `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e`\
Source revision ที่ CLI ระบุ: `24cbc0439e07fd015c0747ab3be6e782a42b5c5b` (Codex รายงานว่าไม่พบใน API ของ Repository สาธารณะ)

### 4.1 ข้อค้นพบจากรายงาน

- Runtime ใช้ Python Standard Library; `pyproject.toml` ประกาศ Python >= 3.8 และไม่มี Runtime Dependencies; build dependency เป็นอีกเรื่องหนึ่ง
- รายงานนับไฟล์ทั้งหมด 537 ไฟล์ โดยมี Python 528 ไฟล์ใต้ `bot/` และ 636,551 บรรทัดรวมบรรทัดว่างและ Comment
- Runtime ค้นและจัดลำดับโมดูลด้วย Priority เรียก `observe` เพื่ออัปเดต State, เรียก `respond` เพื่อเสนอ Candidate, ใช้ Arbiter เลือกคำตอบและ State ของผู้ชนะ แล้วเรียก `after` และบันทึก Turn; การทำสำเนา State มีข้อยกเว้นตามรายงาน
- Understanding ใช้ Normalization, Keyword, Regex, Intent และ Context; Memory สกัด Fact และบันทึกการเปลี่ยนค่า; Knowledge ใช้ Entry, Guard, Index และการจัดอันดับ; Response ใช้ Template, Pool, ฟังก์ชันและ Fallback
- ไม่พบ LLM inference ในเส้นทางตอบที่รายงานตรวจ; ขั้นพัฒนาใช้ Coding Agent และผลประเมินที่ผู้เผยแพร่รายงานใช้ LLM Judge ซึ่งต่างจาก Runtime
- ชุดทดสอบสาธารณะที่ตรวจพบมี `tests/test_cli.py` จำนวน 12 Test Methods ไม่พบ Benchmark Harness และชุดข้อมูลพัฒนาภายในใน Snapshot ที่ตรวจ
- SmolTalkBench มี 1,000 English Single-turn Prompts; README รายงาน Win Rate จาก 0% เป็น 26% แต่ไม่สามารถยืนยันซ้ำหรือใช้แทน Intent Accuracy ภาษาไทย, Context Accuracy หรือ Scam Detection Accuracy ได้
- License ที่รายงานพบคือ Apache 2.0 หากนำโค้ดมาแจกจ่ายต้องปฏิบัติตามเงื่อนไข License และ Attribution ที่เกี่ยวข้อง โครงการเราตั้งใจเขียน Implementation ใหม่ ไม่คัดลอกกฎหรือคลังคำตอบของ PyBot และจะพิจารณา License ของโครงการเองแยกต่างหาก

### 4.2 เส้นทางการทำงานโดยสรุป

```mermaid
flowchart TD
    A[CLI รับข้อความ] --> B[Observe บน State ร่วม]
    B --> C[Respond เสนอ Candidates]
    C --> D[Arbiter เลือกคำตอบ]
    D --> E[After และบันทึก Turn]
    E --> F[CLI แสดงผล]
```

### 4.3 กรณีศึกษาเรื่องรูปประโยค

| ข้อความสมมติ | ผลจาก Static Analysis ของ Codex |
| --- | --- |
| `My name is Poopa` | กฎแนะนำตัวมีส่วน `is` ที่ตรง Pattern สกัดชื่อและบันทึก Fact ได้ตามเส้นทางที่ศึกษา |
| `my name poopa` | ขาดส่วนที่ Regex ต้องการ จึงไม่สร้าง Fact ชื่อใหม่ผ่านเส้นทางแนะนำตัวที่ตรวจใน Session ใหม่ |

Regex หลักใช้ `re.I` จึงไม่ใช่เพราะตัวพิมพ์ใหญ่/เล็กเพียงอย่างเดียว หากใช้ Session เดียวกัน อาจมีชื่อเดิมค้างอยู่ ผลข้างต้นไม่ใช่ผลรันใหม่ ไม่ทราบข้อความตอบสุดท้ายหรือโมดูลผู้ชนะจริง

บทเรียน: ต้องทดสอบประโยคที่มีเจตนาเดียวกันแต่รูปต่างกัน ภาษาไทยไม่เว้นช่องว่างทุกคำ มีการละประธาน คำลงท้าย ภาษาพูด คำย่อและคำปฏิเสธ จึงไม่ควรแปลกฎอังกฤษตรง ๆ

### 4.4 แนวทางถ่ายทอดความรู้

| นำมาประยุกต์ | ยังไม่ใช้ในต้นแบบแรก |
| --- | --- |
| แยก Normalization, Matching, State Update, Response | ระบบค้นหาโมดูลแบบ Dynamic จำนวนมาก |
| กฎมี Rule ID และลำดับที่ตรวจสอบได้ | Deepcopy State ให้ทุก Candidate |
| เก็บข้อความต้นฉบับและรูปที่ปรับแล้วแยกกัน | คลังความรู้ทั่วไปและกฎภาษาอังกฤษของ PyBot |
| ทดสอบ Intent, Fallback และ Context ตามเวอร์ชัน | ใช้ LLM Judge เป็น Metric หลัก |
| เพิ่ม Knowledge Entry และ Index เมื่อจำเป็น | สร้างระบบขนาดใหญ่ก่อนพิสูจน์ Baseline |

Codex เสนอ Memory ใน V0.1; เอกสารนี้เสนอคง Roadmap เดิม โดยเพิ่ม Memory ใน V0.5 เพื่อแยกผลของแต่ละความสามารถชัดเจน ต้องทบทวนก่อนเริ่ม Implementation

### 4.5 แหล่งอ้างอิงสำหรับตรวจซ้ำ

ลิงก์ต่อไปนี้มาจากรายงาน Codex ที่แนบ ไม่ได้ยืนยันใหม่ทุกลิงก์ในขั้นจัดทำเอกสารนี้:

- [README](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/README.md) และ [LICENSE](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/LICENSE)
- [Commit](https://github.com/huggingface/pybot/commit/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e), [Tree](https://api.github.com/repos/huggingface/pybot/git/trees/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e?recursive=1), [pyproject.toml](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/pyproject.toml)
- [Runtime — Turn](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py#L82-L120)
- [Name Patterns](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/facts.py#L275-L309), [Memory Store](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/memory_store.py#L875-L891)
- [Arbiter](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L1014-L1072), [Knowledge Lookup](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4649-L4694)
- [CLI Tests](https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/tests/test_cli.py), [SmolTalkBench](https://huggingface.co/datasets/HuggingFaceSwarms/SmolTalkBench/raw/e4bc258ec8b9380f5fa79725285a13ffa2c07670/README.md), [Unicode UAX #29](https://www.unicode.org/reports/tr29/tr29-49.html#Conformance)

ยังไม่ยืนยันเวลาในการตอบ RAM ความเข้ากันได้ขณะรันบนเครื่องโครงการ หรือ Benchmark ซ้ำของ PyBot ตามรายงาน TASK-001 ไม่มีการติดตั้ง แก้ไฟล์ Clone รันโค้ดที่ดาวน์โหลด หรือใช้ Git; เป็นการรายงานของ Codex ไม่ใช่ Audit ระบบไฟล์อิสระ

เอกสารต่อยอดจาก TASK-004-R4 รวบรวม Static Source Trace ที่ตรวจซ้ำจาก Public Snapshot ตาราง Mapping เหตุผลที่เลือกและไม่เลือกแนวทาง รวมถึงคำถามสำหรับนำเสนอ [PyBot Reference Mapping และเหตุผลด้านสถาปัตยกรรม](docs/pybot-reference-and-design-rationale.md)

## 5. สถาปัตยกรรม AI ของเรา

### 5.1 Prototype V0.1

```mermaid
flowchart TD
    A[CLI หรือ Unit Test] --> B[Engine]
    B --> C[Normalization]
    C --> D[Intent Matching]
    D --> E[Rule Selection]
    E --> F[Response Template หรือ Fallback]
    F --> G[Result: Intent / Rule ID / Response]
    G --> A
```

Engine แยกจาก CLI กฎมีลำดับชัดเจนและให้ผลซ้ำได้เมื่อ Input กับชุดกฎตรงกัน Engine ตรวจ Raw Input ก่อนสร้าง Matching Text ด้วย `strip() + NFC` และส่งข้อผิดพลาดตามสัญญา ส่วนคำตอบ `UNKNOWN` มาจากเส้นทางที่ตัดสินได้ตามปกติ

TASK-004 กำหนด Intent V0.1 แปดประเภท ได้แก่ `GREETING`, `BOT_IDENTITY`, `BOT_CAPABILITIES`, `THANKS`, `FAREWELL`, `HELP`, `UNKNOWN` และ `EMPTY_INPUT` ตาม D-013 ข้อกำหนดฉบับปัจจุบันแยกคำถามความสามารถออกจากการขอความช่วยเหลือทั่วไป และแยกข้อความว่างออกจากข้อความนอกขอบเขต [ข้อกำหนดพฤติกรรม AI V0.1](docs/v0.1-behavior.md)

Public API ใช้ข้อกำหนดที่ต่อยอดจาก D-014 โดย `process_text()` รับ built-in `str` และคืน `Result` ที่มี `intent`, `response` ภาษาไทย และ `rule_id` ตามสัญญาใน §5.4 Core ใช้ Python Standard Library ส่วน Terminal Chat ใช้ dependency เสริมของตนเอง

### 5.2 เป้าหมายสถาปัตยกรรมระยะยาว

```mermaid
flowchart TD
    A[ข้อความภาษาไทย] --> B[Normalization]
    B --> C[Intent และ Context]
    D[Session State] <--> C
    C --> E[Rule Engine]
    F[Knowledge Base พร้อมแหล่งอ้างอิง] --> E
    E --> G[Risk Assessment]
    G --> H[Explanation และ Advice]
    H --> I[CLI หรือ Application]
    J[ชุดทดสอบอิสระ] --> E
    J --> K[Benchmark Report]
```

Risk Result ควรมีระดับความเสี่ยง ประเภทที่เกี่ยวข้อง Rule ID หลักฐาน และคำแนะนำ ไม่แสดงคะแนนเป็นความน่าจะเป็นว่าบุคคลเป็นมิจฉาชีพเมื่อยังไม่ผ่าน Calibration; การไม่พบสัญญาณไม่ได้แปลว่าปลอดภัย ไม่พบข้อมูลเพียงพอให้ Abstain หรือถามเพิ่ม

#### ทิศทาง Cross-platform ที่เจ้าของโครงการอนุมัติ

- เป้าหมายระยะยาวคือรองรับ Android, iOS, Desktop และ Web โดยพิจารณา On-device Processing ตามข้อจำกัดของแต่ละแพลตฟอร์ม ใช้ Python เป็น Reference Implementation สำหรับศึกษาและพัฒนาพฤติกรรม AI ในระยะนี้ ภาษาสำหรับ Production ยังรอผลศึกษา
- ศึกษา Python, Rust, C++, Kotlin/Java และทางเลือกอื่นตามความเหมาะสม ใช้ผลทดลองเทียบความถูกต้องของภาษาไทย เวลา/ภาระ CPU หน่วยความจำ ขนาด Library ความปลอดภัย การเชื่อมต่อแพลตฟอร์ม และต้นทุนบำรุงรักษา Mobile Native Library และ Rust เป็นข้อเสนอของอาจารย์วันที่ 30 พฤศจิกายน 2569 การเลือกภาษายังรอหลักฐานจากการทดลอง
- ใช้ Behavioral Specification, Regression Tests และ Python Reference ตรวจความเทียบเท่าของ Engine หากเปลี่ยนภาษา โดยเทียบเวอร์ชันและนโยบาย Unicode, พฤติกรรม Regex แบบเต็มช่วง และการแปลง Evidence Span ให้ตรงพิกัด Unicode code points แบบครึ่งเปิดใน Matching Text
- TASK-016 ส่งมอบ Terminal Chat กับ Feedback Export และศึกษาการแชร์ Core ข้ามแพลตฟอร์มบนเอกสารและ Python Reference การทดลอง PoC, Benchmark และการเลือกภาษาสำหรับ Production ยังอยู่ในอนาคต เริ่มพิจารณา Scam Detection เมื่อพื้นฐานภาษาไทยและบทสนทนาผ่านเกณฑ์ที่ตกลงกับเจ้าของโครงการ [Feasibility Research](docs/cross-platform-feasibility.md) · [เกณฑ์ความพร้อมบทสนทนา](docs/v0.1-thai-conversation-quality.md#conversation-readiness-ก่อนพิจารณา-scam-detection)

### 5.3 โครงสร้าง Repository ระยะแรก (ข้อเสนอ; มี README เริ่มต้นแล้ว)

```text
thai-anti-scam-ai/            # ชื่อ Repository ที่เลือกแล้ว
├── README.md
├── DESIGN.md
├── AGENTS.md
├── .gitignore
├── thai_ai/
│   ├── __init__.py
│   ├── __main__.py
│   ├── engine.py
│   ├── normalization.py
│   ├── intents.py
│   └── responses.py
├── tests/
│   ├── __init__.py
│   └── test_intents.py
├── datasets/
│   └── development/
├── docs/
│   └── research/
│       └── pybot-study.md
└── reports/
```

สร้างเท่าที่ใช้จริงในแต่ละ Branch ไม่ต้องสร้างไฟล์เปล่าทั้งหมดพร้อมกัน เพิ่ม `context.py`, Knowledge Base และ Risk Modules เมื่อถึง Milestone ที่เกี่ยวข้อง เก็บ Held-out Evaluation แยกจาก Workspace ที่ Codex อ่านได้ ไม่ Commit ข้อมูลส่วนตัวหรือชุดประเมินที่ต้องปิดบังลง GitHub; `.gitignore` ไม่ใช่เครื่องมือป้องกันการเข้าถึงของ Agent

### 5.4 Engine Integration Contract V0.1

TASK-011 ประกอบ `thai_ai.engine.process_text(text, *, rules=...)` ให้คืน frozen `thai_ai.result.Result` ผู้เรียกใช้ชุดกฎเริ่มต้น หรือส่ง tuple ของ `Rule` ผ่าน keyword `rules` ชุดใน TASK-011 มีแปดกฎ ส่วน `matching._DEFAULT_RULES` ปัจจุบันมีสิบกฎและไม่มี explicit UNKNOWN `EMPTY_INPUT` มาจาก Input Routing [Engine entry point](thai_ai/engine.py) · [Default Rules](thai_ai/matching.py)

| ขั้น | ข้อมูลเข้า → ออก | สัญญาข้อผิดพลาด |
| --- | --- | --- |
| Registry | tuple ของ Rule → `RuleRegistry` ที่ตรวจแล้วหนึ่ง instance ต่อการเรียก | `RuntimeError` จาก Configuration เกิดก่อนอ่าน Input |
| Validation และ Normalization | Raw built-in str → `_NormalizedText` พร้อม Raw, Matching Text และ kind เรียก `normalize_text` ครั้งเดียว ซึ่งตรวจ Raw ก่อน `strip() + NFC` | ส่งต่อ `TypeError` หรือ `ValueError` พร้อมเหตุและ raw code-point offset ตาม Policy |
| Routing และ Collection | `empty`/ `format_only` → Decision Record ของ Input path โดยตรง ส่วน `content` → Exact/Regex fullmatch, Guards, Candidate และ Role Evidence จาก Matching Text พร้อม registry เดิม | ส่งต่อข้อผิดพลาดของ Matcher หรือ Guard และข้ามทั้งคู่ใน early paths |
| Resolver | Candidate, Role Evidence, ความยาว Matching Text และ registry เดิม → frozen Decision Record | ส่งต่อข้อผิดพลาดของ Configuration, Candidate, Evidence หรือ Resolver |
| Response และ Result | Decision Record และ registry instance เดิม → Template ตาม R6 และ Response Amendments → `Result(intent, response, rule_id)` | ส่งต่อข้อผิดพลาดของ Decision, Registry, Template หรือการสร้าง Result โดยรักษา Exception เดิม |

Engine แชร์เส้นทางตั้งแต่ Normalization ถึง Decision กับ `decide()` เพื่อรักษา Routing และนโยบายเดิม พิกัดหลักฐานอยู่ใน Matching Text ส่วน JSON เป็นหน้าที่ของผู้เรียกและใช้ `null` สำหรับ `rule_id=None`

กรณี ZWSP เดี่ยวในฐาน R6 อยู่ใน path `format_only` คืน `UNKNOWN` และใช้ Template `unknown_format_only` ส่วน `no_match` ใช้เมื่อการจับคู่และ Guards ไม่ได้ Candidate ที่ผ่านเงื่อนไข ข้อความสรุปที่เรียก format-only ว่า fallback แบบ no-match อยู่ใน Regression Specification ฐาน R6 ที่ตัวประเมินตรวจ SHA-256 ปัจจุบันให้อ่านคู่กับกรณี R6 ที่อนุมัติและ amendments [R6 Approved Outcomes](docs/v0.1-regression-spec.md#approved-outcomes-และ-open-decisions) · [TASK-013](datasets/regression/v0.1-task-013-amendment.json) · [TASK-014](datasets/regression/v0.1-task-014-amendment.json) · [TASK-015](datasets/regression/v0.1-task-015-amendment.json) · [TASK-015-R3 Responses](datasets/regression/v0.1-task-015-response-amendment.json)

### 5.5 Terminal Chat และ Feedback

Terminal Chat ใช้ Python API เดียวกับ Tests เก็บสูงสุด 10 คู่ที่เข้าเกณฑ์ในหน่วยความจำของ CLI เพื่อเรียกข้อความเดิมและเลือกส่งออกหลัง Consent คำสั่ง `/reset` วาดหน้าจอใหม่และคงประวัตินี้ไว้ Banner แสดง FIGlet Slant ที่ความกว้างอย่างน้อย 100 คอลัมน์ ทั้งแบบเต็มและแบบย่อใช้ default foreground ของ Terminal Theme และชื่อกับเวอร์ชันเป็นตัวหนา `process_text()` ทำงานแบบข้อความเดี่ยวโดยไม่อ่านประวัติจาก CLI [วิธีติดตั้ง](README.md#getting-started) · [วิธีส่ง Feedback](README.md#ส่ง-feedback-โดยสมัครใจ)

Feedback Schema v1 ระบุ `engine.source_sha256` เป็น SHA-256 ที่คำนวณเมื่อสร้าง Preview โดยเรียงไฟล์ `.py` ใน Core ตามพาธเทียบกับ `thai_ai/` แล้วรวมพาธแบบ POSIX เข้ารหัส UTF-8 ตามด้วย NUL และ SHA-256 แบบไบต์ของแต่ละไฟล์ ค่า `engine.commit` เป็น `null` fingerprint จึงระบุ source บนดิสก์ในรอบนั้น ส่วนการตรวจ source ที่โหลดและเทียบกับ revision เป็นหน้าที่ของ Official Gate ของ Development Evaluator [Feedback Schema v1](docs/feedback-schema-v1.json) · [Source fingerprint](terminal_feedback.py) · [Development Runner](scripts/development_runner.py)

## 6. หน้าที่และ Workflow

| ผู้รับผิดชอบ | หน้าที่ |
| --- | --- |
| เจ้าของโครงการ | อนุมัติขอบเขต เปิด Branch เอง ส่ง Prompt รัน Git ตรวจ Diff Commit Push Merge Tag และส่งผลกลับ |
| ChatGPT | วางแผน ออกแบบเกณฑ์ทดสอบ เขียน Prompt และสคริปต์ Git ให้ผู้ใช้รัน ตรวจรายงาน เสนอการแก้ไขและจัดทำ DESIGN.md |
| Codex | สร้าง/แก้โค้ดและเอกสารตาม Prompt รัน Test/Benchmark รายงานคำสั่ง ผลจริง ไฟล์ที่เปลี่ยน ข้อผิดพลาด และข้อจำกัด |

ข้อบังคับสำหรับ `AGENTS.md` และทุก Prompt: Codex ห้ามรันคำสั่ง Git ทั้งหมด (รวมคำสั่งอ่านสถานะ) ห้ามแก้ `.git` หรือจัดการ Remote/Branch/Commit/Push/Merge ห้ามแตะโครงการอื่น ไม่เพิ่ม Dependency หรือเปลี่ยน Scope โดยพลการ ไม่อ่าน Held-out Evaluation ขณะพัฒนา ไม่รายงานผลผ่านหากไม่ได้รัน เจ้าของโครงการแจ้งชื่อ Branch ให้ Codex ผ่าน Prompt แทนการให้ Agent ตรวจด้วย Git

### 6.1 Git Branch Strategy ที่เสนอ

- ใช้ `main` เป็นเส้นหลักที่ผ่านการตรวจสอบแล้ว ไม่ต้องมี `develop` เพิ่มในช่วงแรก
- เริ่มด้วย Commit เอกสารตั้งต้นบน `main` ที่เจ้าของโครงการสร้างเอง (เอกสารยังไม่ยืนยันว่า AI ใช้งานได้) จากนั้นทำทีละ Branch โดยแยกจาก `main` ล่าสุดที่ผ่านการ Merge
- ใช้ชื่อ `chore/…`, `test/…`, `feat/…`, `research/…`, `eval/…`, `fix/…` ตามงาน; ชื่อใน Roadmap เป็นข้อเสนอ ไม่ใช่ Branch ที่มีอยู่จริง
- ใช้ Adaptive Roadmap ตามข้อตกลงล่าสุด: ชื่อ จำนวน ลำดับ Branch และ Milestone ไม่ตายตัว สามารถเพิ่ม แทรก แยก รวม หรือปรับเปลี่ยนได้ตามหลักฐานและความจำเป็น บันทึกเหตุผล ผลกระทบ และแผนใหม่ใน Decision Log/Development History โดยไม่เขียนทับประวัติที่เกิดขึ้นจริง
- Push Branch เพื่อสำรองและตรวจสอบความคืบหน้าได้ระหว่างทำงาน แต่ Merge เมื่อผ่านเกณฑ์และบันทึก History แล้วเท่านั้น; เจ้าของโครงการเลือกใช้ Pull Request หรือ Merge ในเครื่องตามความเหมาะสม
- เสนอ Tag แบบ `v0.1.0` เป็นต้น เมื่อ Milestone ผ่านจริง ห้าม Tag เวอร์ชันที่ยังไม่พร้อม ห้าม Force Push, Reset แบบทำลายข้อมูล หรือแก้ประวัติเดิมโดยไม่อนุมัติ

```mermaid
flowchart TD
    A[main ล่าสุดที่ตรวจแล้ว] --> B[เจ้าของโครงการสร้าง Branch]
    B --> C[ChatGPT กำหนด Scope และ Acceptance Criteria]
    C --> D[Codex เขียน Test ก่อนปรับกฎ]
    D --> E[Codex พัฒนาและรัน Test]
    E --> F{ผ่านเกณฑ์หรือไม่}
    F -- ไม่ผ่าน --> G[บันทึกผลและวิเคราะห์ข้อผิดพลาด]
    G --> D
    F -- ผ่าน --> H[ตรวจรายงานและอัปเดต DESIGN.md]
    H --> I[เจ้าของโครงการตรวจ Diff / Commit / Push]
    I --> J[เจ้าของโครงการ Merge เข้า main]
    J --> K[ตรวจผลและ Tag หากเป็น Milestone]
    K --> A
```

หมายเหตุ: ควร Push/Commit งานระหว่าง Branch เมื่อเหมาะสม ไม่ต้องรอจนเสร็จทั้งหมดเพื่อสำรองงาน และควรเก็บผลทดสอบที่ไม่ผ่านด้วย เมื่อ Merge แล้วให้บันทึก Commit/Tag/PR จริงเพิ่มเติมใน DESIGN.md ใน Commit ถัดไปหากจำเป็น (ไม่ใส่ SHA ของ Commit ที่กำลังสร้างเอง เพราะไม่สามารถทราบล่วงหน้า)

### 6.2 Definition of Done ของทุก Branch

1. มี Scope, งานที่ไม่ทำ และ Acceptance Criteria ก่อนเริ่ม
2. มี Test Cases และ Expected Result ก่อนแก้กฎ (Branch เอกสารใช้เกณฑ์ตรวจเอกสารแทน)
3. Codex รายงานผลรันจริง พร้อมคำสั่ง Exit Status/จำนวน Pass/Fail/Skip และข้อจำกัด; ไม่เปลี่ยน Expected Result เพียงเพื่อให้ผ่าน
4. รัน Regression Tests ทั้งหมดที่เกี่ยวข้อง เก็บ Baseline และผลเปรียบเทียบเมื่อมีความหมาย
5. ChatGPT และเจ้าของโครงการตรวจ Diff รายงาน และการเปลี่ยน Scope
6. ทุก Branch ต้องอัปเดต DESIGN.md ก่อนเจ้าของโครงการ Commit และ Push ตาม D-012 โดยบันทึกงาน เหตุผล การเปลี่ยนแผน ผลทดสอบจริง และข้อจำกัด เก็บรายงานขนาดใหญ่ไว้ใน `reports/` แล้วลิงก์จาก DESIGN.md
7. ทุก TASK ผ่าน Documentation Consistency ก่อนส่งมอบและปิดงานตาม AGENTS.md
8. เจ้าของโครงการ Commit, Push, Merge และ Tag ตามความเหมาะสม ตรวจผลบน `main` หลัง Merge หากยังไม่ผ่านให้คงสถานะ Blocked หรือ Failed และรอแก้ไขก่อนเริ่ม Milestone ถัดไป

### 6.3 Continuous Integration (เพิ่มใน TASK-003)

`.github/workflows/ci.yml` กำหนด Workflow `CI` ให้รันเมื่อ Push ทุก Branch หรือเปิดและอัปเดต Pull Request ที่มีเป้าหมายเป็น `main` และรองรับ `workflow_dispatch` เมื่อไฟล์ Workflow อยู่บน Default Branch งาน `Python Tests` ใช้ GitHub-hosted Runner `ubuntu-latest` โดยจำกัดเวลา 10 นาที [GitHub Actions Workflow Syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

ลำดับงานคือ Checkout Source → ตั้งค่า Python 3.14.8 → แสดงเวอร์ชัน → Compile ไฟล์ `.py` ใน `thai_ai/`, `tests/` และ `scripts/` ในหน่วยความจำ → รัน Local Test Runner ด้วย `python3 -B -m scripts.run_tests` หากขั้นใดล้มเหลว งาน CI จะล้มเหลว ใช้ Official Actions ที่ล็อก Full-length Commit SHA ได้แก่ `actions/checkout` v7.0.1 (`3d3c42e5aac5ba805825da76410c181273ba90b1`) และ `actions/setup-python` v7.1.0 (`6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`) [Checkout Release](https://github.com/actions/checkout/releases/tag/v7.0.1) [Setup Python Release](https://github.com/actions/setup-python/releases/tag/v7.1.0)

กำหนด `GITHUB_TOKEN` เป็น `contents: read` และ `persist-credentials: false` สำหรับ Checkout ขั้นตอนนี้เป็นข้อยกเว้นที่เจ้าของโครงการอนุญาตเฉพาะการโหลด Source Code ภายใน GitHub-hosted Runner Workflow ไม่มีการติดตั้ง Python Package เพิ่มเติม ไม่ส่ง Secrets ให้ขั้นตอนทดสอบ และไม่ใช้ Held-out Dataset [GitHub Actions Secure Use](https://docs.github.com/en/actions/reference/security/secure-use)

Test Runner ใช้ `unittest` ค้นหา `test_*.py` ใน `tests/` แล้วแสดงผลราย Test คืน Exit Code `1` เมื่อพบ Failure, Error, Unexpected Success, 0 Tests หรือไม่มี Test ที่จบโดยไม่ถูก Skip เพื่อป้องกันสถานะผ่านที่เกิดจากการไม่ได้ทดสอบอะไร คืน `0` เมื่อ Suite สำเร็จตาม `unittest` และมีอย่างน้อยหนึ่ง Test จบโดยไม่ถูก Skip รวมถึง Expected Failure ที่ถูกเรียกจริง Foundation Smoke Tests ตรวจ Package Import และเอกสาร ผล CI จึงใช้ตรวจความพร้อมของโค้ดตามชุดทดสอบที่รัน ส่วน AI Benchmark ต้องมี Engine, Dataset และเกณฑ์ประเมินที่กำหนดไว้

Test Runner Regression Tests ตรวจการคืน Exit Code ในกรณีผ่าน ล้มเหลว เกิด Error ชุดว่าง Skip ทั้งหมด และมีทั้งผ่านกับ Skip จึงครอบคลุมกรณีที่ Smoke Tests เพียงชุดเดียวไม่สามารถยืนยันได้

Local Verification ยืนยันว่าโค้ดและชุดทดสอบทำงานในเครื่อง และตรวจไวยากรณ์กับค่ากำหนดของ Workflow ได้ก่อน Commit ส่วน Remote Verification ต้องใช้หลักฐานจาก GitHub Actions เพื่อยืนยันการเรียก Workflow ตามเหตุการณ์ การตั้งค่า Runner และ Python ตลอดจนผลของ Job จริง

#### 6.3.1 ผลตรวจ Local แยกตามรอบ

| รายการ | TASK-003 (H-008 และรายงาน TASK-003) | TASK-003-R1 (H-009) |
| --- | --- | --- |
| Local Test Suite | 9 Tests · Pass 9 · Failure 0 · Error 0 · Skip 0 · Exit 0 | 9 Tests · Pass 9 · Failure 0 · Error 0 · Skip 0 · Exit 0 |
| Foundation Smoke Tests | ผ่าน 3/3 | ผ่าน 3/3 |
| Test Runner Regression Tests | ผ่าน 6/6 | ผ่าน 6/6 |
| Python Syntax | ผ่าน 6 ไฟล์ · Exit 0 | ผ่าน 6 ไฟล์ · Exit 0 |
| Workflow YAML Syntax | ผ่าน · Exit 0 | ผ่าน · Exit 0 |
| Workflow Configuration | ผ่าน · Exit 0 | ผ่าน · Exit 0 |

จำนวน Smoke Tests และ Regression Tests ยืนยันจาก Test Methods ใน `tests/test_foundation.py` และ `tests/test_run_tests.py` ตามลำดับ การตรวจเอกสารสามไฟล์ใช้ Subtests ภายใน Smoke Test หนึ่งรายการ

| Suite จำลอง | Exit Code ใน TASK-003 | Exit Code ที่รันซ้ำใน TASK-003-R1 |
| --- | ---: | ---: |
| All Passed | 0 | 0 |
| Failure | 1 | 1 |
| Error | 1 | 1 |
| Empty Suite | 1 | 1 |
| All-skipped Suite | 1 | 1 |
| Passed and Skipped | 0 | 0 |

#### 6.3.2 ข้อพิจารณาสำหรับ CI ในอนาคต

- เมื่อมี AI Behavior Tests ให้กำหนดวิธีตรวจว่าชุดทดสอบที่จำเป็นได้รันจริง เพราะ Runner ปัจจุบันอนุญาตให้บาง Test ถูก Skip หาก Suite ที่เหลือผ่าน
- พิจารณา Branch Protection หลังมีหลักฐานว่า Remote CI ทำงานสำเร็จจริง
- ใช้ CI Passing Rate ติดตามงาน CI และวัด AI Accuracy ด้วย Benchmark และชุดข้อมูลที่กำหนด
- เก็บ Held-out Evaluation Dataset แยกจาก CI ปกติ
- พิจารณาลด Workflow ที่รันซ้ำจาก Push และ Pull Request หากเกิดความซ้ำซ้อนที่มีผลต่อโครงการ

รายการข้างต้นเป็นข้อพิจารณาสำหรับงานในอนาคต การตรวจรอบนี้แก้เฉพาะเอกสาร

### ทิศทางการพัฒนา AI ภาษาไทยให้เป็นธรรมชาติ

Owner กำหนดให้ขยาย Rule-based AI ตามประโยชน์ต่อผู้ใช้ ความครอบคลุม ความถูกต้อง Explainability ประสิทธิภาพ ความปลอดภัย และ Maintainability. จำนวน Rules, Modules, Intents, Source Files และความซับซ้อนให้ประเมินจากหลักฐานและผลต่อการดูแลระบบ ขอบเขต Name Memory ขั้นแรกใน R3/R4 เป็น implementation boundary ของรอบนี้

เป้าหมายระยะยาวครอบคลุมภาษาพูดและภาษาพิมพ์จริง คำผิด คำย่อ คำลากเสียง คำลงท้าย การละประธานและกรรม โครงสร้างประโยคและกิริยา เจตนาเดียวหรือหลายเจตนาในข้อความเดียว บริบท การอ้างถึง การเปลี่ยนหัวข้อ การแก้ไข อารมณ์ ลักษณะการสื่อสาร คำถามไม่สมบูรณ์หรือคำถามต่อเนื่อง และการเลือกคำตอบที่เป็นธรรมชาติและลดการตอบซ้ำตามบริบท ตัวอย่าง «ดีคับ», «ทำไร», «ชื่อไร», «อันนั้น» และ «ไม่ใช่แบบนั้น» ใช้เป็นจุดเริ่มศึกษารูปภาษา โดย Intent หรือ State Transition ของแต่ละรูปยังต้องผ่าน Behavioral Contract

เทียบ PyBot ตามนโยบายอ้างอิง ค้นรูปกฎที่ประกอบกันได้ คำทางเลือก กรอบไวยากรณ์ semantic guards การแก้การอ้างถึง และการเลือกถ้อยคำก่อนเสนอกฎเพิ่ม ใช้ผลทดสอบที่ตรวจซ้ำได้เพื่อประเมินการขยายทีละขั้น [นโยบายการพัฒนาภาษาไทย](AGENTS.md#ทิศทางการพัฒนา-ai-ภาษาไทยให้เป็นธรรมชาติ)

### 6.4 Engineering Principles และ Quality Gate

ให้ความถูกต้อง ความน่าเชื่อถือ ความเสถียร และการดูแลต่อได้มาก่อนความเร็ว เลือกเทคโนโลยีและ Algorithm จากหลักฐาน ความเหมาะสม ข้อจำกัด และมาตรฐานทางวิศวกรรม Python Standard Library เป็นจุดเริ่มต้น การใช้ Dependency ภายนอกต้องมีเหตุผล ผลการศึกษา ความเหมาะสม License และการอนุมัติก่อนใช้ [Engineering Principles สำหรับ Agent](AGENTS.md#engineering-principles)

ให้พัฒนา ทดสอบ วิเคราะห์ข้อผิดพลาด และปรับกฎหลายรอบได้ใน Version เดิม เก็บหลักฐานที่ทำซ้ำได้ อธิบายผลจากกฎที่ทำงานจริง ตรวจผล Regression และปกป้องข้อมูลส่วนตัว การเพิ่ม Version ต้องมีความสามารถและผลทดสอบรองรับ และการปรับ Roadmap ต้องบันทึกเหตุผลและขออนุมัติ

**ก่อน Commit และ Push** ตรวจงานตาม Acceptance Criteria ทบทวนผลจริงและข้อจำกัด อัปเดต DESIGN.md แล้วจัดระดับข้อค้นพบเป็น BLOCKER, HIGH, MEDIUM หรือ LOW หากพบ BLOCKER หรือ HIGH ที่กระทบเกณฑ์ ให้ใช้ `NEEDS_REVISION` และระบุงานแก้ไข ให้ใช้ `READY_FOR_COMMIT` เมื่อผลตรวจผ่านและไม่มีประเด็นที่ขัดขวางการส่งงาน

**ก่อน Merge** ตรวจหลักฐาน Remote CI แยกจาก Local Verification และบันทึก Git ตามข้อมูลที่เจ้าของโครงการยืนยัน

### 6.5 แผนที่เอกสาร

| ประเภท | เอกสารและขอบเขตที่ใช้ |
| --- | --- |
| Current Documentation | [README.md](README.md) สำหรับผู้ทดลอง · [AGENTS.md](AGENTS.md) สำหรับข้อกำหนดงาน · DESIGN.md §5.1 และ §5.4–5.5 สำหรับระบบปัจจุบัน · [Behavioral Specification](docs/v0.1-behavior.md) สำหรับสัญญาและทางไปยัง amendments · [Feedback Schema v1](docs/feedback-schema-v1.json) สำหรับรูปแบบไฟล์ |
| Historical Record | §11 เก็บผลแต่ละรอบ · [Regression Specification R6](docs/v0.1-regression-spec.md) เป็นฐานที่ตรึง SHA-256 และใช้กับ amendments · [Evaluation Plan](docs/v0.1-development-evaluation-plan.md) เก็บวิธีและขอบเขต TASK-012 · [reports/](reports/) เก็บผลตามรอบ ส่วนเอกสาร PyBot, Behavioral Contract, Rule Architecture, Resolver, Thai Text Processing และการศึกษาภาษาไทยใน `docs/` ระบุผลตาม Task และ Snapshot ของตน |
| Reference Research | [PyBot Repository Architecture](docs/pybot-repository-architecture.md) ระบุ snapshot, coverage และทางเลือกที่เทียบกับโครงการ · [Continuous Reference Research Policy](AGENTS.md#continuous-reference-research-policy) ใช้เลือก subsystem ตามงาน |
| Session and Roadmap | [Name Memory Contract](docs/v0.1-name-memory-contract.md) ข้อกำหนด R2.1 ที่ใช้อ้างอิงการ Implement Name Memory ขั้นแรก · [PyBot Capability Gap Analysis](docs/pybot-capability-gap-analysis.md) ศึกษา source และเสนอเกณฑ์ Thai NLU กับ Session ที่รอ Owner Review · DESIGN.md §5.2 และ §7 สำหรับเป้าหมายและ Adaptive Roadmap · [Cross-platform Feasibility](docs/cross-platform-feasibility.md) มีข้อค้นพบจาก Python Reference และข้อเสนอ Platform Adapters กับแผน PoC ที่รอทดลอง |

## 7. Roadmap ตาม Branch (Adaptive Roadmap)

แผนด้านล่างเป็นทิศทางเบื้องต้น ไม่ใช่รายการงานที่ล็อกไว้; ทบทวนก่อนเริ่มแต่ละ Branch ตามผลการศึกษาและการทดสอบ

เดิมหลัง Project Foundation มีแผนเข้าสู่ `test/v0.1-baseline` ตาม H-006 ต่อมาเจ้าของโครงการเสนอเพิ่ม GitHub Actions CI เพื่อลดความผิดพลาดจากการตรวจด้วยมือ จึงแทรก `ci/github-actions` ก่อน Baseline ตาม D-011 ชื่อและลำดับของ Branch และ Task ในอนาคตยังปรับได้เมื่อเจ้าของโครงการอนุมัติและบันทึกเหตุผลไว้

สถานะที่ใช้: `PLANNED`, `IN_PROGRESS`, `BLOCKED`, `FAILED`, `VERIFIED` (ผ่านเกณฑ์แต่ยังไม่ Merge), `READY_FOR_COMMIT` (ผ่านเกณฑ์สำหรับขั้นก่อน Commit และเอกสารพร้อมให้เจ้าของโครงการดำเนินการ), `NEEDS_REVISION` (พบประเด็นที่ต้องแก้ก่อนปิด Branch), `MERGED` (ยืนยัน Merge จริง) ส่วนงานก่อนมี Git ใช้ `PRE-REPO` ไม่สร้างประวัติย้อนหลังว่าเป็น Commit ที่เกิดขึ้นจริง

| ลำดับ | Branch | Milestone | สถานะ |
| --- | --- | --- | --- |
| 00 | `main` — เอกสารตั้งต้น | เริ่ม Repository | เจ้าของโครงการยืนยันแล้ว |
| 01 | `chore/project-foundation` | โครงสร้างและข้อกำหนด (TASK-002) | MERGED |
| 02 | `ci/github-actions` | GitHub Actions CI (TASK-003) | MERGED · Remote CI ผ่านตามที่เจ้าของโครงการยืนยัน |
| 03 | `test/v0.1-baseline` | AI Behavior Specification & Baseline Evaluation (TASK-004) | MERGED · PR #4 · Remote CI ผ่านตามหลักฐานจากเจ้าของโครงการ |
| 03a | `design/v0.1-behavioral-contract` | Behavioral Contract & Regression Engineering (TASK-005 Analysis Phase) | ANALYSIS_COMPLETE_PENDING_REVIEW |
| 03b | `design/v0.1-behavioral-contract` | Thai Text Processing Research & Experiments (TASK-005-R1) | RESEARCH_COMPLETE_PENDING_REVIEW |
| 03c | `design/v0.1-behavioral-contract` | Rule Architecture, Conflict Resolution & Response Contract (TASK-005-R2) | DESIGN_COMPLETE_PENDING_REVIEW |
| 03d | `design/v0.1-behavioral-contract` | Regression Engineering & Behavioral Contract Validation (TASK-005-R3) | REGRESSION_SPEC_COMPLETE_PENDING_REVIEW |
| 03e | `design/v0.1-behavioral-contract` | Final Contract & Quality Review (TASK-005-R4) | NEEDS_REVISION |
| 03f | `design/v0.1-behavioral-contract` | Regression Validator Reliability & Contract Finalization (TASK-005-R5) | REVIEW_COMPLETE_PENDING_OWNER_APPROVAL |
| 03g | `design/v0.1-behavioral-contract` | Contract Approval & Finalization (TASK-005-R6) | MERGED · PR #5 · หลักฐานใน H-030 |
| 04a | `feat/v0.1-runtime-foundation` | AI Runtime Foundation (TASK-006 และ R1) | MERGED ตามที่เจ้าของโครงการแจ้ง · H-033 |
| 04b | `feat/v0.1-rule-matching-guards` | Rule Matching & Context Guards (TASK-007) | MERGED · Remote CI ผ่านตามที่เจ้าของโครงการยืนยัน · H-035 |
| 04c | `design/v0.1-candidate-resolver` | Candidate Resolver Design & Behavioral Analysis (TASK-008) | ANALYSIS_COMPLETE_PENDING_OWNER_REVIEW · H-036 |
| 04d | `design/v0.1-candidate-resolver` | Candidate Resolver Design Decision Closure (TASK-008-R1) | DESIGN_REVISION_COMPLETE_PENDING_OWNER_REVIEW · H-037 |
| 04e | `feat/v0.1-candidate-resolver` | Candidate Resolver Implementation (TASK-009) | READY_FOR_COMMIT · H-038 |
| 04f | `feat/v0.1-response-selection` | Response Selection (TASK-010) | READY_FOR_COMMIT · H-039 |
| 04g | `feat/v0.1-engine-integration` | Engine Integration V0.1 (TASK-011) | READY_FOR_COMMIT · H-040 |
| 04h | `eval/v0.1-development-evaluation` | Development Evaluation & Error Analysis (TASK-012 Analysis) | ANALYSIS_PENDING_OWNER_REVIEW · H-041 |
| 04i | `feat/v0.1-conversational-coverage` | Conversational Coverage Refinement (TASK-013) | MERGED ตามที่เจ้าของโครงการแจ้ง · H-051 |
| 04j | `feat/v0.1-thai-language-analysis` | Thai Language Analysis, Behavioral Design & Implementation (TASK-014-R1–R4) | MERGED · Remote CI ผ่านตามที่เจ้าของโครงการยืนยัน · H-055 |
| 04k | `feat/v0.1-thai-conversation-quality` | Thai Semantic Analysis, Conversation Quality & Pattern Implementation (TASK-015-R1–R4) | MERGED · Remote CI ผ่านตามที่เจ้าของโครงการยืนยัน · H-059 |
| 04l | `feat/v0.1-interactive-terminal-chat` | Terminal Chat, Feedback, Cross-platform Feasibility และ Final Documentation Audit (TASK-016) | READY_FOR_OWNER_FINAL_GATE · H-064 |
| 04 | `feat/v0.1-basic-chatbot` | AI Prototype V0.1 ตามแผนเดิม | PLANNED · รออนุมัติขอบเขตงานต่อ |
| 05 | `feat/v0.2-intent-variants` | V0.2 | PLANNED |
| 06 | `feat/v0.3-informal-thai` | V0.3 | PLANNED |
| 07 | `feat/v0.4-negation-ambiguity` | V0.4 | PLANNED |
| 08 | `feat/v0.5-session-memory` | V0.5 | PLANNED |
| 09 | `feat/v0.6-multi-intent` | V0.6 | PLANNED |
| 10 | `feat/v0.7-knowledge-base` | V0.7 | PLANNED |
| 11 | `feat/v0.8-scam-risk-detection` | V0.8 | PLANNED |
| 12 | `feat/v0.9-explanation-advice` | V0.9 | PLANNED |
| 13 | `eval/v1.0-release-readiness` | V1.0 | PLANNED |
| 14 | ยังไม่กำหนด | Application | รอเลือกขอบเขต |

### 00 — `main` / เอกสารตั้งต้น

**เป้าหมาย:** เริ่ม Repository อย่างโปร่งใสก่อนให้ Codex สร้างโค้ด

- เจ้าของโครงการเลือกชื่อ `thai-anti-scam-ai` แล้ว; ทบทวนขอบเขต V0.1 และยืนยันสถานะ Remote/สิทธิ์การเข้าถึง GitHub ตามจริง
- สร้าง Repository ด้วยตนเอง เก็บ README เริ่มต้นและ DESIGN.md ฉบับที่ตกลงแล้ว ไม่ Commit ความลับหรือ Held-out Data
- ตรวจสถานะ Git, Initial Commit และ Remote ก่อนบันทึก DESIGN.md และ Push; ไม่สร้าง Repository หรือ Remote ซ้ำหากมีอยู่แล้ว

**เกณฑ์ผ่าน:** เจ้าของโครงการยืนยัน Repository, Branch `main`, Commit เริ่มต้น และผล Push จริง; ไม่อ้างว่า AI สร้างเสร็จ

### 01 — `chore/project-foundation`

**เป้าหมาย:** เตรียมสภาพโครงการที่เล็กและตรวจสอบได้

- สร้าง `AGENTS.md` ระบุข้อห้าม Git, ขอบเขต, การรายงานผล และข้อกำหนด Dataset
- ปรับ README, `.gitignore`, เก็บกรณีศึกษา PyBot และจัดโครงสร้าง Package เท่าที่จำเป็น
- ตรวจ Python และแนวทาง Virtual Environment; สร้างเมื่อจำเป็นเท่านั้น ไม่ติดตั้ง Dependency ภายนอก

**เกณฑ์ผ่าน:** เอกสารตรงข้อตกลง ไม่มีโค้ด Scam Detection หรือ Dependency เกิน Scope ไม่มีไฟล์ส่วนตัว และผู้ใช้ตรวจรายการไฟล์ก่อน Commit

### 02 — `ci/github-actions` / TASK-003 GitHub Actions CI

**เป้าหมาย:** เพิ่มการตรวจ Syntax และชุดทดสอบอัตโนมัติก่อนเริ่มพัฒนา AI Engine ตามข้อเสนอของเจ้าของโครงการ

**เกณฑ์ผ่าน:** Workflow ใช้ Official Actions แบบ Pin Full SHA และสิทธิ์อ่านเท่านั้น ชุดทดสอบ Local ผ่าน และเจ้าของโครงการยืนยันการรันบน GitHub Actions หลัง Push รายละเอียดอยู่ในข้อ 6.3 และ H-008 ถึง H-010

### 03 — `test/v0.1-baseline` / TASK-004 AI Behavior Specification & Baseline Evaluation

**เป้าหมาย:** กำหนดสัญญาพฤติกรรมก่อนเขียนกฎเพื่อป้องกันการปรับข้อสอบตามคำตอบ

- ระบุ Taxonomy แปดประเภทและ Proposed Input/Output Contract พร้อม Expected Behavior ใน Test Specification
- สร้าง Development Dataset สมมติพร้อม Case ID และประเมิน Always-UNKNOWN ใน Evaluation Script แยกจาก AI Runtime
- ทดสอบ Dataset และสูตรคำนวณด้วย `unittest` เก็บ Behavior Specification ไว้สร้าง Behavioral Regression Tests เมื่อมี Engine ใน TASK-005

**เกณฑ์ผ่าน:** Dataset ผ่าน Validation ผล Reference Baseline รันซ้ำได้ สูตรคำนวณผ่าน Test ที่ทราบคำตอบ และ Local Suite ผ่านโดยไม่ Skip เพื่อปกปิดข้อผิดพลาด

#### TASK-004-R3 — README Project Homepage & Visual Documentation

ปรับ Project Homepage และ Project Overview ให้เห็น Current Capabilities และ Planned Capabilities ชัดเจน เพิ่ม AI System Architecture Diagram, Development and CI Workflow, Iterative Rule Refinement Workflow, Getting Started, Testing and Evaluation Guide, Repository Structure, Documentation Index และ Development Roadmap

ใช้ Mermaid ที่แก้ไขต่อได้ แยก Current Implementation จาก Planned Architecture และจัดทำแผนภาพของโครงการเองโดยไม่คัดลอกจาก PyBot งานเอกสารผ่านการตรวจในเครื่องและอยู่ในสถานะ `READY_FOR_COMMIT` ตาม H-014 ส่วน Remote CI ยังรอหลักฐานของ Branch นี้

### 03a — `design/v0.1-behavioral-contract` / TASK-005 Analysis Phase

เจ้าของโครงการกำหนดให้แทรกการวิเคราะห์สัญญาพฤติกรรมก่อน Prototype เพื่อระบุขอบเขต Intent, ตรวจตัวอย่างพัฒนา, แยกนโยบาย Input/Output และออกแบบ Regression ที่ตรวจย้อนกลับได้ ขอบเขตนี้ใช้การตรวจเอกสารและการสังเกต Python String Operations ในหน่วยความจำ ผลทดลอง TASK-005-R1 บันทึกใน H-024 ข้อเสนอทางเทคนิคและเกณฑ์ Implementation รอทบทวน [Behavioral Contract Analysis V0.1](docs/v0.1-behavioral-contract-analysis.md)

### 04 — `feat/v0.1-basic-chatbot` / AI Prototype V0.1 ตามแผนเดิม

เดิมเสนอให้ใช้ TASK-005 สำหรับ Prototype ต่อมาแยกงานออกแบบและตรวจ Contract ไว้ใน TASK-005 ถึง R6 ก่อนวางแผน Prototype ใน TASK-006

เจ้าของโครงการกำหนด TASK-006 ให้ทำ Input Validation, Normalization และ Result Contract บน `feat/v0.1-runtime-foundation` ตาม D-041 ผลอยู่ใน H-031 งาน Prototype ที่เหลือใช้แผนทดสอบตามลำดับ Dependency [Test Integration Plan](docs/v0.1-regression-spec.md#test-integration-plan)

TASK-007 ส่งมอบ Candidate Collection แล้ว TASK-008 วิเคราะห์ขั้นตัดสินจาก Candidate เหล่านั้นก่อนลงมือเขียน Resolver งานถัดไปที่เสนอคืออนุมัติสัญญาระหว่าง Collection กับ Resolver แล้วจึงกำหนด Branch และเกณฑ์ Test-first สำหรับการ Implementation งาน Response Selection และ Engine Integration ยัง Pending ตามลำดับ Dependency เดิม [Candidate Resolver Analysis](docs/v0.1-candidate-resolver-analysis.md)

หลัง Review TASK-008 เจ้าของโครงการอนุมัติ D1–D4 ใน TASK-008-R1 รายละเอียดสเปกพร้อมให้ตรวจทาน ขั้นที่เสนอถัดไปคือ Rule Registry, การผลิต Role Evidence และ Resolver แบบ Test-first ส่วนจุดประกอบ Input Routing กับ Response Selection รอกำหนดขอบเขตตามลำดับ Dependency [Candidate Resolver Design Specification](docs/v0.1-candidate-resolver-analysis.md)

TASK-009 ส่งมอบ Registry, Role Evidence, Resolver และ Input Routing ถึง Decision Record ขั้นที่เสนอถัดไปคือ Response Selection จาก Template ที่อนุมัติใน R6 แล้วประกอบและตรวจ public Result ตามแผนเดิม ผลตรวจอยู่ใน H-038

TASK-010 ส่งมอบ `select_response()` สำหรับสร้าง public Result จาก Decision Record และ Template R6 งานถัดไปที่เสนอคือ Engine Integration ตามลำดับเดิมเพื่อทดสอบผลและข้อผิดพลาดผ่านจุดเข้าเดียว ผลตรวจอยู่ใน H-039

TASK-011 ส่งมอบ `process_text()` และทดสอบ Engine ตาม §5.4 ขั้นที่เสนอถัดไปคือประเมิน Engine ด้วย Development Set และ Evaluator เดิมหลังเจ้าของโครงการอนุมัติ โดยคง Independent Evaluation ตามลำดับที่ตกลง [Engine Regression Report](reports/engine-integration-v0.1.md)

**เป้าหมาย:** สร้าง Rule-based Chatbot ภาษาไทยตัวแรกที่รันจริง

- Implement Normalization, Intent Matching, ลำดับกฎ, Response Template, Unknown Fallback และ CLI
- ทดสอบ Intent/Response, ข้อความว่าง, การเรียกซ้ำ และการปิด CLI
- รัน Automated Test และบันทึก Benchmark แรกบนเครื่องจริง

**เกณฑ์ผ่าน:** ผ่านชุด Functional Tests ที่ตกลงไว้ทั้งหมด มีผล Test/Benchmark จริง CLI และ Engine แยกกัน ไม่มี Runtime LLM หรือ Dependency ภายนอก; เสนอ Tag `v0.1.0` หลัง Merge และยืนยันผล

### 05 — `feat/v0.2-intent-variants`

**เป้าหมาย:** รองรับประโยคที่มีเจตนาเดิมแต่ใช้รูปคำต่างกัน

- สร้างชุดประโยคหลายรูปสำหรับ Intent เดิม พร้อมข้อความคล้ายกันแต่คนละเจตนา
- เพิ่ม Pattern และกฎที่สื่อความหมายทั่วไป แทนการจำข้อสอบทีละประโยค
- ตรวจ Priority และ False Matches

**เกณฑ์ผ่าน:** ผ่าน Acceptance Cases ใหม่และ Regression V0.1; รายงาน Intent Accuracy และ Error Analysis บนชุดที่ระบุชัดเจน; เสนอ Tag `v0.2.0`

### 06 — `feat/v0.3-informal-thai`

**เป้าหมาย:** รองรับภาษาไทยไม่เป็นทางการในขอบเขตที่กำหนด

- ทดสอบคำย่อ คำลงท้าย ภาษาพูด คำสะกดผิดที่เลือก การเว้นวรรคและ Unicode
- รักษาข้อความต้นฉบับและหลีกเลี่ยงการ Normalize จนเปลี่ยนความหมาย

**เกณฑ์ผ่าน:** ผ่านชุดกรณีภาษาไม่เป็นทางการที่ตกลงไว้และ Regression เดิม รายงานกรณีที่ยังไม่รองรับ; เสนอ Tag `v0.3.0`

### 07 — `feat/v0.4-negation-ambiguity`

**เป้าหมาย:** แยกการยืนยัน การปฏิเสธ และข้อความกำกวม

- ทดสอบคู่ประโยคที่ต่างกันด้วยคำปฏิเสธและบริบท รวมข้อความยกตัวอย่างคำพูด
- ออกแบบลำดับกฎขัดแย้งและ Fallback ที่ถามเพิ่มเมื่อข้อมูลไม่พอ

**เกณฑ์ผ่าน:** ผ่านชุด Negation/Ambiguity ที่กำหนดและ Regression เดิม ไม่ตัดสินเกินข้อมูล; เสนอ Tag `v0.4.0`

### 08 — `feat/v0.5-session-memory`

**เป้าหมาย:** ทำให้ AI ใช้ข้อมูลบทสนทนาต่อเนื่องได้ภายใน Session

- เพิ่ม Session State, Slot Extraction (เช่น ชื่อสมมติ), การเรียกคืนข้อมูล การแก้ไข และ Reset
- ทดสอบแนะนำตัว ถามชื่อ เปลี่ยนชื่อ ปฏิเสธชื่อ ข้อความไม่ชัดเจน และแยก Session
- ไม่เก็บข้อมูลข้าม Session หรือเขียนข้อมูลส่วนตัวลง Disk โดยอัตโนมัติ

**เกณฑ์ผ่าน:** ผ่าน Multi-turn Tests ทั้ง Intent, Slot, State และ Reset; Regression เดิมผ่าน; เสนอ Tag `v0.5.0`

### 09 — `feat/v0.6-multi-intent`

**เป้าหมาย:** รองรับหลายเจตนาในข้อความเดียวภายในขอบเขตที่ระบุ

- แยกส่วนข้อความเมื่อมีหลักฐานเพียงพอ รักษาคำปฏิเสธและบริบท
- กำหนดลำดับคำตอบและการจัดการ Conflict ไม่เดาความหมายเกินหลักฐาน

**เกณฑ์ผ่าน:** ผ่านชุดหลายเจตนาและกรณีที่ไม่ควรแยกข้อความพร้อม Regression; เสนอ Tag `v0.6.0`

### 10 — `feat/v0.7-knowledge-base`

**เป้าหมาย:** เพิ่มฐานความรู้ด้านการป้องกันภัยที่ตรวจสอบที่มาได้

- กำหนด Taxonomy ของภัยร่วมกับอาจารย์ก่อนสร้างกฎตรวจจับ; รองรับหมวดซ้อนกันตามความจำเป็น
- ศึกษาแหล่งทางการและบันทึก Source URL, วันที่ตรวจสอบ, Rule/Knowledge ID, สัญญาณที่สังเกตได้, ข้อจำกัดและคำแนะนำ
- พัฒนาการค้นคืน Entry แบบเรียบง่ายและ Unknown Fallback; เพิ่ม Index เมื่อมีผลวัดว่าจำเป็น

**เกณฑ์ผ่าน:** ทุก Entry ที่ใช้มีแหล่งอ้างอิงและตรวจสอบได้ ผ่าน Knowledge Retrieval Tests และ Regression; เสนอ Tag `v0.7.0`

แหล่งตั้งต้นที่ต้องตรวจใหม่ก่อนอ้างเป็นข้อเท็จจริง: [ธปท.](https://www.bot.or.th/), [ETDA](https://www.etda.or.th/), [ศูนย์ต่อต้านข่าวปลอม](https://www.antifakenewscenter.com/), [NIST Phish Scale](https://csrc.nist.gov/pubs/tn/2276/final)

### 11 — `feat/v0.8-scam-risk-detection`

**เป้าหมาย:** ตรวจจับสัญญาณเสี่ยงจากข้อความโดยไม่กล่าวหาบุคคล

- กำหนดประเภทภัยที่รองรับและ Expected Labels ก่อนทำกฎ
- แยก Risk Signal Extraction จาก Risk Assessment; เก็บ Rule ID และหลักฐานข้อความอย่างเหมาะสม
- รองรับข้อความปกติ เสี่ยง กำกวม ปฏิเสธ และข้อมูลไม่พอ ใช้ข้อมูลสมมติหรือได้รับอนุญาตเท่านั้น

**เกณฑ์ผ่าน:** ผ่าน Functional/Safety Tests ที่กำหนดและ Regression; รายงาน Precision, Recall, F1, False Positive/Negative และ Abstention ตามชุดที่ระบุ ไม่อ้างคะแนนเป็นความน่าจะเป็น; เสนอ Tag `v0.8.0`

### 12 — `feat/v0.9-explanation-advice`

**เป้าหมาย:** อธิบายผลและแนะนำวิธีป้องกันที่ปลอดภัย

- สร้าง Explanation จากกฎที่ทำงานจริง พร้อมหลักฐานที่จำเป็นและข้อจำกัด
- เชื่อมคำแนะนำกับแหล่งทางการและแยกช่องทางตรวจสอบจากข้อมูลติดต่อที่น่าสงสัย
- ทดสอบความสอดคล้องระหว่าง Risk, Reason, Advice และกรณีหลักฐานไม่พอ

**เกณฑ์ผ่าน:** คำอธิบายตรวจย้อนกลับได้ทุกกรณีที่ทดสอบ ไม่มีการยืนยันความผิดโดยไม่มีหลักฐาน และผ่าน Regression/Safety Tests; เสนอ Tag `v0.9.0`

### 13 — `eval/v1.0-release-readiness`

**เป้าหมาย:** ประเมิน AI อย่างเป็นอิสระก่อนพิจารณานำไปใช้งานจริง

- กำหนดเกณฑ์เชิงตัวเลข จำนวนตัวอย่าง และวิธีประเมินร่วมกับอาจารย์ก่อนเปิด Held-out Set
- Freeze เวอร์ชัน Engine และ Dataset; เจ้าของโครงการรัน Held-out Evaluation ในพื้นที่ที่ Codex ไม่สามารถอ่านได้
- รายงาน Accuracy, Precision, Recall, F1, FPR, FNR, Abstention, Context/Negation Accuracy, เวลา และ RAM ตามขอบเขต พร้อมความผิดพลาดและข้อจำกัด
- หากไม่ผ่าน ห้ามปรับกฎจากคำตอบใน Held-out เดิมแล้วอ้างผลเดิมเป็นการประเมินอิสระ ให้กลับไปปรับด้วย Development Data และกำหนดชุดประเมินอิสระใหม่ตามแผน

**เกณฑ์ผ่าน:** ผ่านเกณฑ์ที่ตกลงไว้จริง มีหลักฐานทำซ้ำได้และตรวจ Safety/Privacy แล้ว จึงเสนอ Tag `v1.0.0`; หากไม่ผ่านคงสถานะยังไม่พร้อม

### 14 — Application (ยังไม่เลือก Branch)

หลังผ่านเกณฑ์ AI Engine จึงหารืออาจารย์ว่าจะเลือก Text Detection, OCR จากภาพ, Speech-to-Text จากเสียงที่ได้รับอนุญาต, AI Assistant หรือรูปแบบอื่น การตรวจเสียงระหว่างโทรจริงมีข้อจำกัดสิทธิ์ของระบบปฏิบัติการ ไม่ถือว่าเป็น Requirement ที่อนุมัติแล้ว ต้องพิจารณาเครื่องมือแปลงข้อมูล ความเป็นส่วนตัว และการทดลองกับมนุษย์ก่อนเลือกแพลตฟอร์มและ Branch เพิ่มเติม

### หัวข้อศึกษาหลัง TASK-016 (Proposed)

Owner สนใจความสามารถของ PyBot เพิ่มเติมหลังทดลอง Conversation Memory และ Contextual Arithmetic ให้เริ่มจาก **PyBot Capability Gap Analysis** ใน TASK ถัดไปที่ได้รับอนุมัติ กลับไปตรวจรายงาน TASK-001 และแหล่งอ้างอิงจริง แยกสิ่งที่ยืนยันจากการทดลองหรือ source ออกจากข้อสันนิษฐาน แล้วใช้ผลกำหนดเกณฑ์สำหรับโครงการโดยไม่คัดลอก Implementation [TASK-001](#4-กรณีศึกษา-pybot-phase-2--task-001) · [PyBot Reference Mapping](docs/pybot-reference-and-design-rationale.md)

| หัวข้อ | สิ่งที่ต้องศึกษา |
| --- | --- |
| Thai Natural Language Understanding และ Entity Extraction | ตรวจขอบเขตวลี ภาษาพูด การละประธาน จำนวน หน่วย และการอ้างถึงคำนาม พร้อมเก็บช่วงข้อความและกรณีคลุมเครือ |
| Session Memory และ Conversation State | ให้ความสำคัญกับหน่วยความจำแบบ in-memory ของแต่ละ Session กำหนดการเริ่ม Session ใหม่ การ Reset และข้อมูลที่เข้าถึงได้ตามสัญญา แยก State แต่ละ Session และแยก Feedback History ไว้ที่ CLI พิจารณาคง `process_text()` แบบ stateless กับ Session API แยกเป็นข้อเสนอที่รอทบทวน |
| Context และ Reference Resolution / Multi-turn Conversation | ศึกษาว่าคำอ้าง เช่น “เรื่องแรก” หรือ “ชิ้นเดิม” มีตัวอ้างอิงเมื่อใด กำหนดเกณฑ์การถามย้ำเมื่อหลักฐานไม่พอและตรวจการเปลี่ยนหัวข้อระหว่างรอบ |
| Rule-based Mathematical Reasoning | แยกการเข้าใจคำถาม การดึงจำนวนและหน่วย การระบุสิ่งที่อ้างถึงจากบริบท และการคำนวณด้วยตัวดำเนินการที่อนุญาต ห้ามใช้ `eval()` กับข้อความผู้ใช้ ต้องตรวจหน่วย ขอบเขต และความกำกวมก่อนคำนวณ |
| Knowledge Base และ Domain-specific Modules | ประเมินแหล่งข้อมูลที่ตรวจย้อนกลับได้ ขอบเขตของแต่ละโดเมน และวิธีกำกับความไม่แน่นอน |
| Multi-turn Evaluation | กำหนดผลคาดหวังต่อ Turn/Session ก่อนพัฒนา ตรวจการอ้างอิง การถามกลับ การเริ่มใหม่หรือ Reset และการไม่ปะปนระหว่าง Session แยกกรณีพัฒนาจากชุดประเมินอิสระ |
| Scam Detection | พิจารณาเมื่อมีหลักฐานว่าพื้นฐานภาษาไทย บริบท การอธิบายผล และเกณฑ์ประเมินพร้อมตามที่ Owner อนุมัติ |

ลำดับ ขอบเขต และ Milestone ปรับได้ตามหลักฐานและทรัพยากร โดยให้ Owner อนุมัติก่อนเริ่มแต่ละงาน

### Context-aware Conversation และ Response Diversity

หลัง Owner ตรวจผล Name Memory ให้ศึกษาเกณฑ์แยก affirmation, negation, acknowledgement, การเล่าเรื่อง และคำถามอ้างบริบท รวมตัวเลือกคำตอบตามความหมายและบริบทที่ระบุชนิดไว้ กำหนดเกณฑ์ลดซ้ำ ตรวจ Decision Evidence และรักษาผลที่ทำซ้ำได้ก่อนเสนอแก้สัญญาหรือขยาย State [หลักฐานและแนวทางต่อยอด](docs/v0.1-name-memory-evaluation.md#ข้อเสนอด้าน-context-aware-conversation-และ-response-diversity)

## 8. Dataset, Benchmark และการทดลอง

- Development Set ใช้พัฒนากฎ; Regression Set ตรวจความสามารถเดิม; Held-out Evaluation Set ห้าม Codex อ่านขณะพัฒนาและห้ามใช้ปรับกฎ เก็บแยกจาก Repository/Workspace ที่ Agent เข้าถึงได้
- ลดข้อมูลรั่วระหว่างชุดด้วยการจัดกลุ่มประโยคที่มาจากต้นฉบับเดียวกัน ตรวจข้อความซ้ำ และบันทึก Dataset Version, Label Schema และจำนวนตัวอย่าง
- กำหนด Test ID, Input สมมติ, Expected Intent/Slot/State/Label, Expected Behavior, Actual Result, Pass/Fail และ Rule ID ตามความเหมาะสม
- ใช้ `unittest`, JSON/JSONL และรายงาน Markdown/JSON/CSV ตามความจำเป็น ใช้ `time.perf_counter()` สำหรับเวลา (ข้อเสนอ) และกำหนดวิธีวัด RAM ก่อนอ้างผล
- ควบคุม Environment, เวอร์ชัน Python/กฎ/Dataset, Warm-up, จำนวนรอบ และวิธีจับเวลาให้เทียบกันได้ รายงานทั้งเวลาเริ่มต้นและเวลาต่อข้อความเมื่อเหมาะสม
- Metric และเกณฑ์ต้องแยกตามขอบเขตเวอร์ชัน: Intent Accuracy = จำนวน Intent ถูก / จำนวนตัวอย่างทั้งหมด; Context/Negation Accuracy วัดในชุดเฉพาะ; Precision = TP/(TP+FP), Recall = TP/(TP+FN), F1 = 2PR/(P+R), FPR = FP/(FP+TN), FNR = FN/(FN+TP); รายงานกรณีตัวหารเป็นศูนย์ตามวิธีที่ระบุและนับ Abstention แยกอย่างโปร่งใส
- เกณฑ์เชิงตัวเลขสำหรับงานวิจัยต้องตกลงตามขอบเขตการประเมิน ตัวเลขของ PyBot ใช้ประกอบกรณีศึกษา ส่วน Baseline ของโครงการมาจากการทดลองในข้อ 8.1
- คะแนนจาก Development Set ใช้ปรับและเปรียบเทียบกฎระหว่างพัฒนา การรายงานความแม่นยำสุดท้ายต้องใช้ Independent Evaluation ด้วยชุดที่ไม่ถูกใช้ปรับกฎและเก็บนอก Public Repository กับ CI ปกติ

### 8.1 Reference Baseline V0.1

[Development Dataset v0.1](datasets/development/v0.1.json) มีข้อความสมมติ 32 ตัวอย่าง แบ่งแปด Intent ประเภทละสี่ตัวอย่าง ตัวจำแนกอ้างอิง Always-UNKNOWN คืน `UNKNOWN` เสมอ รวมถึงข้อความว่าง เก็บ Predictor ใน `scripts/evaluate_baseline.py` แยกจาก `thai_ai/` ตัว Evaluator รับ Predictor ที่รับข้อความแล้วคืน Intent จึงใช้สูตรเดิมกับ Predictor อื่นได้

รัน `python3 -B -m scripts.evaluate_baseline` เพื่อดูผล หรือใช้ `--output reports/baseline-v0.1.json` เพื่อบันทึก JSON ที่ตรงกับผลใน Terminal รายงานระบุ Dataset Version, SHA-256, Python, Platform และ Confusion Matrix โดยแถวคือ Expected Intent และคอลัมน์คือ Predicted Intent ผลที่รันจริงอยู่ใน H-011 และ [รายงาน Baseline](reports/baseline-v0.1.json)

### 8.2 Quality Review ของ Baseline (TASK-004-R1)

- **Dataset** ตรวจความหมาย Label และ Expected Behavior ครบ 32 ตัวอย่าง มี 8 Intent ประเภทละ 4 รายการ ไม่มี ID หรือ Input ซ้ำตรงตัว `DEV-V01-029` ถึง `032` เป็นสตริงว่าง ช่องว่าง แท็บ และ whitespace ผสมที่ตั้งใจเก็บแยกกัน `DEV-V01-004` เป็นคำทักทายที่มีลักษณะเป็นคำบอกการกระทำได้ `DEV-V01-007` อาจสื่อถึงชนิดหรือหน้าที่ของบอต และ `DEV-V01-021` อาจฟังเหมือนขอความช่วยเหลือเร่งด่วน Label เดิมสมเหตุสมผลในบทสนทนาที่ไม่มีบริบทเพิ่มเติม สำหรับ `DEV-V01-006` ควรระบุว่าคำตอบต้องระบุชื่อบอตหรือชื่อโครงการหรือไม่ กลุ่ม `009` กับ `012`, `013` กับ `015` และ `019` กับ `020` มีความหมายใกล้กัน จึงมีข้อจำกัดเมื่อต้องวัดความหลากหลาย
- **Evaluator** `validate_dataset()` ตรวจข้อมูลก่อนเริ่มทำนาย `evaluate()` รับ Predictor แยกจากการอ่านไฟล์ และคำนวณจาก Confusion Matrix แถว Expected และคอลัมน์ Predicted ไม่มีการฝังคะแนน 12.5% Class ที่ไม่มีตัวอย่างได้ Support 0, Correct 0 และ Accuracy `null` ส่วน `build_report()` คำนวณ Hash จากไบต์เดียวกับที่นำไปอ่าน
- **Test Quality** สูตรและ Matrix ใน `tests/test_baseline.py` เทียบกับจำนวนและเซลล์ที่ระบุไว้ล่วงหน้า `tests/test_dataset.py` ตรวจ Schema ขั้นพื้นฐานและคำบ่งชี้ใน Expected Behavior ส่วน Foundation Tests และ Runner Tests ตรวจการโหลดไฟล์และสถานะของ Suite ตามลำดับ การตรวจคำบ่งชี้ไม่ได้ยืนยันความถูกต้องเชิงความหมาย การตรวจในหน่วยความจำรอบนี้เพิ่ม Invalid JSON, Predictor Exception, All Correct, All Incorrect และการเทียบรายงานเต็มโดยไม่เพิ่มไฟล์ทดสอบ

| Severity | ประเภทและหลักฐาน | ผลกระทบและแนวทางที่เสนอ |
| --- | --- | --- |
| HIGH | ยืนยันแล้วใน `build_report()` และ `main()` ของ `scripts/evaluate_baseline.py` ที่บรรทัด 97–101 และ 125–138 การจำลอง Input จากหน่วยความจำที่มี `NaN` ในฟิลด์เพิ่มเติมยังคืน Exit 0 และออกรายงาน อีกกรณีที่มี `expected_intent` ซ้ำ โดยค่าแรกผิดและค่าท้ายถูก ก็คืน Exit 0 และออกรายงาน [RFC 8259 ข้อ 4 และ 6](https://www.rfc-editor.org/rfc/rfc8259) | กระทบเกณฑ์ Validation เพราะคำสั่งอาจรายงานผลสำเร็จจาก JSON ที่ผิดมาตรฐานหรือ Label ที่ถูกทับก่อนตรวจ เสนอให้ TASK-004-R2 ปฏิเสธค่าตัวเลขนอกมาตรฐานและชื่อสมาชิกซ้ำก่อน Schema Validation พร้อมเพิ่ม Regression Tests ยืนยัน Exit 1 และไม่มีรายงานสำหรับข้อมูลผิด |
| MEDIUM | ช่องว่างด้านการทดสอบใน `tests/test_baseline.py` มี Mixed และ Zero Support อยู่แล้ว แต่กรณี JSON ผิด, Predictor Exception, All Correct, All Incorrect และการเทียบรายงานเต็มยังไม่อยู่ใน Suite ถาวร | ผลตรวจเพิ่มในรอบนี้ทำซ้ำได้ในหน่วยความจำ แต่ CI ยังไม่คุ้มครองกรณีเหล่านี้ เสนอให้เพิ่ม Regression ตามความเสี่ยง โดยให้ความสำคัญกับ Validation |
| MEDIUM | ข้อเสนอเชิงออกแบบใน `docs/v0.1-behavior.md` ส่วน Proposed Contract ยังต้องระบุวิธีตรวจความหมายคำตอบ ขอบเขต whitespace และเงื่อนไข `rule_id` ใน Fallback ให้ชัด | เสนอให้ยืนยันก่อน TASK-005 ว่า Input เดิมใน Engine และ Rule Version เดียวกันให้ผลเดิม ระบุเงื่อนไขที่ต้องมี `rule_id` และกรณีที่ใช้ `null` ตรวจผลตอบจากองค์ประกอบที่ต้องมีและสิ่งที่ห้ามอ้าง ตัวอย่างเช่น `EMPTY_INPUT` ต้องขอให้ป้อนข้อความ และ `UNKNOWN` ต้องแจ้งขอบเขตหรือชวนระบุคำขอใหม่โดยไม่ตอบข้อเท็จจริงนอกขอบเขต |
| LOW | ข้อจำกัดด้านความหลากหลายและความกำกวมของตัวอย่างตามรายการ Dataset ข้างต้น | เก็บชุดและ Hash ปัจจุบันเป็นหลักฐานเดิม พิจารณาเพิ่มคู่ตัวอย่างข้าม Intent และรูปประโยคที่ต่างกันในรอบที่เจ้าของโครงการอนุมัติ |

ข้อเสนอ `TypeError` สำหรับ Non-string เหมาะกับ Python Contract เพราะทำให้ผู้เรียกแยกข้อผิดพลาดชนิดข้อมูลจาก `EMPTY_INPUT` และ `UNKNOWN` ได้ ให้ยืนยันก่อน Implementation เมื่อกำหนด Behavioral Regression Tests ให้ตรวจชนิดและค่าของ `intent` ตรวจข้อความตอบที่ไม่ว่างและองค์ประกอบตาม Intent ตรวจ `rule_id` ตามเงื่อนไขของกฎ และตรวจ Input ซ้ำภายใต้การตั้งค่าเดียวกัน โดยยอมรับถ้อยคำภาษาไทยได้หลายแบบ

### 8.3 Strict JSON Parsing สำหรับ Evaluator (TASK-004-R2)

`parse_dataset_json()` ใช้ `parse_constant` ปฏิเสธ `NaN`, `Infinity` และ `-Infinity` และใช้ `object_pairs_hook` ตรวจชื่อสมาชิกซ้ำในทุก Object ก่อนแปลงเป็น Dictionary รวมถึงชื่อที่ตรงกันหลังถอด JSON escape เช่น `id` กับ `\u0069d` การปฏิเสธชื่อซ้ำเป็นนโยบายของโครงการเพื่อป้องกันค่าที่ถูกทับก่อนตรวจ Schema

นโยบายของ Evaluator ใช้ `parse_float` ตรวจว่าค่าที่อ่านได้เป็น `float` แบบ finite ตัวเลขเช่น `1e400` มีรูปแบบ JSON Number ที่ถูกต้อง แต่เกินช่วง finite ของ `float` จึงถูกปฏิเสธพร้อมข้อความระบุสาเหตุ ตัวเลข finite ที่อยู่ในช่วง เช่น `1e308` ยังอ่านได้

หากอ่าน JSON ไม่สำเร็จ CLI ใช้ Error Handler เดิมเพื่อแจ้งสาเหตุใน stderr และคืน Exit `1` ก่อนคำนวณ Metrics หรือเปิดไฟล์รายงาน Regression Tests ครอบคลุมตัวอ่าน JSON และการรัน CLI จริงทั้งกรณีที่ไฟล์รายงานยังไม่มีและมีอยู่แล้ว

## 9. ความปลอดภัยและความเป็นส่วนตัว

เน้นป้องกันภัย ไม่สร้างบทพูดหรือระบบสำหรับหลอกคนจริง ไม่ใช้ข้อมูล OTP, Password หรือข้อมูลการเงินจริง ใช้ข้อมูลสมมติหรือได้รับอนุญาตและตัดข้อมูลระบุตัวตน ไม่แชร์ผลวิเคราะห์กับบุคคลอื่นโดยอัตโนมัติ ไม่ระบุว่าบุคคลเป็นมิจฉาชีพจากสัญญาณเพียงอย่างเดียว เก็บข้อมูลเท่าที่จำเป็นและกำหนดวิธีลบ ตรวจข้อกำหนดของมหาวิทยาลัยและการขอความยินยอมก่อนวิจัยกับมนุษย์ การอนุมัติแนวคิดไม่ใช่การอนุมัติจริยธรรมการวิจัยหรือการรับรองความปลอดภัย

## 10. Decision Log

| ID | วันที่ | การตัดสินใจ / ข้อเสนอ | สถานะและเหตุผล |
| --- | --- | --- | --- |
| D-001 | 2026-11-27 | AI Engine เป็นผลงานหลัก | แนวคิดได้รับความเห็นชอบจากอาจารย์; Application เลือกภายหลัง |
| D-002 | 2026-11-27 | Python Rule-based, Standard Library ก่อน | แนวทางเดิม; ลดความซับซ้อนและทดสอบได้ |
| D-003 | 2026-11-27 | เจ้าของโครงการควบคุม Git ทั้งหมด | ตกลงแล้ว; Codex ห้ามรัน Git |
| D-004 | 2026-11-27 | ศึกษา PyBot แบบ Read-only | Codex ส่งรายงานแล้ว; ไม่ใช้ซอร์สทั้งโปรเจกต์เป็นผลงาน |
| D-005 | 2026-11-27 | DESIGN.md ภาษาไทยและ History ต่อ Branch | ตกลงแล้วตามคำขอล่าสุด |
| D-006 | 2026-11-27 | `main` + Branch ทีละงาน, ชื่อและ Tag ตาม Milestone | ข้อเสนอ; ทบทวนก่อนเริ่ม Git |
| D-007 | 2026-11-27 | คง Session Memory ไว้ V0.5 | ข้อเสนอของ ChatGPT; แตกต่างจากคำแนะนำ V0.1 ของ Codex เพื่อวัดผลแยกทีละความสามารถ |
| D-008 | 2026-11-27 | Test-first และแยก Held-out นอก Workspace | หลักแยกชุดข้อมูลตามแผนเดิม; วิธีจัดเก็บเป็นข้อเสนอเชิงปฏิบัติ |
| D-009 | 2026-11-27 | Adaptive Roadmap | เจ้าของโครงการยืนยันว่าเพิ่ม แทรก แยก รวม เปลี่ยนชื่อ หรือปรับลำดับ Branch และ Milestone ได้ตามผลการทดลอง โดยบันทึกเหตุผลและรักษาประวัติเดิม |
| D-010 | 2026-11-27 | Repository `thai-anti-scam-ai` | เจ้าของโครงการเลือกชื่อและส่งภาพ VS Code/Terminal ที่แสดง `main` และ README.md |
| D-011 | 2026-11-27 | เพิ่ม GitHub Actions CI ก่อน Baseline V0.1 | เจ้าของโครงการเสนอใน TASK-003 ให้แทรก `ci/github-actions` ตาม Adaptive Roadmap เพื่อให้ตรวจ Syntax และรันชุดทดสอบซ้ำได้บน Push และ PR ก่อนเริ่ม AI Engine โดยใช้ Test Runner เดียวกับ Local |
| D-012 | 2026-11-27 | บังคับอัปเดต DESIGN.md ก่อน Commit และ Push ในทุก Branch | เจ้าของโครงการกำหนดใน TASK-003-R1 เพื่อบันทึกเหตุผล แผน และผลทดสอบก่อนส่งงาน พร้อมแยกความพร้อมในเครื่องออกจากผล Remote CI และหลักฐานการ Merge |
| D-013 | 2026-11-27 | กำหนด Intent Taxonomy V0.1 แปดประเภท | ใช้ชุด Intent ที่เจ้าของโครงการกำหนดใน TASK-004 แทนข้อเสนอเบื้องต้นในข้อ 5.1 โดยแยก HELP ออกจาก BOT_CAPABILITIES และแยก EMPTY_INPUT ออกจาก UNKNOWN เพื่อกำหนดพฤติกรรมที่ทดสอบได้ก่อนเขียนกฎ |
| D-014 | 2026-11-27 | เสนอ Input/Output Contract สำหรับ V0.1 | รับ Python `str` และคืน `intent`, `response` ภาษาไทย และ `rule_id` หรือ `null` ตามกรณี วิธีจัดการ Non-string ที่เสนอคือ `TypeError` รอยืนยันก่อน Implementation |
| D-015 | 2026-11-27 | เริ่มด้วย Development Dataset ขนาดเล็ก | ใช้ข้อความสมมติภาษาไทย 32 ตัวอย่าง แบ่งแต่ละ Intent เท่ากันเพื่อทบทวน Label, Expected Behavior และกรณีขอบเขตได้ง่าย |
| D-016 | 2026-11-27 | ใช้ Always-UNKNOWN และแยก Predictor ออกจาก AI Runtime | ใช้ตัวจำแนกค่าคงที่ใน Evaluation Script เป็นจุดเทียบก่อนเขียนกฎ และเปิดให้ใช้สูตร Evaluator เดิมกับ Predictor อื่นได้ |
| D-017 | 2026-11-27 | ใช้ Development Accuracy สำหรับเทียบระหว่างพัฒนา | รายงานความแม่นยำสุดท้ายของงานวิจัยด้วย Independent Evaluation ที่ไม่ถูกใช้ปรับกฎ |
| D-018 | 2026-11-27 | เก็บ Held-out Dataset นอก Public Repository | เก็บแยกจาก Workspace ที่ Agent เข้าถึงได้และ CI ปกติ เจ้าของโครงการเป็นผู้ควบคุมการประเมินอิสระ |
| D-019 | 2026-11-27 | ให้คุณภาพและความเสถียรมาก่อนความเร็ว | เจ้าของโครงการกำหนดให้ยึดความถูกต้อง ความน่าเชื่อถือ และมาตรฐานการใช้งานจริงเป็นเกณฑ์พัฒนา |
| D-020 | 2026-11-27 | เลือกเทคโนโลยีตามหลักฐานและความเหมาะสม | ประเมินข้อจำกัด คุณภาพ และความเหมาะสมก่อนเลือก เครื่องมือภายนอกต้องมีผลการศึกษา เหตุผล License และการอนุมัติ |
| D-021 | 2026-11-27 | ใช้ Quality Gate ก่อนปิด Branch | จัดระดับข้อค้นพบ ตรวจหลักฐานและ Acceptance Criteria ก่อน Commit/Push และแยกการยืนยัน Remote CI กับ Merge |
| D-022 | 2026-11-27 | ปรับกฎหลายรอบใน Version เดิมได้ | ทำซ้ำตามผลทดสอบและการวิเคราะห์ข้อผิดพลาด แทรกงานหรือ Branch ตาม Adaptive Roadmap เมื่อได้รับอนุมัติ เพิ่ม Version เมื่อความสามารถและผลทดสอบรองรับ |
| D-023 | 2026-11-27 | ใช้ Strict JSON Parsing สำหรับ Dataset ของ Evaluator | ปฏิเสธค่าพิเศษนอกมาตรฐาน ตัวเลขที่แปลงเป็น float อนันต์ และชื่อสมาชิกซ้ำทุกระดับก่อน Schema Validation ใช้ Regression Tests ตรวจการ Parse และสถานะ CLI โดยรักษา Metrics, Hash และรายงาน Baseline เดิมสำหรับ Dataset ที่ถูกต้อง |
| D-024 | 2026-11-27 | ใช้ README.md เป็น Project Homepage พร้อมแผนภาพ Mermaid | อ้างความสามารถและผลตรวจจากโค้ด การตั้งค่า รายงาน หรือหลักฐานที่ยืนยันแล้ว แยก Current Implementation ออกจาก Planned Capabilities และใช้ Mermaid แบบ inline ที่แก้ไขได้เพื่อให้ GitHub อ่านแผนภาพจาก Markdown ได้ Badge ระบุสถานะของ `main` เท่านั้น |
| D-025 | 2026-11-27 | ใช้ PyBot เป็น Architecture Reference และปรับใช้เฉพาะหลักการที่เหมาะสม | อ้าง Public Snapshot แบบเจาะจง แยกสิ่งที่อ่านพบออกจากการตัดสินใจของโครงการ เลือก Separation of Responsibilities และการทดสอบย้อนกลับตามขอบเขต งานนี้ไม่นำ Source Code, Rules หรือ Response Pools ของ PyBot มาใช้ |
| D-026 | 2026-11-27 | แยก Current Implementation ออกจาก Proposed Architecture และออกแบบโดยคำนึงถึงภาษาไทย | ระบุสิ่งที่ยังไม่มี Runtime อย่างชัดเจน และทดลอง Normalization กับภาษาไทยโดยรักษา Raw Text, คำปฏิเสธ และขอบเขตของหลักฐานก่อนเลือกวิธี |
| D-027 | 2026-11-27 | แยกการประเมิน Anti-Scam ออกจากการประเมินบทสนทนา | วัด Risk ตาม Label ภาษาไทยด้วย Precision, Recall และ Error Rates เมื่อมีระบบให้ประเมิน SmolTalkBench Win Rate และ Always-UNKNOWN Development Baseline วัดคนละขอบเขตกับผล Anti-Scam |
| D-028 | 2026-11-27 | ใช้ README เป็น Product-focused Project Homepage | หลังเจ้าของโครงการตรวจหน้า GitHub จริง ให้เน้นความสามารถ สถาปัตยกรรม วิธีใช้งาน และผลประเมินสำหรับผู้อ่านภายนอก รายละเอียดการทำงานภายในและประวัติอยู่ใน DESIGN.md และ AGENTS.md |
| D-029 | 2026-11-27 | ใช้ Project Banner แบบ SVG ต้นฉบับสำหรับ Visual Identity | ให้หน้าหลักสื่อถึงงานวิจัยภาษาไทยแบบใช้กฎด้วยตัวอักษรไทยและโล่เชิงสัญลักษณ์ บนพื้น Navy–Teal ใช้ SVG เพื่อรักษาความคมชัดและแก้ไข Source ได้ แยกภาพประจำโครงการจากแผนภาพ Runtime ใช้สถานะ Research in Progress โดยไม่กล่าวอ้างผลหรือความพร้อมใช้งาน และไม่ใช้ Assets ของ PyBot |
| D-030 | 2026-11-27 | ใช้ ban.png เป็น Banner บน README | เจ้าของโครงการเลือกภาพนี้สำหรับหน้าหลัก เก็บ SVG ต้นฉบับไว้ตามเดิม และกำกับภาพว่าแสดงแนวคิดงานวิจัยที่ยังไม่ได้ Implement |
| D-031 | 2026-11-27 | ยืนยัน ban.png เป็น Banner ที่ใช้งานจริงก่อนส่งงาน | ทำตามการเลือกของเจ้าของโครงการใน D-030 และแก้ Directory Tree ให้ตรงกับไฟล์จริงที่พบในรอบ R6-FINAL ประวัติการสร้าง SVG ยังคงอยู่ใน D-029 และ H-017 |
| D-032 | 2026-11-27 | แทรก TASK-005 Analysis Phase ก่อน AI Prototype V0.1 | เจ้าของโครงการกำหนด Branch และขอบเขตเพื่อทบทวน Contract กับ Regression ก่อนเริ่ม Runtime ผลกระทบคือ Prototype ยังอยู่ในแผนและรอการอนุมัติหลังทบทวน |
| D-033 | 2026-11-27 | เสนอนโยบาย Input, Selection, Output และ Regression ที่ตรวจย้อนกลับได้ | Proposed · คง Taxonomy ตาม D-013 และบันทึก Q-00 ถึง Q-14 หลักฐาน String Operations ยังไม่พอเลือก Normalization หรือเพดานความยาว รายละเอียดรอทดลองและทบทวน |
| D-034 | 2026-11-27 | ใช้มาตรฐาน Concise Documentation | เจ้าของโครงการกำหนดให้ลดเนื้อหาซ้ำและเก็บหลักฐานที่ใช้ตรวจซ้ำได้ ความละเอียดของการศึกษาและทดสอบขึ้นกับงาน [AGENTS.md](AGENTS.md#concise-documentation) |
| D-035 | 2026-11-27 | เสนอ Raw เป็นตัวควบคุมและ strip + NFC สำหรับทดสอบ Matching View หลังตรวจ Input | Proposed · รักษาความต่าง 8/8 และรวมคู่เทียบเท่า 3/8 ในชุดสมมติ ส่วน compatibility folding และเพดานความยาวต้องศึกษาต่อ |
| D-036 | 2026-11-27 | เสนอ Input Policy, ลำดับเลือกกฎ และ Response Contract V0.1 | Proposed · ตรวจอักขระก่อน blank ใช้ allowlist TAB/LF/CR จัดกฎภายใน Intent ตาม Priority → Specificity → rule_id และแยก ambiguity จาก Internal Error |
| D-037 | 2026-11-27 | ใช้ Contract ที่เจ้าของโครงการเลือกเป็นฐาน Regression Specification ของ R3 | ใช้ในชุดอ้างอิงรอบนี้ · Pending ไม่มีผลคาดหวังบังคับ ส่วนการอนุมัติ Runtime และ Template รอการตรวจทาน |
| D-038 | 2026-11-28 | เสนอแก้การตรวจ oracle ขัดกันข้ามหมวดก่อนตรึง Regression | Proposed · กำหนดความเท่ากันตามจุดเรียกและ Configuration เดียวกัน รอเจ้าของทบทวนโดยคง Expected Outcome เดิม |
| D-039 | 2026-11-28 | ใช้จุดเรียกและ Raw Typed Fixture ตรวจความขัดแย้ง และตรวจผลคาดหวังเทียบ Contract | Implemented เฉพาะ validator · ตรวจผู้ชนะและ path จาก Fixture โดยคงผลคาดหวังเดิม ส่วน Pending, S15, Template และ Result Contract รอ Owner Approval |
| D-040 | 2026-11-28 | เจ้าของอนุมัติผล Intent สี่กรณี, ZWSP เดี่ยว S15, Template และ Result Contract V0.1 | อนุมัติใน R6 · คง Raw ตาม Input Policy เดิม ใช้ frozen dataclass พร้อม Runtime Validation และอนุมัติขอบเขตการทดลองชั่วคราว 32,768 raw code points กับ 2 วินาทีต่อ child process |
| D-041 | 2026-11-28 | เจ้าของโครงการกำหนด TASK-006 บน `feat/v0.1-runtime-foundation` | ใช้ Behavioral Contract R6 ทำสามส่วนพื้นฐานและพิสูจน์แต่ละส่วนก่อนเริ่มกฎ, Resolver, Response Selection หรือ CLI |
| D-042 | 2026-11-28 | เจ้าของโครงการกำหนด TASK-007 บน `feat/v0.1-rule-matching-guards` | จับคู่และรวบรวมหลักฐานจากวลีที่อนุมัติ เก็บทุก Candidate ที่ผ่าน Guard พร้อมช่วงใน Matching Text การตัดสินผู้ชนะและการเลือกคำตอบรอขั้นถัดไป |
| D-043 | 2026-11-28 | เจ้าของโครงการกำหนด TASK-008 บน `design/v0.1-candidate-resolver` | เพิ่มงานวิเคราะห์ก่อนเขียน Resolver โดยใช้ Contract และ Expected Outcomes ที่ตรึงใน R6 |
| D-044 | 2026-11-28 | เสนอ Resolver แบบ pure function รับ Candidate ที่ผ่าน Guard พร้อมหลักฐานบทบาท และคืน Decision ภายในแยกจากการเลือกคำตอบ | Proposed · หลักฐานบทบาทยังไม่อยู่ใน Collection และ span ปัจจุบันอ้าง Matching Text รอเจ้าของโครงการอนุมัติ interface, reason codes และขอบเขตงานถัดไป |
| D-045 | 2026-11-28 | อนุมัติ Role Evidence และ frozen Decision Record (TASK-008-R1 D1–D2) | Owner Review ของ TASK-008 อนุมัติให้ใช้หลักฐานจากกฎและบริบทที่ตรวจย้อนกลับได้ ใช้ผู้ชนะเฉพาะ RESOLVED รวม explicit UNKNOWN และแยก Record จาก Response Text |
| D-046 | 2026-11-28 | อนุมัติ Rule Registry และ Input Routing ก่อน Resolver (TASK-008-R1 D3–D4) | ตรวจ Candidate เทียบ Registry และรายงาน metadata mismatch เป็น Configuration Error ส่งเฉพาะ content เข้า Resolver หลังแยก empty กับ format_only หลักการนี้ใช้แทนส่วนที่เกี่ยวข้องในข้อเสนอ D-044 |
| D-047 | 2026-11-28 | เจ้าของโครงการกำหนด TASK-009 บน `feat/v0.1-candidate-resolver` | ใช้ D1–D4 ทำ Registry, Role Evidence, Resolver และ Input Routing แบบ Test-first ให้ `decide` คืน Decision Record เพื่อทดสอบก่อนเชื่อม Response Selection |
| D-048 | 2026-11-28 | ใช้ Template R6 แบบคงที่ใน Response Selection (TASK-010) | ใช้แค็ตตาล็อกใน Runtime และเทียบถ้อยคำทุกเส้นทางกับ Regression JSON ผ่านเทสต์ เลือกด้วย Intent และ path จาก Decision ที่ผ่านการตรวจ ทวน Rule Registry แล้วคืน Result เดิม |
| D-049 | 2026-11-28 | ใช้ `thai_ai.engine.process_text()` เป็น Public API ของ Engine V0.1 (TASK-011) | Engine เป็นเจ้าของ Registry snapshot ต่อการเรียก ส่ง instance เดียวกันผ่านการตัดสินและเลือกคำตอบ ใช้ชุดกฎเริ่มต้นของ TASK-007 และรักษา interface ของ Component |
| D-050 | 2026-11-30 | เพิ่มวลีตรงสำหรับ BOT_CAPABILITIES และ HELP และใช้ข้อความ BOT_IDENTITY ตาม TASK-013 | เพิ่มกฎเฉพาะวลีเพื่อให้ Rule ID ตรวจย้อนกลับได้ แยกข้อความและผลคาดหวังของงานนี้ไว้ใน [R6 Amendment](datasets/regression/v0.1-task-013-amendment.json) |
| D-051 | 2026-11-30 | ใช้ Python Reference Implementation ระหว่างพัฒนาและกำหนด Cross-platform เป็นเป้าหมายระยะยาว | เจ้าของโครงการอนุมัติทิศทางตาม §5.2 และกำหนด TASK-016 สำหรับ Terminal Chat, Test Distribution และศึกษา Mobile Deployment เบื้องต้น ภาษาสำหรับ Production รอหลักฐานเปรียบเทียบ |

## 11. Development History (บันทึกเพิ่มตามงานจริง)

ไม่เขียนประวัติให้เหมือนงานสำเร็จล่วงหน้า ไม่ลบผลที่เคยล้มเหลว ให้เพิ่มรายการแก้ไขพร้อมเหตุผล และแยกผลจากรายงาน Codex ออกจากผลที่เจ้าของโครงการยืนยันใน Terminal/Git

### H-001 — PRE-REPO / Environment Inspection

- วันที่: 2026-11-27 | สถานะ: เสร็จสำหรับขอบเขตตรวจเบื้องต้น
- งาน: ตรวจ System, Python, Pip, Git, Codex, Workspace, Storage, Authentication, Standard Library และ PTY
- เหตุผล: ยืนยันความพร้อมก่อนสร้างโครงการ ไม่แก้เครื่องโดยไม่จำเป็น
- ผลจริง: ตามข้อ 3; Python และ Git เรียกใช้ได้, Authentication/Import/PTY ผ่าน
- ข้อจำกัด: Storage 7.7 GiB; สาเหตุของ Shell Warning ยังไม่ยืนยัน; ไม่มี AI Test
- หลักฐาน: ผล Terminal สองชุดจากเจ้าของโครงการ
- Branch / Commit / Push: N/A (ก่อนสร้าง Repository)
- งานถัดไป: ศึกษา PyBot (ดำเนินการแล้วใน H-002)

### H-002 — PRE-REPO / TASK-001 PyBot Study

- วันที่: 2026-11-27 | สถานะ: ได้รับรายงานและสรุปแล้ว; การตรวจ Source ซ้ำอิสระยังไม่ครบ
- งาน: Codex ศึกษา README, License, Source, Runtime, Memory, Arbiter, Tests และ Benchmark แบบ Read-only
- เหตุผล: เรียนรู้หลักการออกแบบโดยไม่ Clone หรือใช้โค้ดทั้งโครงการ
- ผล: พบแนวคิดแยกโมดูล กฎและ Priority; Static Trace กรณีรูปประโยคแนะนำตัว; ข้อค้นพบและแหล่งอ้างอิงตามข้อ 4
- ข้อจำกัด: ไม่มี Runtime Test ใหม่ ไม่มีการวัด Benchmark ซ้ำ; Source Revision ภายในที่ระบุใน CLI ไม่พบตามรายงาน
- หลักฐาน: รายงาน TASK-001 ฉบับเต็มที่เจ้าของโครงการส่ง
- Branch / Commit / Push: N/A (ก่อนสร้าง Repository)
- งานถัดไป: ออกแบบ V0.1, Branch Strategy และ DESIGN.md

### H-003 — PRE-REPO / Design and Branch Planning

- วันที่: 2026-11-27 | สถานะ: จัดทำร่าง DESIGN.md แล้ว รอเจ้าของโครงการทบทวน
- งาน: รวมบริบทเดิม ผล Environment และรายงาน PyBot; เสนอ Scope V0.1, Branch Roadmap, Acceptance Criteria, Git Workflow และ History
- เหตุผล: ควบคุมขอบเขตและวัดพัฒนาการทีละ Branch พร้อมหลักฐานสำหรับรายงานจบ
- ผล: เอกสาร DESIGN.md ฉบับ 0.1; ยังไม่มีโค้ดหรือ Repository ใหม่
- ข้อจำกัด: ชื่อ Repository, รายละเอียด Acceptance Criteria, เกณฑ์เชิงตัวเลขและ Branch Strategy ยังต้องยืนยัน; ไม่มี Test หรือ Benchmark ใหม่
- Branch / Commit / Push: N/A (ก่อนสร้าง Repository)
- งานถัดไป: ทบทวนแผน จากนั้นเจ้าของโครงการเริ่ม Git บน `main` ด้วยคำสั่งเฉพาะสถานะจริง แล้วเริ่ม `chore/project-foundation`

### H-004 — `main` / Repository Initialization

- วันที่: 2026-11-27 | สถานะ: IN_PROGRESS
- งาน: เจ้าของโครงการสร้าง Repository ชื่อ `thai-anti-scam-ai` และเปิดใน VS Code; ภาพ Terminal แสดง `~/Project/thai-anti-scam-ai` บน `main`
- ผลที่เห็น: README.md มีหัวข้อ `# thai-anti-scam-ai`; ยังไม่เห็น DESIGN.md ใน Explorer ขณะถ่ายภาพ
- เหตุผล: ตั้งต้นประวัติโครงการก่อนเริ่มพัฒนา
- ข้อตกลง: Roadmap ยืดหยุ่นตาม D-009; ปรับ DESIGN.md ฉบับ 0.2 ให้ตรงชื่อและสถานะจริง
- หลักฐาน: ภาพ VS Code และ Terminal ที่เจ้าของโครงการส่ง
- ข้อจำกัด: ยังไม่ได้ตรวจ `git status`, Initial Commit SHA, Remote, Upstream, Visibility หรือผล Push; ไม่มี AI Test
- Git: `main` ตามภาพ; Commit/Push/Merge/Tag ยังไม่ยืนยัน
- งานถัดไป: เจ้าของโครงการนำ DESIGN.md เข้า Repository ตรวจสถานะ Git และบันทึกเอกสารตั้งต้น จากนั้นสร้าง `chore/project-foundation` เพื่อให้ Codex ทำ TASK-002

### H-005 — `chore/project-foundation` / TASK-002

- วันที่: 2026-11-27 | สถานะ: IN_PROGRESS (รอเจ้าของโครงการตรวจทาน)
- Branch มาจากข้อมูลที่เจ้าของโครงการแจ้ง ส่วนสถานะ `main` ใน H-004 และข้อ 13 เป็นข้อมูล ณ ช่วง Repository Initialization
- งาน: วางโครงสร้างเอกสารและ Package ขั้นต่ำสำหรับการพัฒนา Rule-based AI ภาษาไทยตามเกณฑ์ของ TASK-002
- ไฟล์ที่สร้าง: `AGENTS.md`, `.gitignore`, `thai_ai/__init__.py`, `tests/__init__.py`
- ไฟล์ที่แก้ไข: `README.md`, `DESIGN.md`
- ผลตรวจสภาพแวดล้อม: `python3 -B --version` ได้ `Python 3.14.8` และ `uname -sm` ได้ `Darwin arm64` ทั้งสองคำสั่งมี Exit Status 0
- ผลตรวจ Import: `python3 -B -S -c 'from pathlib import Path; import thai_ai; import tests; assert Path(thai_ai.__file__).resolve() == Path("thai_ai/__init__.py").resolve(); assert Path(tests.__file__).resolve() == Path("tests/__init__.py").resolve(); print("Package import: OK")'` มี Exit Status 0 และแสดง `Package import: OK`
- ผลตรวจโครงสร้างก่อนเพิ่มรายการนี้: สคริปต์ Python Standard Library ผ่านด้วย Exit Status 0 ตรวจว่าเอกสารอ่านได้เป็น UTF-8 ลิงก์จาก README ชี้ไปที่ DESIGN.md ไฟล์ Package ทั้งสองมีเฉพาะ Docstring ไม่มี Runtime Import และ SHA-256 ของ DESIGN.md ตรงกับต้นฉบับ ณ เวลาที่ตรวจ
- ผลตรวจหลังเพิ่มรายการ: สคริปต์ Python Standard Library มี Exit Status 0 และแสดง `TASK-002 history entry: OK` กับ `Original DESIGN.md bytes: preserved` โดยคำนวณ SHA-256 หลังตัดรายการ H-005 ออกจากข้อมูลในหน่วยความจำ
- กรณีศึกษา PyBot: ใช้สรุปในข้อ 4 ไฟล์ต้นทางของรายงาน TASK-001 ฉบับเต็มยังไม่ได้ถูกนำเข้า Repository และไม่มีการตรวจ Source Code ของ PyBot เพิ่มเติมในงานนี้
- ข้อจำกัด: ยังไม่มี AI Engine, CLI, Scam Detection, Intent Rules, Response Rules, Session Memory, Evaluation Dataset หรือ Functional Tests จึงไม่มีผลทดสอบพฤติกรรม AI หรือ Benchmark ไม่ได้เข้าถึง Held-out Dataset ไม่ได้ติดตั้ง Dependency หรือสร้าง Virtual Environment และไม่ได้ดำเนินการ Git
- งานถัดไป: ให้เจ้าของโครงการตรวจทานรายการไฟล์และผลตรวจ TASK-002 ก่อนพิจารณางานถัดไปตาม Roadmap

### H-006 — `chore/project-foundation` / TASK-002-R1

- วันที่: 2026-11-27 | สถานะ: `READY_FOR_COMMIT`
- ผลการ Review: เจ้าของโครงการยืนยันว่าได้ตรวจทานไฟล์ก่อน Commit แล้ว และ Project Foundation ผ่าน Acceptance Criteria ด้านโครงสร้างและเอกสารของ TASK-002
- ผลตรวจ Package ตามรายงาน TASK-002: Import `thai_ai` และ `tests` จากไฟล์ใน Repository สำเร็จบน Python 3.14.8 / Darwin arm64 ด้วย Exit Status `0` และ Output `Package import: OK` คำสั่งที่รันจริงอยู่ใน H-005
- ผลตรวจโครงสร้างตามรายงาน TASK-002: สคริปต์ Python Standard Library จบด้วย Exit Status `0` ตรวจว่ารายการไฟล์ตรงตามขอบเขต เอกสารอ่านได้เป็น UTF-8 ลิงก์ใน README ชี้ไปที่ DESIGN.md และไฟล์ Package ทั้งสองมีเฉพาะ Docstring โดยไม่มี Runtime Import การตรวจ SHA-256 ยืนยันว่าเนื้อหาเดิมของ DESIGN.md ตรงกับต้นฉบับของ TASK-002 หลังแยก H-005 ออกในหน่วยความจำ
- ข้อจำกัด: Functional Tests, AI Algorithm และ Benchmark ยังไม่ได้สร้าง ผล Import ครอบคลุมเฉพาะการโหลด Package
- ไฟล์ที่แก้ไขใน TASK-002-R1: `DESIGN.md`
- สถานะ Git: เจ้าของโครงการยังไม่ได้ Commit, Push หรือ Merge สำหรับ Project Foundation
- งานถัดไปที่เสนอ: `test/v0.1-baseline` เพื่อกำหนดพฤติกรรมที่คาดหวังและชุดทดสอบ AI V0.1 ก่อนเขียนกฎ
- Adaptive Roadmap: ชื่อ ลำดับ และขอบเขตของ Branch และ Milestone ในอนาคตยังปรับได้ตามผลการทดลอง เมื่อเจ้าของโครงการอนุมัติและบันทึกเหตุผลไว้

### H-007 — `chore/project-foundation` / ปิด TASK-002

- วันที่บันทึก: 2026-11-27 | สถานะ: `MERGED`
- หลักฐานจากเจ้าของโครงการใน TASK-003: Initial Commit `36281b8`, Initial Design Commit `7139bbc`, Project Foundation Commit `8022db1` และ Merge Commit `8bda4e8` โดย Pull Request #1 ถูก Merge เข้า `main` แล้ว
- เจ้าของโครงการยืนยันว่า `main` ตรงกับ `origin/main` และ Working Tree ไม่มีการเปลี่ยนแปลงค้างก่อนสร้าง Branch ใหม่ ใช้หลักฐานจากเจ้าของโครงการโดยตรง

### H-008 — `ci/github-actions` / TASK-003 CI Setup

- วันที่: 2026-11-27 | Local Verification: ผ่าน | Remote CI: `PENDING_REMOTE_VERIFICATION`
- งาน: เพิ่ม CI ตามข้อเสนอของเจ้าของโครงการก่อน Baseline V0.1 ตาม D-011 และข้อ 6.3
- ไฟล์ที่สร้าง: `.github/workflows/ci.yml`, `scripts/__init__.py`, `scripts/run_tests.py`, `tests/test_foundation.py`, `tests/test_run_tests.py`
- ไฟล์ที่แก้ไข: `AGENTS.md`, `README.md`, `DESIGN.md`
- Local Tests: `python3 -B -m scripts.run_tests` บน Python 3.14.8 / Darwin arm64 ได้ Exit Status `0` และ `OK` รวม 9 Tests (Pass 9, Fail 0, Error 0, Skip 0) แบ่งเป็น Foundation Smoke Tests 3 และ Test Runner Regression Tests 6
- Syntax: รันขั้นตอน `Check Python syntax` ด้วย Python Standard Library ในเครื่อง Compile สำเร็จ 6 ไฟล์ (Exit Status `0`) ตรวจไวยากรณ์ YAML ของ Workflow ด้วย Ruby Psych ได้ `Workflow YAML syntax: OK` (Exit Status `0`) ไม่เกิด Bytecode Cache ในสามไดเรกทอรีที่ตรวจ
- การตรวจ Exit Code ด้วย Suite จำลองและ `unittest.mock`: ผ่านทั้งหมดและชุดที่มีทั้งผ่านกับ Skip คืน `0` กรณี Failure, Error, 0 Tests และ Skip ทั้งหมดคืน `1` ตามที่กำหนด
- ข้อจำกัด: ยังไม่มีหลักฐานการรันบน GitHub-hosted Runner และยังไม่ได้สร้าง AI Algorithm, AI Behavior Tests หรือ Benchmark ไม่ได้ติดตั้ง Dependency และไม่ได้เข้าถึง Held-out Evaluation
- งานถัดไปที่เสนอ: หลังเจ้าของโครงการยืนยันผล Remote CI ให้พิจารณา TASK-004 บน `test/v0.1-baseline` เพื่อกำหนดพฤติกรรมที่คาดหวังและชุดทดสอบ AI V0.1 ก่อนเขียนกฎ

### H-009 — `ci/github-actions` / TASK-003-R1

- วันที่: 2026-11-27 | สถานะก่อน Commit: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เป้าหมายและเหตุผล: ตรวจ Local Verification ครั้งสุดท้ายก่อนเจ้าของโครงการดำเนินการ Git และบันทึกข้อกำหนดการอัปเดต DESIGN.md สำหรับทุก Branch ตาม D-012
- ผล Review จาก ChatGPT ที่เจ้าของโครงการแจ้ง: รายงาน TASK-003 และ Configuration ของ `ci.yml` ผ่านตามขอบเขตที่กำหนด การ Review ดังกล่าวยังไม่ครอบคลุมการตรวจ Source Code ทุกไฟล์โดยอิสระ
- ผลตรวจ Local ของ Codex: รัน `python3 -B -m scripts.run_tests` จาก Repository Root บน Python 3.14.8 / Darwin arm64 ได้ `Ran 9 tests`, `OK` และ Exit Status `0` (Pass 9, Failure 0, Error 0, Skip 0) ตรวจ Python Syntax ผ่าน 6 ไฟล์ และตรวจ Workflow YAML Syntax กับ Configuration ด้วย Ruby Psych ผ่าน ทั้งสามการตรวจได้ Exit Status `0` ผล Suite จำลองทั้งหกกรณีตรงกับ TASK-003 ตามตารางข้อ 6.3.1
- ไฟล์ที่แก้ไข: `DESIGN.md` และ `AGENTS.md`
- หลักฐาน Git สำหรับ Branch นี้: Commit, Push, PR และ Merge ยังไม่ได้รับการยืนยันจากเจ้าของโครงการ
- งานถัดไป: เจ้าของโครงการ Commit และ Push แล้วตรวจผล GitHub Actions เพื่อยืนยันการทำงานบน Runner จริง จากนั้นพิจารณา TASK-004 Test Design & Baseline บน `test/v0.1-baseline` เพื่อกำหนดพฤติกรรมและชุดทดสอบก่อนเขียนกฎ

### H-010 — `ci/github-actions` / ปิด TASK-003 และ TASK-003-R1

- วันที่บันทึก: 2026-11-27 | สถานะ: `MERGED`
- เจ้าของโครงการยืนยันว่า PR #2 ของ `ci/github-actions` Merge เข้า `main` ด้วย Merge Commit `30e52b1`
- Remote CI ผ่านตามคำยืนยันของเจ้าของโครงการและภาพหน้า GitHub ที่แสดง Merge Commit พร้อมเครื่องหมายตรวจสอบสีเขียว รายละเอียด Workflow Run ID, Remote Test Log, Remote Test Count, ระยะเวลารัน และ Full Commit SHA ยังไม่มีหลักฐานยืนยัน
- ผล Local รอบสุดท้ายก่อนปิด Branch อยู่ใน H-009 และข้อ 6.3.1

### H-011 — `test/v0.1-baseline` / TASK-004

- วันที่: 2026-11-27 | สถานะ: `IN_PROGRESS` · รอเจ้าของโครงการ Review
- เป้าหมายและเหตุผล: กำหนดพฤติกรรม V0.1 ล่วงหน้าและวัด Reference Baseline บน Dataset ที่มี Version และ SHA-256 เพื่อให้ตรวจและเปรียบเทียบผลการพัฒนาในภายหลัง
- ไฟล์ที่สร้าง: `docs/v0.1-behavior.md`, `datasets/development/v0.1.json`, `scripts/evaluate_baseline.py`, `tests/test_dataset.py`, `tests/test_baseline.py` และ `reports/baseline-v0.1.json`
- ไฟล์ที่แก้ไข: `README.md` และ `DESIGN.md`
- สภาพแวดล้อม: Python 3.14.8 / Darwin arm64
- ผลก่อนและหลัง: `python3 -B -m scripts.run_tests` ก่อนแก้ไขได้ 9 Tests (Pass 9, Failure 0, Error 0, Skip 0) และหลังแก้ไขได้ 22 Tests (Pass 22, Failure 0, Error 0, Skip 0) ทั้งสองรอบ Exit Status `0` ตรวจ Syntax ตาม CI ด้วย `compile()` ผ่าน 9 ไฟล์ (Exit Status `0`)
- ผล Baseline: `python3 -B -m scripts.evaluate_baseline` และ `python3 -B -m scripts.evaluate_baseline --output reports/baseline-v0.1.json` ได้ Exit Status `0` ทำนายถูก 4 ผิด 28 จาก 32 ตัวอย่าง (Intent Accuracy 12.5%) แถว `UNKNOWN` ถูก 4/4 ส่วนอีกเจ็ด Intent ถูก 0/4 ทุกรายการถูกทำนายว่า `UNKNOWN`
- Dataset Version `v0.1` · SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed`
- การทำซ้ำ: รันคำสั่งประเมินซ้ำแล้ว Output ตรงกับไฟล์รายงานทุกไบต์ รวมถึง Metrics และ Confusion Matrix
- ปัญหาและข้อจำกัด: ไม่พบข้อผิดพลาดในชุดทดสอบและคำสั่งประเมินที่รัน ผลมาจากข้อความสมมติที่ใช้พัฒนาและวัดเฉพาะ Intent ของตัวจำแนกอ้างอิง ยังไม่มี AI Engine, Behavioral Regression Tests, ผลประเมินแบบอิสระ หรือหลักฐาน Remote CI สำหรับ TASK-004
- งานถัดไปที่เสนอ: หลัง Review ให้พิจารณา TASK-005 AI Prototype V0.1 เพื่อยืนยันวิธีจัดการ Non-string และนำ Test Specification ไปสร้าง Behavioral Regression Tests ก่อนเขียนกฎ

### H-012 — `test/v0.1-baseline` / TASK-004-R1

- วันที่: 2026-11-27 | Final Quality Gate: `NEEDS_REVISION` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เป้าหมาย: ตรวจคุณภาพข้อกำหนด Dataset เครื่องมือประเมิน และ Assertions ก่อนเจ้าของโครงการ Commit หรือ Push พร้อมบันทึก Engineering Principles ตาม D-019 ถึง D-022
- Dataset Audit: ตรวจครบ 32/32 รายการ เจตนาและพฤติกรรมที่คาดหวังสอดคล้องกับ V0.1 ในบริบทที่กำหนด ไม่มี ID หรือ Input ซ้ำตรงตัว ระบุกรณีกำกวมและความหลากหลายที่จำกัดไว้ในข้อ 8.2 พร้อมเหตุผลที่คง EMPTY_INPUT ทั้งสี่รูปแบบ
- Source และ Test Review: ตรวจการแยก Predictor จาก Evaluator สูตรและแนวแกน Confusion Matrix การคำนวณ Hash และ Assertions ที่กำหนดค่าคาดหวังล่วงหน้า กรณีในหน่วยความจำยืนยันการปฏิเสธ Schema ผิด การส่งต่อ Predictor Exception และผล All Correct, All Incorrect, Mixed และ Zero Support พบ HIGH ด้านการอ่าน JSON ตามข้อ 8.2
- ผลจริงรอบ R1: `python3 -B -m scripts.run_tests` บน Python 3.14.8 / Darwin arm64 จบด้วย Exit Status `0` พบและรัน 22 Tests (Pass 22, Failure 0, Error 0, Skip 0) ตรวจ Syntax ด้วยวิธี CI ผ่าน 9 ไฟล์ (Exit Status `0`) การตรวจจำลองผ่าน stdin จบด้วย Exit Status `0` และยืนยันว่า CLI คืน Exit `1` เมื่อ JSON ผิดไวยากรณ์ทั่วไป แต่คืน `0` สำหรับสองกรณี HIGH
- Baseline รอบ R1: `python3 -B -m scripts.evaluate_baseline` จบด้วย Exit Status `0` ได้ 32 ตัวอย่าง ถูก 4 ผิด 28 และ Intent Accuracy 12.5% ตรวจแยกจากโค้ด Evaluator แล้วว่าทุกแถวมี 4 รายการที่คอลัมน์ `UNKNOWN` เซลล์อื่นเป็น 0 รันซ้ำและเทียบผลตรงกับรายงานเดิมทุกไบต์ โดยใช้รายงานแบบอ่านอย่างเดียว
- Dataset Version `v0.1` · SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed` ตรงกับรายงานเดิมและผล TASK-004 ใน H-011
- ข้อจำกัด: ผลยืนยันเฉพาะชุดพัฒนาและ Predictor อ้างอิง ยังไม่มีผลพฤติกรรม AI หรือการประเมินอิสระ Commit, Push, PR และ Merge ของ Branch นี้ยังไม่มีหลักฐานยืนยัน
- ไฟล์ที่แก้ไข: `DESIGN.md` และ `AGENTS.md`
- งานถัดไปที่เสนอ: TASK-004-R2 เพื่อแก้ JSON ingestion และเพิ่ม Regression Tests ตามข้อ 8.2 ก่อนผ่าน Quality Gate แล้วจึงพิจารณา TASK-005 ตามการอนุมัติของเจ้าของโครงการ

### H-013 — `test/v0.1-baseline` / TASK-004-R2

- วันที่: 2026-11-27 | Local Quality Gate: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- ข้อค้นพบจาก R1 และ Root Cause: `json.loads()` ใช้ค่าปริยายที่ยอมรับ non-standard constants และเก็บเฉพาะค่าท้ายสุดของชื่อสมาชิกซ้ำ ข้อมูลจึงผ่านถึง Schema Validation ได้ ก่อนแก้ไขยืนยันผ่าน CLI จริงด้วย Dataset จำลองว่า `NaN` และ `expected_intent` ซ้ำต่างคืน Exit `0` และสร้างรายงาน
- วิธีแก้: ใช้นโยบาย D-023 และ Decoder Hooks ตามข้อ 8.3 ก่อนเรียก Evaluator เมื่อข้อมูลผิด CLI แจ้งสาเหตุและจบก่อนเขียนรายงาน
- ไฟล์ที่เปลี่ยน: แก้ `scripts/evaluate_baseline.py` และ `DESIGN.md` เพิ่ม `tests/test_baseline_json.py` จำนวน 8 Tests แบ่งเป็น Parsing 5 และ CLI Integration 3
- ผล Test-first: `python3 -B -m unittest -v tests.test_baseline_json.BaselineCliTests` ก่อนแก้โค้ดรัน 3 Tests และมี 4 subtest failures (Exit `1`) เพราะกรณี `NaN` และคีย์ซ้ำยังคืน Exit `0` ทั้งเมื่อมีและยังไม่มีรายงาน
- ผล Local: `python3 -B -m scripts.run_tests` ก่อนเพิ่ม Tests ผ่าน 22/22 หลังแก้ผ่าน 30/30 (Pass 30, Failure 0, Error 0, Skip 0, Exit `0`) ตรวจ Syntax ตาม CI ผ่าน 10 ไฟล์ (Exit `0`) บน Python 3.14.8 / Darwin arm64
- Baseline ก่อนและหลัง: Always-UNKNOWN คงที่ 32 ตัวอย่าง ถูก 4 ผิด 28 และ Accuracy 12.5% โดย `UNKNOWN` ถูก 4/4 และอีกเจ็ด Intent ถูก 0/4 Confusion Matrix เหมือนเดิม
- การทำซ้ำ: `python3 -B -m scripts.evaluate_baseline` ได้ Exit `0` การเปรียบเทียบสองรอบด้วยและไม่มี `--output` ไปยังไดเรกทอรีชั่วคราวใน Repository ได้ Exit `0` ทั้งสองรอบ stdout และไฟล์ชั่วคราวตรงกับรายงานที่เก็บไว้ทุกไบต์
- Dataset `v0.1` · SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed`
- ข้อจำกัด: ขอบเขตตัวเลขตามข้อ 8.3 ใช้เฉพาะตัวอ่าน JSON ของ Evaluator ผล Baseline เป็นผลบน Development Dataset และยังไม่มีหลักฐาน Remote CI, Commit, Push, PR หรือ Merge สำหรับ Branch นี้
- งานถัดไปที่เสนอ: TASK-004-R3 README & Visual Documentation เพื่ออธิบายสถานะปัจจุบันและแผน AI ด้วยเอกสารและภาพที่แก้ไขได้ ก่อนพิจารณางาน Prototype ตาม Adaptive Roadmap

### H-014 — `test/v0.1-baseline` / TASK-004-R3

- วันที่: 2026-11-27 | Final Review: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เป้าหมาย: ทำให้ README เป็นหน้าหลักสำหรับผู้เยี่ยมชม Repository และใช้หลักฐานแยกสิ่งที่ทำงานอยู่จากแผน AI ตาม D-024
- ส่วนที่จัดทำ: Project Header และสารบัญ, Project Overview, Current Capabilities, Architecture, Development Workflow, Getting Started, Testing and Evaluation, Repository Structure, Documentation Index และ Adaptive Roadmap
- แผนภาพ Mermaid inline 4 รายการ: Current Evaluation Architecture, Planned AI Architecture, Development and CI Workflow และ Iterative Rule Refinement ใช้เส้นประกับแผนภาพ AI ที่ยังไม่ได้ Implement และแสดงป้ายผู้รับผิดชอบเพื่อแยก GitHub Actions ออกจาก Code Review และ Merge ของทีม
- หลักฐาน GitHub แบบอ่านอย่างเดียว: ตรวจชื่อ Public Repository, Clone URL, Default Branch `main` และ Workflow `CI` ที่ `.github/workflows/ci.yml` ยืนยันว่า Badge ที่ระบุ `branch=main` และลิงก์ไปหน้า Workflow ตอบ HTTP 200 ใช้ URL จริงใน Getting Started และระบุว่า Evaluator ใช้ได้ใน Checkout ที่มีไฟล์ดังกล่าว สถานะของ Badge ใช้เฉพาะ `main`
- ผลตรวจเอกสาร: ใช้ Python Standard Library ตรวจลิงก์ภายใน 31 จุด รวม Relative Links และ Anchors ตรวจ Directory Tree ตรงกับไฟล์โครงการจริง 18 ไฟล์ ตรวจ Markdown fences 7 คู่ และตรวจ Mermaid ทั้ง 4 แผนภาพแบบ Static โดยเทียบ Flowchart Syntax และเส้นทางกับ Source Code และข้อกำหนด
- ผลตรวจคำสั่ง: `python3 -B --version` ได้ Python 3.14.8, Local Test Runner ผ่าน 30/30 (Pass 30, Failure 0, Error 0, Skip 0, Exit `0`) และ Python Syntax ผ่าน 10 ไฟล์ตามวิธี CI (Exit `0`)
- Baseline: ยืนยันผลจาก H-013 โดยรัน `python3 -B -m scripts.evaluate_baseline` และรันแบบระบุ `--output` ไปยังไฟล์ชั่วคราว ทั้งสองได้ Exit `0` และตรงกับรายงานเดิมทุกไบต์ (Always-UNKNOWN ถูก 4/32, Accuracy 12.5% บน Development Dataset) Dataset และรายงานที่บันทึกไว้มี SHA-256 ตรงกับก่อนเริ่มงาน
- ไฟล์ที่แก้ไข: `README.md` และ `DESIGN.md` ใช้แผนภาพ inline จึงไม่ต้องสร้าง Assets
- ข้อจำกัด: เครื่องนี้ไม่มี Mermaid Renderer หรือ Markdown Linter การตรวจแผนภาพรอบนี้เป็น Static Verification ส่วนการแสดงผลจริงบน GitHub และ Remote CI ของ Branch นี้ยังรอตรวจหลังเจ้าของโครงการ Push คำสั่ง Clone ใน README ตรวจสอบจาก URL และข้อมูล GitHub โดยไม่ได้รันคำสั่ง Git
- งานถัดไปที่เสนอ: เจ้าของโครงการตรวจทาน README ก่อน Commit และ Push จากนั้นตรวจการแสดงผลแผนภาพกับ Remote CI ก่อนพิจารณา TASK-005 เมื่ออนุมัติ

### H-015 — `test/v0.1-baseline` / TASK-004-R4

- วันที่: 2026-11-27 | Local Quality Gate: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เป้าหมาย: อธิบาย PyBot เป็นกรณีศึกษาทางสถาปัตยกรรม เก็บเหตุผลที่เลือกหรือไม่เลือกแนวทาง และเตรียมเอกสารสำหรับการนำเสนอโครงการ
- ฐานวิจัย: ใช้สรุป TASK-001 ในข้อ 4 ร่วมกับ Static Source Analysis ผ่าน HTTPS จาก Public Snapshot `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ไฟล์รายงาน TASK-001 ฉบับเต็มยังไม่พบใน Repository นี้ และ `SOURCE_COMMIT` ที่ CLI ระบุยังยืนยันไม่ได้จาก Public API
- ผลศึกษา: บันทึกโครงสร้างและ Runtime Lifecycle, Priority และ Arbiter, Understanding, Session Memory, Knowledge, Composition และ Fallback แยก 12 Methods ใน `tests/test_cli.py` ที่นับจาก Snapshot ออกจากรายงาน Agent Swarm และ SmolTalkBench ของผู้เผยแพร่
- ผล Mapping: ครอบคลุม 18 แนวคิด ระบุสถานะการส่งมอบและ Test ที่ใช้ยืนยัน เลือกหลักการแยกความรับผิดชอบและปรับแนวคิดเรื่องการตีความ ลำดับกฎ และ Fallback ให้เหมาะกับภาษาไทย ตัดการคัดลอก Source Code, Dynamic Discovery จำนวนมาก และ Silent Exception Skipping ออกจากขอบเขตต้นแบบ
- ผลส่งมอบ: แยก Evaluation Tooling ที่รันได้จริงจากข้อเสนอ Conversational และ Anti-Scam Architecture ระบุกรณีตัวอย่างภาษาไทย แผนประเมินแยกโดเมน และ Academic Q&A ภาษาไทย 16 ข้อ
- ไฟล์ที่เปลี่ยน: เพิ่ม `docs/pybot-reference-and-design-rationale.md` และแก้ `README.md` กับ `DESIGN.md`
- Verification: ตรวจ UTF-8, โครงสร้าง Markdown, Relative Links, ชื่อสถานะ และเลข Revision ผ่าน ตรวจเส้นทาง Reference ใน Source Tree และอ่านไฟล์อ้างอิง 21 ไฟล์ตาม Snapshot รวม Line Anchors 5 ช่วง Local Tests ผ่าน 30/30 และตรวจ Python Syntax ผ่าน 10 ไฟล์ Dataset, Report, Source Code, Tests และ CI Workflow ตรงกับก่อนเริ่มงาน
- ข้อจำกัด: ไม่ได้รัน PyBot หรือทำซ้ำ Benchmark ของผู้เผยแพร่ ข้อเสนอ AI Architecture ยังต้องตกลงและทดสอบในงานต่อไป และยังไม่มีหลักฐาน Remote CI ของ Branch นี้
- งานถัดไปที่เสนอ: ให้เจ้าของโครงการตรวจทานเอกสารและยืนยัน Remote CI ตามขั้นตอน ก่อนพิจารณา TASK-005 เพื่อกำหนดขอบเขต Prototype V0.1 จาก Behavior Contract และกรณี Regression ที่ตกลงกัน

### H-016 — `test/v0.1-baseline` / TASK-004-R5

- วันที่: 2026-11-27 | สถานะก่อน Commit และ Push: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- ปัญหาและเหตุผล: เจ้าของโครงการตรวจหน้า GitHub แล้วพบว่ารายละเอียดหน้าที่ทีมและลำดับงาน Git เบียดเนื้อหาเกี่ยวกับผลงาน จึงปรับ README ให้ผู้อ่านภายนอกเข้าใจสิ่งที่รันได้ วิธีลองใช้ และข้อจำกัดได้เร็วขึ้นตาม D-028
- เนื้อหาที่นำออกจาก README: แผนภาพและคำอธิบาย Development Workflow การแบ่งหน้าที่ทีม ขั้นตอน Commit, Push, Pull Request และ Merge รวมถึงหมายเลข TASK และสถานะชั่วคราว ลดแผนภาพ Iterative Rule Refinement ออกจากหน้าหลัก ส่วนหลักการและประวัติเดิมยังอยู่ใน DESIGN.md และ AGENTS.md
- เนื้อหาที่รักษา: ภาพรวม แนวทางใช้งานและทดสอบ ผล Always-UNKNOWN 12.5% บน Development Dataset, Badge ที่ระบุ `main`, ลิงก์ PyBot Reference Study และแผนเพิ่มความสามารถ เพิ่มข้อจำกัดและจริยธรรมให้เห็นชัดขึ้น
- แผนภาพ: คง Current Evaluation Architecture และ Planned AI Architecture เป็น Mermaid แนวนอนสองภาพ ลดข้อความและจำนวน Node โดยใช้เส้นทึบกับการประเมินที่รันได้ และเส้นประพร้อมป้ายสถานะกับสถาปัตยกรรม AI ในแผน
- ผลตรวจ: ตรวจ README แบบ Static ผ่าน 10 หัวข้อ ลิงก์ภายใน 18 จุด รายการใน Directory Tree 11 จุด และ Mermaid 2 ภาพ ยืนยัน Clone URL, ไฟล์ Test Runner และ Evaluator บน Default Branch รวมถึง URL ของ Badge `main` ผ่าน HTTPS แบบอ่านอย่างเดียว
- ผล Local: `python3 -B -m scripts.run_tests` ได้ 30 Tests (Pass 30, Failure 0, Error 0, Skip 0, Exit `0`) `python3 -B -m scripts.evaluate_baseline` ได้ Exit `0` และตรงกับรายงานเดิมทุกไบต์ Dataset v0.1 และรายงาน Baseline ที่เก็บไว้มี SHA-256 ตรงกับก่อนเริ่มงาน
- ไฟล์ที่แก้ไข: `README.md` และ `DESIGN.md` เท่านั้น ไม่เพิ่ม Asset
- ข้อจำกัดและงานถัดไป: ตรวจ Mermaid แบบ Static เนื่องจากไม่มี Renderer ในเครื่อง รอเจ้าของโครงการตรวจการแสดงผลหน้า README และ Remote CI บน GitHub ก่อนพิจารณาต้นแบบ V0.1

### H-017 — `test/v0.1-baseline` / TASK-004-R6

- วันที่: 2026-11-27 | Local Quality Gate: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เป้าหมาย: สร้างเอกลักษณ์ภาพสำหรับ README ให้สื่อถึงการวิจัยเกี่ยวกับภาษาไทย กฎ และหลักฐาน ตาม D-029
- งานที่ทำ: เพิ่ม `docs/assets/project-banner.svg` ขนาด ViewBox 1600 × 500 เป็น Static SVG ที่แก้ไข Source ได้ ใช้ตัวอักษร “ก” และโล่เป็นเครื่องหมายประจำภาพ เพิ่มภาพและ Alternative Text ก่อน H1 ใน README ตลอดจนเพิ่มไฟล์ Banner ใน Directory Tree โดยรักษาเนื้อหา Product-focused จาก R5
- ผลตรวจภาพ: Render ด้วย `sips` ที่ 1600 × 500 พิกเซล และตรวจฉบับย่อกว้าง 420 พิกเซลบนพื้นสว่างและมืด ข้อความทั้งสามและกราฟิกปรากฏครบในกรอบ ลบไฟล์ Preview ชั่วคราวหลังตรวจ
- ผลตรวจเอกสาร: ตรวจ XML, ViewBox, ข้อความ, Static Elements และการอ้างอิงใน SVG ยืนยันว่าไม่มี Script, Animation หรือทรัพยากรภายนอก ตรวจตำแหน่ง Banner, Alternative Text, H1, CI Badge และลิงก์ภายใน README ครบ 19 จุด
- ผล Local: `python3 -B -m scripts.run_tests` ได้ 30 Tests (Pass 30, Failure 0, Error 0, Skip 0, Exit `0`) ตรวจ SHA-256 ยืนยันว่า Dataset และ Baseline Report ตรงกับก่อนเริ่มงาน ผล `python3 -B -m scripts.evaluate_baseline` ตรงกับรายงานเดิมทุกไบต์ (Exit `0`)
- ไฟล์ที่เปลี่ยน: เพิ่ม `docs/assets/project-banner.svg` และแก้ `README.md` กับ `DESIGN.md`
- ข้อจำกัดและงานถัดไป: การตรวจภาพเป็นผล Render ในเครื่อง เจ้าของโครงการยังต้องตรวจการแสดง Banner และ Remote CI บน GitHub หลัง Push ก่อนพิจารณา TASK-005

### H-018 — `test/v0.1-baseline` / TASK-004-R6 ติดตามการเลือก Banner

- วันที่: 2026-11-27 | Local Quality Gate: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- เปลี่ยน Banner ใน README ให้ใช้ `docs/assets/ban.png` ที่เจ้าของโครงการเลือกตาม D-030 เพิ่มคำกำกับสถานะ AI และอัปเดตรายการไฟล์ใน Directory Tree เก็บรูป PNG และ SVG เดิมไว้
- ตรวจไฟล์ PNG ขนาด 2244 × 701 พิกเซลและ Relative Link ใน README รัน `python3 -B -m scripts.run_tests` ผ่าน 30/30 (Exit `0`) การแสดงผลบน GitHub รอตรวจหลัง Push

### H-019 — `test/v0.1-baseline` / TASK-004-R6-FINAL

- วันที่: 2026-11-27 | Local Quality Gate: `READY_FOR_COMMIT` | Remote CI: `PENDING_REMOTE_VERIFICATION`
- Banner ปัจจุบันคือ `docs/assets/ban.png` ขนาด 2244 × 701 พิกเซล และ 1,730,078 ไบต์ ตรวจ PNG signature, CRC ครบ 4 chunks และถอดข้อมูลภาพได้ครบ 701 แถว
- README อ้าง PNG ในบรรทัดแรก มี Alternative Text และคำกำกับว่าเป็นแนวคิดงานวิจัย โดย AI Engine และ Scam Detection ยังไม่ได้ Implement ตรวจ Relative Links ครบ 19 จุดและ Directory Tree ตรงกับไฟล์ที่แสดง
- `docs/assets/project-banner.svg` ไม่พบตั้งแต่เริ่มตรวจรอบนี้ จึงนำเฉพาะรายการ SVG ที่ค้างใน Directory Tree ของ README ออก งานนี้ไม่ได้ลบหรือกู้คืนไฟล์ SVG และคงบันทึก D-029, H-017 และ H-018 ไว้ตามเดิม
- `python3 -B -m scripts.run_tests` ได้ Pass 30/30, Failure 0, Error 0, Skip 0 (Exit `0`) และ `python3 -B -m scripts.evaluate_baseline` ได้ 4/32 หรือ 12.5% (Exit `0`) โดย Output ตรงกับรายงานเดิมทุกไบต์ ตรวจ SHA-256 ยืนยันว่า Dataset และ Baseline Report ตรงกับค่าที่บันทึกไว้ก่อนเริ่มงาน
- แก้เฉพาะ `README.md` และ `DESIGN.md` การแสดง Banner บน GitHub และ Remote CI ยังรอตรวจหลังเจ้าของโครงการ Push

### H-020 — `test/v0.1-baseline` / ปิด TASK-004 และ README Refinement

- วันที่บันทึก: 2026-11-27 · สถานะ Merge: `MERGED` ตามหลักฐานที่เจ้าของโครงการระบุใน TASK-005 ทาง PR #4 เข้า `main` ด้วย Merge Commit แบบย่อ `164e9a3`
- Remote CI ผ่านตามคำยืนยันของเจ้าของโครงการ ผู้ใช้ระบุว่าภาพหน้า GitHub แสดงเครื่องหมายตรวจสอบสีเขียวบน Merge Commit ยังไม่มี Full SHA, SHA ของ Merge อื่นสำหรับ Baseline, Run ID, จำนวน Remote Tests หรือ Duration
- เจ้าของโครงการยืนยันว่า Banner แสดงบนหน้า README จริงและเป็นผู้นำ SVG เดิมออก ในเครื่องตรวจ `docs/assets/ban.png` ได้ 2244 × 701 พิกเซล และ 1,730,078 ไบต์ ประวัติการใช้ SVG อยู่ใน D-029, H-017 ถึง H-019 โดยผลการแสดง Mermaid บน GitHub ยังไม่มีหลักฐานเฉพาะ
- Local Results ก่อนปิด Branch ตาม H-019 แยกจากผล Remote ข้อความสถานะเก่าในประวัติสะท้อนข้อมูล ณ เวลาที่บันทึก

### H-021 — `design/v0.1-behavioral-contract` / TASK-005 Analysis Phase

- วันที่: 2026-11-27 · สถานะงาน Local: `ANALYSIS_COMPLETE_PENDING_REVIEW` ก่อนเจ้าของโครงการพิจารณา Commit/Push · Remote CI และ Merge ของ TASK-005 ยังรอหลักฐานจากเจ้าของโครงการ
- งาน: สรุป Current Implementation กับ Contract เดิม วิเคราะห์ 8 Intent และ Traceability 32 กรณี ยืนยันจากเอกสารได้ 28 กรณี คง Label เดิมและส่งเรื่อง 004, 006, 007, 021 ให้ทบทวน ออกแบบ Regression/Test-first, Decision Matrix และแผนทดลอง TASK-005-R1
- ผลทดลองจริง: `python3 -B -` ผ่าน stdin (คำสั่งเต็มในเอกสารวิเคราะห์) Exit `0` บน Python 3.14.8 / Darwin arm64 / UCD 16.0.0 พบ whitespace ของ Python 29 code points, BOM และ zero-width ที่ตรวจยังอยู่หลัง strip, surrogate ทดลอง encode แบบ UTF-8 ไม่ได้ และ NFKC เปลี่ยนรูปสระอำในตัวอย่างที่ NFC คงไว้
- ก่อนและหลังแก้เอกสาร: `python3 -B -m scripts.run_tests` ได้ 30 Tests, Pass 30, Failure 0, Error 0, Skip 0, Exit `0` และ `python3 -B -m scripts.evaluate_baseline` ได้ 32 ตัวอย่าง ถูก 4 ผิด 28 (12.5%), Exit `0` โดย stdout ตรงรายงานเดิมทุกไบต์
- Dataset SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed` และ Baseline Report SHA-256 `c1219b9eab5e806e181e0d02c6525349e8da9f9aee9fdad77636246d7a79e38e`
- ตรวจ Syntax ตามวิธี CI ด้วย `python3 -B -` และ `compile()` ในหน่วยความจำครบ 10 ไฟล์ (Exit `0`) ตรวจ UTF-8 และโครงสร้าง Markdown แบบ Static 6 ไฟล์ ตรวจ Traceability จาก JSON 32/32, coverage map 15 Requirements, Decision Matrix 15 คำถาม และ Directory Tree ใน README 14 เส้นทาง (Exit `0`) ประวัติเดิม D-001 ถึง D-031 และ H-001 ถึง H-019 ตรงตาม SHA-256 ของช่วงข้อความก่อนแก้ และไฟล์อื่นนอกชุดส่งมอบ 17 ไฟล์มี SHA-256 เดิม
- ตรวจ Relative Links 55 รายการ พบ Anchor เดิมใน PyBot Reference ชี้ `../README.md#architecture` ซึ่งไม่มีแล้วหลังเปลี่ยนชื่อหัวข้อใน README คงรายการเดิมตามขอบเขตที่ให้เพิ่มเฉพาะ Mapping ของ TASK-005 ลิงก์ Relative ที่เพิ่มในรอบนี้ชี้ไปยังปลายทางจริง
- ไฟล์ที่เปลี่ยน: เพิ่ม `docs/v0.1-behavioral-contract-analysis.md` และแก้ `DESIGN.md`, `README.md`, `docs/pybot-reference-and-design-rationale.md`
- ข้อจำกัด: Local Tests ครอบคลุม Tooling ยังไม่มี Behavioral Test หรือ Benchmark ของ Engine ผลเปรียบเทียบ Normalization, การเลือก Intent, เพดานความยาว และ Result Object ยังรอหลักฐานหรือการตัดสินใจ
- งานถัดไปที่เสนอ: เจ้าของโครงการทบทวน Contract และแผน TASK-005-R1 เพื่อกำหนด oracle กับกรณีเสี่ยงก่อนทดลองเปรียบเทียบวิธี

### H-022 — `design/v0.1-behavioral-contract` / TASK-005 Documentation Refinement

- เพิ่มมาตรฐาน Concise Documentation ใน `AGENTS.md` และแก้ลิงก์ Evaluation Architecture ใน PyBot Reference ตามข้อค้นพบ H-021
- ตรวจ Relative Links 56 จุดใน Markdown 6 ไฟล์ผ่าน และ `python3 -B -m scripts.run_tests` ได้ 30/30, Failure 0, Error 0, Skip 0 ทั้งคู่ Exit `0`
- การปรับเนื้อหา PyBot Reference รอไฟล์ฉบับปรับปรุงจากเจ้าของโครงการ เพื่อนำมาเทียบกับข้อค้นพบ TASK-005 และหลักฐานอ้างอิง

### H-023 — `design/v0.1-behavioral-contract` / TASK-005 Documentation Refinement ส่งตรวจ

- ใช้ PyBot Reference ฉบับย่อของเจ้าของโครงการเป็นฐาน แทรกข้อค้นพบ TASK-005 ในตารางเดิมและลิงก์รายละเอียดการทดลอง คง Source References, License, ข้อจำกัด และสถานะ Implemented/Proposed
- ตรวจ Relative Links ผ่าน 44/44 ใน Markdown 6 ไฟล์ ป้าย Source References ของ PyBot ครบ 33 รายการ และ `python3 -B -m scripts.run_tests` ผ่าน 30/30, Failure 0, Error 0, Skip 0 ทั้งหมด Exit `0`
- สถานะส่งตรวจในเครื่อง เจ้าของโครงการทบทวนเอกสารและข้อเสนอ TASK-005 ก่อนพิจารณาแผนทดลอง

### H-024 — `design/v0.1-behavioral-contract` / TASK-005-R1

- สถานะในเครื่อง `RESEARCH_COMPLETE_PENDING_REVIEW` ตรวจ Unicode และ Matching View บนข้อความสมมติ ใช้ข้อมูลเพื่อทบทวน Input Contract คง Dataset และ Label เดิมทั้งสี่รายการที่ส่งให้ทบทวน
- `python3 -B -m scripts.experiments.text_processing` รันเต็มสองชุด Exit `0` ทั้งคู่ EXP-001 ตรง 64/64 และ EXP-002 ตรง 24/24 พบ Python whitespace 29 เทียบกับ White_Space 25 ตัว ผล EXP-001–003 ตรงกันทั้งสองชุด และตรวจซ้ำด้วย `--behavior-only` Exit `0` ตรงกับรายงาน
- EXP-003 ให้ strip + NFC รวมได้ 3/8 คู่และ collision 0/8 ส่วน strip + NFKC รวมได้ 5/8 และ collision 1/8 EXP-004 วัด 340 จุดต่อชุด เวลา median ต่างกันมัธยฐาน 2.73% และมากสุด 35.94% ค่า peak traced allocations ตรงกัน 340/340 จุด ผลเป็นต้นทุนของ Text Processing ยังไม่กำหนดเพดาน Engine
- ก่อนและหลังงาน `python3 -B -m scripts.run_tests` ผ่าน 30/30, Failure 0, Error 0, Skip 0 และ `python3 -B -m scripts.evaluate_baseline` ได้ 4/32 (12.5%) ตรง Baseline Report ทุกไบต์ ทั้งคู่ Exit `0` Hash Dataset และ Baseline Report ตรง H-021 ตรวจ Syntax ตาม CI ผ่าน 11 ไฟล์ Exit `0`
- ส่งมอบสคริปต์ รายงาน JSON และบทสรุป อัปเดต Decision Matrix และ Documentation Index เจ้าของโครงการทบทวน whitespace/controls, format characters และตัวเลือก Normalization ก่อนอนุมัติงานถัดไป Remote CI และ Merge ยังรอหลักฐาน [สคริปต์](scripts/experiments/text_processing.py) · [รายงาน JSON](reports/text-processing-v0.1.json) · [บทสรุป](docs/v0.1-thai-text-processing.md)

### H-025 — `design/v0.1-behavioral-contract` / TASK-005-R2

- สถานะในเครื่อง `DESIGN_COMPLETE_PENDING_REVIEW` จัดทำ Input Policy, Rule Contract, Decision Table, Response Rubric และ 26 Scenario ที่อ้าง Requirement เดิม เพื่อเตรียม Regression ใน R3 คง Raw และ Label ของ 004, 006, 007, 021 [Rule Architecture V0.1](docs/v0.1-rule-architecture.md)
- ก่อนและหลัง `python3 -B -m scripts.run_tests` ผ่าน 30/30, Failure 0, Error 0, Skip 0 และ `python3 -B -m scripts.evaluate_baseline` ได้ 4/32 (12.5%) ตรงรายงานเดิมทุกไบต์ ทั้งคู่ Exit `0` SHA-256 ของ Dataset, Baseline Report และผล R1 ตรงกับก่อนเริ่มงาน
- `python3 -B -m scripts.experiments.text_processing --behavior-only` Exit `0` และ EXP-001–003 ตรงรายงาน R1 ตรวจ allowlist กับหลักฐาน EXP-002 ได้ whitespace ที่รับ 22 code points และครอบคลุม EMPTY_INPUT เดิม 4/4 ตรวจ Syntax 11 ไฟล์และ Relative Links ผ่าน การตรวจเอกสารรอบแรก Exit `1` เพราะตัวกรองนับหัวตารางในจำนวน Scenario หลังระบุรูป S01–S26 ตรวจซ้ำได้ Exit `0`
- งานรอบนี้ใช้ Decision Table และการตรวจเอกสาร ยังไม่มีผลจาก Intent Resolver จริง เจ้าของโครงการทบทวน allowlist, Bidi_Control, การเลือกข้าม Intent และ Rubric ก่อนตรึง expected outcomes ใน R3 เพดานความยาวและต้นทุน Regex รอการวัดเมื่อมีกฎจริง Remote CI และ Merge รอหลักฐาน

### H-026 — `design/v0.1-behavioral-contract` / TASK-005-R3

- สถานะในเครื่อง `REGRESSION_SPEC_COMPLETE_PENDING_REVIEW` สร้าง 147 Cases แบ่งเป็น Mandatory 141 และ Pending 6 เชื่อมครบ 15 Requirements และ 26 Scenario ของ R2 คง Raw Input กับ Label เดิมครบ 32 ตัวอย่าง วางชุดอ้างอิงก่อนเริ่ม Runtime [Regression Specification V0.1](docs/v0.1-regression-spec.md)
- เพิ่ม Test Methods ตรวจ Specification 15 วิธี และ helper ใต้ `tests/` ที่ใช้ Strict JSON Parser เดิม ตรวจ Schema, Fixtures, Coverage และผลขัดแย้ง การทดสอบ negative case ของตำแหน่งอักขระคืน Exit `1` ครั้งแรกเพราะ validator ยอมรับตำแหน่งตัวที่สอง หลังแก้ validator ชุด Specification ผ่าน 15/15 Exit `0` โดยคงผลคาดหวังเดิม
- `python3 -B -m scripts.run_tests` ก่อนงานผ่าน 30/30 และหลังงาน 45/45, Failure 0, Error 0, Skip 0, Exit `0` `python3 -B -m scripts.evaluate_baseline` ก่อนและหลังได้ 4/32 (12.5%) ตรงรายงานเดิมทุกไบต์ Exit `0` Dataset, Baseline Report และรายงาน R1 มี SHA-256 เดิม ตรวจ Syntax ตาม CI ผ่าน 13 ไฟล์
- Behavioral Tests และการตรวจความหมายของ Template โดยผู้ทบทวนยังรอดำเนินการ เจ้าของโครงการทบทวน Pending Cases, Template และเกณฑ์ทรัพยากรก่อนอนุมัติ Implementation และการเก็บ Behavioral RED แยกจาก Specification Validation Remote CI และ Merge ยังรอหลักฐาน

### H-027 — `design/v0.1-behavioral-contract` / TASK-005-R4

- วันที่ 2026-11-28 · ตรวจครบ 147 กรณี (141 Mandatory, 6 Pending), 15/15 Requirements, 26/26 Scenario IDs และถ้อยคำจริง 11 Template records สำหรับ 8 Intent S15 ยังขาด ZWSP เดี่ยว แม้มีกรณีผสม อ้างอิง Development Dataset เดิมครบ 32 ตัวอย่าง
- สถานะ `NEEDS_REVISION` เพราะ synthetic probe ระดับ HIGH ยืนยันว่า validator ยอมรับ Result กับ ValueError สำหรับ Input เดียวกันเมื่อแยกหมวด จาก 12 probes ปฏิเสธ 9 และยอมรับ 3 รวมผู้ชนะ Priority ต่ำกว่าและ path format-only ที่ระบุผิดด้วย คง Source Code และ Expected Outcome เดิม [ผลตรวจและแนวทางแก้](docs/v0.1-regression-spec.md#final-quality-review)
- `python3 -B -m scripts.run_tests` ผ่าน 45/45, Failure 0, Error 0, Skip 0, Exit `0` `python3 -B -m scripts.evaluate_baseline` ได้ 4/32 (12.5%) และ stdout ตรงรายงานเดิมทุกไบต์ Exit `0` Syntax ตาม CI ผ่าน 13 ไฟล์ และ Dataset ทั้งสองชุด, Baseline Report, รายงาน R1 มี SHA-256 เดิม
- เพิ่มแผน Test-first ตาม Dependency และข้อเสนอแยก process สำหรับทดลอง Regex เจ้าของโครงการทบทวนการแก้ HIGH, Pending และ Template ก่อนพิจารณา Implementation เพดานและงบใช้งานจริงรอผล Engine ส่วน Remote CI และ Merge ยังรอหลักฐาน

### H-028 — `design/v0.1-behavioral-contract` / TASK-005-R5

- สถานะ `REVIEW_COMPLETE_PENDING_OWNER_APPROVAL` แก้ HIGH เรื่อง category แยกคีย์ของจุดเรียกเดียวกัน และ MEDIUM เรื่องผลผู้ชนะกับ format-only ที่ขัด Contract ตรวจ ZWSP เดี่ยวด้วย synthetic fixture ในหน่วยความจำ การเพิ่ม S15 ลง Dataset ยังรออนุมัติ [Regression Specification](docs/v0.1-regression-spec.md)
- ก่อนแก้ 12 probes จาก R4 ปฏิเสธ 9 และยอมรับ 3 หลังแก้ปฏิเสธ 12/12 `python3 -B -m unittest -v tests.test_regression_spec` ได้ RED 23 methods, 10 failures รวม subtests, 1 error, Exit `1` หลังแก้ผ่าน 23/23 Exit `0` ครอบคลุม fixture ที่ถูกต้อง การสลับ Candidate, tie, guard และกรณีผลเดียวกันแต่ตรวจ follow-up เพิ่ม
- `python3 -B -m scripts.run_tests` ก่อนแก้ผ่าน 45/45 หลังแก้ผ่าน 53/53, Failure 0, Error 0, Skip 0 ทั้งคู่ Exit `0` `python3 -B -m scripts.evaluate_baseline` ได้ 4/32 (12.5%) และ stdout ตรงรายงานเดิมทุกไบต์ Exit `0` SHA-256 ของ Dataset ทั้งสองชุด, Baseline Report และรายงาน R1 คงเดิม มี 147 Cases (141 Mandatory, 6 Pending), Requirements 15/15 และ Scenario IDs 26/26
- ทบทวนถ้อยคำจริง 11 records ของ 8 Intent คง Template และ Expected Outcome เดิม เสนอขอบเขตทดลอง 32,768 raw code points กับ 2 วินาทีต่อ child process ตรวจกลไกหยุดด้วย dummy worker ได้ timeout ที่ตั้ง 0.25 วินาทีและ reap สำเร็จ (child `-9`, parent Exit `0`, เวลา 0.253 วินาที) ส่วนเพดานและงบใช้งานจริงรอผล Engine
- แก้ `tests/regression_spec_validation.py`, `tests/test_regression_spec.py`, Regression Specification, Decision Matrix และ DESIGN.md งานถัดไปคือ Owner Review สำหรับ Pending Cases, S15, Template และ Result Contract ก่อนตรึงผลคาดหวังสำหรับ Behavioral Tests · Remote CI `PENDING_REMOTE_VERIFICATION`

### H-029 — `design/v0.1-behavioral-contract` / TASK-005-R6

- สถานะในเครื่อง `READY_FOR_COMMIT` ตามผลอนุมัติ D-040 ตรึงสามกรณีเป็น UNKNOWN/no_match/None, คำขอเริ่มต้นร่วมกับคำขอบคุณเป็น HELP พร้อมอ้างกฎผู้ชนะ และเพิ่ม `INT-ZWSP-ONLY` สำหรับ S15 เป็น UNKNOWN/format_only/None รักษา ID เดิมและเปลี่ยนถ้อยคำเฉพาะ BOT_CAPABILITIES กับ UNKNOWN แบบ ambiguity
- Regression Specification `v0.1` มี 148 Cases (146 Mandatory, 2 Pending), Requirements 15/15, Scenarios 26/26 และ SHA-256 `5d300acdadcb48d3bce4ea98bf9564a6e5346b81b45864a3c6b843199cc9b948` คง Pending สำหรับ Production Input Limit และ Regex Budget [Regression Specification](docs/v0.1-regression-spec.md)
- ก่อนปรับ Local Tests ผ่าน 53/53 หลังอัปเดต Dataset รอบแรก Specification Tests 23 methods ได้ 1 failure และ 1 error (Exit `1`) จาก fixture ZWSP สังเคราะห์ที่กลายเป็นกรณีซ้ำ และตัวตรวจ Pending ที่อ้าง BOM ซึ่งอนุมัติแล้ว หลังปรับให้ตรวจ S15 จริงและใช้กรณีที่ยัง Pending ชุด Specification ผ่าน 24/24 และ Local Tests ผ่าน 54/54, Failure 0, Error 0, Skip 0, Exit `0`
- Negative probes จาก R4 ถูกปฏิเสธ 12/12 และ R5 เพิ่มเติม 8/8 Syntax ตาม CI ผ่าน 13 ไฟล์ และตรวจ UTF-8 กับ Relative Links 85 รายการผ่าน Baseline 4/32 (12.5%) ตรงรายงานเดิมทุกไบต์ Exit `0` SHA-256 ของ Development Dataset, Baseline Report และ R1 Report คงเดิม Validator ตรวจ Specification ส่วน Behavioral Tests รอ TASK-006
- Remote CI `PENDING_REMOTE_VERIFICATION` งานถัดไปคือเจ้าของโครงการตรวจทานการปิด Design Branch และสั่งเริ่ม TASK-006 เพื่อบันทึก Behavioral RED จากชุดที่อนุมัติก่อนเขียน Engine

### H-030 — `design/v0.1-behavioral-contract` / ปิด TASK-005

- เจ้าของโครงการยืนยัน PR #5 Merge เข้า `main` ด้วย Merge Commit แบบย่อ `a8eb239` และแจ้งว่าภาพ GitHub แสดงเครื่องหมายตรวจสอบสีเขียว หลักฐาน Remote อยู่ที่ระดับเครื่องหมายสถานะ Full SHA, Workflow Run ID และจำนวน Remote Tests ยังไม่มีหลักฐาน ผล Local ก่อนปิด Branch อยู่ใน H-029

### H-031 — `feat/v0.1-runtime-foundation` / TASK-006

- สถานะในเครื่อง `IMPLEMENTATION_COMPLETE_PENDING_REVIEW` บน CPython 3.14.8 / macOS 27.2.1 / Apple M4 arm64 · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐานจากเจ้าของโครงการ
- `validate_input(text)` ตรวจ built-in str และสแกน Raw ซ้ายไปขวา Error ระบุเหตุผลและ offset แบบเริ่มที่ 0 โดยไม่สะท้อนข้อความเต็ม `normalize_text(text)` เรียก Validation ก่อนคืน `raw_text`, `matching_text` และ `kind` (`empty`, `format_only`, `content`) ค่า Raw อยู่ในหน่วยความจำของผู้เรียกและซ่อนจาก repr อัตโนมัติ ใช้ UCD 16.0.0 สำหรับ Bidi_Control และ Variation_Selector ตามข้อมูลเดิม การแยก Raw/Matching และขั้นประมวลผลนำหลักการจากการศึกษา PyBot มาปรับใช้
- `Result(intent, response, rule_id)` เป็น frozen dataclass ที่ตรวจ built-in str, Taxonomy, response หลัง trim, Unicode scalar values และรูปแบบ ASCII `[a-z0-9][a-z0-9.-]*` คืน `RuntimeError` เมื่อผลผิด Contract ค่า `None` เป็นข้อบังคับสำหรับ EMPTY_INPUT เป็นตัวเลือกสำหรับ UNKNOWN และ Intent อื่นต้องมีรหัส Adapter ใช้ `dataclasses.asdict()` กับ `json.dumps()` เพื่อคงทั้งสามฟิลด์และ JSON null การยืนยันกฎที่ชนะ เส้นทาง UNKNOWN และ Rubric ต้องมี Engine/Resolver/Response Selection

| รอบ | คำสั่งเฉพาะส่วน `python3 -B -m unittest -v <module>` | RED (Exit 1, Error 0, Skip 0) | GREEN (Exit 0) | Local Suite หลังรอบ (Exit 0) |
| --- | --- | --- | --- | --- |
| Validation | `tests.test_validation` | 3 methods, 39 subtest failures เพราะไม่ปฏิเสธ Input ผิด Contract | 3/3 | 57/57 |
| Normalization | `tests.test_normalization` | 6 methods, 51 failures รวม subtests เพราะคงข้อความดิบและจำแนกทุกข้อความเป็น content | 6/6 | 63/63 |
| Result | `tests.test_result` | 5 methods, 39 failures รวม subtests เพราะรับผลผิด Contract และแก้ field ได้ | 5/5 | 68/68 |

| สถานะ Regression v0.1 | จำนวน | Case IDs และสิ่งที่ตรวจ |
| --- | ---: | --- |
| Executed and Passed · ครบ | 56 | `IN-01`–`IN-35`, `IN-SUBCLASS-PRECEDENCE` ตรวจ type/reason/offset ตามที่ระบุ (BC-IN-01–03, BC-ERR-01) · `NORM-01`–`NORM-17` ตรวจค่า Raw และ idempotence (BC-IN-02–03) · `WIRE-EMPTY`, `WIRE-UNKNOWN-NO-MATCH`, `WIRE-UNKNOWN-EXPLICIT` ตรวจ field และ JSON round-trip (BC-OUT-01) |
| Executed and Passed · บางส่วน | 19 | `DEV-029`–`DEV-032`, `INT-06`, `INT-07`, `INT-09`–`INT-11`, `INT-CR-ONLY`, `INT-ZWSP-ONLY` ตรวจเส้นทาง empty/format-only · `DEV-001` และ `INT-08` ตรวจ Matching Text เท่ากัน · `INT-12`, `INT-13`, `OPEN-BOM-PREFIX`, `OPEN-ZWSP-IN-WORD`, `OPEN-COMBINING-ONLY` ตรวจเส้นทาง content และคงข้อความ (BC-IN-02–03) · `ERR-OUTPUT` ตรวจ RuntimeError จาก Result โดยตรง (BC-OUT-01, BC-ERR-01) ทุกกรณียังรอผลระดับ Engine |
| Executed and Failed · Final | 0 | ผล RED ของแต่ละรอบอยู่ในตารางด้านบน |
| Not Yet Applicable — awaiting component | 71 | Intent 39 (`DEV-002`–`DEV-028`, `INT-01`–`INT-05`, `INT-14`–`INT-19`, `OPEN-MIXED-REQUEST`) รอ Matching/Guards/Response · Resolver 18 (`RES-01`–`RES-13`, `ERR-MATCHING`, `ERR-GUARD`, `ERR-SELECTION`, `ERR-RESPONSE`, `ERR-CONFIG`) รอ Resolver และ Engine Integration · Response Review 14 (`REVIEW-*`, `REJECT-*`) รอตรวจการเลือกและความหมายของคำตอบจาก Engine |
| Pending Decision | 2 | `OPEN-LENGTH-LIMIT`, `OPEN-REGEX-BUDGET` |

- `python3 -B -m scripts.run_tests` ก่อนงาน 54/54 หลังงาน 68/68 (Specification Tests 24/24, ใหม่ 14 methods, Failure 0, Error 0, Skip 0, Exit `0`) Baseline ก่อนและหลัง `python3 -B -m scripts.evaluate_baseline` Exit `0`, Always-UNKNOWN 4/32 (12.5%), stdout ตรงรายงานเดิมทุกไบต์ SHA-256 ของ Regression Spec ตรง H-029, Development และ Baseline Report ตรง H-021, R1 Report ตรงก่อนเริ่มงาน (`372f52e8753342e3fdb6a9d880ac4a8f1d184aa84cab5e40d0af02cc68ba39cd`) และ `python3 -B -m scripts.experiments.text_processing --behavior-only` Exit `0` โดย EXP-001–003 และ hash ของ script/fixture ตรงรายงาน ตรวจ Python Syntax ตาม CI ผ่าน 20 ไฟล์
- ทดลองด้วย `python3 -B -` และ `subprocess.run(timeout=2)` ขนาด 128, 512, 2,048, 8,192 และ 32,768 raw code points แยก child จับเวลาด้วย `perf_counter` และวัด peak ด้วย `tracemalloc` หลังสร้าง Input ใช้ข้อความไทยซ้ำ, format-only (ZWSP/space/U+180F/U+FE0F), `Cafe\u0301` ซ้ำ และ U+0315 ครึ่งหนึ่งตามด้วย U+0300 ครึ่งหนึ่ง ตรวจ Raw, ประเภท, ส่วนท้ายหรือผลจัดลำดับตรงที่คาด Child ผ่าน 40/40, Exit `0` ที่ 32,768 ตัว วัดได้ 2.041–4.187 ms และ peak 535–196,706 bytes ตามรูปข้อความ เป็นผลตัวอย่างราย child ไม่ครอบคลุมทุก Unicode input และไม่ใช่ process RAM Validation และการจำแนกรูปข้อความสแกนตามความยาว ใช้หน่วยความจำเสริมนอกเหนือจากข้อความคงที่ ส่วนการตัดขอบและ NFC อาจจัดสรรข้อความใหม่ เพดาน Input และ Regex Budget สำหรับ Production ยัง Pending
- ตรวจเอกสารแบบ Static ด้วย `python3 -B -` Exit `0` ผ่าน UTF-8, Markdown fences และ Relative Links 86 จุดใน 9 ไฟล์ รันตัวอย่าง Python จาก README ผ่าน และ SHA-256 ของช่วง D-001–D-040 กับ H-001–H-029 ตรงก่อนแก้ สคริปต์ชั่วคราวสำหรับแสดง Case IDs และสรุปตัวเลข Baseline เคยได้ `KeyError` จากชื่อฟิลด์ที่ใช้ในสคริปต์ ตรวจซ้ำด้วยชื่อใน Schema แล้วผ่านโดยใช้ไฟล์เดิม
- เพิ่ม `thai_ai/{validation,normalization,result}.py`, `tests/runtime_fixtures.py`, `tests/test_{validation,normalization,result}.py` อัปเดต README, PyBot Reference และ DESIGN.md งานถัดไปให้เจ้าของโครงการตรวจ TASK-006 แล้วพิจารณา Rule Matching และ Context Guards แบบ Test-first เพื่อสร้าง Candidate ที่ตรวจย้อนกลับได้ก่อนเริ่ม Resolver

### H-032 — `feat/v0.1-runtime-foundation` / TASK-006-R1

- Local Quality Gate `READY_FOR_COMMIT` · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐานจากเจ้าของโครงการ
- **MEDIUM · แก้แล้ว** เทสต์เดิมใช้ substring ตรวจเหตุผล จึงยอมรับข้อความที่ระบุเหตุผลหลักผิดแต่มีคำที่ถูกต้องอยู่ภายใน อีกจุดคือกรณีตรวจ Validation ก่อนประมวลผลไม่มี prefix ที่ NFC ทำให้ตำแหน่งเปลี่ยน เพิ่ม assertion ให้เหตุผลตรงที่ต้นข้อความใน `tests/test_validation.py` และตรวจ offset 6 ของ surrogate หลัง `Cafe\u0301` ซึ่งมี Bidi_Control ตามหลังใน `tests/test_normalization.py`
- ทดสอบจำลองด้วย `python3 -B -` และ `unittest.mock.patch` บน 14 methods ชุดเดิมผ่านทั้งตัวจำลอง NFC ก่อน Validation และตัวจำลองที่รายงานเหตุผล Bidi ผิด หลังแก้เทสต์ ทั้งสองได้ RED ตามลำดับ 1 failure และ 13 subtest failures (Exit `1`, Error 0, Skip 0) ตัวจำลองรับ str subclass และข้าม Result Validation ถูกจับได้ตั้งแต่ชุดเดิม `python3 -B -m unittest -v tests.test_validation tests.test_normalization tests.test_result` ได้ GREEN 14/14 (Exit `0`) กับ Runtime จริง โค้ด Runtime ตรง Contract ในขอบเขตที่ตรวจ จึงแก้เฉพาะสองไฟล์ทดสอบและ DESIGN.md
- Probes ผ่านด้วย `python3 -B -` ใน child `-B -S` ที่ deadline 2 วินาที (Exit `0`) ตรวจ Cc ครบ 65 ตัว (รับ 3), Bidi_Control 12 ตัว, surrogate 2,048 ตัว, ลำดับข้อผิดพลาด 6 คู่ และ RTL ปกติ ตรวจ UCD 16.0.0 สำหรับ Cf ที่อนุญาต 158 ตัวกับ Variation_Selector 260 ตัว และข้อความ 32,768 code points ทั้งกรณีคงข้อความครบและกรณีปฏิเสธอักขระผิดตัวสุดท้าย Result ผ่าน 9 โครงสร้างและ JSON round-trips ปฏิเสธ 8 โครงสร้างผิดและการแก้หรือลบฟิลด์ปกติ 6 ครั้ง
- ตรวจ Type Hints, Public Interfaces และทิศทาง dependency แล้ว Runtime ใช้ Standard Library และ Validation ภายในแพ็กเกจ มีค่าคงที่แบบ immutable และไม่พบ I/O หรือการทำงานภายนอกระหว่าง import ชุด Behavioral Tests อ่าน Expected Outcomes โดยตรงจาก JSON ผ่านตัวอ่าน strict และสร้าง typed fixtures ตามชนิดจริง ไม่เรียก Regression Validator เป็น oracle
- ยืนยัน Case IDs จาก subtests ที่ผ่าน **56 ครบ** (Validation 36 ตรวจ type/reason/offset ตามที่ระบุ, Normalization 17 ตรวจ matching/raw/idempotence, Wire 3 ตรวจทุกฟิลด์และ round-trip), **19 บางส่วน** (Input path หรือ Matching Text 18 และ `ERR-OUTPUT` 1), **71 รอ Component** (Intent 39, Resolver/Engine 18, Response Review 14) และ **2 Pending** ตรงตาราง H-031
- `python3 -B -m scripts.run_tests` ก่อนและหลังผ่าน 68/68 (Exit `0`, Failure 0, Error 0, Skip 0) ตรวจ Syntax ตาม CI ผ่าน 20 ไฟล์และ Relative Links 86 จุด `python3 -B -m scripts.evaluate_baseline` Exit `0`, Always-UNKNOWN 4/32 (12.5%) และ stdout ตรงรายงานทุกไบต์ SHA-256 ของ Regression Spec, Development Dataset, Baseline Report และ R1 Report ตรง H-029/H-031 ผล EXP-001–003 และ hash ของ script/fixture ตรงรายงานเมื่อรัน `--behavior-only` (Exit `0`)
- Result ตรวจโครงสร้างและรูปแบบรหัสได้ การยืนยันผู้ชนะ เส้นทาง UNKNOWN และความหมายของคำตอบยังต้องตรวจร่วมกับ Engine ส่วน `OPEN-LENGTH-LIMIT` และ `OPEN-REGEX-BUDGET` ยัง Pending งานถัดไปให้เจ้าของโครงการตรวจและดำเนินการ Commit/Push เพื่อเก็บหลักฐาน Remote CI แล้วจึงพิจารณา Rule Matching และ Context Guards เพื่อรองรับ Candidate ที่ตรวจย้อนกลับได้

### H-033 — `feat/v0.1-runtime-foundation` / ปิด TASK-006 และ TASK-006-R1

- เจ้าของโครงการยืนยันว่า TASK-006 และ TASK-006-R1 ผ่าน Local Review และ Merge เข้า `main` แล้ว ผล Local อยู่ใน H-031 และ H-032 ยังไม่มีเลข PR, Merge SHA หรือหลักฐาน Remote CI เพิ่มเติม

### H-034 — `feat/v0.1-rule-matching-guards` / TASK-007

- สถานะ `READY_FOR_COMMIT` · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอเจ้าของโครงการยืนยัน
- `thai_ai.matching.Rule` เป็น frozen dataclass รองรับวลีคงที่ ให้ Priority เป็น int และ Specificity 0–2 กฎเริ่มต้นใช้ Priority 0 และแยกคำถามที่อ้างบอตหรือระบบชัดที่ Specificity 2 ใช้ตัวตรวจ Taxonomy และรูปแบบ Rule ID เดียวกับ Result ห้ามลงทะเบียน EMPTY_INPUT และตรวจ Rule ID ซ้ำก่อนตรวจ Input
- Matching ใช้ Exact สำหรับวลีที่เป็นทั้งประโยคหรือทั้งช่วง และ Regex แบบ `fullmatch` กับรูปประโยคคงที่ที่ระบุขอบเขตคำอ้าง คำปฏิเสธ ผู้รับคนอื่น และคำขอเฉพาะด้าน หากเป็นข้อความสองช่วงที่คั่นด้วย ASCII space จะพิจารณาเมื่อทั้งคู่มีหลักฐานตามกฎหรือรูปบริบท Guard ตัดเฉพาะหลักฐานที่ถูกปฏิเสธ อ้าง หรือส่งถึงเป้าหมายอื่น รวมคำขอเฉพาะที่ตัด HELP ตาม S11 กรณี S12 รองรับ Rule UNKNOWN ที่ลงทะเบียนแบบระบุคำขอเต็ม ตัวเลือกนี้อยู่ใน configuration ทดสอบ กฎเริ่มต้นใช้ configuration แบบไม่มี explicit UNKNOWN ตาม R6
- `thai_ai.candidates.collect_candidates(text, *, rules=...)` คืน `CandidateCollection` ที่ถือ Raw/Matching Text และประเภท Input ในหน่วยความจำ ข้าม Matcher สำหรับ empty/format-only แต่ละ `Candidate` มี Rule ID, Intent, Priority, Specificity และช่วง code points แบบครึ่งเปิดใน Matching Text รวมช่วงที่ผ่านของกฎเดียวกัน เก็บลำดับ Rule ID เพื่อผลซ้ำ Candidate ในข้อความหลายเจตนายังอยู่ครบ ลำดับนี้ไม่มีความหมายด้านความสำคัญ วิธีแยกขั้นอาศัยแนวคิดจาก PyBot Reference
- **Test-first** `python3 -B -m unittest -v tests.test_candidate_collection` หลังสร้าง interface ขั้นต่ำได้ RED 8 methods รวม 68 failures และ 2 errors (Exit `1`) จากพฤติกรรมที่ยังไม่มี เช่น ผลว่างแทน Candidate และการตรวจ Input ก่อน duplicate configuration หลัง Implement ผ่าน 8/8 (Exit `0`) เพิ่มกรณี S12 พบว่า Matcher ตัด exact UNKNOWN ไปพร้อมหลักฐาน HELP ได้ RED 1 failure (Exit `1`) หลังแก้ให้ exact UNKNOWN ใช้หลักฐานจากคำขอทั้งช่วงได้ GREEN 9/9 (Exit `0`)

| สถานะสำหรับ TASK-007 | จำนวน | Case IDs และขอบเขต |
| --- | ---: | --- |
| Fully Verified | 1 | `ERR-CONFIG` ตรวจ duplicate ID และ Error precedence |
| Partially Verified · Matching และ Guards | 57 | `DEV-001`–`DEV-032`, `INT-01`–`INT-19`, `INT-CR-ONLY`, `INT-ZWSP-ONLY`, `OPEN-BOM-PREFIX`, `OPEN-ZWSP-IN-WORD`, `OPEN-COMBINING-ONLY`, `OPEN-MIXED-REQUEST` ตรวจ Candidate ที่มีหรือไม่มี รักษาหลักฐานหลายเจตนา กรองบริบทและข้าม Matcher ใน early paths ตรวจ Candidate หลังข้อความลาและเทียบ Candidate เมื่อมี padding ผลและ response ระดับ Engine ยังรอ |
| Partially Verified · Collection และ faults | 15 | `RES-01`–`RES-13` ตรวจ metadata และทุก Candidate ที่ผ่าน boolean guards ที่ fixture ให้ รวม permutation ที่ระบุ ส่วน intro precedence และ winner ยังรอ Resolver · `ERR-MATCHING`, `ERR-GUARD` ตรวจส่งข้อผิดพลาดตัวเดิมต่อที่จุดรวบรวมผล |
| Awaiting · ยังไม่รันเป็น Behavioral Cases | 16 | `ERR-SELECTION`, `ERR-RESPONSE` และ 14 กรณี `REVIEW-*` / `REJECT-*` |
| Pending Decision | 2 | `OPEN-LENGTH-LIMIT`, `OPEN-REGEX-BUDGET` |

- ตรวจ Case IDs ที่ผ่านจาก subtests ได้ 73 รายการตรง mapping ผลสะสมจาก 146 Mandatory Cases เป็น **57 ครบ, 73 บางส่วน, 16 รอ** โดยรวม `ERR-OUTPUT` ที่ตรวจบางส่วนใน TASK-006 Expected Outcomes มาจากชุดเดิมและ R2/R6 ส่วน Resolver fixtures ตรวจการรวบรวมผู้ผ่านโดยรักษาค่าจาก fixture
- Regex ทั้งหมดเป็นรูปคงที่ ไม่มี nested quantifiers ทดสอบด้วย `python3 -B -` และ `subprocess.run(timeout=2)` ใช้ข้อความทักซ้ำแล้วลงท้ายผิด ข้อความอ้างที่ไม่มีตัวปิด คำขอสูตรที่มี LF กลางข้อความ และคำทักนำที่ส่วนท้ายไม่ตรง ที่ขนาด 128, 512, 2,048, 8,192 และ 32,768 raw code points แยกการวัดเวลาออกจาก peak traced memory ผ่าน 40/40 child processes (Exit `0`) ที่ขนาดสูงสุดใช้ 2.005–2.436 ms และ 1,534–67,512 bytes ตามรูปข้อความ ขอบเขตนี้เป็นการทดลอง เพดานใช้งานจริงและ Regex Budget ยัง Pending
- `python3 -B -m scripts.run_tests` ก่อนงาน 68/68 หลังงาน 77/77 (Exit `0`, Failure 0, Error 0, Skip 0) ตรวจ Syntax ตาม CI ผ่าน 25 ไฟล์ และ Relative Links 86 จุด (Exit `0`) `python3 -B -m scripts.evaluate_baseline` Exit `0` ผล Always-UNKNOWN 4/32 (12.5%) ตรงรายงานทุกไบต์ SHA-256 ของ Regression Spec, Development Dataset, Baseline Report และ R1 Report ตรง H-029/H-031 ผลนี้ยังไม่มีการวัดความแม่นยำของ Runtime
- เพิ่ม `thai_ai/{matching,guards,candidates,_rule_metadata}.py` และ `tests/test_candidate_collection.py` แก้ `thai_ai/result.py` ให้ใช้ตัวตรวจ metadata เดียวกัน และอัปเดต README กับ DESIGN.md งานถัดไปที่เสนอคือ Candidate Resolver หลังเจ้าของโครงการทบทวน Branch เพื่อทดสอบ precedence และ ambiguity ด้วย Candidate ที่ตรวจย้อนกลับได้ การเทียบ span กลับ Raw และการรองรับรูปประโยคอื่นต้องมีข้อกำหนดหรือกรณีทดสอบเพิ่มเติม

### H-035 — `feat/v0.1-rule-matching-guards` / ปิด TASK-007

- ผล Local ก่อน Commit อยู่ใน H-034 ผล GitHub Actions ผ่านและ Pull Request Merge สำเร็จตามคำยืนยันของเจ้าของโครงการ แยกเก็บสองสถานะนี้จาก Local Verification รายละเอียด PR Number, Commit SHA และ Workflow Run ID ยังไม่มีหลักฐาน

### H-036 — `design/v0.1-candidate-resolver` / TASK-008

- วันที่ 2026-11-28 · `ANALYSIS_COMPLETE_PENDING_OWNER_REVIEW` · Remote CI และ Merge ของ TASK-008 ยังรอหลักฐานจากเจ้าของโครงการ
- Implemented มี Validation, Normalization, Result และ Candidate Collection ข้อเสนอ Resolver แยก same-intent ranking จาก cross-intent precedence ตาม R6 และคืน Decision State ให้ Response Selection การส่งหลักฐานบทบาท ผู้ชนะ และ reason codes รออนุมัติ พิกัดหลักฐานอยู่ใน Matching Text
- Traceability ครบ 148 Case IDs มี 146 Mandatory และ 2 Pending สถานะสะสมจาก Runtime ที่มีอยู่คือ 57 ครบระดับ Component, 73 บางส่วน, 16 รอ Component/Review ชุด Resolver fixtures 13 กรณียังตรวจเฉพาะ Collection และรอการตัดสินจริง
- Local Verification บน Python 3.14.8 / Darwin arm64 ทั้งหมด Exit `0` โดย `python3 -B -m scripts.run_tests` ก่อนและหลังผ่าน 77/77 (Failure 0, Error 0, Skip 0) และ `python3 -B -` นับ Case IDs จาก subtests ของ Component 23 methods ได้ 57 ครบและ 73 บางส่วนตรง Matrix ตรวจ Syntax 25 ไฟล์ UTF-8 และ Markdown fences 10 ไฟล์ Relative Links/Anchors 109 จุด และเทียบ Matrix ครบ 148 แถวกับ Regression JSON ประวัติ D-001–D-042 และ H-001–H-034 ตรงต้นฉบับ
- `python3 -B -m scripts.evaluate_baseline` Exit `0` ได้ Always-UNKNOWN 4/32 (12.5%) และ stdout ตรงรายงานเดิมทุกไบต์ SHA-256 ของ Development Dataset, Regression JSON, Baseline Report และ R1 Report ตรง H-021/H-029/H-031 ผล Local ยังไม่มีการตัดสินจาก Resolver หรือการประเมิน AI Engine
- ไฟล์ที่เปลี่ยนคือ [Candidate Resolver Analysis](docs/v0.1-candidate-resolver-analysis.md), DESIGN.md และ Documentation Index กับ Repository Structure ใน README.md งานถัดไปให้เจ้าของโครงการทบทวนสัญญา evidence/decision และอนุมัติขอบเขต Implementation เพื่อกำหนด RED จาก fixture เดิมก่อนเริ่ม Runtime

### H-037 — `design/v0.1-candidate-resolver` / TASK-008-R1

- วันที่ 2026-11-28 · `DESIGN_REVISION_COMPLETE_PENDING_OWNER_REVIEW` · Remote CI และ Merge ของ Design Branch ยังรอหลักฐาน
- เจ้าของโครงการทบทวน TASK-008 และอนุมัติ D1–D4 ตาม D-045/D-046 ปรับสเปกเดิมให้ระบุ Role Evidence, Decision State และ Reason Code, การตรวจ Registry/Candidate และ Input Routing ก่อน Resolver
- Candidate Collection ปัจจุบันใช้ tuple ของ Rule และรวมหลาย span ต่อกฎ การสร้าง Registry snapshot, การส่งหลักฐานบทบาท และการประกอบ Engine ยังเป็น Dependency Matrix คง 148 Case IDs และแยกจุดตรวจ Resolver 13, Collection 63, Engine 99, Response 85, Foundation 57 และ Pending 2 จำนวนจุดตรวจซ้อนกันได้
- Local Verification บน Python 3.14.8 / Darwin arm64 · `python3 -B -m scripts.run_tests` Exit `0` ผ่าน 77/77, Failure 0, Error 0, Skip 0 · `python3 -B -m scripts.evaluate_baseline` Exit `0` ได้ Always-UNKNOWN 4/32 (12.5%) และ stdout ตรงรายงานเดิมทุกไบต์
- ตรวจด้วย `python3 -B -` Exit `0` ยืนยัน Syntax 25 ไฟล์, Markdown UTF-8 และ fences 10 ไฟล์, Relative Links/Anchors 108 จุด, Matrix ตรง JSON 148/148 และ SHA-256 ของไฟล์สำคัญตรงกับค่าที่บันทึกไว้ ประวัติ D-001–D-044 และ H-001–H-036 ตรงต้นฉบับ ตรวจ Mermaid แบบ Static ผ่าน 2 แผนภาพ รอบแรก Exit `1` เพราะสคริปต์คาดจำนวนเส้นของ Decision Flowchart ต่ำไปหนึ่งเส้น หลังแก้ตัวนับและตรวจเส้นทางซ้ำได้ Exit `0` ผลตรวจนี้ยังไม่มีผลจาก Resolver Runtime หรือการ render บน GitHub
- แก้ [Candidate Resolver Design Specification](docs/v0.1-candidate-resolver-analysis.md) และ DESIGN.md งานถัดไปคือเจ้าของโครงการทบทวนรายละเอียดสเปกกับขอบเขต Implementation เพื่อเริ่ม Test-first จาก 13 Resolver fixtures คู่ precedence รูปใหม่, Raw Span Mapping และ Production Limits ยังรอข้อกำหนดหรือหลักฐาน

### H-038 — `feat/v0.1-candidate-resolver` / TASK-009

- วันที่ 2026-11-28 · Local Quality Gate `READY_FOR_COMMIT` · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐานจากเจ้าของโครงการ สเปก D1–D4 อยู่ใน Working Tree ตาม D-045/D-046 คำสั่ง TASK-009 อนุมัติให้เริ่ม Implementation ส่วนสถานะ Remote ของ Design Branch ยังไม่มีข้อมูลเพิ่ม
- `RuleRegistry` มี tuple ของ Rule และ index แบบอ่านอย่างเดียว ตรวจ Configuration ก่อน Raw Input และใช้ snapshot เดียวกันสำหรับ Matching กับ Resolver ตรวจ Candidate ทุกตัวก่อนจัดอันดับ Rule ID ที่ไม่พบหรือ metadata ที่มีรูปถูกต้องแต่ไม่ตรง Registry ส่ง `RuntimeError` พร้อมรหัส Configuration ส่วน Candidate/Span ผิดรูปและ Candidate record ซ้ำมีรหัสของตนเอง Collector รวมหลาย Span ไว้ในหนึ่ง Candidate ต่อกฎ
- `decide()` normalize ครั้งเดียวแล้วคืน EMPTY หรือ FORMAT_ONLY ก่อนเรียก Matcher/Resolver สำหรับ content ใช้หลักฐาน C08 จากคู่ช่วงตรงที่ผ่าน Guard และ R6 จากคู่ข้อความที่อนุมัติ เลือกใน Intent เดียวตาม Priority → Specificity → ASCII rule_id กรณีที่ไม่มีหลักฐานพอข้าม Intent คืน AMBIGUOUS frozen Decision Record เก็บหลักฐาน พิกัด Matching Text กฎผู้ชนะและเหตุผล รวม explicit UNKNOWN ผู้เรียกยังใช้ `collect_candidates()` และ `Result` ตาม interface เดิม
- **Test-first** `python3 -B -m unittest tests.test_resolver` ครั้งแรก Exit `1` เพราะยังไม่มี module เมื่อเพิ่มเฉพาะ API และ stub ให้เทสต์เรียก Runtime ได้จริง แยกรันชื่อ class ต่อท้าย module พบ Resolution 4 methods (16 errors), Integrity 6 (24 failures, 1 error) และ Routing Integration 6 (1 failure, 76 errors) ทุกคำสั่ง Exit `1` สาเหตุหลักคือการจัดอันดับและ Routing ยังโยน `NotImplementedError` ส่วน Registry stub ยังไม่ปฏิเสธ Configuration ผิด หลัง Implement ได้ GREEN 4/4, 6/6, 6/6 (Exit `0`) เพิ่ม integration checks สองรายการสำหรับ snapshot เดียวกันและ Guard ที่ตัด Role Evidence
- **Regression** `python3 -B -m scripts.run_tests` ก่อนงานผ่าน 77/77 หลังงาน 95/95 โดย Failure 0, Error 0, Skip 0 และ Exit `0` เทสต์ใหม่ 18 methods แบ่งเป็น Component 10 และ Integration 8 ตรวจ ID จาก subtests ที่ผ่านด้วย `python3 -B -` (Exit `0`) ได้ `RES-01`–`RES-13` ครบตาม outcome ระดับ Resolver และ 57 Text Case IDs ครบระดับ Decision ได้แก่ `DEV-001`–`DEV-032`, `INT-01`–`INT-19`, `INT-CR-ONLY`, `INT-ZWSP-ONLY`, `OPEN-BOM-PREFIX`, `OPEN-ZWSP-IN-WORD`, `OPEN-COMBINING-ONLY`, `OPEN-MIXED-REQUEST` และ `ERR-CONFIG` อีกหนึ่ง ID ที่ตรวจ Configuration precedence รวม 71 ID ไม่ซ้ำ
- สถานะทั้ง Specification ยังเป็น 57 ครบที่ขอบเขต Component, 73 บางส่วน, 16 รอ และ 2 Pending ใน 73 บางส่วนมี 70 กรณีที่ตรวจถึง Decision แล้ว รวม 13 Resolver fixtures และ 57 Text Cases ส่วนผล Response Template, การส่งต่อข้อผิดพลาดผ่าน Engine, Manual Review และ Mapping กลับ Raw Text ยังรอส่วนงานที่เกี่ยวข้อง
- `python3 -B -m unittest -v tests.test_candidate_collection tests.test_regression_spec` ผ่าน 33/33 (Exit `0`) `python3 -B -m scripts.evaluate_baseline` Exit `0` ได้ Always-UNKNOWN 4/32 (12.5%) stdout ตรงรายงานทุกไบต์ SHA-256 ของ Development Dataset, Regression JSON, Baseline Report และรายงาน R1 ตรง H-021/H-029/H-031 ผล Baseline เป็นของตัวจำแนกอ้างอิง
- ตรวจด้วย `python3 -B -` Exit `0` ผ่าน Python Syntax ตาม CI 29 ไฟล์ ตัวอย่าง README 3 รายการ UTF-8 และ Markdown fences 10 ไฟล์ และ Relative Links/Anchors 108 จุด ตรวจ Matrix เทียบ JSON 148/148 แถวและยืนยันประวัติเดิม D-001–D-046 และ H-001–H-037 ตรงต้นฉบับ
- เพิ่ม `thai_ai/{_evidence,registry,resolver}.py` กับ `tests/test_resolver.py` แก้ `thai_ai/{_rule_metadata,matching,candidates}.py`, README.md และ DESIGN.md งานถัดไปให้เจ้าของโครงการตรวจ TASK-009 และพิจารณา Response Selection เพื่อพิสูจน์ Template, Rule ID และ fault propagation ที่จุดคืน public Result

### H-039 — `feat/v0.1-response-selection` / TASK-010

- วันที่ 2026-11-28 · Local Quality Gate `READY_FOR_COMMIT` · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐานจากเจ้าของโครงการ คำสั่ง TASK-010 อ้างถึง TASK-009 ที่ Merge เข้า `main` แต่หลักฐานที่มีใน Repository ยังสิ้นสุดที่สถานะ H-038 และยังไม่มี PR, SHA หรือ Remote CI เพิ่มเติม การตรวจครั้งนี้ใช้ Resolver ที่อยู่ใน Working Tree
- เพิ่ม `thai_ai/response.py` และ `tests/test_response.py` อัปเดต README และ DESIGN.md `select_response()` ใช้การตรวจ invariant ของ Decision Record เดิมและทวน Candidate เทียบ Rule Registry เลือก Template R6 แบบอ่านอย่างเดียวครบ 11 เส้นทาง และสร้าง public `Result` เดิม หาก Template หายหรือ Configuration ผิดให้ส่ง Exception กฎกำหนดเองใช้ Registry จากชุดกฎเดียวกับที่สร้าง Decision
- **Test-first** `python3 -B -m unittest tests.test_response` บน API stub คืน Exit `1` (12 methods, 8 failures, 107 errors) เพราะ Template Registry และการเลือกคำตอบยังคืน `NotImplementedError` หลัง Implement เป็น GREEN 12/12 (Exit `0`) ชุดรวม `python3 -B -m scripts.run_tests` ก่อนงาน 95/95 หลังงาน 107/107 ทั้งสองรอบ Exit `0`, Failure 0, Error 0, Skip 0
- **ชุดเฉพาะส่วน** `python3 -B -m unittest` แยก Template Tests 4/4, Response Integrity ร่วมกับ Result Contract 10/10, Resolver Integration ร่วมกับ Resolver เดิม 21/21 และ Regression Specification 24/24 ทุกคำสั่ง Exit `0`
- **Regression IDs** ตัวสังเกต `python3 -B -` Exit `0` นับเทสต์ใหม่ 12 methods และ top-level unittest assertions 330 ครั้ง ตรวจ 89 Case IDs ไม่ซ้ำ ได้แก่ 57 text fixtures และ `RES-01`–`RES-13` ที่ประกอบถึง public Result, `WIRE-EMPTY`, `WIRE-UNKNOWN-NO-MATCH`, `WIRE-UNKNOWN-EXPLICIT`, 14 `REVIEW-*` / `REJECT-*` และ `ERR-RESPONSE` / `ERR-OUTPUT` ที่ขอบเขต Response Selection ตรวจ Rubric จากความหมายของข้อความจริงและกรณีปฏิเสธประกอบกับการเทียบข้อความที่อนุมัติ
- **Verification** ตรวจ Syntax ตาม CI 31 ไฟล์และรัน `python3 -B -m scripts.evaluate_baseline` Exit `0` ได้ Always-UNKNOWN 4/32 (12.5%) ตรงรายงานทุกไบต์ SHA-256 ของ Development Dataset, Regression JSON, Baseline Report และรายงาน R1 ตรงกับ H-038
- ตรวจเอกสารด้วย `python3 -B -` ได้ Exit `0` ครอบคลุม UTF-8 และ Markdown fences 10 ไฟล์, Relative Links/Anchors 108 จุด, ตัวอย่าง Python ใน README 4 รายการ, Matrix 148/148 แถว และประวัติเดิม D-001–D-047 กับ H-001–H-038 รอบแรกได้ Exit `1` เพราะคำสั่งตรวจ README มี string literal ไม่สมบูรณ์ แก้คำสั่งและรันตรวจใหม่แล้วผ่าน
- งานถัดไปให้เจ้าของโครงการตรวจ TASK-010 และพิจารณา Engine Integration เพื่อทดสอบการส่งต่อ stage faults และผล public Result ผ่านจุดเข้าเดียว `ERR-SELECTION` และการทดสอบ faults ผ่าน Engine ยังรอ ส่วน `OPEN-LENGTH-LIMIT` กับ `OPEN-REGEX-BUDGET` ยัง Pending

### H-040 — `feat/v0.1-engine-integration` / TASK-011

- วันที่ 2026-11-28 · Local Quality Gate `READY_FOR_COMMIT` · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐานจากเจ้าของโครงการ
- บันทึก Integration Contract ใน §5.4 ก่อนเขียน Runtime `process_text()` สร้าง registry ก่อน validation แล้วแชร์เส้นทางเดิมกับ `decide()` จนได้ Decision Record ส่ง registry instance เดิมเข้า `select_response()` ซึ่งสร้าง `Result` ทดสอบยืนยันการ normalize ครั้งเดียว พิกัด Matching Text, early routing bypass, ผลซ้ำและลำดับกฎ รวม explicit UNKNOWN ใน configuration ที่ระบุ
- **Test-first** `python3 -B -m unittest tests.test_engine` บน API stub ได้ Exit `1` (12 methods, 13 failures, 109 errors) เพราะ Pipeline ยังโยน `NotImplementedError` หลังเชื่อม Component ได้ GREEN 12/12 (Exit `0`) `python3 -B -m scripts.run_tests` ก่อนงาน 107/107 หลังงาน 119/119 ทั้งสอง Exit `0`, Failure 0, Error 0, Skip 0 ชุด Engine รวม Regression Specification ผ่าน 36/36 (Exit `0`)
- **Regression** จับ Case IDs จาก subtests ด้วย `python3 -B -` (Exit `0`) พบ Engine API 102 IDs ได้แก่ 93 end-to-end (57 text และ 36 Input errors), 3 JSON wire, 1 Configuration จริง และ 5 injected faults ส่วน 44 IDs ตรวจที่ระดับ Component และ 2 คง Pending รวม 148 แถว ครบ Requirements 15 และ Scenarios 26 Exception เดิมและ cause ผ่าน Engine ตาม fault fixtures [Coverage Matrix](reports/engine-integration-v0.1.md#case-matrix)
- **Performance** บน Python 3.14.8 / Darwin arm64 การทดลองแยก child ผ่าน 14/14 (Exit `0`) ที่ deadline 2 วินาที Engine median 30.12 µs สำหรับข้อความสั้น, 2.07 ms สำหรับข้อความยาว 32,768 code points และ 2.24 ms สำหรับ Regex near-match ขนาดเดียวกัน Peak traced Python allocations ของรูปที่ทดสอบ 2,952–5,566 bytes ตัวเลขขึ้นกับ input และสภาพแวดล้อม Production Input Limit กับ Regex Budget ยัง Pending [รายละเอียดการทดลอง](reports/engine-integration-v0.1.md#performance--ปริมาณงานทดลอง)
- **Verification** ผ่าน Syntax ตาม CI 33 ไฟล์ (Exit `0`) `python3 -B -m scripts.evaluate_baseline` Exit `0` ให้ Always-UNKNOWN 4/32 (12.5%) ตรงรายงานทุกไบต์ SHA-256 ของ Development Dataset, Regression JSON และ Baseline Report ตรง H-039 ตรวจเอกสาร UTF-8 11 ไฟล์ ลิงก์และ Anchor 112 จุด ตัวอย่าง Python ใน README 4 รายการ เมทริกซ์ 148 แถว และประวัติเดิม D-001–D-048/H-001–H-039 ด้วย `python3 -B -` Exit `0`
- เพิ่ม `thai_ai/engine.py`, `tests/test_engine.py` และ `reports/engine-integration-v0.1.md` แก้ `thai_ai/resolver.py`, README และ DESIGN.md งานถัดไปให้เจ้าของโครงการ Review ก่อนพิจารณา Development Evaluation เพื่อวัดผลบนชุดพัฒนาด้วย Evaluator เดิม

### H-041 — `eval/v0.1-development-evaluation` / TASK-012

- วันที่ 2026-11-29 · `ANALYSIS_PENDING_OWNER_REVIEW` · Local Verification ผ่านตามรายการด้านล่าง · Remote CI และ Merge รอหลักฐานจากเจ้าของโครงการ
- เพิ่ม [Development Evaluation Plan](docs/v0.1-development-evaluation-plan.md) และอัปเดต Roadmap กับสถานะงานใน DESIGN.md กำหนดการตรวจ Intent, Response และ Runtime ผ่าน Public API แยก Template ที่อนุมัติออกจากการทบทวนความหมายโดยคน และเสนอรูปแบบรายงานราย Sample ID
- บน CPython 3.14.8 / Darwin arm64 / Unicode 16.0.0 รัน `python3 -B -m scripts.run_tests` ได้ `Ran 119 tests` และ `OK` (Exit `0`, Pass 119, Failure 0, Error 0, Skip 0)
- ตรวจด้วย `python3 -B -` (Exit `0`) เชื่อม Development/Regression ได้ 32/32 รายการ โดย Raw Input และ Intent ตรงกัน ส่วน path/Template/`rule_id` สอดคล้องกับ Regression พบ 11 Template records และ Case ID ในรายงาน TASK-011 ตรง Regression JSON 148/148 ตรวจ Baseline โดยเรียก `python3 -B -m scripts.evaluate_baseline` สองรอบ (Exit `0` ทั้งคู่) ได้ 4/32 หรือ 12.5% และ stdout ตรงรายงานเดิมทุกไบต์
- ตรวจด้วย `python3 -B -` (Exit `0`) ครบ 9 หัวข้อของแผน, UTF-8 และ Markdown fences 12 ไฟล์, Relative Links/Anchors 151 จุด (ในแผน 37 จุด) และ SHA-256 ก่อน/หลังตรงกันสำหรับไฟล์เดิม 52 ไฟล์นอกเหนือจาก DESIGN.md รวม Runtime, Dataset ทั้งสองชุด, Regression Specification และ Baseline Report ประวัติเดิมใน DESIGN.md ตรวจย้อนกลับได้ตรงกับไบต์ก่อนแก้
- ผลชุดทดสอบเดิมและ Baseline replay ใช้ยืนยันหลักฐานสำหรับแผน รอบนี้ยังไม่มีคะแนน Development Evaluation ของ Engine หรือผลทบทวนความหมาย ข้อมูล 32 ตัวอย่างวัดบทสนทนาและมีความทับซ้อนกับตัวอย่างที่ใช้กำหนดกฎ
- งานถัดไปให้เจ้าของโครงการทบทวนการให้คะแนนเมื่อผลไม่ครบ วิธีเก็บหลักฐานเส้นทางและกฎผู้ชนะ ขอบเขตการทบทวนโดยคน และรูปแบบรายงาน เพื่อกำหนดเกณฑ์ของรอบ Implementation ก่อนเริ่มงาน

### H-042 — `eval/v0.1-development-evaluation` / TASK-012-R1-B

- `BLOCKED` · รอ Owner Approval สำหรับจุดเรียกและสัญญาข้อมูลเข้า/ออกของ Development Evaluator ที่ Known-answer และ Evidence Gate Tests จะเรียก แผน R3 ระบุ Fixture, Expected Outcomes และโครงสร้างรายงาน ส่วน `scripts.evaluate_baseline.evaluate()` รับผลทำนายเป็น Label เดียว [Evaluation Plan และ Test Design](docs/v0.1-development-evaluation-plan.md#known-answer-test-design)
- ชุดเดิมผ่าน 119/119 และ Syntax ตาม CI ผ่าน 33 ไฟล์ ทั้งสอง Exit `0` โดย Failure, Error และ Skip เป็น 0 รอบนี้จึงมีเฉพาะผลตรวจชุดเดิม ส่วน Tests ใหม่และ RED/GREEN รอสัญญา interface
- เพิ่มเฉพาะบันทึกนี้ใน DESIGN.md งานถัดไปให้เจ้าของโครงการอนุมัติจุดเรียกสำหรับ Metrics และ Evidence Gate พร้อมรูปแบบข้อมูล Fixture ก่อนเขียน Known-answer Tests

### H-043 — `eval/v0.1-development-evaluation` / TASK-012-R1-B Public Interface

- `PUBLIC_INTERFACE_DEFINED_PENDING_OWNER_APPROVAL` · เพิ่มข้อเสนอ Pure Function ใน [Evaluation Plan](docs/v0.1-development-evaluation-plan.md#public-interface-สำหรับ-known-answer-tests) กำหนด Outcome ตาม Sample ID และแยก Core, Runner และ Report Layer ให้ Runner รวม Source Integrity เข้ากับ Official Gate
- ตรวจความครอบคลุมของ Fixtures 6/6 และ Inventory A–E ชุดเดิมผ่าน 119/119 (Exit `0`, Failure 0, Error 0, Skip 0) รออนุมัติ module path, สัญญา Mapping/Outcome และขอบเขต Official Gate ก่อนเขียน Known-answer Tests และเก็บ RED

### H-044 — `eval/v0.1-development-evaluation` / TASK-012-R1-B Known-answer Tests

- `KNOWN_ANSWER_TESTS_COMPLETE_PENDING_REVIEW` · เจ้าของโครงการอนุมัติ Pure Core และ Outcome ตาม Sample ID โดยให้ Runner ตัดสิน Official Gate ขั้นสุดท้าย บันทึกสัญญาข้อมูลเข้าและผล Core ใน [Evaluation Plan](docs/v0.1-development-evaluation-plan.md#public-interface-สำหรับ-known-answer-tests)
- เพิ่ม `tests/test_development_evaluation.py` ครอบคลุม Fixtures ทั้ง 6, Metrics, Evidence Comparison และเหตุผลการระงับคะแนน ชุดใหม่ 21 methods ได้ Fixture checks ผ่าน 2 และ RED 19 เพราะยังไม่มี `scripts.evaluate_development` (Exit `1`, Error 0, Skip 0) ชุดรวมได้ Pass 121, Failure 19 ตาม RED เดียวกัน ส่วนชุดเดิมแยกผ่าน 119/119 (Exit `0`) และ Syntax ผ่าน 34 ไฟล์ (Exit `0`)
- งานถัดไปให้เจ้าของโครงการ Review Tests และ RED ก่อนอนุมัติ Implementation ส่วนการตรวจ Source Integrity ที่ Official Gate และการ render รายงานทั้งสองรูปแบบรอจุดเรียกของ Runner และ Report Layer

### H-045 — `eval/v0.1-development-evaluation` / TASK-012-R2

- `EVALUATOR_IMPLEMENTATION_COMPLETE_PENDING_REVIEW` · ส่ง Pure Core, Runner ที่ตรวจ Runtime source และ SHA-256, และ Report Layer ที่ใช้ record เดียวกัน เพิ่ม Runner/Report Tests โดยคง Known-answer Tests และ Expected Outcomes เดิม [Evaluation Plan](docs/v0.1-development-evaluation-plan.md)
- Test-first ได้ RED 19 failures จาก Core ที่ยังไม่มีและ 8 errors จาก Runner ที่ยังไม่มี (Exit `1`) ข้อทดสอบแหล่ง import ที่ชี้ไปยัง Runtime ไฟล์อื่นใน HEAD พบข้อผิดพลาดเพิ่ม 1 กรณีและผ่านหลังตรวจจับคู่ชื่อโมดูลกับ path ชุดรวมผ่าน 151/151 ได้แก่ชุดเดิม 119, Known-answer 21 และ Runner/Report 11 โดย Failure 0, Error 0, Skip 0 (Exit `0`) และ Syntax ตาม CI ผ่าน 38 ไฟล์ (Exit `0`)
- รัน Development Evaluator ได้ Exit `0` และรายงานสองรูปแบบตรงกันเมื่อ render Markdown จาก JSON รันซ้ำได้ผลทุกไบต์เมื่อ Working Tree Status คงที่ ครอบคลุม 32/32 Sample IDs ผล Intent ตรง 32/32, การตรวจ Contract อัตโนมัติผ่าน 32/32 และ Manual Review รอผู้ทบทวนทั้ง 32 รายการ Baseline เดิมรันซ้ำได้เท่าเดิม [Markdown](reports/v0.1-development-evaluation.md) · [JSON](reports/v0.1-development-evaluation.json)
- งานถัดไปให้เจ้าของโครงการทบทวนผลบน Development Set และประเมินความหมายของคำตอบ การอนุมัติผลแบบอิสระใช้ขั้นตอนและชุดข้อมูลแยกต่างหาก Remote CI และ Merge รอหลักฐาน

### H-046 — `feat/v0.1-conversational-coverage` / TASK-013

- `READY_FOR_OWNER_REVIEW` · เพิ่ม `capabilities.short-question` สำหรับ “ช่วยอะไรได้บ้าง” และ `help.short-request` สำหรับ “ช่วยหน่อยครับ” ทั้งสองใช้ Priority 0 และ Specificity 1 กับ Matcher เดิม การปฏิเสธ คำพูดอ้างถึงและข้อความเกี่ยวกับคนอื่นที่ทดสอบยังได้ UNKNOWN หากพบสองเจตนาร่วมกัน Resolver ใช้ผล ambiguity ตามนโยบายเดิม
- ข้อความ BOT_IDENTITY ที่อนุมัติอยู่ใน [R6 Amendment](datasets/regression/v0.1-task-013-amendment.json) Runtime ใช้ถ้อยคำตรงกับ Amendment เทสต์ทบทวนข้อความ R6 ในฐานะหลักฐานเดิม ส่วน Regression ที่เรียก Runtime ปัจจุบันและ Development Evaluator ใช้ Template ที่มีผลจาก Amendment
- Test-first ได้ 11 methods, 16 failures รวม subtests, Error 0, Skip 0 (Exit `1`) ก่อนแก้ Runtime คำขอสั้นทั้งสองเป็น UNKNOWN และ BOT_IDENTITY คืนข้อความ R6 หลังแก้ชุดใหม่ผ่าน 11/11 ชุด Regression ที่เกี่ยวข้องผ่าน 86/86 ชุดรวมจาก 151/151 เป็น 162/162 ทั้งหมด Exit `0`, Failure 0, Error 0, Skip 0
- เทียบผล `process_text()` กับรายงาน TASK-012 บนชุดพัฒนา พบ 28/32 ตรงทั้งสามฟิลด์ และ 4/32 เปลี่ยนเฉพาะข้อความ BOT_IDENTITY Baseline replay ตรงรายงานเดิมทุกไบต์ (Exit `0`) Runner Tests ใช้ fixture ของ Runtime blobs เพื่อทดสอบขั้นตอนที่ต้องมี HEAD ตรงกับ source ส่วนการตรวจจาก Git จริงยังระงับ Official Evaluation เมื่อ Runtime ที่แก้ยังต่างจาก HEAD
- Quality Gate ผ่าน Syntax ตาม CI 39 ไฟล์, Markdown UTF-8 13 ไฟล์, Relative Links/Anchors 169 จุด และ `git diff --check` (Exit `0`) ค่า SHA-256 ของไฟล์คุ้มครอง 19 ไฟล์ตรงกับก่อนเริ่ม รวม Development Dataset, R6, Baseline และรายงาน TASK-012
- งานถัดไปให้เจ้าของโครงการตรวจคำตอบและ Rules ใหม่ก่อนดำเนินการ Git ผล Remote CI และ Merge รอหลักฐาน

### H-047 — `feat/v0.1-conversational-coverage` / TASK-013-R1

- `READY_FOR_COMMIT` · พบ False Positive 2 กรณีเมื่อ `help.short-request` เป็นวลีนำของประโยคที่ลงท้ายด้วยการปฏิเสธหรือคำขอเฉพาะที่ Guard รองรับ เพิ่ม Regression 1 method ได้ RED 2 subtest failures (Exit `1`) แล้วแก้ Candidate Collection ให้ตัดเฉพาะวลีนำนี้ก่อนส่งเข้า Resolver ได้ GREEN 12/12 (Exit `0`) ตรวจข้อความเชิงลบ 17/17 และผล Candidate/Resolver 9 กรณีในลำดับกฎปกติและย้อนกลับ (Exit `0`)
- เทียบ Development Set พบ Intent และ Rule ID ตรงรายงาน TASK-012 32/32 โดย 28 ผลตรงทั้งสามฟิลด์และ 4 ผลเปลี่ยนเฉพาะข้อความ BOT_IDENTITY ตาม Amendment ทดลองคืนข้อความผิดเหมือนกันทั้งสองรอบ 2 กรณี Evaluator ยังให้ Template check เป็น Fail เทียบกับ Amendment ที่อ่านแยกจาก Runtime รายงาน TASK-012 คงเป็นหลักฐานเดิมและ Manual Review รอผู้ทบทวน 32/32
- Local Suite ผ่าน 163/163 (Exit `0`, Failure 0, Error 0, Skip 0) รันผ่าน Test Runner เดิมโดยใช้ fixture ในหน่วยความจำแทนข้อมูล Git ของ Runner Tests ตรวจ Syntax 39 ไฟล์, UTF-8 ของ Markdown 13 ไฟล์, Relative Links/Anchors 168 จุด และ SHA-256 ของไฟล์คุ้มครอง 8/8 ตรงเดิม (Exit `0`) งานถัดไปให้เจ้าของโครงการตรวจและจัดการ Commit พร้อมติดตาม Manual Review ของ TASK-012

### H-048 — `feat/v0.1-conversational-coverage` / TASK-013-R2

- `READY_FOR_COMMIT` · ใช้ข้อความ BOT_IDENTITY ที่อนุมัติเพื่อสื่อวัตถุประสงค์ของต้นแบบ อัปเดต [R6 Amendment](datasets/regression/v0.1-task-013-amendment.json) และ SHA-256 ที่ Evaluator ใช้ตรวจ การทดสอบเดิมอ่าน Expected Response จาก Amendment
- RED ก่อนแก้ Runtime พบข้อความเดิม 1 failure (Exit `1`) หลังแก้ Local Suite ผ่าน 163/163 (Exit `0`, Failure 0, Error 0, Skip 0) โดยใช้ fixture ในหน่วยความจำแทนข้อมูล Git เทียบ Development Set แล้ว Intent และ Rule ID ตรงเดิม 32/32 และ 4 ผลเปลี่ยนเฉพาะข้อความ BOT_IDENTITY รายงาน TASK-012 คงไว้เป็นหลักฐานเดิม งานถัดไปรอเจ้าของโครงการจัดการ Selective Staging และ Commit

### H-049 — `feat/v0.1-conversational-coverage` / TASK-013-R3

- `REPRODUCTION_PENDING` · Engine ให้ผลตรงกันสำหรับข้อความตัวอย่างสามวลี 720 ครั้งใน process เดียว (เรียงกลุ่มและสลับลำดับ) และ 180 ครั้งใน 3 process ใหม่ที่ใช้ hash seed ต่างกัน `run_chat.py` ให้ Intent, Rule ID และข้อความตรงกัน 90/90 ครั้งทั้ง pipe และ PTY เมื่อเก็บ trace ในหน่วยความจำ CLI รับ Raw Input ตรงกับที่ส่งและให้ผลเท่ากับ Engine ทั้ง 26/26 กรณีต่อช่องทาง รวมการปฏิเสธ Input (Exit `0`)
- CLI และ Tests ผูกกับ `process_text()` จาก Checkout เดียวกัน CLI ใช้ `strip().lower()` สำหรับคำสั่งและส่งข้อความต้นฉบับเข้า Engine การเรียกแต่ละครั้งสร้าง Registry ใหม่และข้อมูล Default Rules ตรงกันก่อนและหลังทดลอง ตัวอย่างสมมติ `'สวัส\u200bดีครับ'` คง U+200B ใน Matching Text ทำให้ Candidate ว่างและคืน UNKNOWN แบบ no-match ส่วน NBSP ที่ขอบถูกตัดและ U+200E ได้ ValueError ตามนโยบายเดิม ผลนี้ยังระบุสาเหตุของเหตุการณ์ที่ Owner พบไม่ได้
- Local Suite ผ่าน 163/163 (Exit `0`, Failure 0, Error 0, Skip 0) ใช้ fixture ในหน่วยความจำแทนการอ่าน Git ของ Runner Tests งานถัดไปเก็บคู่ตัวอย่างที่ตรงและที่ได้ UNKNOWN จาก session จริง โดยบันทึก `repr(raw)`, code points, Matching Text, Candidate/decision, วิธีป้อนข้อความ และ Python/Module Paths ก่อนพิจารณาแก้พฤติกรรม

### H-050 — `feat/v0.1-conversational-coverage` / TASK-013-R4

- `READY_FOR_COMMIT` · เจ้าของโครงการรายงานว่าช่องว่างธรรมดาที่ขอบข้อความไม่มีผลต่อ Intent ในกรณีที่ทดลอง พบ Prompt แสดงผลผิดปกติหลังพิมพ์และลบภาษาไทย การใช้ `readline` และ ASCII Prompt ยังเกิดอาการเดิม การแยก Prompt คนละบรรทัดป้องกันอาการได้ แต่เจ้าของโครงการต้องการคงรูปแบบบรรทัดเดียว
- เจ้าของโครงการทดลอง `prompt_toolkit` ใน Virtual Environment ภายนอก Repository และได้รูปแบบที่ต้องการ การทดลองล่าสุดได้ Raw Input และคำตอบ GREETING ถูกต้อง 5/5 ปิดการตรวจสอบรอบนี้โดยคงข้อสรุปว่าต้นเหตุของ UNKNOWN ก่อนหน้ายังไม่ยืนยัน
- แยก Terminal Chat Utility เป็นงานต่างหาก โดยให้ Runtime ใช้เฉพาะ Standard Library ส่วน Manual Review ของ TASK-012 ยัง Pending

### H-051 — `feat/v0.1-thai-language-analysis` / TASK-014-R1

- วันที่ 2026-11-30 · สถานะ `THAI_LANGUAGE_ANALYSIS_COMPLETE_PENDING_OWNER_REVIEW` · ไฟล์ที่เปลี่ยนคือ DESIGN.md และ [Thai Language Analysis & Behavioral Design](docs/v0.1-thai-language-analysis.md)
- กำหนดผลคาดหวังจากความหมายก่อนเรียก Engine ด้วย `python3 -B -` บน Python 3.14.8 / Darwin arm64 / UCD 16.0.0 (Exit `0`) ทั้ง 7 ข้อความจากเจ้าของโครงการได้ `UNKNOWN / no_match` ในชุดสำรวจ 59 รายการตรงกับ Intent ที่เสนอ 38 และต่าง 21 (BOT_IDENTITY 12, BOT_CAPABILITIES 7, HELP 2) รันซ้ำจากตารางในเอกสารได้ผลและ SHA-256 ของ Input ตรงเดิม ตัวเลขใช้วิเคราะห์ช่องว่างของรูปภาษา
- เสนอใช้กลุ่มแกนวลีร่วมกับ Pattern ทั้งช่วงแบบจำกัด คงหลักฐานสำหรับ Guard และ Resolver เดิม โดยเฉพาะการถอนคำขอหรือระบุงานเฉพาะหลังวลีเปิด HELP และ C08 สำหรับคำทักนำคำถาม เสนอคง `UNKNOWN` สำหรับ “ทำอะไรบ้าง” กับ “ดีครับ” เมื่อใช้เป็นข้อความเดี่ยว รอเจ้าของโครงการยืนยัน ข้อเสนอถ้อยคำตอบแยกจากการจำแนก Intent
- Local Test Runner `scripts.run_tests` เรียกจาก Repository Root ด้วย `python3 -B -` และ `runpy.run_module` โดยใช้ fixture ในหน่วยความจำแทนข้อมูล Git ใน Development Runner Tests ได้ `Ran 163 tests`, `OK`, Exit `0` (Pass 163, Failure 0, Error 0, Skip 0) ผลนี้ครอบคลุมชุดทดสอบในเครื่องภายใต้ fixture
- เจ้าของโครงการยืนยันว่า TASK-013 Merge แล้ว ส่วน TASK-014-R1 รอ Owner Review ก่อน Commit/Push และรอหลักฐาน Remote CI กับ Merge แยกกัน Manual Review ของ TASK-012 ยัง Pending และ Terminal Chat Utility เป็นงานแยก
- งานถัดไปที่เสนอคือให้เจ้าของโครงการทบทวนป้ายกำกวม ขอบเขต Pattern และถ้อยคำตัวอย่าง เพื่ออนุมัติ Acceptance Cases แบบ Test-first สำหรับรอบ Implementation โดยคง Roadmap เดิมจนกว่าจะตกลงขอบเขต

### H-052 — `feat/v0.1-thai-language-analysis` / TASK-014-R2

- วันที่ 2026-11-30 · `BEHAVIORAL_DESIGN_READY_FOR_APPROVAL` · เพิ่มส่วน Behavioral Design Review ใน [เอกสารวิเคราะห์เดิม](docs/v0.1-thai-language-analysis.md#task-014-r2-behavioral-design-review) และอัปเดต DESIGN.md
- เจ้าของโครงการยืนยันผลคาดหวังของ 7 ข้อความ รวม `UNKNOWN` สำหรับ “ทำอะไรบ้าง” และ “ดีครับ” ใช้หลักฐาน H-051 กำหนด Pattern และผล Test-first สำหรับ 11 กรณีเป้าหมาย พร้อมคู่ลบและพฤติกรรมเดิม เสนอให้ใช้ Rule ID เดิมกับรูปใหม่ คง C08, R6 และ Template BOT_IDENTITY ตาม TASK-013
- ตรวจเอกสารและขอบเขตด้วย `python3 -B -` (Exit `0`) โดยเทียบ 11 แถวกับ R1 และ Template ปัจจุบัน 11 เส้นทาง แจงรูปจาก Pattern ได้ 111 วลี มี 5 วลีตรงกฎเดิมด้วย Rule ID เดิม และกรณีลบ 16 รายการอยู่นอกชุดวลีโดยตรง SHA-256 ของส่วน R1 และไฟล์คุ้มครอง 59 ไฟล์ตรงเดิม การตรวจนี้เป็น Static Review ตามขอบเขต R2
- ขั้นถัดไปเสนอให้เจ้าของโครงการอนุมัติ Pattern, Acceptance Cases และแนวทางทบทวนถ้อยคำก่อนเริ่ม Implementation · Commit/Push รอ Owner Review · Remote CI และ Merge รอหลักฐานแยกกัน

### H-053 — `feat/v0.1-thai-language-analysis` / TASK-014-R3

- วันที่ 2026-11-30 · `THAI_LANGUAGE_IMPLEMENTATION_READY_FOR_REVIEW` · ปรับ `thai_ai/matching.py` ให้ประกอบวลีตามขอบเขต R2 แล้วจับเต็มช่วงด้วย Matcher เดิม เพิ่ม 0 กฎ ปรับชุดวลีของ 4 กฎเดิม รวม 106 รูปใหม่ โดยคง Rule ID, Priority, Specificity, Guards และ Resolver
- เพิ่ม `datasets/regression/v0.1-task-014-amendment.json` และ `tests/test_thai_language_patterns.py` ตรึง 48 กรณีก่อนแก้ Runtime ปรับ assertion ใน `tests/test_conversational_coverage.py` ให้ตรวจว่าวลีเดิมอยู่ในกลุ่มที่ขยาย ส่วนผลคาดหวังระดับพฤติกรรมคงเดิม อัปเดต DESIGN.md และ [ผล Implementation และตารางก่อน–หลัง](docs/v0.1-thai-language-analysis.md#task-014-r3-thai-language-pattern-implementation)
- `python3 -B -m unittest -v tests.test_thai_language_patterns` ได้ RED 36 subtest failures รวมครบ 11 เป้าหมาย (5 methods, Error 0, Skip 0, Exit `1`) และ GREEN 5/5 methods, Acceptance Cases 48/48 (Failure 0, Error 0, Skip 0, Exit `0`) ตรวจขอบเขตด้วย `python3 -B -` ผ่าน 111/111 รูป และ `no_match` 23/23 รวม 16 คู่ลบของ R2 (Exit `0`)
- สำรวจด้วย `python3 -B -` บน Python 3.14.8 / Darwin arm64 / UCD 16.0.0 (Exit `0` ก่อนและหลัง) Intent ตรงผลที่เสนอ 38/59 → 49/59 ดีขึ้นเฉพาะ 11 กรณีที่อนุมัติ คงเดิม 48 ถดถอย 0 Development Set ผ่านเกณฑ์เดิม 32/32 และผลตรงก่อนแก้ครบ รอบแรกของสคริปต์เก็บผล Development ได้ Exit `1` จากการอ้าง `EvaluationSample.text` แก้เป็น `raw_text` และรันซ้ำผ่านก่อนแก้ Matcher
- Local Test Runner ผ่าน 168/168 (Exit `0`, Failure 0, Error 0, Skip 0) เรียก `scripts.run_tests` ผ่าน `runpy` พร้อม checkout fixture ในหน่วยความจำแทนการเรียก Git ตรวจ Syntax ตาม CI ผ่าน 40 ไฟล์ (Exit `0`) ผลชุดสำรวจและ Development เป็นการตรวจในเครื่อง Manual Review ของ TASK-012 ยัง Pending
- ตรวจเอกสารด้วย `python3 -B -` (Exit `0`) เทียบตาราง 59 แถวกับผลรันและ SHA-256 ของไฟล์คุ้มครอง 57 ไฟล์ รวมหลักฐานที่ตรึงก่อน RED ตัวตรวจสองครั้งแรกอ่าน newline ท้ายประวัติและแถวหัวข้อ Local ผิด แก้เงื่อนไขในคำสั่งแล้วตรวจซ้ำผ่านโดยใช้ข้อมูลเดิม
- ขั้นถัดไปให้เจ้าของโครงการตรวจ Diff และผล Acceptance ก่อน Commit/Push เพื่อยืนยันการขยาย Pattern ตามที่อนุมัติ · Remote CI และ Merge ยังรอหลักฐานแยกกัน

### H-054 — `feat/v0.1-thai-language-analysis` / TASK-014-R4

- วันที่ 2026-11-30 · `READY_FOR_COMMIT` · ตรวจขอบเขตและภาษาไทยครบ 106 รูปใหม่ (17/82/5/2 รูปใน `identity.direct`, `capabilities.direct`, `capabilities.short-question`, `help.short-request` ตามลำดับ) รูปทั้งหมดเกิดจากแกน ผู้ถูกถาม คำท้าย และเครื่องหมายที่ R2 กำหนด `ไร` ใช้เฉพาะในแกนถามความสามารถ ส่วนรูปละผู้ถูกถามตีความตามบริบทแชตตรง
- `python3 -B -` (Exit `0`) ตรวจชุดวลีจาก R2 ผ่าน 111/111 รวม Rule ID, Priority, Specificity และ span ตรวจรูปใหม่ในคำอ้างและเมื่อมีข้อความต่อท้าย 212/212 ได้ `UNKNOWN / no_match` ตามขอบเขตตัวอย่างทั้งสองแบบ ตรวจข้อความเว้นวรรค 5/5 ตรง R2 โดย C08 เก็บคำทักช่วง `[0, 10)` แล้วเลือกคำถาม “ชื่ออะไรครับ” หรือ “คุณ ชื่ออะไร?” ส่วน “ชื่ออะไรครับ ทำไรได้” มีสอง Candidate จึงได้ `ambiguity` รูป “คุณ ชื่ออะไร? ทำไรได้” ได้ `no_match` ตามข้อจำกัดการแบ่งที่ ASCII space แรก
- `python3 -B -m unittest -v tests.test_conversational_coverage tests.test_thai_language_patterns` ผ่าน 17/17 (Exit `0`, Failure 0, Error 0, Skip 0) ตัวตรวจในหน่วยความจำ (Exit `0`) ยืนยันว่า assertion ของ TASK-013 ยังจับการถอดวลีเดิม การเปลี่ยน Priority และ Candidate ที่เข้ามาแข่งได้ ตรวจ SHA-256 ด้วย `python3 -B -` (Exit `0`) ยืนยัน Amendment และ Tests ตรงกับก่อน RED รวมไฟล์คุ้มครอง 57 ไฟล์ตรงค่าก่อน R3 ผลคาดหวังใน Amendment อ้าง R2 และ Template ที่อนุมัติ
- อ่านชุดสำรวจเดิมผ่าน `python3 -B -` (Exit `0`) พบ Intent ตรงผลเสนอ 49/59 ส่วน L12, L20, L21, L24, L35, L36, L37, L52, L53 และ L58 ได้ `UNKNOWN / no_match` จากกรอบคำถามทางอ้อม รูปสะกดและลากเสียง คำท้าย หรือช่องว่างนอกขอบเขต [ผลสำรวจรายข้อความ](docs/v0.1-thai-language-analysis.md#เปรียบเทียบผลสำรวจ-59-รายการ)
- รอบ R4 แก้เฉพาะ DESIGN.md และใช้ผล Full Suite 168/168 จาก H-053 ประกอบการตรวจ ขั้นถัดไปให้เจ้าของโครงการตรวจและจัดการ Selective Staging/Commit ของ 6 ไฟล์ใน TASK-014 · Remote CI และ Merge รอหลักฐาน

### H-055 — `feat/v0.1-thai-conversation-quality` / TASK-015-R1

- วันที่ 2026-11-30 · `THAI_CONVERSATION_DESIGN_READY_FOR_REVIEW` · เจ้าของโครงการยืนยันว่า TASK-014 Merge และ Remote CI ผ่าน โดยแจ้ง Commit ก่อน Merge `90fd6f2b66c214575b16c93c6b47c865815683d2` ผลเดิม Full Suite 168/168 และชุดสำรวจ 49/59 ดู H-053/H-054
- สร้าง [Thai Semantic Analysis & Conversation Quality](docs/v0.1-thai-conversation-quality.md) และอัปเดต DESIGN.md กำหนด Proposed Semantic Intent ก่อนเรียก Engine ด้วย `python3 -B -` (Exit `0`, Python 3.14.8 / Darwin arm64 / UCD 16.0.0) ผลตรง 26/36 ข้อความ ตรวจ Template จริงครบ 11/11 เส้นทาง รวม explicit UNKNOWN ผ่านกฎตัวอย่างในหน่วยความจำ
- เสนอ Matching เต็มช่วงสำหรับคำขอชื่อที่ระบุเจ้าของข้อมูล คำถามชื่อทางอ้อม และคำถามข้อจำกัดที่ระบุผู้ถูกถาม รวม Positive 5 ข้อความใน 3 กรอบ การแยกวลีแบบจำกัดให้พิจารณาต่างรอบเพราะกระทบ path เดิม ส่วนคำตอบ `no_match` เสนอให้ชวนคุยต่อโดยอิงข้อมูลเท่าที่ผลตัดสินระบุได้ คงข้อความ BOT_IDENTITY ตาม TASK-013
- เสนอให้ประเมิน Matching กับ Response แยกกันและใช้เกณฑ์ความพร้อมจากคู่ลบ ความสม่ำเสมอ การตรวจถ้อยคำโดยคน และข้อมูลที่เจ้าของโครงการประเมินแยกจากงานพัฒนากฎ Manual Review ของ TASK-012 ยัง Pending และ Terminal Chat Utility เป็นงานแยก
- งานถัดไปให้เจ้าของโครงการทบทวนขอบเขต กรณีคาดหวัง และถ้อยคำก่อนเริ่ม Test-first · TASK-015-R1 รอ Owner Review ก่อน Commit/Push ส่วน Remote CI และ Merge ของงานนี้รอหลักฐานแยกกัน

### H-056 — `feat/v0.1-thai-conversation-quality` / TASK-015-R2

- วันที่ 2026-11-30 · `THAI_SEMANTIC_IMPLEMENTATION_READY_FOR_REVIEW` · เพิ่มสี่วลีที่อนุมัติ (L12, L35, L36, L20) ใน `thai_ai/matching.py` ผ่านกฎเดิม `identity.bot-reference`, `identity.direct` และ `capabilities.direct` ใช้แกนชื่อร่วมกันและจำกัดกรอบกับคำท้ายเป็นคู่ที่อนุมัติ คงกฎทั้งหมด 10 กฎและ Guard เดิม
- เพิ่ม `datasets/regression/v0.1-task-015-amendment.json` กับ `tests/test_thai_semantic_patterns.py` และอัปเดต DESIGN.md กับ [เอกสารวิเคราะห์และผลก่อน–หลัง](docs/v0.1-thai-conversation-quality.md#task-015-r2-thai-semantic-pattern-implementation) C06 “คุณทำอะไรไม่ได้บ้างคะ” ยังอยู่นอกขอบเขต R2 คง `UNKNOWN / no_match` ส่วน L37 ใช้ป้าย `BOT_IDENTITY` ในชุด TASK-014 และ `UNKNOWN` ในชุด TASK-015 ตามหลักฐานคนละรอบ
- `python3 -B -m unittest -v tests.test_thai_semantic_patterns` ได้ RED 16 subtest failures ใน 5 methods (Exit `1`) และ GREEN 5/5 methods ครบ 47 กรณี (Exit `0`, Failure 0, Error 0, Skip 0) ใช้ Expected Outcome เดิม ตรวจ Registry, Evidence Span, คำอ้าง, C08, R6 และ path ของคู่หลายเจตนา
- `python3 -B -` ก่อนและหลัง (Exit `0` ทั้งสองรอบ) สำรวจ TASK-015 ตรง 26/36 → 30/36 (ดีขึ้น 4 คงเดิม 32 ถดถอย 0) และ TASK-014 ตรง 49/59 → 53/59 (ดีขึ้น 4 คงเดิม 55 ถดถอย 0) Development Set ผ่านและคงเดิม 32/32 ผลเปลี่ยนเฉพาะสี่วลีที่อนุมัติ
- Full Suite 173/173 (Exit `0`, Failure 0, Error 0, Skip 0) เรียก `scripts.run_tests` ผ่าน `runpy` พร้อม checkout fixture ในหน่วยความจำสำหรับ Development Runner Tests ตรวจ Syntax ตาม CI ผ่าน 41 ไฟล์ (Exit `0`) ตรวจ SHA-256 ของไฟล์คุ้มครอง 61 ไฟล์และหลักฐานก่อน RED ตรงเดิม (Exit `0`)
- Manual Review ของ TASK-012 ยัง Pending การเปลี่ยน Response และการแบ่งวลีรอทบทวนแยก ขั้นถัดไปให้เจ้าของโครงการตรวจ Diff และผล Acceptance ก่อน Commit/Push · Remote CI และ Merge รอหลักฐานแยกกัน

### H-057 — `feat/v0.1-thai-conversation-quality` / TASK-015-R3

- วันที่ 2026-11-30 · `NATURAL_RESPONSE_IMPLEMENTATION_READY_FOR_REVIEW` · ปรับข้อความใน `thai_ai/response.py` สำหรับ HELP, BOT_CAPABILITIES, `UNKNOWN/no_match` และ `UNKNOWN/ambiguity` ตามถ้อยคำที่เจ้าของโครงการให้ คงอีก 7 เส้นทางและผลตัดสินเดิม รวม BOT_IDENTITY ของ TASK-013 [ตารางคำตอบก่อน–หลัง](docs/v0.1-thai-conversation-quality.md#task-015-r3-natural-response-refinement)
- ตรึง [TASK-015-R3 Response Amendment](datasets/regression/v0.1-task-015-response-amendment.json) ก่อนแก้ Runtime ปรับ Evaluator และ Test oracle ให้อ่าน R6 → TASK-013 → TASK-015-R3 ตาม Template ID ตรึง SHA-256 ของ Amendment ใน Manifest และคงหลักฐาน R6, Amendments เดิม และรายงาน TASK-012
- RED ได้ 7 subtest failures จาก 2 methods ที่ตรวจแค็ตตาล็อกและลำดับ Amendment และ 4 failures จาก 1 method ที่จำลองข้อความผิดตรงกัน (Exit `1` ทั้งสองคำสั่ง) GREEN ผ่าน 2/2 และ 1/1 (Exit `0`) โดยใช้ Expected Responses เดิม กรณีจำลองตรวจพบ `TEMPLATE_MISMATCH` ครบ 12/12 แม้ Primary กับ Evidence ตรงกัน
- `python3 -B -` (Exit `0` ก่อนและหลัง) ตรวจครบ 11 เส้นทาง เปลี่ยนเฉพาะ 4 ที่อนุมัติ Development Set เปลี่ยน Response 12/32 และ Contract Check ผ่าน 32/32 ในการรันสองรอบด้วย checkout fixture ชุดสำรวจ TASK-014 คง 53/59 และ TASK-015 คง 30/36 เปลี่ยนเฉพาะ Response 43/59 และ 31/36 ตามลำดับ ผลตัดสินและ Evidence Span คงเดิมครบทั้งสามชุด
- Full Suite 174/174 (Exit `0`, Failure 0, Error 0, Skip 0) เรียก `scripts.run_tests` ผ่าน `runpy` พร้อม checkout fixture ในหน่วยความจำสำหรับ Development Runner Tests ตรวจ Syntax 41 ไฟล์ และ SHA-256 ของไฟล์คุ้มครอง 55 ไฟล์กับหลักฐานก่อน RED 8 ไฟล์ตรงเดิม (Exit `0` ทั้งสองการตรวจ) Manual Review ของ TASK-012 ยัง Pending เจ้าของโครงการตรวจถ้อยคำก่อนพิจารณา Commit/Push · Remote CI และ Merge รอหลักฐานแยกกัน

### H-058 — `feat/v0.1-thai-conversation-quality` / TASK-015-R4

- วันที่ 2026-11-30 · `READY_FOR_COMMIT` · เจ้าของโครงการทดลองคำตอบใหม่ใน 4 เส้นทางและรายงานว่าตรงตามถ้อยคำที่กำหนด หลักฐานนี้ใช้ยืนยันการทดลองเฉพาะเส้นทาง ส่วน Human Evaluation ทั้งระบบและ Manual Review ของ TASK-012 ยัง Pending
- เรียก Engine โดยตรงด้วย `python3 -B -` (Exit `0`) ตรงสเปก 11/11 ข้อความ “ชื่ออะร” ได้ `UNKNOWN/no_match` และต่างจาก “ชื่ออะไร” ที่ U+0E44 ส่วน “ทำไรได้” เดี่ยวได้ `BOT_CAPABILITIES/matched` และยังมี Candidate เดิมเมื่ออยู่ในข้อความสองเจตนาที่ได้ `UNKNOWN/ambiguity` ข้อมูล code points จาก Terminal ยังไม่มี [ตารางผลเรียกตรงและ Backlog ภาษาไทย](docs/v0.1-thai-conversation-quality.md#task-015-r4-owner-conversation-review)
- เทสต์เจาะจง Response และ Evaluator ผ่าน 3/3 (Exit `0`, Failure 0, Error 0, Skip 0) ใช้ checkout fixture ในหน่วยความจำ ตรวจ 11 เส้นทาง ลำดับ Amendment และการจับ `TEMPLATE_MISMATCH` ผล Full Suite ใช้ 174/174 จาก H-057 รอบนี้แก้สองไฟล์ Markdown และตรวจด้วย Python ว่าส่วนที่เพิ่มไม่มี trailing whitespace ช่องว่างท้ายบรรทัด 3 จุดในเนื้อหาเดิมใช้ Markdown hard break
- บันทึกทิศทาง Cross-platform และ Python Reference ตาม D-051 เจ้าของโครงการตรวจและจัดการ Selective Staging ของ 14 ไฟล์ใน TASK-015 ก่อน Commit/Push · Remote CI และ Merge รอหลักฐาน · งานถัดไปที่วางไว้คือ TASK-016 ตามขอบเขตใน §5.2

### H-059 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R1

- วันที่ 2026-11-30 · `TERMINAL_CHAT_DISTRIBUTION_READY_FOR_OWNER_REVIEW` · Local Gate `READY_FOR_COMMIT` · Commit/Push รอ Owner Review · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐาน
- **หลักฐานก่อนเริ่มจาก Owner** TASK-015 Merge แล้วและ Remote CI ผ่าน Owner สร้าง Branch จาก Merge Commit `9914525` การรัน baseline ครั้งแรกมี 8 failures และ 2 errors พร้อม `Cached bytecode prevents source verification: thai_ai` หลังย้าย `__pycache__` ไปเก็บนอก Repository ชุดเดิมผ่าน 174/174 ใน 1.044 วินาทีโดย Source Code และ Tests เดิม งานรอบนี้ใช้ baseline ที่ Owner ให้และคงการตรวจ Source Integrity เดิม
- ใช้ `PromptSession` หนึ่ง instance ต่อการสนทนาเพื่อคงพรอมต์ไทยบรรทัดเดียวและแก้ไขข้อความในเทอร์มินัล ส่ง `str` ที่พรอมต์คืนให้ `process_text()` โดยตรง `/reset` วาดหน้าจอใหม่ `/trace` แสดง `ascii()` ของ Raw Input, code points, จำนวนและพาธตามคำสั่ง ใช้ `InMemoryHistory` สำหรับประวัติระหว่างรัน
- **การติดตั้งจริง** บน macOS 27.2.1 arm64 / CPython 3.14.8 สร้าง `.venv` ใหม่ด้วย `python3 -B -m venv .venv` และติดตั้งด้วย `.venv/bin/python3 -B -m pip install --no-compile -r requirements-chat.txt` จาก PyPI สำเร็จ (Exit `0`) `pip 26.2.1` รายงาน `pip check` เป็น `No broken requirements found.` (Exit `0`) เลือก `prompt_toolkit 3.0.53` (BSD-3-Clause) ซึ่งประกาศ Python 3.14 และระบุ `wcwidth>=0.1.4` เป็น Runtime Dependency เดียว `wcwidth 0.9.5` (MIT) ไม่มี Dependency ต่อ Pin ทั้งสองเวอร์ชัน ไฟล์ wheel อาจต่างตามแพลตฟอร์มและ requirements ใช้ version pins โดยไม่มี artifact hashes [prompt_toolkit](https://pypi.org/project/prompt-toolkit/3.0.53/) · [Release Notes](https://github.com/prompt-toolkit/python-prompt-toolkit/releases/tag/3.0.53) · [wcwidth](https://pypi.org/project/wcwidth/0.9.5/)
- **Unit tests** `python3 -B -m unittest -v tests.test_run_chat` บนโค้ดเดิมได้ RED 5 methods (1 failure, 5 errors รวม subtests, Exit `1`) จากจุดเรียก CLI loop ที่ยังไม่มีและการแจ้ง Dependency ที่ยังขาด ก่อน Implement ตรวจ Expected Rule ID ให้ตรงกฎ `greeting.direct` จาก Runtime เดิม หลัง Implement ผ่าน 5/5 (Exit `0`) ใช้พรอมต์จำลองและ Engine จริงเพื่อตรวจ Raw, คำสั่ง, Validation และผลแสดงผล
- **รันโปรแกรมจริง** `python3 -B run_chat.py` ผ่าน macOS PTY สาม session (Exit `0` ทั้งสาม) ตรวจสี Banner/พรอมต์ การพิมพ์และลบข้อความไทยกลางบรรทัด การวางข้อความมี NBSP, Raw แบบ escaped, Input Error, ข้อความว่าง, `/help`, `/debug`, `/trace`, `/reset`, `/exit`, `Ctrl+C`, `Ctrl+D` และตรวจรายการไฟล์ใน Checkout คงเดิมหลังสนทนา ครั้งแรกตัวตรวจสีเจอ `NO_COLOR=1` ครั้งที่สองตัวอ่าน PTY พบพรอมต์จากการวาดซ้ำก่อนผลคำสั่ง ทั้งสอง Exit `1` แก้สภาพแวดล้อมและตัวอ่านทดสอบแล้วผ่าน โปรแกรมจริงใน Python ที่ไม่มี `prompt_toolkit` คืน Exit `1` พร้อมคำสั่งติดตั้ง และใน Virtual Environment เมื่อไม่มีเทอร์มินัลโต้ตอบคืน Exit `1` พร้อมคำแนะนำ
- **Quality Gate** `python3 -B -m scripts.run_tests` ผ่าน 179/179 ทั้งใน Python ที่ไม่มี `prompt_toolkit` และใน `.venv` โดยใช้ checkout fixture สำหรับข้อมูล Git ของ Development Runner Tests รอบตรวจซ้ำเจอ cache ใน `thai_ai/` อีกครั้งและได้ 8 failures, 2 errors (Exit `1`) พร้อมข้อความ Source Integrity เดิม ยังไม่ทราบว่า process ใดสร้าง cache รันด้วย `PYTHONPYCACHEPREFIX` หรือ `-X pycache_prefix` ชี้พาธว่างแล้วผ่าน 179/179 ทั้งสองสภาพแวดล้อม (Exit `0`, Failure 0, Error 0, Skip 0) โดยเก็บ cache ที่พบไว้
- **ตรวจไฟล์** Python syntax ผ่าน 43 ไฟล์ ตรวจ UTF-8 และ trailing whitespace ของส่วนที่แก้ผ่าน SHA-256 ของไฟล์คุ้มครอง 66 ไฟล์และ H-001 ถึง H-058 ตรงเดิม ตรวจ `.gitignore` พบกฎสำหรับ `.venv/`, Python cache และไฟล์ local secrets อยู่แล้ว
- **ไฟล์** แก้ `run_chat.py`, `README.md`, `AGENTS.md`, `DESIGN.md` เพิ่ม `requirements-chat.txt`, `tests/test_run_chat.py`
- **ข้อจำกัดและงานถัดไป** Linux และ Windows PowerShell `NOT_TESTED` ผล macOS เป็น PTY และยังขึ้นกับการแสดงผลของแอปเทอร์มินัล Manual Review ของ TASK-012 ยัง Pending ให้ Owner ตรวจงาน R1 แล้วเสนอทดสอบการติดตั้งและการแก้ข้อความไทยบน Linux กับ Windows ใน R2 เพื่อเก็บหลักฐานก่อนตัดสินใจเรื่อง CLI CI

### H-060 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R2

- วันที่ 2026-11-30 · `FEEDBACK_COLLECTION_READY_FOR_OWNER_REVIEW` · Local Gate ผ่านในสำเนา source ที่ไม่มี cache · Commit/Push รอ Owner Review · Remote CI `PENDING_REMOTE_VERIFICATION` · Merge รอหลักฐาน
- ปรับ ASCII Art และหัวโปรแกรม `THAI-ANTI-SCAM-AI` รักษาสีและพรอมต์บรรทัดเดียว ใช้ completion ใกล้เคอร์เซอร์สำหรับคำสั่ง `/` และเพิ่มคำแนะนำ Activate `.venv` ตามที่ Owner พบว่า Python ภายนอกไม่มี `prompt_toolkit`
- `/report` เลือกได้จาก 10 คู่ล่าสุดที่ข้อความและคำตอบอยู่ในขอบเขต 2,048 และ 4,096 code points ตามลำดับ ใช้ชุดเดียวกับปุ่มลูกศรขึ้น เลือกหมวดและระบุเจตนาหรือความคิดเห็นได้ต่อคู่ ผู้ทดลองตรวจ JSON แล้วตอบ `yes` เพื่อสร้างไฟล์ใหม่แบบ exclusive ใน `feedback/` การยกเลิกและออกจากแชตจะไม่สร้างรายงาน
- Schema v1 บันทึก Raw Input เดิมและ Intent, Response, Rule ID จาก Engine รายงานระบุ Engine V0.1, SHA-256 จาก source บนดิสก์ขณะสร้างตัวอย่าง และ `commit: null` สำหรับ Commit ที่ไม่ทราบ ทีมวิจัยเก็บรายงานดิบภายนอก Repository และทบทวนก่อนใช้ปรับกฎ ผลสมัครใจใช้ศึกษาเคสและไม่นับเป็น Accuracy หรือ Held-out [Feedback JSON Schema v1](docs/feedback-schema-v1.json) · [คู่มือส่ง Feedback](README.md#ส่ง-feedback-โดยสมัครใจ)
- `python3 -B -m unittest -v tests.test_run_chat` บน CLI เดิมได้ RED 12 methods (2 failures, 7 errors, Exit `1`) จาก Banner/คำแนะนำเดิมและจุดเรียกที่ยังไม่มี หลัง Implement และเพิ่มการตรวจลบไฟล์บางส่วนเมื่อเขียนพลาดได้ 13/13 (Exit `0`) พรอมต์จำลองและ Engine จริงตรวจการเลือกคู่, Unicode, Consent, การยกเลิก, ชื่อไฟล์ใหม่, I/O Error และการออกตามปกติ
- **macOS 27.2.1 arm64 / CPython 3.14.8** ใช้ `.venv` เดิม (`prompt_toolkit 3.0.53`, `wcwidth 0.9.5`, `pip check` Exit `0`) ทั้ง `python3 -B run_chat.py` และ `python3 -B -m run_chat` ผ่าน PTY (Exit `0`) ตรวจเมนู `/` และ Tab, การแก้ไขและวางภาษาไทย, การเรียกข้อความด้วยปุ่มขึ้น, การยกเลิกก่อนบันทึก และไฟล์จากสองคู่ที่เลือก ครั้งแรก PTY ไม่แสดงเมนูเมื่อไม่มี CPR และไม่จองพื้นที่ (Exit `1`) หลังจองพื้นที่เฉพาะตอนเติมคำสั่งตรวจซ้ำผ่าน Python ภายนอก `.venv` คืน Exit `1` พร้อมคำสั่ง Activate และติดตั้ง
- **Quality Gate** `python3 -B -m scripts.run_tests` พร้อม checkout fixture ใน Checkout เดิมเจอ `Cached bytecode prevents source verification: thai_ai` (187 tests, 8 failures, 2 errors, Exit `1`) ทดสอบซ้ำในสำเนาที่ตรวจ SHA-256 ตรงกัน 74 ไฟล์และไม่มี bytecode ได้ 187/187 ทั้ง Python ที่ไม่มี `prompt_toolkit` และใน `.venv` (Exit `0`, Failure 0, Error 0, Skip 0) เก็บ cache 13 ไฟล์เดิมไว้โดยค่า SHA-256 ตรงเดิมและใช้ Cache Path ค่าเริ่มต้นทุกครั้ง
- **ไฟล์** แก้ `.gitignore`, `README.md`, `DESIGN.md`, `run_chat.py`, `tests/test_run_chat.py` เพิ่ม `terminal_feedback.py` และ `docs/feedback-schema-v1.json`
- **ข้อจำกัดและงานถัดไป** ระบบให้ผู้ทดลองคัดข้อมูลระบุตัวตนเอง Linux และ Windows PowerShell `NOT_TESTED` ผล macOS มาจาก PTY Manual Review ของ TASK-012 ยัง Pending ให้ Owner ตรวจตัวอย่างส่งออกและจัดเก็บ cache นอก Checkout ด้วยตนเองก่อนตรวจ Gate ใน Checkout เดิม เสนอทดสอบ Terminal บน Linux และ Windows ก่อนพิจารณา CLI CI

### H-061 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R2.1

- วันที่ 2026-11-30 · `TERMINAL_UX_REFINEMENT_READY_FOR_OWNER_REVIEW` · Full Suite Gate `NEEDS_REVISION` · Remote CI และ Merge รอหลักฐาน
- **Owner Review** Owner ทดลองบน macOS และยืนยันว่าสนทนาและส่งออกได้ตามต้องการ รายงาน `report-q1sxybq9.json` มี 4 turns พร้อม Actual Intent, Actual Response, Rule ID, Feedback Category, Source SHA-256 และ Consent ตามที่ Owner แจ้ง Owner ขอเปลี่ยน Banner และย่อขั้นตอนยืนยัน
- สร้าง ASCII Art แบบเส้น 4 บรรทัดสำหรับ `THAI-ANTI-SCAM-AI` โดยคงสี Cyan และ V0.1 หลัง Preview ตอบ `y/Y` เพื่อบันทึก หรือ `n/N` เพื่อยกเลิก ค่าเปล่าหรือค่าอื่นจะถามใหม่ เอกสารระบุการใช้ `/cancel`, `Ctrl+C` และ `Ctrl+D` ตามเดิม
- **ผลทดสอบ** ก่อนแก้ 3 tests เจาะจงได้ 2 failures (Exit `1`) จาก Banner และ Consent เดิม หลังแก้ `python3 -B -m unittest -v tests.test_run_chat` ผ่าน 16/16 และ `python3 -B -m unittest tests.test_engine tests.test_run_chat` ผ่าน 28/28 (Exit `0` ทั้งคู่) บน macOS 27.2.1 arm64 / Python 3.14.8 การทดสอบ PTY เจาะจงผ่าน (Exit `0`) หลังแก้ตัวอ่านที่จับข้อความข้าม ANSI ไม่ได้ในครั้งแรก ตรวจสี Banner, Preview, การถามซ้ำ, ยกเลิกด้วย `N`, ยืนยันด้วย `Y` และกลับไปสนทนา
- **Full Suite** `python3 -B -m scripts.run_tests` พร้อม checkout fixture ได้ `Ran 185 tests`, `FAILED (failures=7, errors=37)`, Exit `1` ใน Checkout เดิมและสำเนา source ที่ตรวจ SHA-256 ตรงกัน 72 ไฟล์ทั้งสองสภาพแวดล้อม พบ `FileNotFoundError` สำหรับ `datasets/development/v0.1.json` ซึ่งหายก่อนเริ่มแก้ สำเนาทดสอบไม่มี bytecode และ cache เดิม 13 ไฟล์มี SHA-256 ตรงเดิม
- แก้ `run_chat.py`, `terminal_feedback.py`, `tests/test_run_chat.py`, `README.md`, `DESIGN.md` ตรวจ Markdown trailing whitespace ในส่วนที่แก้แล้ว งานถัดไปให้ Owner ตรวจ Banner และ Consent พร้อมคืน Development Set เดิมเพื่อรัน Full Suite ก่อน Commit/Push ผล Linux และ Windows `NOT_TESTED` ในรอบนี้ และ Manual Review ของ TASK-012 ยัง Pending

### H-062 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R2.2

- วันที่ 2026-11-30 · `FIGLET_SLANT_BANNER_READY_FOR_OWNER_REVIEW` · Full Suite ใน Checkout เดิม `NEEDS_REVISION` · Remote CI และ Merge รอหลักฐาน
- **Owner Review** Owner ไม่อนุมัติ Banner R2.1 เพราะเป็นเส้นบางและทรงตรง จึงใช้ `THAI-ANTI-SCAM-AI` จาก `slant.flf` ตามสเปก เพื่อให้ตัวอักษรเอียงและมีโครงชัด เก็บ ASCII ที่สร้างได้เป็น raw string แสดงภาพเต็มสีขาว 5 บรรทัดที่ความกว้างตั้งแต่ 100 คอลัมน์ ที่แคบกว่าแสดงชื่อและเวอร์ชันบรรทัดเดิมพร้อมเมนู
- **ที่มาและสิทธิ์** Slant โดย Glenn Chappell (1993) ใช้ไฟล์ทางการ SHA-256 `0a1f6ebfa9b0a1658107765d5273f537e2a626c79a6fb431e1ca1e5330a74f2a` ส่วนหัวระบุการปรับ metadata โดย Paul Burton (1996) และอนุญาตให้แก้ฟอนต์หากระบุผู้แก้ใน comment ใช้ Python Standard Library สำหรับสร้างผลด้วยกฎ horizontal smushing ของฟอนต์ ตรวจด้วยสองวิธีคำนวณระยะซ้อนและเทียบตัวอย่าง `ABCDEFG` ทางการ หลังแก้ตัวอ่านที่เลือก HTML block ผิด ตัดช่องว่างท้ายบรรทัดและแถวว่างของผลลัพธ์ เก็บเฉพาะภาพที่สร้างได้และ attribution ตัวโปรแกรม FIGlet ต้นทางใช้ BSD 3-Clause [ตัวอย่าง Slant](https://www.figlet.org/cgi-bin/fontdb_example.cgi?font=slant.flf) · [ไฟล์ฟอนต์และเงื่อนไข](https://www.figlet.org/fonts/slant.flf) · [FIGlet License](https://raw.githubusercontent.com/cmatsuoka/figlet/master/LICENSE)
- **Development Dataset Integrity** หลัง Owner คืนไฟล์ที่หายใน H-061 ตรวจ `datasets/development/v0.1.json` ด้วย `python3 -B -` ได้ SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed` และ 32 ตัวอย่าง ตรงค่าที่กำหนด (Exit `0`)
- **ผลทดสอบ** Banner tests ก่อนแก้ได้ 2 errors เพราะยังไม่มีพารามิเตอร์ความกว้าง (Exit `1`) หลังแก้ `python3 -B -m unittest -v tests.test_run_chat` ผ่าน 17/17 รวม Consent (Exit `0`) บน macOS 27.2.1 arm64 / Python 3.14.8 PTY ที่ 100 คอลัมน์แสดงภาพครบ ที่ 99 และ 80 คอลัมน์แสดงชื่อและเวอร์ชัน (Exit `0` ทั้งสาม) ตัวตรวจ PTY ครั้งแรกคาด ANSI `37` แต่ `ansiwhite` ส่ง `97` จึงแก้ตัวตรวจแล้วรันซ้ำ
- **Full Suite** `python3 -B -m scripts.run_tests` พร้อม checkout fixture ได้ 191 tests, 8 failures, 2 errors (Exit `1`) ใน Checkout เดิม โดย Source Integrity พบ `Cached bytecode prevents source verification: thai_ai` สำเนาที่ไม่มี cache ตรวจ SHA-256 ตรงกัน 73 ไฟล์ ผ่าน 191/191 ทั้ง Python ภายนอก `.venv` และใน `.venv` (Exit `0`, Failure 0, Error 0, Skip 0) ใช้ Cache Path ค่าเริ่มต้นและตรวจ SHA-256 ของ cache เดิม 13 ไฟล์ตรงเดิม
- แก้ `run_chat.py`, `tests/test_run_chat.py` และ `DESIGN.md` ตรวจ Markdown trailing whitespace ในส่วนที่แก้ผ่าน งานถัดไปให้ Owner ตรวจรูปทรง Banner และจัดเก็บ cache เดิมก่อนรัน Full Suite ใน Checkout จริงเพื่อปิด Quality Gate

### H-063 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R3

- วันที่ 2026-11-30 · `CROSS_PLATFORM_FEASIBILITY_RESEARCH_READY_FOR_REVIEW` · Remote CI และ Merge รอหลักฐานจาก Owner
- **Owner Quality Gate** Owner ยืนยันว่า Terminal Chat กับ Feedback ใช้ได้ตามขอบเขตทดลองและอนุมัติ Banner FIGlet Slant สีขาว Development Dataset ตรง SHA-256 เดิม Full Suite ใน Checkout จริงผ่าน 191/191 ใน 1.051 วินาทีหลังย้าย bytecode cache ออกนอก Repository และ Owner ระบุ Base HEAD เป็น Merge Commit `9914525` ผลนี้ปิดปัญหา cache ในการรันที่รายงานต่อจาก H-062
- **ผลศึกษา** ตรวจเส้นทางจริงจาก Rule Registry ถึง Result/Evidence แยก Core ออกจาก CLI, Feedback และ Evaluator เปรียบเทียบ Python Embedded, Rust, C++, Kotlin/JVM หรือ Java และ Kotlin Multiplatform บนหกแพลตฟอร์ม จุดที่ต้องพิสูจน์คือ Unicode เวอร์ชันและการตรวจ Raw, regex fullmatch และพิกัดหลักฐานหลัง NFC, packaging ตาม ABI และสิทธิ์รับข้อมูลของแอป [Feasibility Research และแผน PoC](docs/cross-platform-feasibility.md)
- **หลักฐานในเครื่อง** `python3 -B -` บน CPython 3.14.8 / macOS 27.2.1 arm64 ยืนยัน UCD 16.0.0, Regression ตัวอย่าง 24/24 และ Development Set 32 ตัวอย่างพร้อม SHA-256 เดิม (Exit `0`) ตรวจเอกสารและ SHA-256 ของไฟล์เดิมในขอบเขตแล้ว Runtime และ Tests ตรงเดิม จึงใช้ข้อยกเว้นงานเอกสารของ TASK-016-R3 สำหรับ Full Suite ผลนี้เป็น Feasibility Research โดยผลทดสอบ Native และ Benchmark ยังรอ PoC
- **ไฟล์** เพิ่ม `docs/cross-platform-feasibility.md` และอัปเดต `DESIGN.md` ขั้นถัดไปให้ Owner ทบทวนแล้วอนุมัติขอบเขต PoC และอุปกรณ์ ใช้ความเทียบเท่าด้านพฤติกรรมเป็น Mandatory Gate ก่อนเปรียบเทียบประสิทธิภาพ ภาษาสำหรับ Production, Production Input Length, Regex Budget และ Manual Review ของ TASK-012 ยัง Pending

### H-064 — `feat/v0.1-interactive-terminal-chat` / TASK-016-R4

- วันที่ 2026-11-30 · `READY_FOR_OWNER_FINAL_GATE` · Owner จะรัน Final Quality Gate ใน Checkout จริงก่อน Commit · Remote CI และ Merge รอหลักฐาน
- **หลักฐานที่ใช้อ้างอิง** Owner ระบุ Base HEAD `9914525` อนุมัติ Banner FIGlet Slant สีขาว และทดลอง Terminal Chat กับ Feedback Export บน macOS ผล Full Suite จาก Checkout จริง **191/191 ใน 1.051 วินาที** ตาม H-063 และ R3 ตรวจ Regression ตัวอย่างผ่าน 24/24 R4 ใช้ผล Full Suite ของ Owner ตามข้อยกเว้นงานเอกสาร
- **Documentation Consistency** ตรวจ Markdown 16 ไฟล์ เทียบ README กับ Engine, CLI, Schema v1, dependency pins และหลักฐานประเมิน คงรายงาน TASK-012 ที่มีผล Intent และ Contract อัตโนมัติ 32/32 โดย Manual Review Pending 32/32 คง Regression Specification ฐาน R6 ตาม SHA-256 ของตัวประเมิน และชี้แจง path `format_only` ในเอกสารปัจจุบัน เพิ่ม Closing Gate ใน AGENTS.md และบันทึก Roadmap หลัง TASK-016 เป็นข้อเสนอ
- **Markdown Integrity** พบ U+27E7 ทั้ง 216 ตำแหน่งในไฟล์ต้นฉบับ `docs/cross-platform-feasibility.md` แก้เฉพาะตัวปิด inline code และเปลี่ยนช่องว่างท้ายบรรทัดเดิมสองบรรทัดใน §4 เป็น backslash ตรวจ UTF-8, fences, inline code, tables, Mermaid แบบ static, relative links/anchors และ trailing whitespace ผ่านด้วย `python3 -B -` (Exit `0`)
- **ตรวจคู่มือและ Runtime** เปิด `python3 -B run_chat.py` และ `python3 -B -m run_chat` จาก `.venv` บน macOS 27.2.1 arm64 / CPython 3.14.8 ผ่าน PTY 2/2 รวม `/help` และ `/exit` (Exit `0`) รันตัวอย่าง Engine ใน README และตรวจ `bash -n` กับ 3 บล็อกผ่าน ส่วน PowerShell ตรวจเฉพาะข้อความคำสั่ง ระบบ Python ที่ขาด `prompt_toolkit` ให้ข้อความตามคู่มือ (Exit `1` ตามคาด) ตรวจ `pip check` ผ่าน (Exit `0`) ตัวตรวจ metadata ผ่านด้วย pins 3.0.53 กับ 0.9.5 หลังแก้ข้อคาดหมายเดิมให้ตรงกับ constraint `wcwidth>=0.1.4` การทดสอบ `tests.test_foundation.FoundationTests.test_project_documents_are_readable_as_utf8` ผ่าน 1/1 (Exit `0`)
- **Integrity** เทียบ SHA-256 ก่อนและหลังด้วย `python3 -B -` (Exit `0`) Runtime 15 ไฟล์ Tests 22 ไฟล์ เครื่องมือ 7 ไฟล์ Datasets 6 ไฟล์ Reports 5 ไฟล์ และ Feedback Schema ตรงเดิม ประวัติ H-001–H-063 ตรงเดิม Development Set มี 32 ID ไม่ซ้ำ SHA-256 `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed`
- **ไฟล์ R4** `README.md`, `DESIGN.md`, `AGENTS.md`, `docs/cross-platform-feasibility.md`, `docs/v0.1-behavior.md`, `docs/v0.1-candidate-resolver-analysis.md`, `docs/v0.1-development-evaluation-plan.md` และ `docs/v0.1-thai-language-analysis.md`
- **Selective Staging R1–R4 จาก H-059–H-064** รวม 14 ไฟล์ ได้แก่ไฟล์ R4 ทั้ง 8 ไฟล์ รวมกับ `.gitignore`, `requirements-chat.txt`, `run_chat.py`, `terminal_feedback.py`, `docs/feedback-schema-v1.json` และ `tests/test_run_chat.py`
- **งานถัดไป** หลัง Owner Final Gate เสนอ PyBot Capability Gap Analysis เพื่อกำหนดขอบเขต Thai NLU และ in-memory Session ตามหลักฐาน Windows และ Linux Terminal Chat ยัง `NOT_TESTED` Native PoC, Benchmark และภาษาสำหรับ Production ยังรอการตัดสินใจและการทดลอง

### H-065 — `research/pybot-capability-gap` / TASK-017-R1

- 2026-12-01 · `PYBOT_CAPABILITY_GAP_RESEARCH_READY_FOR_REVIEW` · ขอบเขตเอกสารและ Static Analysis
- Owner ยืนยัน TASK-016 ผ่าน Remote CI และ Merge แล้วที่ commit `74d0a516e163f46a5df110a7ee41d8a4a7f44703` พร้อม Full Suite ก่อน Merge **191/191 ใน 1.095 วินาที** หลักฐานนี้แยกจากผลที่บันทึกใน H-063–H-064 ส่วน TASK-017-R1 รอ Owner Review และหลักฐาน CI / Merge ของงานนี้
- ตรวจ public source ของ PyBot ที่ `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ตาม TASK-001 พบการจำ fact และ count การอ่าน context และคำนวณจากข้อมูลเดิมเฉพาะรูปแบบ ข้อสังเกตเรื่องขนมของ Owner ยังไม่ยืนยันด้วยซอร์สหรือผลรัน เสนอให้ตกลง Thai NLU, Entity/reference และ multi-turn behavior ก่อนทดลอง Session API แบบ in-memory และคณิตศาสตร์แบบจำกัด Python ยังเป็น Reference Implementation
- ไฟล์ส่งตรวจ `docs/pybot-capability-gap-analysis.md`, `README.md` และ `DESIGN.md` คู่มือยังระบุ Linux และ Windows Terminal Chat เป็น `NOT_TESTED` และคง TASK-012 Manual Review ที่ Pending 32/32 รายการ
- `python3 -B -m unittest -q tests.test_dataset tests.test_regression_spec` ผ่าน **29/29** ใน 0.296 วินาที, Failure 0, Error 0, Skip 0, Exit `0` ใช้ Baseline ของ Owner ตามข้อยกเว้น TASK-017-R1 สำหรับ Full Suite
- ตรวจ SHA-256 ก่อนและหลังด้วยสคริปต์ Python 3.14.8 ที่รันด้วย `-B` (Exit `0`) สร้าง manifest ต่อกลุ่มด้วยบรรทัด `SHA-256 ของไฟล์ + ช่องว่างสองตัว + พาธ POSIX จาก Root + LF` เรียงตามพาธแล้ว hash UTF-8 ทั้งชุด
  - Runtime และเครื่องมือ 23 ไฟล์ใน `thai_ai/`, `scripts/`, `run_chat.py`, `terminal_feedback.py` และ `requirements-chat.txt` ตรงเดิมที่ `48a849bde50331a117cd2a7a3c6fe5623888b4db6cbeabbf81a984f531a10997`
  - Tests 22 ไฟล์ตรงเดิมที่ `9195eede5e94f76cc6ead6603daa2f90125e028a28052dd53cdf25bcbab4c9a2` ทั้งสองกลุ่มนับเฉพาะ source/config และข้าม bytecode cache
  - Datasets 6 ไฟล์ตรงเดิมที่ `d95eba6852d4008dca2d5f696a54b2bab4fa9d43aeea662a064add0051dfe0ec` อ่าน JSON แบบ strict ผ่าน 6/6 และ hash ของ inputs ที่ Official Evaluator ตรึงไว้ผ่าน 6/6
- ตรวจเอกสารแบบ static (Exit `0`) UTF-8 และ fences 17 ไฟล์ ลิงก์ relative รวม anchors 321 รายการ และไฟล์หรือช่วงบรรทัดอ้างอิงซอร์ส PyBot ใน archive 40 รายการ H-001–H-064 ตรง byte-for-byte ตรวจคู่มือเทียบ CLI และ pins ตรวจ `bash -n` ผ่าน 3/3 และรันตัวอย่าง Python ใน README ผ่านทั้งสอง assertions (Exit `0`)
- งานถัดไปที่เสนอคือ Owner Review กรณีศึกษาไทยและกติกาอัปเดต State ใน [รายงาน](docs/pybot-capability-gap-analysis.md) เพื่อกำหนดขอบเขตและ Expected Results ก่อนเริ่มงานถัดไป

### H-066 — `research/pybot-capability-gap` / TASK-017-R2

- 2026-12-01 · `MULTI_TURN_BEHAVIOR_DESIGN_READY_FOR_OWNER_REVIEW` · งานวิจัยและออกแบบพฤติกรรม
- ใช้ข้อค้นพบแบบ static จาก R1 ประกอบการออกแบบกรณี A–K ตามภาษาไทยและข้อจำกัดด้าน State กรณีขนมของ PyBot ยังเป็น Owner Observation ข้อเสนอขั้นต่ำคือจำชื่อผู้ใช้หนึ่งค่าต่อ Session ใน RAM ผ่าน API แยก ส่วนการคำนวณที่ยังไม่ยืนยันเหตุการณ์เสนอให้คง State และส่งทางเลือกคำตอบให้ Owner ตัดสิน [Thai Multi-turn Behavioral Design](docs/v0.1-multi-turn-behavior-design.md)
- ไฟล์ส่งตรวจ `docs/v0.1-multi-turn-behavior-design.md`, `DESIGN.md` และ `README.md` Manual Review TASK-012 ยัง Pending 32/32 ส่วน Linux และ Windows Terminal Chat ยัง `NOT_TESTED`
- ใช้ Full Suite 191/191 จาก Owner Gate ของ TASK-016 ตามข้อยกเว้น TASK-017-R2 ผล Targeted Tests 29/29 เป็นของ R1 ตาม H-065 รอบ R2 ใช้ `python3 -B -` (Exit `0`) ตรวจ SHA-256 แบบ manifest ตาม H-065 ตรงเดิมทั้ง Runtime/เครื่องมือ 23 ไฟล์ Tests 22 ไฟล์ และ Datasets 6 ไฟล์ อ่าน JSON แบบ strict ผ่าน 6/6 และ H-001–H-065 คงเดิมทุกไบต์
- Documentation Consistency ตรวจ UTF-8 และ fences 18 ไฟล์ ลิงก์ relative และ anchors 333 รายการ พร้อมตาราง State A–K ตรวจคำสั่ง Bash ใน README ด้วย `bash -n` ผ่าน 3/3 และรันตัวอย่าง Python ผ่านทั้งสอง assertions (Exit `0`)
- งานถัดไปที่เสนอให้ Owner อนุมัติกรณี Mandatory สัญญา State/API และกติกาเมื่อชื่อใหม่ขัดกับค่าเดิมก่อนเริ่ม Implementation สถานะ Remote CI และ Merge รอหลักฐานจาก Owner

### H-067 — `research/pybot-capability-gap` / TASK-017-R3

- 2026-12-01 · `SESSION_BEHAVIOR_CONTRACT_READY_FOR_FINAL_REVIEW` · เอกสารและการออกแบบพฤติกรรม
- Reviewer เห็นชอบ Stateless Transition API แยกจาก `process_text()` และรายงานว่าไม่พบ U+27E7 ในเอกสาร R1/R2 ใช้ MT-A/B/C/I/J/K เป็นฐาน Mandatory สำหรับชื่อหนึ่งค่าต่อ Session กำหนดการคงชื่อเมื่อ conflict การอ้างแหล่งที่มาของ fact และการตรวจ generation ก่อน commit หลัง Reset [Session Behavioral Contract](docs/v0.1-multi-turn-behavior-design.md#task-017-r3--session-behavioral-contract)
- MT-D ถึง MT-H อยู่ในขั้นสำรวจ MT-E2 ให้ตอบแบบมีเงื่อนไขเมื่อข้อมูลครบและคงยอด ส่วนที่ข้อมูลขาดให้ถามเพิ่ม บันทึกเหตุผลที่ต่างจากข้อเสนอ R1 กรณี B โดยคงรายงาน R1 และค่า Expected Behavior ในบันทึก R2 เดิม
- ไฟล์ส่งตรวจ `docs/v0.1-multi-turn-behavior-design.md`, `DESIGN.md` และ `README.md` Manual Review TASK-012 ยัง Pending 32/32 ส่วน Linux และ Windows Terminal Chat ยัง `NOT_TESTED`
- `python3 -B -m unittest -q tests.test_validation tests.test_normalization tests.test_result tests.test_engine tests.test_dataset tests.test_regression_spec` ผ่าน 55/55 ใน 0.316 วินาที Failure 0, Error 0, Skip 0, Exit `0` Full Suite อ้างอิง Owner Gate ของ TASK-016 ที่ผ่าน 191/191 ใน 1.095 วินาที รอบนี้เว้นคำสั่ง Full Suite เพราะ `tests.test_development_runner` ส่งบางคำสั่งต่อไปยัง Git จริง
- Final Audit ด้วย `python3 -B -` (Exit `0`) ค่า SHA-256 แบบ manifest ตาม H-065 ตรงก่อนและหลังสำหรับ Runtime/เครื่องมือ 23 ไฟล์ Tests 22 ไฟล์ และ Datasets 6 ไฟล์ อ่าน Dataset JSON แบบ strict ผ่าน 6/6 รักษา H-001–H-066, R1, เนื้อหาเดิม R2 และ Behavioral/Regression Specification ตาม hash ก่อนงาน
- ตรวจ Markdown 18 ไฟล์และลิงก์ภายในพร้อม anchors 344 รายการ ตรวจตาราง R3 และตัวอย่าง Unicode span/เพดานชื่อ ไม่พบ U+27E7 หรือ trailing whitespace ในไฟล์ที่แก้ ตรวจ pins, `bash -n` ผ่าน 3/3 และตัวอย่าง Python ใน README ผ่านทั้งสอง assertions รอบแรกสคริปต์ audit ตัดย่อหน้าเกริ่น R2 ออกจากการเทียบ hash จึงได้ Exit `1` แก้ตำแหน่งแบ่งแล้วตรวจซ้ำผ่านโดยไม่แก้ข้อความ R2
- งานถัดไปที่เสนอให้ Owner ตรวจกรอบภาษาและกรณีทดสอบ อนุมัติรายละเอียด API/error และถ้อยคำตอบก่อนเริ่ม Name Memory กำหนด Reset ในระดับ API ก่อน ส่วนการเชื่อม CLI รอขอบเขตแยก Remote CI และ Merge ของ Branch นี้รอหลักฐานจาก Owner

### H-068 — `research/pybot-capability-gap` / TASK-017-R4

- 2026-12-01 · `PYBOT_REPOSITORY_ARCHITECTURE_AUDIT_READY_FOR_REVIEW` · Research and documentation only
- GitHub REST API ระบุ `main` ที่ `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ตรง R1 ค่า SHA-256 ของ archive ตรงเดิม ตรวจ tree/blob 537/537, AST Python 530/530 และอ่าน implementation เฉพาะเส้นทางใน 49 ไฟล์ พบการถามกลับและบอกแหล่งข้อมูลตามขอบเขต การถอนชื่อที่มี State ค้าง และ knowledge cards ตามช่องทาง/ช่วงเหตุการณ์ การทดสอบและ benchmark ของ PyBot เป็นหลักฐานจากซอร์สและรายงาน upstream รอบนี้ไม่ได้รัน [รายงาน R4](docs/pybot-repository-architecture.md)
- เพิ่ม Continuous Reference Research Policy ใน `AGENTS.md` ให้ตรวจเฉพาะ subsystem ที่เกี่ยวข้อง ใช้แหล่งวิชาการประกอบและตรวจด้วย Behavioral Specification ของโครงการ
- ไฟล์ R4 คือ `docs/pybot-repository-architecture.md`, `AGENTS.md`, `DESIGN.md` และ `README.md` รายการสะสม R1–R4 รวม 6 ไฟล์ โดยเพิ่ม `docs/pybot-capability-gap-analysis.md` กับ `docs/v0.1-multi-turn-behavior-design.md` จากรอบก่อน Manual Review TASK-012 ยัง Pending 32/32 และ Linux/Windows Terminal Chat ยัง `NOT_TESTED`
- `python3 -B -m unittest -q tests.test_dataset tests.test_regression_spec` ผ่าน 29/29 ใน 0.305 วินาที, Failure 0, Error 0, Skip 0, Exit `0` ใช้ Baseline Full Suite จาก TASK-016 Owner Gate ตามข้อยกเว้น R4
- Final Audit ด้วย `python3 -B -` (Exit `0`) ค่า SHA-256 แบบ manifest ตาม H-065 ตรงก่อนและหลังสำหรับ Runtime/เครื่องมือ 23 ไฟล์ Tests 22 ไฟล์ และ Datasets 6 ไฟล์ อ่าน JSON แบบ strict ผ่าน 6/6 Development Set มี 32 ID ไม่ซ้ำและแบ่ง 8 Intent ประเภทละ 4 ผล hash ของ R1–R3, V0.1 specifications และประวัติ H-001–H-067 ตรงเดิม
- ตรวจ Markdown 19 ไฟล์ ลิงก์ภายในและ anchors 375 รายการ และเป้าหมายพาธ/บรรทัดของซอร์ส pinned 63 รายการ ตรวจรายชื่อโมดูล 109/109 และ coverage paths 49 รายการ ตรวจ `bash -n` ผ่าน 3/3 กับตัวอย่าง Python ใน README ผ่านทั้งสอง assertions (Exit `0`)
- งานถัดไปให้ Owner ตรวจ audit และ Final Review ของ Name Memory ใน R3 ก่อนเปิด Implementation แนวทดลองเพิ่มเติมยังเป็นข้อเสนอ Remote CI และ Merge ของ Branch รอหลักฐานจาก Owner

### H-069 — `research/pybot-capability-gap` / TASK-017-R5

- 2026-12-01 · `ADAPTIVE_BANNER_READY_FOR_OWNER_FINAL_GATE` · Owner อนุมัติรูปทรงเดิมและอนุญาตให้ปรับสีใน CLI เป็นข้อยกเว้นของ TASK-017
- `run_chat.banner()` ส่ง FIGlet Slant ด้วย style ว่าง และส่งชื่อกับเวอร์ชันด้วย style `bold` ผ่าน `print_formatted_text` ของ prompt_toolkit 3.0.53 ทั้งแบบเต็มและแบบย่อจึงใช้ default foreground ของ Theme การ reset attributes ของ renderer จำกัดสไตล์ไว้ที่การพิมพ์แต่ละครั้ง ASCII Art ตรงเดิมทุกไบต์รวม newline ที่ขอบ รูปแบบแสดงผลและเกณฑ์ 100 คอลัมน์คงเดิม
- Test-first ก่อนแก้ CLI ใช้ `python3 -B -m unittest -v` กับ Banner tests สอง methods ได้ 3 failures รวม subtests ที่ความกว้าง 99 และ 80 เพราะ style เดิมเป็น `ansiwhite` (Exit `1`) หลังแก้ `python3 -B -m unittest -v tests.test_run_chat` ผ่าน **17/17** ใน 0.029 วินาที, Failure 0, Error 0, Skip 0, Exit `0` รวม `/reset`, Consent `y/n` และ Feedback Export ด้วยข้อมูลสมมติ
- `.venv/bin/python -B -` เปิด `run_chat.py` และ `-m run_chat` ผ่าน PTY บน macOS 27.2.1 arm64 / CPython 3.14.8 ตรวจ 100, 99 และ 80 คอลัมน์พร้อม `/reset` และ `/exit` ผ่าน 3/3 subprocess Exit `0` ตรวจ default foreground และไม่มีสีพื้นหลังที่กำหนดสำหรับ Banner ชื่อและเวอร์ชันยังหนา พรอมต์สีเขียว ป้ายคำตอบสีฟ้า และข้อความคำตอบเป็นสีเริ่มต้น ไม่มี OSC background query ผลนี้ตรวจ ANSI ยังไม่ใช่การยืนยันสีที่มองเห็นบน Dark/Light/Custom Theme Linux และ Windows Terminal Chat ยัง `NOT_TESTED`
- เปลี่ยน `run_chat.py`, `tests/test_run_chat.py`, `README.md` และ `DESIGN.md` ใน R5 ไฟล์สะสม R1–R5 รวม **8 ไฟล์** โดยอีกสี่ไฟล์คือ `AGENTS.md`, `docs/pybot-capability-gap-analysis.md`, `docs/v0.1-multi-turn-behavior-design.md` และ `docs/pybot-repository-architecture.md`
- Documentation Consistency ด้วย `python3 -B -` (Exit `0`) ตรวจ UTF-8, Markdown fences, trailing whitespace และลิงก์ภายในพร้อม anchors 376 รายการใน Markdown 19 ไฟล์ เทียบคู่มือกับ CLI และ dependency pins ตรวจ `bash -n` ผ่าน 3/3 ตัวอย่าง Python ผ่านทั้งสอง assertions และ `.venv/bin/python -B -m pip check` ผ่าน (Exit `0`) Manual Review TASK-012 ยัง Pending 32/32 ส่วน Cross-platform ยังคงอยู่ในขั้น Feasibility
- SHA-256 ก่อนและหลังตรงสำหรับ Core, เครื่องมือ, Feedback และ pins 22 ไฟล์, Tests นอก `test_run_chat.py` 21 ไฟล์ และ Datasets 6 ไฟล์ ข้อมูล JSON อ่านแบบ strict ผ่าน 6/6 Development Set ยังมี 32 ID ไม่ซ้ำ Hash ของ Feedback Schema, Regression/Behavioral Specification, R1–R4, AGENTS.md และ H-001–H-068 ตรงเดิม
- งานถัดไปให้ Owner ตรวจสีบน Terminal จริงและรัน `python3 -B -m scripts.run_tests` ใน Checkout ก่อน Commit เพราะ Full Suite เรียก Git ทางอ้อม Remote CI และ Merge รอหลักฐานจาก Owner ส่วน Name Memory ยังรออนุมัติกรอบภาษา API, Error Contract และถ้อยคำตอบ

### H-070 — `feat/v0.1-session-memory` / TASK-018-R1

- 2026-12-01 · `THAI_NAME_MEMORY_RESEARCH_READY_FOR_OWNER_REVIEW` · Research and documentation only
- Owner ยืนยัน TASK-017 ผ่าน CI และ Merge ที่ commit `58ae217a73744e529d2c96ba5aea5510bced2fba` พร้อม Full Suite ก่อน Merge **191/191 ใน 2.449 วินาที** ใช้เป็น Baseline ของงานเอกสารรอบนี้ Full Suite เรียก Git ทางอ้อมจึงไม่รันซ้ำตามขอบเขตที่ Owner กำหนด
- ตรวจ Name Memory จาก snapshot PyBot `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` ที่ SHA-256 ตรงหลักฐานเดิม PyBot เขียนชื่อก่อน arbitration การรับชื่อสั้นพึ่งตัวบอก pending กับถ้อยคำจากรอบก่อน และการถอนชื่อคงข้อมูลในหลักฐานและประวัติ รอบนี้ศึกษาแบบ static [Thai Name Memory Research](docs/v0.1-name-memory-research.md)
- เสนอให้ใช้ full-span สำหรับกรอบภาษาไทย ตรวจชื่อหลัง NFC และคง State เมื่อค่าขัดแย้งจนกว่าจะได้รับประโยคแก้ไขเต็ม รักษา Stateless Transition API แยกจาก `process_text()` และขอบเขต RAM-only รายละเอียดกรอบภาษา ชุดอักษร คำลงท้าย การถอนชื่อ API, errors, evidence และถ้อยคำเป็นข้อเสนอสำหรับ R2
- `python3 -B -m unittest -q tests.test_dataset tests.test_regression_spec` ผ่าน **29/29** ใน 0.297 วินาที, Failure 0, Error 0, Skip 0, Exit `0` ตรวจ SHA-256 ก่อนและหลังของ Runtime/เครื่องมือ 23 ไฟล์ Tests 22 ไฟล์ และ Development/Regression Datasets 6 ไฟล์ตรงเดิม Development Set คง 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4
- Closing Gate ด้วย `python3 -B -` (Exit `0`) ตรวจ Markdown 20 ไฟล์ ลิงก์ภายใน 400 จุด และช่วงซอร์ส PyBot 42 ช่วงใน 17 ไฟล์ที่ digest ตรง manifest ตัวอย่าง Bash ใน README ผ่านการตรวจ syntax 3/3 และตัวอย่าง Python ผ่านทั้งสอง assertions Manual Review TASK-012 ยัง Pending 32/32, Linux และ Windows Terminal Chat ยัง `NOT_TESTED` ส่วน Cross-platform อยู่ในขั้น Feasibility
- ไฟล์ที่เปลี่ยนคือ `docs/v0.1-name-memory-research.md`, `DESIGN.md` และ `README.md` งานถัดไปให้ Owner ตรวจ Decision Table ใน R2 ก่อนเปิด Implementation ส่วน CI/Merge ของ TASK-018 ยังไม่มีหลักฐาน

### H-071 — `feat/v0.1-session-memory` / TASK-018-R2

- 2026-12-01 · `NAME_MEMORY_CONTRACT_READY_FOR_OWNER_APPROVAL` · Documentation and contract design only
- ใช้หลักฐาน PyBot static จาก H-070 และตรวจจุดที่เกี่ยวกับการอ่านชื่อ provenance การถามกลับ การถอน และ lifecycle เสนอกรอบภาษา รูปชื่อ การคุ้มกันการเขียน และ exact Thai templates ที่รักษา Mandatory MT-A/B/C/I/J/K จาก TASK-017
- [Name Memory Contract](docs/v0.1-name-memory-contract.md) เสนอ `thai_ai.session` รวม `new_session`, `transition` และ `reset_session` พร้อม immutable State/Result/Evidence, validation errors, atomic commit และการกันผลอ่าน/เขียนที่ stale. `process_text()`, `Result` และ 8 Intent เดิมตามสัญญา
- `python3 -B -m unittest -q tests.test_dataset tests.test_regression_spec` ผ่าน **29/29** ใน 0.297 วินาที Failure 0, Error 0, Skip 0, Exit `0` ใช้ Full Suite **191/191** ของ TASK-017 จาก Owner เป็น Baseline ไม่รันชุดที่เรียก Git ทางอ้อม
- Closing Gate ตรวจ SHA-256 ของ Runtime/เครื่องมือ 23 ไฟล์, Tests 22 ไฟล์, Datasets 6 ไฟล์ก่อนและหลังตรงเดิม ตรวจ Development Set 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4 ตรวจ Markdown 21 ไฟล์ ลิงก์ภายใน 412 จุด และพาธ/ช่วง PyBot 12 ช่วงใน 9 ไฟล์ด้วย `python3 -B -` (Exit `0`) ตรวจตัวอย่าง Bash ใน README ผ่าน syntax 3/3 และตัวอย่าง Python ผ่านทั้งสอง assertions. Manual Review TASK-012 ยัง Pending 32/32
- เปลี่ยน `docs/v0.1-name-memory-contract.md`, `DESIGN.md` และ `README.md` รายละเอียดกรอบภาษา ชื่อคร่อม/อักษร Latin, API/errors/evidence, ถ้อยคำ และชุด Expected Results รอ Owner อนุมัติก่อนเริ่ม Test-first ใน R3; CLI และ Feedback History คงพฤติกรรมเดิม ยังไม่มีหลักฐาน CI/Merge ของ TASK-018

### H-072 — `feat/v0.1-session-memory` / TASK-018-R2.1

- 2026-12-01 · `NAME_MEMORY_CONTRACT_REFINED_READY_FOR_TEST_FIRST` · Reviewer เห็นชอบ Stateless Transition API และ Immutable State และรายงานว่าตรวจช่วงหลักฐาน 11 รายการในงานก่อนหน้าตรงสัญญา
- [ร่าง R2.1](docs/v0.1-name-memory-contract.md) กำหนดขอบเขตชื่อคร่อมและ guard คำท้ายแบบจำกัด เปลี่ยน X11/N03b รูปไม่คร่อมเป็น CLARIFY พร้อมคู่รูปคร่อมและ exact Thai templates. C1 คง State แต่ใช้ DELEGATED แทนการตอบรับชื่อเพื่อนเฉพาะ ตรวจ V0.1 ได้ UNKNOWN/no_match และแยกผลสังเกตจาก regression oracle. เก็บ [ร่าง R2 เดิม](docs/v0.1-name-memory-contract-r2-draft.md) ตรงทุกไบต์
- คง `thai_ai.session`, signatures, typed records และ error/evidence ของ R2. Caller ดูแล authorization, ordering, commit และการเผยแพร่คำตอบ API ไม่มี deduplication หรือหลักประกัน exactly-once; R3 ใช้ Caller Test Harness ตรวจ stale โดยไม่สร้าง production Session Manager
- `python3 -B -m unittest -q tests.test_dataset tests.test_regression_spec` ผ่าน **29/29** ใน 0.147 วินาที Failure 0, Error 0, Skip 0, Exit `0`. ใช้ Full Suite 191/191 จาก TASK-017 เป็น Baseline เพราะชุดเต็มเรียก Git ทางอ้อม
- ตรวจ Unicode code-point spans ด้วย `python3 -B -` (Exit `0`) ผ่าน **52 รายการใน R2.1** และ 35 ในร่าง R2 ยืนยันขอบ 63/64/65 และไม่พบ U+27E7. Closing Gate ตรวจ Markdown 22 ไฟล์ ลิงก์ภายใน 428 จุด และ trailing whitespace ในไฟล์ที่ส่งมอบด้วย `python3 -B -` (Exit `0`). SHA-256 ก่อนและหลังของ Runtime/เครื่องมือ 23 ไฟล์ Tests 22 ไฟล์ Datasets 6 ไฟล์ตรงเดิม Development Set 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4. Manual Review TASK-012 ยัง Pending 32/32
- เปลี่ยนเอกสารสัญญาปัจจุบัน เพิ่มสำเนาร่าง R2 และอัปเดต README กับ DESIGN. งานถัดไป Owner อนุมัติผลต่าง X11/N03b, แนว C1, templates และ Expected Results ก่อน R3; Session Memory ยัง Proposed

### H-073 — `feat/v0.1-session-memory` / TASK-018-R3

- 2026-12-01 · `SESSION_STATE_FOUNDATION_READY_FOR_NAME_MEMORY_IMPLEMENTATION` · Owner อนุมัติ R2.1 เป็น oracle ของ R3. เพิ่มนโยบาย Natural Thai AI ใน AGENTS.md และ DESIGN.md เพื่อขยายความครอบคลุมตามหลักฐาน ขอบเขตภาษาในรอบแรกเป็น implementation boundary
- **Test-first RED** ก่อนเพิ่ม Runtime ใช้ `python3 -B -m unittest -q tests.test_session_foundation` และคำสั่งเดียวกันสำหรับ `tests.test_session_name` ได้ 15 และ 11 tests ตามลำดับ Failure 15 และ 11, Error 0, Skip 0, Exit `1` ทั้งคู่ ชุดทดสอบโหลดได้และรายงานว่าขาด public module `thai_ai.session`
- **Foundation GREEN** `thai_ai.session` เพิ่ม immutable nested records, enums/errors, built-in type checks, metadata, canonical name/provenance และ Raw Input validation. `new_session()` และ `reset_session()` คืน snapshot ใหม่. `transition()` ตรวจ request ตามลำดับแล้วแจ้งงาน R4 ด้วย `NotImplementedError` สำหรับ input ที่ valid. Caller Test Harness ใช้ผลจำลองตามสัญญาเพื่อแยก ordering, commit, isolation, reset/close และการไม่เผยแพร่ผล stale. Foundation **15/15** ใน 0.004 วินาที (Exit `0`, Failure 0, Error 0, Skip 0)
- **Name Behavior RED** 11 methods ยังรอ R4 รอบแรกหลังเพิ่ม Foundation พบ 175 failures ที่ขาด Name Transition ระหว่างเพิ่ม X01 แบบไม่ลงท้ายพบ 1 fixture error และ 169 failures จากการขาด implementation แก้เฉพาะฟิลด์ว่างใน test tuple คงผลคาดหวังตาม R2.1 รอบตรวจสุดท้าย `python3 -B -m unittest -q tests.test_session_name` ได้ 11 methods และ 177 failures รวม subtests จาก Name Transition ที่ยังไม่ implement, Error 0, Skip 0, Exit `1`
- **Regression** `python3 -B -m unittest -q` กับโมดูลเดิม 18 โมดูล ยกเว้น `tests.test_development_runner` ผ่าน **179/179** ใน 0.464 วินาที (Exit `0`, Failure 0, Error 0, Skip 0). Full Suite **191/191** จาก TASK-017 เป็น baseline ชุดเต็มปัจจุบันยังมี Name Behavior RED และชุด runner เรียก Git ทางอ้อม รอ R4 และ Owner gate ก่อน Commit
- ใช้ผลอ่าน PyBot จาก TASK-017 และ TASK-018-R1/R2 สำหรับ provenance และการแยก read/write, extraction, transition และ response. Name inspection ใน R3 ตรวจค่าของ fact ใน snapshot แยกจากภาษา เช่นค่าหลายช่วงใน State ผ่าน validation หลังเขียนจากรูปคร่อมได้ คงสัญญาเดิมและไม่เพิ่มตัวจำแนกใน R3
- **Closing Gate** `python3 -B -` (Exit `0`) ตรวจ syntax 3/3, public signatures 3/3, exact templates ใน test fixtures 13/13, Markdown 22 ไฟล์ และลิงก์/anchors 432 จุด ไม่มี trailing whitespace ในไฟล์ที่แก้ ตรวจ SHA-256 ของ Runtime และ Tests เดิม กับ Datasets 6 ไฟล์ตรง baseline และ Development Set ยังมี 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4. Manual Review TASK-012 ยัง Pending 32/32
- ไฟล์ `thai_ai/session.py`, `tests/test_session_foundation.py`, `tests/test_session_name.py`, `AGENTS.md`, `README.md` และ `DESIGN.md`. งานถัดไป R4 เพิ่ม name recognition/transition, exact responses และ output validation ตาม R2.1

### H-074 — `feat/v0.1-session-memory` / TASK-018-R4

- 2026-12-01 · `NAME_MEMORY_IMPLEMENTATION_READY_FOR_EVALUATION` · เพิ่ม Name Memory ตาม [R2.1](docs/v0.1-name-memory-contract.md) แยกการอ่านกรอบภาษา/ชื่อ การตัดสิน fact และการสร้างคำตอบ คง `process_text()`, `Result` และ 8 Intent เดิม
- ทวนหลักฐาน PyBot จาก R1/R2 เพื่อใช้หลักแยก extraction/storage/retrieval/response ในระบบของเรา ตัวอ่านภาษาไม่แตะ State. ผลลัพธ์ตรวจช่วง Matching Text และ provenance ก่อนส่ง Caller ผู้ใช้ชื่อหลายช่วงต้องคร่อมค่าในกรอบเขียนเพื่อแยกชื่อจากข้อความต่อท้าย
- **RED → GREEN** Name Behavior จาก 11 methods, 177 failures รวม subtests (Exit `1`; H-073 และ baseline R4) เป็น **11/11 เดิมผ่าน และเพิ่ม Caller integration 4/4**. Foundation **15/15**, รวม `python3 -B -m unittest -q tests.test_session_foundation tests.test_session_name` **30/30** ใน 0.010 วินาที · Regression เดิม 18 โมดูล **179/179** ใน 0.462 วินาที ทั้งสอง Exit `0`, Failure 0, Error 0, Skip 0. ผลรวมเป็นชุดไม่เรียก Git ส่วน Full Suite ใน Checkout รอ Owner
- **Closing Gate** `python3 -B -` (Exit `0`) ตรวจ span จาก NFC แยกจาก Runtime 52 รายการและตรวจผล Runtime ตรงกัน 104 ครั้งบน State ว่างและ State มีชื่อ รวมขอบ 63/64/65. Python syntax 47/47, Markdown 22 ไฟล์, ลิงก์/anchors 454 จุด และตัวอย่าง Python ใน README ผ่านทั้งสองชุด SHA-256 ของ Datasets คุ้มครอง 6/6 ตรงเดิม Development Set มี 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4. Oracle เดิมและเนื้อหา Name Behavior tests จาก R3 คงเดิม
- เพิ่ม [Development Progress](#development-progress) ตามหลักฐาน Owner และปรับ [Concise Documentation](AGENTS.md#concise-documentation) ให้ลิงก์ถึงข้อมูลเดิมและรักษารายละเอียดจำเป็น ขอบเขต Name Memory รุ่นแรกยังจำกัดกรอบชื่อ ภาษาไทย–Latin และคำกำกวมที่ระบุในสัญญา
- อัปเดต `thai_ai/session.py`, `tests/test_session_name.py`, `AGENTS.md`, `DESIGN.md`, `README.md` และ `docs/v0.1-behavior.md` เฉพาะคำอธิบายขอบเขต API. Manual Review TASK-012 ยัง Pending 32/32. งานถัดไปให้ Owner ตรวจผล Full Suite และประเมิน Name Memory ผ่าน API ก่อนตัดสินใจเรื่อง CLI; Merge ยังรอยืนยัน

### H-075 — `feat/v0.1-session-memory` / TASK-018-R5

- 2026-12-01 · `NAME_MEMORY_EVALUATION_READY_FOR_OWNER_FINAL_GATE` · [ผลประเมิน](docs/v0.1-name-memory-evaluation.md) 32 ข้อความ × 2 State พบ 6 ผลเสนอเขียนชื่อผิดเมื่อ State ว่าง และ 6 ผลตีความชื่อผิดแต่คง State เมื่อมีชื่อเดิม ส่วนบทสนทนา 15 Turn ตรวจ State ตรงคาดทุกช่วงและ Caller ทิ้งผลอ่าน/เขียนที่ค้างตอน Reset. ผลประเมินความเป็นธรรมชาติยังรอ Owner
- แก้ record ที่ขาด slot ให้ `transition()` และ `reset_session()` ส่ง `InvalidSessionStateError` ตาม R2.1. RED 1 method / 8 subtest errors (Exit `1`) → GREEN 1 method / 8 subtests (Exit `0`) คง Oracle เดิมและไม่เปลี่ยนกติกาคำลงท้ายหรือกรอบภาษา
- `python3 -B -` กับ unittest ผ่าน **210 methods / 1,375 subtests** ได้แก่ Foundation 12/81, Name 11/176, Caller 8/0, Legacy 179/1,118 (methods/subtests) ทุกกลุ่ม Exit `0`, Failure 0, Error 0, Skip 0. Owner Full Suite คาด **222 methods** รวม Development Runner 12 methods ที่นับด้วย discovery และยังไม่ได้รัน
- Closing Gate ด้วย `python3 -B -` (Exit `0`) ตรวจ Python syntax 47/47, Markdown 23 ไฟล์ ลิงก์ภายใน 461 จุด และตัวอย่าง Python ใน README ทั้งสองชุด SHA-256 ของ Datasets คุ้มครอง 6/6 ตรงเดิม Development Set คง 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4 และตรวจ evidence span ตรงการนับ NFC อิสระ 104 ครั้งบนสอง State รวมขอบ 63/64/65
- ไฟล์ R5 คือ `thai_ai/session.py`, `tests/test_session_foundation.py`, `docs/v0.1-name-memory-evaluation.md`, `README.md` และ `DESIGN.md`. Manual Review TASK-012 ยัง Pending 32/32. งานถัดไปให้ Owner รัน Full Suite และพิจารณากรอบขีดขอบชื่อ/clarification ก่อนขยายเส้นทางเขียน

### H-076 — `feat/v0.1-session-memory` / TASK-018-R5.1

- 2026-12-01 · `NAME_MEMORY_REFINED_READY_FOR_OWNER_FINAL_GATE` · [Amendment R5.1](docs/v0.1-name-memory-contract.md#amendment-r51) บันทึกก่อนเทสต์และ Runtime. แยกคำท้ายและขอบอนุประโยคที่กำกวม คงชื่อภายใน quote ตามขอบผู้ใช้ เพิ่มถามกลับสำหรับ «ใช่» และตอบรับชื่อเพื่อนแบบ read-only รวมหลักฐาน Rule ID และ span
- เทสต์ Name ก่อน Runtime RED 22 methods / 43 failures รวม subtests (Exit `1`). ผลสุดท้ายไม่เรียก Git **217 methods / 1,433 subtests** ได้แก่ Foundation 12/81, Name 18/234, Caller 8/0 และ Legacy 179/1,118. ทุกกลุ่ม Exit `0`, Failure 0, Error 0, Skip 0. Full Suite Owner คาด **229 methods** รวม Development Runner 12 methods ที่นับด้วย discovery เท่านั้น
- [ตรวจซ้ำ R5](docs/v0.1-name-memory-evaluation.md#การตรวจซ้ำ-task-018-r51) 32 ข้อความ × 2 State พบผลเสนอเขียนชื่อผิด **6 → 0**. หกกรณีเดิมขอขีดขอบชื่อและคง State ทั้งสองแบบ ยังมีชื่อที่ไม่ถูกเสนอ 6 กรณีตาม Expected Meaning เดิม บทสนทนา 15 Turn ตรง State ทุก Turn และการตอบชื่อเพื่อนอ้างเฉพาะข้อความปัจจุบัน
- ทวน PyBot แบบ static เฉพาะ reading, normalization guards, short answers และ reply selection ใช้เป็นเหตุผลแยกความหมายออกจากสิทธิ์เขียน ส่วน context แบบระบุชนิดและการเลือก template แบบ deterministic เป็นแนวทางอนาคต. Manual Review TASK-012 Pending 32/32
- Closing Gate `python3 -B -` (Exit `0`) ตรวจ syntax 47/47, Markdown 23 ไฟล์และลิงก์ภายใน 467 จุด. SHA-256 ของ Datasets คุ้มครอง 6/6 ตรงเดิม Development Set มี 32 ID ไม่ซ้ำ 8 Intent ประเภทละ 4. เนื้อหา R2.1 ก่อน amendment และผล R5 ก่อนตรวจซ้ำตรงทุกไบต์
- แก้ `thai_ai/session.py`, `tests/test_session_name.py`, `docs/v0.1-name-memory-contract.md`, `docs/v0.1-name-memory-evaluation.md`, `README.md` และ `DESIGN.md`. งานถัดไป Owner รัน Full Suite ใน Checkout และทบทวนขอบเขต Context-aware Conversation ก่อนเริ่มงานถัดไป

### แบบบันทึกผล Branch (คัดลอกเมื่อเริ่มงาน ไม่ใช่ผลจริง)

```markdown
### H-XXX — `<branch>` / `<task-id>`
- วันที่เริ่ม / วันที่ตรวจล่าสุด:
- สถานะ: PLANNED / IN_PROGRESS / BLOCKED / FAILED / VERIFIED / MERGED
- เป้าหมายและเหตุผล:
- ขอบเขตงาน / งานที่ไม่ทำ:
- Acceptance Criteria ที่ตกลงไว้:
- Prompt Version / Task ID:
- ไฟล์ที่เปลี่ยน:
- กฎหรือ Algorithm ที่เปลี่ยน / เหตุผล:
- คำสั่งทดสอบจริง / Exit Status:
- Dataset Version / จำนวนกรณี:
- ผลจริงก่อนและหลัง / Pass / Fail / Skip:
- ข้อผิดพลาด / สาเหตุ / สิ่งที่แก้:
- ข้อจำกัด / งานที่ยังไม่ผ่าน:
- หลักฐาน: ลิงก์รายงานหรือผล Terminal ที่ไม่มีข้อมูลส่วนตัว
- ผู้ตรวจสอบ / ผลการตรวจ:
- Git: Branch / Commit SHA / Push / PR / Merge / Tag (เจ้าของโครงการยืนยันเท่านั้น)
- งานถัดไป / เหตุผล:
```

## 12. รูปแบบสรุปท้ายคำตอบทุกครั้ง

| หัวข้อ | รายการที่ต้องระบุ |
| --- | --- |
| Current Branch | ชื่อจริงที่ผู้ใช้ยืนยัน หรือ PRE-REPO หากยังไม่มี |
| Current Task | งานที่กำลังทำ |
| Objective | ทำเพื่ออะไร |
| Result | ผลจริงที่มีหลักฐาน หรือยังไม่ทดสอบ |
| Next Step | งานถัดไปเพียงขั้นที่เกี่ยวข้อง |
| Reason | เหตุผลของงานถัดไป |
| DESIGN.md | บันทึกอะไรแล้ว / ต้องอัปเดตอะไรต่อ |
| Git Status | งาน Git ที่เจ้าของโครงการต้องทำ หรือยังไม่ต้องทำ |

## 13. สถานะปัจจุบันและงานถัดไป

- [x] อาจารย์เห็นชอบแนวคิดโครงการ
- [x] ตรวจ Environment เบื้องต้น
- [x] ได้รับรายงาน TASK-001 และสรุปผลการศึกษา PyBot
- [x] จัดทำร่าง DESIGN.md และเสนอ Branch Roadmap
- [x] เลือกชื่อ Repository `thai-anti-scam-ai` และยืนยัน Adaptive Roadmap
- [x] เห็น Local Repository และ `main` จากภาพที่เจ้าของโครงการส่ง
- [x] บันทึก Initial Commit, Initial Design Commit และสถานะ `main` กับ `origin/main` ตามหลักฐานจากเจ้าของโครงการ
- [x] จัดทำข้อกำหนดพฤติกรรม V0.1 และเกณฑ์ทดสอบใน TASK-004
- [x] ดำเนินงาน Project Foundation บน `chore/project-foundation` ตามชื่อ Branch ที่เจ้าของโครงการแจ้ง
- [x] เจ้าของโครงการตรวจทานไฟล์และยืนยันผล Acceptance Criteria ด้านโครงสร้างและเอกสาร
- [x] เจ้าของโครงการยืนยัน Commit และ Merge งาน Project Foundation ผ่าน Pull Request #1
- [x] ตั้งค่า CI และตรวจ Local Tests สำหรับ TASK-003
- [x] ตรวจ Local Verification ซ้ำและอัปเดตเอกสารก่อน Commit และ Push ใน TASK-003-R1
- [x] เจ้าของโครงการยืนยันผล Remote CI และ Merge ของ CI Branch ผ่าน PR #2
- [x] จัดทำ Development Dataset และบันทึก Reference Baseline ที่รันซ้ำได้
- [x] ทบทวนคุณภาพ Baseline และรันซ้ำใน TASK-004-R1
- [x] แก้ข้อค้นพบ HIGH ด้าน Validation ใน TASK-004-R2 และตรวจ Local Quality Gate ซ้ำ
- [x] จัดทำ README Project Homepage และตรวจเอกสารใน TASK-004-R3
- [x] จัดทำ PyBot Reference Mapping และเหตุผลด้านสถาปัตยกรรมใน TASK-004-R4
- [x] ปรับ README ให้เน้นผลงาน วิธีใช้งาน และผลประเมินใน TASK-004-R5
- [x] เพิ่ม Project Banner แบบ SVG และตรวจการแสดงผลในเครื่องใน TASK-004-R6
- [x] เจ้าของโครงการยืนยัน Remote CI, Merge ของ `test/v0.1-baseline` และการแสดง Banner บน GitHub
- [ ] หลักฐานเฉพาะการแสดงผล Mermaid บน GitHub
- [x] จัดทำการวิเคราะห์ Behavioral Contract และ Regression Engineering ของ TASK-005
- [x] ดำเนิน TASK-005-R1 Thai Text Processing Research & Experiments
- [x] จัดทำ Rule Architecture, Conflict Resolution และ Response Contract ใน TASK-005-R2
- [x] สร้างและตรวจ Regression Specification ใน TASK-005-R3
- [x] ตรวจ Final Contract และบันทึกข้อค้นพบใน TASK-005-R4
- [x] แก้ validator และตรวจหลักฐานตามขอบเขต TASK-005-R5
- [x] บันทึก Contract และผลตรวจหลังเจ้าของโครงการอนุมัติใน TASK-005-R6
- [x] เจ้าของโครงการยืนยัน PR #5 Merge เข้า `main`
- [x] พัฒนา Runtime Foundation และรัน Behavioral Tests ใน TASK-006
- [x] ตรวจ Local Quality Gate ของ Runtime Foundation ใน TASK-006-R1
- [x] เจ้าของโครงการยืนยันว่า TASK-006 และ TASK-006-R1 Merge เข้า `main`
- [x] พัฒนาและตรวจ Rule Matching, Context Guards และ Candidate Collection ใน TASK-007
- [x] เจ้าของโครงการยืนยันผล GitHub Actions และ Pull Request Merge ของ TASK-007
- [x] จัดทำ Candidate Resolver Analysis และ Traceability ใน TASK-008
- [x] เจ้าของโครงการอนุมัติหลักการ D1–D4 และจัดทำสเปก TASK-008-R1
- [x] เจ้าของโครงการกำหนดขอบเขต Implementation และพัฒนา Candidate Resolver ใน TASK-009
- [x] พัฒนา Response Selection และตรวจ public Result ที่ขอบเขต Component ใน TASK-010
- [x] ประกอบ Engine V0.1 และทดสอบผ่าน Public API ใน TASK-011
- [x] จัดทำแผน Development Evaluation สำหรับ Owner Review ใน TASK-012
- [x] ทดสอบและปรับความครอบคลุมบทสนทนาใน TASK-013
- [x] จัดทำการวิเคราะห์ภาษาไทยและข้อเสนอพฤติกรรมใน TASK-014-R1
- [x] จัดทำสเปกพฤติกรรมและ Acceptance Cases สำหรับ Owner Review ใน TASK-014-R2
- [x] พัฒนาและตรวจ Thai Language Patterns ตาม Acceptance Cases ใน TASK-014-R3
- [x] ตรวจคุณภาพ Thai Language Patterns ก่อน Commit ใน TASK-014-R4
- [x] วิเคราะห์ความหมายภาษาไทยและจัดทำข้อเสนอคุณภาพบทสนทนาใน TASK-015-R1
- [x] พัฒนาและตรวจกรอบความหมายที่อนุมัติใน TASK-015-R2
- [x] ปรับถ้อยคำตอบและตรวจการโหลด Response Amendment ใน TASK-015-R3
- [x] ตรวจผลทดลองสนทนาของเจ้าของโครงการและบันทึกทิศทาง Cross-platform ใน TASK-015-R4
- [x] เจ้าของโครงการยืนยันการทดลอง Terminal Chat, Feedback Export และ FIGlet Slant บน macOS
- [x] ตรวจ Documentation Consistency และ Integrity ใน TASK-016-R4
- [x] Owner ยืนยัน Full Suite ก่อน Merge, Remote CI และ Merge ของ TASK-016 ตาม H-065
- [x] จัดทำ PyBot Capability Gap Analysis และข้อเสนอ Thai NLU กับ Session สำหรับ Owner Review
- [x] จัดทำ Thai Multi-turn Behavioral Design สำหรับ Owner Review
- [x] จัดทำ Session Behavioral Contract สำหรับ Final Review
- [x] จัดทำ PyBot Repository Architecture Audit และ Continuous Reference Research Policy
- [x] ปรับ Banner ให้ใช้สีเริ่มต้นของ Theme และตรวจผ่าน macOS PTY
- [x] Owner ยืนยัน Full Suite ก่อน Merge, Remote CI และ Merge ของ TASK-017 ตาม H-070
- [x] จัดทำ PyBot Comparative Research และข้อเสนอ Thai Name Memory สำหรับ Owner Review
- [x] จัดทำร่าง Behavioral และ Session API Contract สำหรับ Owner Approval
- [x] ปรับ Name Memory Contract ตามผลตรวจ R1/R2 และตรวจ Expected Results ใน R2.1
- [x] พัฒนาและตรวจ Session State Foundation แบบ Test-first พร้อมระบุนโยบาย Natural Thai AI
- [x] เพิ่ม Name Memory API และตรวจ Mandatory Cases กับ Caller lifecycle จากผลจริง
- [x] ประเมิน Name Memory บนตัวอย่างภาษาไทยเพิ่มเติมและบทสนทนาหลาย Session
- [x] ปรับขอบเขตชื่อและเพิ่มคำตอบแบบ read-only ตาม Amendment R5.1
- [ ] พัฒนาและวัดผล AI ทีละ Milestone

- **Current Branch** `feat/v0.1-session-memory` ตามที่เจ้าของโครงการแจ้ง
- **Current Task** TASK-018-R5.1 — Name Memory Accuracy & Natural Conversation Refinement
- **Status** `NAME_MEMORY_REFINED_READY_FOR_OWNER_FINAL_GATE`
- **Next Step** Owner รัน Full Suite ใน Checkout จริงและทบทวนผลก่อนยืนยัน Merge
- **Reason** Amendment tests และ regression แบบไม่เรียก Git ผ่านแล้ว ผล Full Suite และ Merge ยังรอหลักฐาน
- **Git Status** ยังไม่มีหลักฐาน CI/Merge ของ TASK-018
