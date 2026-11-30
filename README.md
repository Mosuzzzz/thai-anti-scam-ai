![Thai Rule-based Anti-Scam AI — Research Project](docs/assets/ban.png)

*ภาพแสดงแนวคิดงานวิจัย*

# Thai Rule-based Anti-Scam AI

โครงการจบที่ศึกษาการพัฒนา AI ภาษาไทยแบบใช้กฎ เพื่อจำแนกเจตนาอย่างอธิบายได้ และวางพื้นฐานสำหรับการประเมินความเสี่ยงจากการหลอกลวง

[![CI on main](https://github.com/siwakon8285/thai-anti-scam-ai/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/siwakon8285/thai-anti-scam-ai/actions/workflows/ci.yml?query=branch%3Amain)

**สถานะ** Engine V0.1 ผ่าน Local Tests · **Python อ้างอิง** 3.14.8 · **Runtime** Python Standard Library

[ความสามารถปัจจุบัน](#current-capabilities) · [สถาปัตยกรรม](#system-architecture) · [เริ่มต้นใช้งาน](#getting-started) · [ผลประเมิน](#testing-and-evaluation) · [เอกสาร](#documentation) · [แผนพัฒนา](#capability-roadmap)

## Project Overview

โครงการศึกษาว่ากฎที่อธิบายและทดสอบได้ช่วยตีความข้อความภาษาไทยได้อย่างไร ต้นแบบบทสนทนา V0.1 มีเป้าหมายจำแนกเจตนาเบื้องต้นและตอบข้อความตาม [Behavior Specification](docs/v0.1-behavior.md)

## Current Capabilities

| ส่วนที่ใช้งานได้ | สิ่งที่ตรวจสอบได้ |
| --- | --- |
| Runtime Foundation | ตรวจชนิดและอักขระดิบ สร้าง Matching Text ด้วย `strip()` และ NFC และตรวจโครงสร้างผลลัพธ์สามฟิลด์ |
| Candidate Collection | จับวลีที่มีหลักฐานรองรับ ตรวจบริบทของคำปฏิเสธและคำพูดที่ถูกอ้าง และคืน Candidate ที่ผ่านพร้อมตำแหน่งใน Matching Text |
| Candidate Resolver | เลือก Intent จาก Candidate ที่ผ่าน Guard และหลักฐานบทบาท หรือคืนเหตุผลที่งดตัดสิน |
| Response Selection | เลือกข้อความตอบกลับจาก Template ที่อนุมัติใน R6 และคืน `Result` พร้อม Rule ID ของผู้ชนะตามเส้นทาง |
| Engine | ประมวลผลข้อความหนึ่งรายการผ่าน `thai_ai.engine.process_text()` ด้วยชุดกฎเดิมหรือ tuple ของ Rule ที่ระบุ |
| [Conversational Coverage](datasets/regression/v0.1-task-013-amendment.json) | รองรับ “ช่วยอะไรได้บ้าง” และ “ช่วยหน่อยครับ” แบบตรงวลี และใช้คำตอบ BOT_IDENTITY ที่อนุมัติสำหรับ TASK-013 |
| [Development Dataset v0.1](datasets/development/v0.1.json) | ข้อความสมมติภาษาไทยและกรณีข้อความว่าง รวม 32 ตัวอย่าง ครบ 8 Intent |
| [Baseline Evaluator](scripts/evaluate_baseline.py) | ตรวจ JSON และ Schema แล้ววัด Intent Accuracy และ Confusion Matrix ของตัวจำแนก Always-UNKNOWN |
| [Development Evaluator](docs/v0.1-development-evaluation-plan.md) | เรียก Engine สองรอบบน Development Set ตรวจหลักฐานและบันทึกผลราย Sample ID |
| [Automated Tests](tests/) | ตรวจ Component, Engine end-to-end, Regression Specification, ชุดข้อมูล และ Evaluator |

## System Architecture

`process_text()` ตรวจ Rule Registry ก่อนประมวลผลข้อความและใช้ snapshot เดียวกันตลอด Pipeline

```mermaid
flowchart LR
    input["ข้อความภาษาไทย"] --> text["ตรวจและปรับข้อความ"]
    registry["ตรวจ Rule Registry"] --> text
    text -->|content| matches["จับคู่และตรวจบริบท"]
    matches --> candidates["รวบรวม Candidate"]
    candidates --> selection["Candidate Resolver"]
    selection --> decision["Decision Record"]
    text -->|empty หรือ format-only| decision
    decision --> response["เลือก Template ที่อนุมัติ"]
    response --> output["ตรวจ Result"]
```

## Evaluation Architecture

**Current Implementation** Evaluator อ่าน Dataset แบบ UTF-8 ปฏิเสธคีย์ JSON ซ้ำและค่าตัวเลขที่แปลงเป็นอนันต์ แล้วตรวจ Schema ก่อนส่งแต่ละข้อความให้ตัวจำแนกอ้างอิง [โค้ด Evaluator](scripts/evaluate_baseline.py)

```mermaid
flowchart LR
    dataset["Dataset JSON"] --> validation["ตรวจ JSON และ Schema"]
    validation --> predictor["Always-UNKNOWN"]
    predictor --> metrics["คำนวณ Metrics"]
    metrics --> report["รายงาน JSON"]
```

## Getting Started

ใช้ Python 3.14.8 เป็นเวอร์ชันอ้างอิงและรันจาก Repository Root

```bash
git clone https://github.com/siwakon8285/thai-anti-scam-ai.git
cd thai-anti-scam-ai
python3 -B --version
python3 -B -m scripts.run_tests
python3 -B -m scripts.evaluate_baseline
```

Evaluator แสดง JSON ทาง Terminal หากต้องการเก็บผลแยก ให้ใช้ `python3 -B -m scripts.evaluate_baseline --output reports/baseline-local.json`

เรียก Engine จาก Python เพื่อรับ Intent, ข้อความตอบ และ Rule ID หากใช้ชุดกฎที่กำหนดเอง ให้ส่ง tuple ของ Rule ผ่าน `rules=`

```python
from thai_ai.engine import process_text

result = process_text("สวัสดีครับ คุณคือใคร")
assert result.intent == "BOT_IDENTITY"
assert result.rule_id == "identity.direct"
print(result.response)
```

เรียก Runtime Foundation จาก Python ได้โดยตรง

```python
from thai_ai.normalization import normalize_text

text = normalize_text("  สวัสดีครับ  ")
assert text.raw_text == "  สวัสดีครับ  "
assert text.matching_text == "สวัสดีครับ"
assert text.kind == "content"
```

เรียก Candidate Collection เพื่อดูหลักฐานที่ผ่านกฎและ Guard

```python
from thai_ai.candidates import collect_candidates

collection = collect_candidates("สวัสดีครับ คุณคือใคร")
assert {candidate.intent for candidate in collection.candidates} == {"GREETING", "BOT_IDENTITY"}
```

เรียก `decide()` เพื่อดู Intent, กฎผู้ชนะ และเหตุผลของผลตัดสิน

```python
from thai_ai.resolver import decide

decision = decide("สวัสดีครับ คุณคือใคร")
assert decision.intent == "BOT_IDENTITY"
assert decision.rule_id == "identity.direct"
assert decision.selection_basis == "C08_INTRO_QUESTION"
```

## Testing and Evaluation

Test Runner ใช้ `unittest` และ GitHub Actions รันชุดเดียวกันหลังตรวจ Python Syntax Badge แสดงสถานะ CI ของ `main` รายงาน Engine แยกผล end-to-end, การฉีด fault, ผลระดับ Component และกรณี Pending [GitHub Actions](.github/workflows/ci.yml) · [Engine Regression Report](reports/engine-integration-v0.1.md)

| ผล Reference Baseline v0.1 | ค่า |
| --- | --- |
| Development Dataset | 32 ตัวอย่าง · 8 Intent |
| ตัวจำแนกอ้างอิง | Always-UNKNOWN |
| ผลทำนาย | ถูก 4 · ผิด 28 |
| Development Intent Accuracy | **12.5%** |

**12.5% เป็นผลของตัวจำแนกอ้างอิงบน Development Dataset** ใช้เป็นจุดเทียบในการพัฒนากฎ ผล Engine บน 32 ตัวอย่างอยู่ในรายงานสำหรับ Owner Review ส่วน Independent Evaluation อยู่ในแผน [Baseline JSON](reports/baseline-v0.1.json) · [Development Markdown](reports/v0.1-development-evaluation.md) · [Development JSON](reports/v0.1-development-evaluation.json)

รัน Development Evaluation จาก Repository Root ด้วย Python 3.14.8 เครื่องมืออ่าน Full HEAD, Working Tree และ Runtime hash แล้วสร้างรายงานคู่ใน `reports/` หากมี bytecode cache ของ Runtime ให้ใช้ `-X pycache_prefix=<เส้นทางว่าง>` เพื่อยืนยันแหล่ง import

```bash
python3 -B -m scripts.evaluate_development
```

## Repository Structure

```text
thai-anti-scam-ai/
├── datasets/
│   ├── development/v0.1.json
│   └── regression/v0.1.json
├── docs/
│   ├── assets/
│   │   └── ban.png
│   ├── v0.1-behavior.md
│   ├── v0.1-behavioral-contract-analysis.md
│   ├── v0.1-thai-text-processing.md
│   ├── v0.1-rule-architecture.md
│   ├── v0.1-regression-spec.md
│   ├── v0.1-candidate-resolver-analysis.md
│   └── pybot-reference-and-design-rationale.md
├── reports/
│   ├── baseline-v0.1.json
│   ├── engine-integration-v0.1.md
│   ├── text-processing-v0.1.json
│   ├── v0.1-development-evaluation.json
│   └── v0.1-development-evaluation.md
├── scripts/
│   ├── development_report.py
│   ├── development_runner.py
│   ├── experiments/text_processing.py
│   ├── evaluate_baseline.py
│   ├── evaluate_development.py
│   └── run_tests.py
├── tests/
├── thai_ai/
│   ├── _evidence.py
│   ├── _rule_metadata.py
│   ├── candidates.py
│   ├── engine.py
│   ├── guards.py
│   ├── matching.py
│   ├── normalization.py
│   ├── registry.py
│   ├── resolver.py
│   ├── response.py
│   ├── result.py
│   └── validation.py
└── DESIGN.md
```

## Documentation

- [Behavior Specification V0.1](docs/v0.1-behavior.md) — Intent ที่รองรับตามแผน พฤติกรรมที่คาดหวัง และ Proposed Contract
- [Behavioral Contract Analysis V0.1](docs/v0.1-behavioral-contract-analysis.md) — ขอบเขต Intent การตรวจย้อนกลับ 32 ตัวอย่าง และข้อเสนอด้าน Regression
- [Thai Text Processing Experiments V0.1](docs/v0.1-thai-text-processing.md) — การทดลอง Unicode และการเทียบรูปข้อความภาษาไทย
- [Rule Architecture V0.1](docs/v0.1-rule-architecture.md) — ข้อเสนอการเลือก Intent และสัญญาคำตอบ
- [Regression Specification V0.1](docs/v0.1-regression-spec.md) — กรณีอ้างอิงและผลคาดหวังสำหรับทดสอบก่อนพัฒนา Engine
- [Development Evaluation Plan](docs/v0.1-development-evaluation-plan.md) — Metrics, Evidence Gate และรูปแบบรายงาน
- [Candidate Resolver Design V0.1](docs/v0.1-candidate-resolver-analysis.md) — สัญญาการตัดสิน Intent และ Traceability ของ Regression Cases
- [PyBot Reference Study](docs/pybot-reference-and-design-rationale.md) — กรณีศึกษา PyBot และเหตุผลที่เลือกปรับแนวคิดให้เหมาะกับภาษาไทย
- [DESIGN.md](DESIGN.md) — สถาปัตยกรรม แนวทางประเมิน และเหตุผลด้านการออกแบบ

## Capability Roadmap

| ขอบเขต | ความสามารถ |
| --- | --- |
| ปัจจุบัน | Engine V0.1 สำหรับข้อความเดียว พร้อมผล Regression ในเครื่องและ Reference Baseline |
| งาน V0.1 ถัดไป | ทบทวนผล Development Evaluation และ Manual Response Review |
| ระยะถัดไปตามผลทดลอง | เพิ่มความครอบคลุมของภาษาไทย ศึกษาบริบทและ Session Memory แล้วพัฒนาการประเมินความเสี่ยงและการทดสอบอิสระ |

ลำดับการเพิ่มความสามารถปรับได้ตามผลการทดลองใน [Adaptive Roadmap](DESIGN.md)

## Limitations and Ethical Considerations

- กฎปัจจุบันรองรับวลีและบริบทในชุดกฎ V0.1 พิกัดหลักฐานอยู่ใน Matching Text ส่วน Scam Detection ยังอยู่ในแผน
- ใช้ข้อมูลสมมติหรือข้อมูลที่ได้รับอนุญาตและตัดข้อมูลระบุตัวตน ชุด Held-out สำหรับการประเมินอิสระในอนาคตต้องแยกจากข้อมูลที่ใช้ปรับกฎ
- หากพัฒนาการประเมินความเสี่ยงในอนาคต ผลต้องอธิบายหลักฐานและข้อจำกัด หลีกเลี่ยงการกล่าวหาบุคคลหรือรับรองความปลอดภัยจากการไม่พบสัญญาณ
