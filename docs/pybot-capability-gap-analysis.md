# PyBot Capability Gap Analysis และสถาปัตยกรรมภาษาไทย

TASK-017-R1 · `research/pybot-capability-gap` · 1 ธันวาคม 2026 · ข้อเสนอสำหรับ Owner Review

การเปรียบเทียบใช้โครงการหลัง TASK-016 เป็นฐาน Name Memory ที่เพิ่มภายหลังใช้ผ่าน Python Session API ตาม TASK-018 [ขอบเขตที่ใช้งานได้](../DESIGN.md#56-name-memory-ผ่าน-python-session-api)

## 1. บทสรุป

PyBot มีทั้งการจำข้อเท็จจริง การอ่านคำอ้างอิง และการคำนวณจากข้อมูลรอบก่อน แต่ใช้หลายกลไกตามโดเมน ตัวอย่างที่ไล่ตามซอร์สได้คือการคำนวณเปอร์เซ็นต์จากตัวเลขในประวัติ การคำนวณส่วนต่างของเป้าหมายออมเงิน และการลดจำนวนสัตว์เลี้ยงเมื่อข้อความอ้างถึงสัตว์หนึ่งตัวจากกลุ่มที่เคยบันทึกไว้ กรณีขนมภาษาไทยของ Owner ยังจับคู่กับเส้นทางซอร์สที่ยืนยันได้ไม่ได้ [Maths][math] · [Saving][saving] · [Pet facts][pet-facts]

V0.1 จำแนกเจตนาและอธิบายการเลือกกฎในข้อความเดี่ยวได้ ช่องว่างสำคัญคือการแยกผู้พูดและเจ้าของข้อมูล การรู้ว่าข้อความยืนยัน แก้ไข ปฏิเสธ อ้างคำพูด หรือสมมติ การผูกคำที่ละไว้เข้ากับ Entity และการตัดสินใจว่าจะเปลี่ยน State เมื่อใด เสนอให้ Owner อนุมัติเกณฑ์พฤติกรรมภาษาไทยหลายข้อความก่อน แล้วทดลอง Session ในหน่วยความจำผ่าน API แยกจาก `process_text()` ส่วนคณิตศาสตร์เริ่มจากการเทียบจำนวนและหน่วยเมื่อมีโจทย์ที่ชัดเจน [Engine](../thai_ai/engine.py) · [Thai Conversation Quality](v0.1-thai-conversation-quality.md)

## 2. แหล่งข้อมูลและขอบเขตหลักฐาน

| ระดับหลักฐาน | ความหมายและขอบเขต |
| --- | --- |
| Verified from Source | อ่านซอร์สจริงและตรวจเส้นทางเรียก ค่าที่คืน และจุดอ่านหรือเขียน State ข้อสรุปเป็นผลวิเคราะห์ static รวมถึง assertions ที่อ่านจากไฟล์ทดสอบ |
| Documented Capability | คู่มือ upstream ระบุการจำชื่อและ `/reset` ส่วนพฤติกรรมตามเอกสารของโครงการอ่านคู่กับซอร์สและรายงานของแต่ละ TASK [PyBot README][upstream-readme] |
| Owner Observation | Owner รายงานว่าทดลองจำจำนวนขนมและคำนวณข้ามข้อความ และความจำหายเมื่อเริ่มโปรแกรมใหม่หรือ Reset ตัวอย่างไทยกับผลเชิงแนวคิด 3 ชิ้นมาจากโจทย์ TASK-017-R1 โดยไม่มี transcript ฉบับจริงหรือ revision ของโปรแกรมที่ Owner รัน |
| Inference | ความเสี่ยงที่คาดจากโค้ดและความเหมาะสมกับภาษาไทย รวมถึงข้อเสนอด้าน API และการประเมิน |
| Not Verified | ผลรันจริงของ PyBot ภาษาและข้อความ literal ที่ Owner ใช้ โมดูลผู้ชนะ ประสิทธิภาพ การรองรับภาษาไทย และการแยกข้อมูลเมื่อหลายผู้ใช้ทำงานพร้อมกัน |

TASK-001 ระบุ Repository `https://github.com/huggingface/pybot` และ public revision `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` รอบนี้ใช้ archive ที่ GitHub ให้ผ่าน HTTPS ตาม revision เดียวกัน SHA-256 ของ bytes ที่ได้รับคือ `dd64eb19e7e4c89fe11155aa9d71cfa6fd2633637433ade526eeac352035d287` อ่านไฟล์ใน archive โดยไม่ import หรือรัน PyBot ค่า hash นี้ระบุ archive ที่ตรวจในรอบนี้ [TASK-001](../DESIGN.md#4-กรณีศึกษา-pybot-phase-2--task-001) · [TASK-004-R4 Reference](pybot-reference-and-design-rationale.md) · [Commit][commit] · [Archive][archive]

`pyproject.toml` ระบุ package version `0.1.0` และ Apache-2.0 ตามไฟล์ใน snapshot ส่วน `pybot.py` ประกาศ `SOURCE_COMMIT` เป็น `24cbc0439e07fd015c0747ab3be6e782a42b5c5b` เมื่อขอ `bot/runtime.py` ที่ revision นั้นจาก GitHub Raw ได้ HTTP 404 จึงยึด public snapshot `7d63c7f` สำหรับข้อค้นพบทั้งหมด ใช้สรุป TASK-001 ใน DESIGN และ Reference Mapping เพราะไม่มีรายงาน TASK-001 ฉบับเต็มใน repository [Package metadata][metadata] · [CLI][cli] · [License][license]

ฝั่งโครงการใช้ซอร์ส `thai_ai/` และจุดเชื่อมของ CLI หลัง TASK-016 ตามสถานะที่ Owner ยืนยัน ประกอบกับเอกสารประมวลผลข้อความ วิเคราะห์ภาษาและความหมาย ข้อกำหนด V0.1 และผลศึกษาเรื่องการพอร์ต [Thai Text Processing](v0.1-thai-text-processing.md) · [Thai Language Analysis](v0.1-thai-language-analysis.md) · [Rule Architecture](v0.1-rule-architecture.md) · [Resolver](v0.1-candidate-resolver-analysis.md) · [Cross-platform](cross-platform-feasibility.md)

## 3. สถาปัตยกรรม PyBot

`pybot.chat()` และ `pipe()` ส่งข้อความกับ dict ของการสนทนาเข้า `answer()` → `bot.runtime.turn()` ตัว Runtime โหลด hook จากโมดูลตาม priority จากมากไปน้อยและชื่อไฟล์ จากนั้นเรียก `observe` บน State ร่วม เรียก `respond` บนสำเนาราย candidate เลือกคำตอบผ่าน arbiter นำ State ของผู้ชนะกลับมา แล้วเรียก `after` และเพิ่มประวัติ Runtime คืน dict ที่มี `reply`, `module`, `candidates` ส่วน CLI จัดคำตอบเป็นหนึ่งบรรทัดและแสดงชื่อโมดูลได้ [CLI][cli] · [Runtime][runtime]

กลไกในสองคอลัมน์แรกเป็น Verified from Source ข้อจำกัดที่เป็นผลคาดการณ์และการนำไปใช้เป็น Inference

| องค์ประกอบ | กลไก เส้นทาง และ State | ข้อจำกัดและความเหมาะสม |
| --- | --- | --- |
| Input Processing | `pybot.py` มี `chat`, `pipe`, `one_shot`, `answer` รับข้อความจากพรอมต์ stdin หรืออาร์กิวเมนต์ โหมด interactive แยกคำสั่งและข้ามบรรทัดว่าง `pipe` ตัด CR/LF แล้วใช้ State เดียวทั้ง stream `answer` จับ exception และใช้คำตอบทั่วไป [CLI][cli] | แยก adapter ออกจาก Runtime ได้ การกลบ error เป็นคำตอบเดียวทำให้วิเคราะห์ข้อผิดพลาดยาก V0.1 มี validation และสัญญา error ของตนเอง |
| Text Normalization | `bot/understanding/normalize.py::normalise()` คืน `text`, `clean`, `words`, `plain`, `norm`, `fixes`, `clauses`, `focus` และสัญญาณอื่น แก้รูปคำ คำย่อและ contraction อังกฤษ และปรับช่องว่าง `_read_line` เรียกก่อนการจำแนก การแปลงนี้คืนข้อมูลสำหรับ turn โดยไม่เขียน Session dict เอง [Normalization][normalization] | หลาย text view ช่วยรักษาข้อความต้นฉบับ กฎแก้คำอังกฤษอาศัยการสะกดและตำแหน่งคำ การแก้อัตโนมัติอาจเปลี่ยนชื่อหรือความหมายเมื่อใช้กับภาษาไทย |
| Language Understanding | `understanding/__init__.py::understand()` เรียก `_read_line()` รวม normalization, `kinds.classify()`, การหา topic/entity และ reference ลองอ่านใหม่บางกรอบ `modules/understand.py::observe()` เขียนผลและ `looks_back` ลง `memory["understood"]` ก่อนโมดูลตอบ [Understanding][understanding] · [Kinds][kinds] · [Observer][understand-hook] | เป็นการตีความแบบ heuristics และหลายมุมมอง อาจอ่านผิดเมื่อหัวข้อเปลี่ยน แนวคิดเรื่องคำถามและข้อความที่พึ่งบริบทใช้ได้กับไทยเมื่อกำหนดเกณฑ์จากกรณีไทย |
| Intent Recognition | `kinds.classify(line)` ให้ชนิดข้อความ เช่น คำถามและคำขอบคุณ `modules/intent.py::observe()` ใช้ `compose.fit.wants`, `clause.shape` และ `what_it_asks.the_shape_it_asks` หาชนิดคำตอบ เช่น จำนวน เวลา หรือเหตุผล อ่านค่า `intent_wants` เดิมและอัปเดตทุก turn รวมการล้าง `wants` เมื่อไม่มีรูปแบบที่รองรับ [Kinds][kinds] · [Intent hook][intent-hook] | การจำแนกชนิดข้อความและชนิดคำตอบคนละระดับกับ 8 Intent ของ V0.1 การใช้ค่าเดิมช่วยคำถามต่อเนื่อง แต่อาจโยงชนิดคำตอบจากเรื่องก่อนเมื่อภาษากำกวม |
| Pattern Matching | `memory/facts.py::extract()` อ่านข้อความและธงคำถาม คืน dict เฉพาะข้อเท็จจริงที่พบ เช่น ชื่อจากชุดรูปประโยค ส่วน `knowledge/lookup.py::score()` ให้คะแนน Entry จากรูปคำและหลักฐานข้อความ โมดูลเฉพาะยังมี matcher ของตนเองก่อนเสนอคำตอบ [Fact extraction][extract] · [Lookup scoring][lookup] | กฎกระจายตามวัตถุประสงค์ มีทั้งการจับรูปประโยคและให้คะแนน ความขัดแย้งอาจต้องจัดการในหลายชั้น ภาษาไทยควรใช้ evidence ที่อ้างตำแหน่งและกำหนด guards ตามผู้พูด ขอบเขตคำปฏิเสธและคำอ้าง |
| Entity Extraction | `understanding/topics.py::detect_entities()` อ่าน text และรูป normalized จับชื่อหรือชื่อเรื่องในเครื่องหมายคำพูด บุคคล สถานที่และสิ่งของ คืนรายการ `text/type/at` ที่เรียงตามตำแหน่งในระบบ token ขจัดชื่อซ้ำด้วยตัวพิมพ์เล็ก และใช้คำข้างเคียงตัดสินชื่อคนหรือสถานที่ `facts.extract()` แยกข้อมูลเพื่อบันทึกอีกชั้น [Entities][entities] · [Facts][extract] | ตัวพิมพ์ใหญ่และรายการคำอังกฤษเป็นหลักฐานสำคัญ ค่า `at` ต้องตีความตาม token ของ PyBot ส่วนโครงการต้องกำหนดตำแหน่งหลักฐานไทยให้ตรงกับสัญญา Matching Text ที่มีอยู่ |
| Memory | `modules/memory_store.py::observe → _observe` อ่านผล NLU, เรียก `counts.observe` และ `facts.extract` จากนั้นบันทึกผ่าน `memory.remember` หรือเส้นทางเฉพาะ `memory.user`, `log`, `others` ให้ช่องเก็บข้อเท็จจริง ส่วน `memory_store.respond` และ `store_replies` อ่านกลับ [Store][store] · [Memory][memory] · [Recall replies][store-replies] | ข้อเท็จจริงบางชนิดใช้ค่าใหม่ทับเดิม บางชนิดเก็บเป็นรายการและเก็บค่าก่อนหน้า ขอบเขตการเก็บและการถอนข้อมูลต่างกันตามชนิด เหมาะเป็นบทเรียนให้ทำกติกาการอัปเดตที่ตรวจได้ก่อนเปิดใช้ |
| Conversation State | `runtime.turn` รับ dict จาก caller อัปเดต `understood`, สัญญาณต่อเนื่องและประวัติ `turns` ผ่าน hooks ส่วน `chat` สร้าง dict ใหม่ตอนเริ่มและ Reset [Runtime][runtime] · [CLI][cli] | รูปข้อมูลยืดหยุ่น แต่ key ที่หลายโมดูลใช้ร่วมกันและข้อยกเว้นเรื่องการ copy ทำให้ติดตาม side effect ยาก |
| Context / Reference Resolution | `_read_line()` อ่าน turn ย้อนหลัง ตรวจหัวข้อและ Entity เดิม แล้วส่ง current reading, previous line/entities/topic เข้า `references.resolve()` คืน referent และ `followup` เลือกกลุ่มคำของสิ่งแรกก่อนชื่อ สถานที่ บุคคล และใช้หัวข้อเป็นทางท้าย อาจยกเลิกการชี้กลับเมื่อพบหัวข้อใหม่หรือสรรพนามที่อยู่ในกรอบคำถาม [Reading][reading] · [References][references] | ตัวเลือกจากหัวข้อและประวัติช่วยข้อความสั้น แต่ยังเป็น heuristic ภาษาไทยต้องรองรับการละประธานและกรรม พร้อมผลลัพธ์ «ต้องถามเพิ่ม» เมื่อมีหลายสิ่งที่เข้ากันได้ |
| Mathematical Reasoning | `modules/answers.py::_respond()` เรียก `knowledge/maths.py::solve(text, understood, memory)` คืนข้อความคำนวณหรือ `None` รองรับรูปโจทย์เฉพาะและอ่านตัวเลขย้อนหลังในบางกรณี อีกทางคือการแก้ count โดย memory store ก่อนเลือกคำตอบ [Answers][math-call] · [Maths][math] · [Pet updates][pet-store] | สูตรและกฎรายโดเมนฝังอยู่กับการตีความและแต่งคำตอบบางส่วน การคำนวณถูกยังตอบผิดได้หากอ้างอิงจำนวนผิด โครงการต้องตรวจ Entity หน่วย และเจตนาก่อนคำนวณ |
| Knowledge Base | `bot/knowledge/__init__.py::domains()/entries()` รวม entries ของโดเมน `lookup.py::Entry`, `_word_index()`, `_reaching()`, `score()`, `find()` ใช้คีย์ อันดับ บริบทและเงื่อนไขกรอง คืน Entry หรือ `None` ให้โมดูลคำตอบ ใช้ `reject` ข้ามรายการที่ตอบไม่ได้ และเปิด `use_context` ได้สำหรับบริบทที่เหมาะสม [Domains][domains] · [Entry lookup][lookup-find] · [Index][index] | คำที่พ้องกันอาจไปผิดโดเมน จำเป็นต้องดูแลแหล่งและอายุความรู้ ถ้าต้องการคำแนะนำในอนาคตให้เริ่มจากข้อมูลเฉพาะงานที่มีเจ้าของและตรวจสอบได้ |
| Response Composition | `modules/answers.py::respond/_respond` ประกอบคำตอบจากกฎ สูตรและ Entry `compose/__init__.py::pick(options, memory, seed_text)` เลือกข้อความตามประวัติ เลี่ยงคำตอบที่อ้างเรื่องที่ยังไม่เกิดและคำตอบซ้ำ แล้วใช้ seed จาก turn และข้อความเลือกจากตัวเลือกที่เหลือ `compose/fallback_chain.py` เป็นอีกเส้นทางของคำตอบ [Answers][answers] · [Pool selection][compose] · [Fallback chain][fallback] | ตัวเลือกช่วยความลื่นไหลแต่ขึ้นกับถ้อยคำและประวัติ ควรเก็บเหตุผลและข้อจำกัดของการตอบไว้ในผลแบบมีโครงสร้างก่อนสร้างข้อความ |
| Candidate Selection | `modules/arbiter.py::choose/_choose` รับข้อความ dict และ candidate `module/priority/reply` อ่านประวัติและความเหมาะสมของคำตอบรวมถึง band ด้านความปลอดภัยและการตอบซ้ำ คืน index `runtime._choose` ใช้ candidate แรกเมื่อ arbiter ใช้งานไม่ได้หรือคืนค่าผิด [Arbiter][arbiter] · [Runtime][runtime] | มีการตัดสินจากข้อความตอบและเงื่อนไขเฉพาะจำนวนมาก ผลของ Runtime มีชื่อโมดูลและ candidate ให้ตรวจ แต่ไม่มี decision contract แบบ reason code และ spans ของ V0.1 |
| Domain-specific Modules | `modules/safety.py::respond()` ใช้ข้อความและประวัติเสนอคำตอบเฉพาะสถานการณ์หรือคืน `None` เช่น เมื่อพบกรอบความฝันที่เกิดไปแล้ว บางทางอัปเดต `safety_person` สำหรับการอ้างบุคคลใน turn ต่อไป ใช้ priority สูง `modules/saving_followup.py::respond/_read` เรียกตัวอ่านเป้าหมายออมเงินจาก `memory/saving.py` และเสนอคำตอบเมื่อเข้ากรอบ บางทางเตรียม `understood` ชั่วคราวแล้วคืนค่าเดิม [Safety][safety] · [Saving follow-up][saving-hook] | การแยกโดเมนช่วยคุมข้อยกเว้น แต่การจัด priority และ State ที่ทับซ้อนเพิ่มภาระ โครงการควรจำกัดโดเมนตามหลักฐานและกรณีใช้งานที่ Owner อนุมัติ |

## 4. สถาปัตยกรรมของโครงการปัจจุบัน

- `process_text(text, *, rules=...)` สร้าง `RuleRegistry` แบบ read-only ต่อการเรียก แล้วส่งเข้า `_decide_with_registry()` และ `select_response()` คืน `Result(intent, response, rule_id)` มีเพียงข้อความและชุดกฎเป็นอินพุต ข้อมูลการสนทนาไม่มีเส้นทางเข้าหรือออกจาก API การเลือก rule กับ template เดิมจึงอิงข้อความปัจจุบันและ configuration ที่กำหนด [Engine](../thai_ai/engine.py) · [Registry](../thai_ai/registry.py) · [Result](../thai_ai/result.py)
- `validate_input()` ตรวจ built-in `str` และอักขระต้องห้าม `normalize_text()` เก็บ Raw แยกจาก Matching Text แบบ strip + NFC และจำแนก `empty`, `format_only`, `content` ไม่มีการตัดคำไทยทั่วไปหรือแปลงจำนวน [Validation](../thai_ai/validation.py) · [Normalization](../thai_ai/normalization.py)
- `_find_matches()` จับข้อความเต็มหรือคู่ข้อความที่มีหลักฐานรองรับ `_match_clause()` และ `passes_guard()` ตรวจกรอบบริบทและ Candidate ที่เข้าเกณฑ์ `_collect_roles()` เก็บหลักฐานบทบาทในข้อความเดียว Candidate มี spans แบบครึ่งเปิดใน Matching Text จึงอธิบายได้ว่ากฎอาศัยข้อความส่วนใด [Matching](../thai_ai/matching.py) · [Guards](../thai_ai/guards.py) · [Candidates](../thai_ai/candidates.py)
- `decide()` คืน `DecisionRecord` ที่มี evidence, reason และ selection basis ตามกรณี Resolver จัดลำดับใน Intent เดียวและใช้ precedence ที่อนุมัติเมื่อครอบคลุมหลักฐาน หากขัดกันและไม่มีหลักฐานพอใช้ fallback `select_response()` เลือก template ตาม path การตัดสินใจ `format_only` มีทางออกของตนเอง [Resolver](../thai_ai/resolver.py) · [Response](../thai_ai/response.py) · [V0.1 Contract](v0.1-behavior.md)
- CLI เรียก Engine ครั้งละข้อความและเก็บประวัติสูงสุด 10 คู่ที่เข้าเกณฑ์เพื่อเรียกข้อความเดิมและทำ Feedback `/reset` วาดหน้าจอใหม่และคงประวัติ Debug และ Trace การส่งออกไฟล์เกิดหลังผู้ใช้ตรวจ Preview และยืนยัน ประวัติฝั่ง CLI ไม่มีเส้นเชื่อมกลับเข้า Engine [Terminal Chat](../run_chat.py) · [Feedback](../terminal_feedback.py) · [README](../README.md#ส่ง-feedback-โดยสมัครใจ)

## 5. Capability Gap Matrix

สถานะด้านซอร์สประเมินจากเส้นทางใน §3–4 ลำดับความสำคัญเป็นข้อเสนอ **ก่อน Session** หมายถึงต้องนิยามหรือมีหลักฐานทดสอบก่อนเปิดเขียน State **หลัง Session** หมายถึงติดตามเมื่อมีกรณีที่ใช้จริง และ **ตามขอบเขต** หมายถึงรอหลักฐานจากงานเฉพาะโดเมน

| ขีดความสามารถ | PyBot ที่ตรวจพบ | โครงการหลัง TASK-016 | ความสำคัญและเงื่อนไข |
| --- | --- | --- | --- |
| Input, normalization, matching | CLI, text views, regex/lexical rules | มีแล้วในขอบเขตข้อความเดี่ยว | รักษา Raw, NFC, offsets, พฤติกรรม invalid/format-only และ fallback |
| Thai NLU / Intent | kinds, wants, topics และ heuristics ภาษาอังกฤษ | มีบางส่วนจาก 8 Intent และ guards | ก่อน Session กำหนดผู้พูด ผู้ถูกกล่าวถึง ประเภทข้อความและเจตนาการเปลี่ยนข้อมูล |
| Entity / quantity / unit | entity list, fact extraction และ count เฉพาะหมวด | ยังไม่มีผลลัพธ์ Entity หรือ quantity สำหรับผู้เรียก | ก่อน Session นิยาม slot และ classifier ภาษาไทย พร้อมหลักฐานตำแหน่ง |
| Session Memory / Conversation State | dict ต่อการสนทนา มีทั้ง facts และ turns | ยังไม่มีใน Engine ประวัติ CLI ใช้ทำ Feedback | หลังนิยามพฤติกรรม กำหนด lifecycle, reset, limits และ isolation |
| Context / Reference | topic, pronouns, ประวัติ, การอ่านซ้ำ | มีเฉพาะบริบทในข้อความเดียว | ก่อนเปิดการแก้ State ข้าม turn รองรับผู้พูดและ Entity เดียวที่ยืนยันได้ |
| Candidate Selection / Explainability | arbiter ใช้ priority, fit, history และ reply | มีแล้วในข้อความเดียวพร้อม Rule ID และ decision evidence | ขยายใน API ใหม่ให้ trace การ bind, การปฏิเสธ update และผลหลัง commit |
| Response Composition | entries, templates, pools และประวัติคำตอบ | มี template แบบ deterministic สำหรับ Intent เดิม | เพิ่มถ้อยคำถามกลับ บอกที่มาจำนวน และแจ้งสถานะ unknown หลังมีผลเชิงโครงสร้าง |
| Mathematical Reasoning | สูตรในข้อความเดียว การอ้างตัวเลขย้อนหลัง และ update เฉพาะหมวด | ยังไม่มี | หลัง Entity, unit, reference และ State ทำงานตามสัญญา ให้ประเมินการเทียบจำนวนและบวก/ลบที่มีประโยชน์ต่อโจทย์ |
| Knowledge Base / Domain modules | registry หลายโดเมนและ hooks เฉพาะด้าน | ยังไม่มี KB ทั่วไป เทมเพลตช่วยระบุขอบเขต | คลังทั่วไปและ dynamic module discovery ยังไม่จำเป็น พิจารณา KB ขนาดเล็กเมื่อมีเจ้าของข้อมูลและแหล่งอ้างอิง |
| Multi-turn evaluation / Future Scam Detection | มี CLI test source สำหรับ turn/reset และโมดูลเฉพาะโดเมนที่ยกตัวอย่างข้างต้น | ยังไม่มี Session contract หรือ Scam Detection | กำหนดเกณฑ์หลายข้อความก่อนลงมือ งานความเสี่ยงต้องมีการประเมินแยกและ Owner อนุมัติ |

## 6. Memory และ Context Analysis

### หลักฐานจาก PyBot

- **การจำชื่อ** `facts.extract()` และรูปประโยคแนะนำตัวอ่านชื่อจากข้อความอังกฤษ `memory_store._observe()` รวมค่าที่สกัดแล้วส่งเข้า `remember()` ซึ่งบันทึกชื่อปัจจุบันและหลักฐานใน `facts_log` เมื่อคำถามเรียกชื่อเข้าทาง `memory_store.respond → _the_store_reply → store_replies._name_reply` ฟังก์ชันอ่าน `name(memory)` และเสนอคำตอบ ถ้าไม่มีชื่อจะตั้ง `asked_for = "name"` ใน State ของ candidate เพื่อให้ข้อความถัดไปอ่านเป็นการให้ชื่อได้ คำตอบที่ออกจริงยังผ่าน Arbiter [Name patterns][name-patterns] · [Store][store] · [Recall name][recall-name]
- **Lifecycle และ isolation** `chat` สร้าง dict ใหม่และแทน dict เมื่อ `/reset` ส่วน one-shot ใช้ dict ใหม่ต่อคำถามและ pipe ใช้ dict เดิมต่อ stream การเรียก Runtime โดยตรงขึ้นกับ caller ว่าจะส่ง dict เดิมหรือแยกกัน `tests/test_cli.py::test_reset_makes_pybot_forget_what_was_said` ตรวจจำนวน turn ก่อนตอบเป็น `[0, 1, 0]` เมื่อ Reset หลักฐานคือ assertion ในซอร์ส [CLI][cli] · [CLI tests][cli-tests]
- **ข้อเท็จจริงและความขัดแย้ง** `user` เก็บค่าปัจจุบัน `others` แยกผู้ถูกกล่าวถึง และ `facts_log` ของเส้นทาง `remember()` เก็บค่ากับ turn และข้อความ กฎ correction ใน `memory_store._observe` จัดการกรณีเฉพาะก่อนบันทึกตามปกติ ส่วน `counts.observe` ใช้ `user["how_many"]` เป็น map ของชนิดสิ่งของไปยังจำนวนเต็มและเขียนตรงเมื่อได้ค่าใหม่ `counts.answer` คืนจำนวนที่ทราบและระบุจำนวนที่ไม่ทราบได้สำหรับคำถามที่เข้ารูป [Memory][memory] · [Store][store] · [Counts][counts]
- **กรณีใกล้เคียงการให้ขนม** `_forget_denied()` เรียก `facts.given_away_one(text, own)` อ่านรูปอังกฤษและเล็งชนิดสัตว์ที่มี `count ≥ 2` หากเหลือชนิดเดียวจึงส่ง record ให้ `memory.forget(memory, "pets", ...)` ลด count หนึ่งและลบ field เมื่อเหลือหนึ่ง รายการใน `gone` นับ record ที่เอาออก จึงอาจคืนรายการว่างแม้ count ลดลง รูปแบบนี้ขึ้นกับรายการสัตว์และ cue ภาษาอังกฤษ ตัว matcher ไม่มีการกรองคำปฏิเสธหรือสมมติฐานภายใน `given_away_one` เอง และ state representation คนละส่วนกับ count ทั่วไป จึงยังไม่มีหลักฐานว่าทำ transition เดียวกันกับขนม [Observer call][pet-store] · [Pet reference][pet-facts] · [Decrement][forget]
- **การเก็บและการลืม** `runtime.turn` เพิ่มข้อความและคำตอบท้าย `turns` โดยไม่มีเพดานรวมในฟังก์ชัน `remember` จำกัดบางรายการ เช่น `LIST_FACTS` เหลือแปดรายการ แต่ `facts_log` ใช้ append และ `forget` ลบค่าปัจจุบันตามชนิด โดยประวัติข้อความยังอยู่ หน้าต่างย้อนหลังสี่ข้อความใน Understanding และค่า default แปดในบาง helper ของ History จำกัดการค้นของแต่ละเส้นทาง `compose.pick` ยังอ่านประวัติเต็ม ขนาดความจำจริงและระยะเวลาที่ข้อมูลคงอยู่ใน process ยัง Not Verified [Runtime][runtime] · [Memory][memory] · [Reading][reading] · [History][history] · [Composition][compose]
- **ขอบเขตการแยก State** `observe` และ `after` เขียน dict หลักก่อนและหลังการเลือก สำเนาของ `respond` แชร์ `turns` และ `_copy` คืน dict เดิมเมื่อ deepcopy ล้มเหลว จึงไม่รับประกัน rollback ทุกกรณี มี cache ระดับโมดูลด้วย เช่น `saving_followup._SEEN` เก็บ input/reply โดยใช้ identity ของ dict และข้อมูล turn และล้างเมื่อเกินเกณฑ์ โค้ด Reset แทน conversation dict แต่ไม่มีการล้าง cache นี้จาก CLI การรั่วข้ามผู้ใช้และผลการทำงานพร้อมกันยัง Not Verified [Runtime][runtime] · [Saving cache][saving-hook] · [CLI][cli]

### ขอบเขตที่เสนอสำหรับโครงการ

| ประเภท | อายุและการใช้งาน |
| --- | --- |
| Session Memory | State เชิงโครงสร้างใน RAM ต่อ Session ให้ caller ถือและปิดหรือ Reset อย่างชัดเจน เก็บเฉพาะ slot ที่อนุมัติ เช่น Entity ID ภายใน Session, เจ้าของข้อมูล, จำนวนและหน่วย, turn ID, Rule ID และสถานะของข้อเท็จจริง |
| Persistent Memory | ข้อมูลที่คงหลังปิด process หรือเชื่อมข้ามอุปกรณ์ อยู่นอกขอบเขตรอบแรกและต้องมีการตัดสินเรื่องสิทธิ์ อายุข้อมูล และการลบก่อนเสนอพัฒนา |
| Feedback History | หน่วยความจำของ UI สำหรับทบทวนและส่งออกโดยสมัครใจตาม TASK-016 การส่งออกเป็นขั้นตอนเก็บหลักฐานวิจัย เมื่อมี Session API ในอนาคต UI อาจมีคำสั่งล้าง Session แยกจากการวาดหน้าจอใหม่ โดยให้ Owner อนุมัติ semantics ของคำสั่งก่อน |

เสนอให้เริ่มจาก State ว่างทุก Session และใช้สิทธิ์ของ caller เป็นขอบเขตการเข้าถึง State เก็บเพดานจำนวน fact, candidate reference และอายุบริบทเป็นจำนวน turn กำหนดนโยบายเมื่อเต็มหรือข้อมูลหมดอายุให้ตรวจซ้ำได้ การถอน fact ควรลบทั้งค่าที่ใช้งานและดัชนีอ้างอิงที่เกี่ยวข้อง การหมดอายุหรือ Reset คืนสถานะ «ไม่ทราบ» และยกเลิกคำถามค้าง หากอนุญาตให้ trace ให้ใช้เหตุผล, turn ID และ spans ใน turn ที่เหมาะสม โดยหลีกเลี่ยงการเก็บบทสนทนาดิบและข้อมูลอ่อนไหวอัตโนมัติ

ทุก turn แยกข้อเสนอเปลี่ยน State ออกจากการยืนยันผล ใช้เฉพาะข้อมูลที่รู้ผู้พูดและเจ้าของ การแก้ไขควรเจาะ fact เดิมได้หนึ่งรายการ ข้อขัดแย้งที่ไม่ชัดให้ถามกลับและคงค่าปัจจุบัน ข้อความอ้าง คำถาม และสมมติฐานเป็นหลักฐานสำหรับตีความโดยไม่มีสิทธิ์แก้ fact โดยปริยาย ถ้าขยายสู่ app ที่มีหลาย turn พร้อมกัน ให้ serialize ต่อ Session หรือใช้ revision เช็กการอัปเดตชนกัน และกำหนดวิธีป้องกันการใช้ event เดิมซ้ำก่อนเปิดรับ retry

## 7. Mathematical Reasoning Analysis

**Verified from Source** `answers._respond()` ส่งข้อความ reading และ State เข้า `maths.solve()` ตัว solver คืนคำตอบรูปแบบเฉพาะที่ให้ผลอย่างแรกหรือใช้ `_calc()` ท้ายสุด นิพจน์ถูกจำกัดอักขระและความยาวก่อน parse เป็น AST จากนั้น `_eval()` เดิน node ด้วย operation ที่อนุญาตและจำกัด exponent บางกรณี การหารด้วยศูนย์หรือ parse ผิดใน `_calc` คืน `None` ซึ่งเปิดให้เส้นทางตอบอื่นทำงานต่อ [Answers call][math-call] · [Solver][math] · [Arithmetic parser][calc]

**Verified from Source** `_percent_of_the_figure_in_the_chat()` รับเปอร์เซ็นต์เมื่อไม่มีจำนวนฐานในข้อความและมีคำอ้างหรือรูปคำถามที่เข้าเกณฑ์ `_amount_in_the_chat()` อ่านข้อความผู้ใช้สาม turn ล่าสุด เลือกจำนวนท้ายข้อความที่เข้าเกณฑ์หลังตัดเปอร์เซ็นต์ และกำหนดค่าขั้นต่ำ 10 ผลเป็นข้อความคำนวณโดยไม่มีการหักยอดใน State สำหรับเส้นทางนี้ ส่วน `saving_followup._read → saving.the_gap_left → _gap_said` ใช้เป้าหมายและยอดที่อ่านได้จากบริบทมาหาส่วนต่างเมื่อยอดต่ำกว่าเป้าหมาย ทั้งสองกรณีต่างจากการลด count ของสัตว์ใน §6 [Percent follow-up][percent] · [Saving hook][saving-hook] · [Saving calculation][saving]

**Inference** คำอ้างอย่าง «จากยอดนั้น» ต้องผูกกับยอดที่มีเจ้าของ หน่วย และหลักฐานก่อนคำนวณ การหยิบตัวเลขล่าสุดอาจเอาวันที่ จำนวนครั้ง หรือยอดคนละรายการมาใช้ ผลเลขที่ถูกต้องจึงยังอธิบายเหตุการณ์ผิดได้

### ขั้นตอนที่เสนอสำหรับภาษาไทย

| ขั้น | Input → Output และเกณฑ์พฤติกรรม |
| --- | --- |
| Language Understanding | ข้อความพร้อมบริบทจำกัด → ประเภทคำกล่าวและขอบเขตของ clause เช่น เหตุการณ์เกิดแล้ว การขอคำนวณ หรือสมมติ แยก «ให้ไปแล้ว» จาก «ถ้าให้» และ «ยังไม่ได้ให้» |
| Number Extraction | Matching Text → ค่าและ span รองรับเลขอารบิก `4`, เลขไทย `๔` และคำ `สี่` ผ่านรูปจำนวนภาษาไทยที่ตกลงไว้ เช่น กฎของ «สิบ» และ «เอ็ด» เก็บ token เดิมสำหรับ trace แยกจำนวนจากหมายเลขอ้างอิง วัน และตัวเลขในคำอ้าง เทียบรูปที่ผสมชุดตัวเลขหรือการเขียนแบบไม่ชัดตามนโยบายที่อนุมัติ |
| Unit Extraction | จำนวนกับคำติดกันหรือเว้นวรรค → หน่วยหรือ classifier เช่น `ชิ้น`, `ลูก`, `บาท` ระบุกรณีที่ไม่มีหน่วย หลีกเลี่ยงการเทียบข้ามหน่วยหรือสกุลเงินหากไม่มีการแปลงที่อนุมัติ |
| Entity Binding | จำนวน หน่วย ผู้พูดและข้อมูล Session → Entity เดียวพร้อมหลักฐาน หรือผลว่าไม่ทราบ/กำกวม หลีกเลี่ยงการเลือก Entity จากความใหม่อย่างเดียว |
| Operation Selection | เหตุการณ์กับ Entity ที่ยืนยันได้ → operation แบบจำกัด เช่น compare, add, subtract แยกการกำหนดยอดใหม่ออกจากการบวกเพิ่ม |
| Calculation | operation กับ operands ที่ตรวจแล้ว → จำนวนและหน่วย หรือข้อผิดพลาดตามสัญญา ใช้จำนวนเต็มสำหรับ count และพิจารณา fixed-point สำหรับยอดเงินในอนาคต กำหนดขอบเขตขนาด นโยบายค่าติดลบและการปัดเศษ หากรองรับหารภายหลังให้ตรวจศูนย์ก่อน ไม่มีการใช้ `eval()` หรือ execute ข้อความผู้ใช้ |
| State Transition | ผลคำนวณพร้อมประเภทข้อความ → proposed delta เมื่อเป็นเหตุการณ์ที่ยืนยันและมีหลักฐานครบ กรณีสมมติคำนวณชั่วคราว คงค่าจริงตามเดิม |
| Response Generation | ผลเชิงโครงสร้าง → คำตอบที่ระบุจำนวน หน่วยและที่มา หรือถามเฉพาะข้อมูลที่ขาด กรณีไม่ทราบบอกว่าไม่ทราบ กรณีหน่วยไม่ตรงหรือหารด้วยศูนย์คืนเหตุผลและคง State เดิม |

ประโยชน์ใกล้เป้าหมายที่สุดคือแยกและเทียบจำนวนที่กล่าวถึงในหลาย turn เช่น ยอดที่แสดงกับยอดที่ถูกขอซ้ำในกรณีสมมติ ความต่างเป็นเพียงหลักฐานหนึ่งของการวิเคราะห์ในอนาคต การบวกและลบขนาดเล็กเหมาะกับการทดสอบการผูก Entity และความถูกต้องของ transition ส่วนสูตรทั่วไป สมการ และการแปลงหน่วยหลายชนิดยังไม่มีกรณีใช้งานที่ต้องรองรับทันที

## 8. กรณีศึกษาภาษาไทยแบบ Multi-turn

ผลทั้งหมดเป็น **Proposed** เพื่อคุยกับ Owner และเป็นโจทย์สำหรับออกแบบหลายข้อความ ชื่อประเภทข้อความในตารางเป็นคำอธิบายทางภาษา ส่วน Intent Taxonomy V0.1 ยังคงเดิม

| กรณีและข้อความตามลำดับ | ภาษา เจตนา Entity และการอ้างอิง | Expected behavior และ State transition | ความเสี่ยงและคู่เทียบ |
| --- | --- | --- | --- |
| A · «ผมชื่อสมชาย» → «ผมชื่ออะไร» | รู้ว่า «ผม» คือผู้พูดทั้งสองรอบ ชื่อเป็น slot ของผู้พูด เทิร์นสองเป็นคำถามเรียกข้อมูล | ว่าง → ชื่อที่ผู้พูดระบุ → ตอบ «สมชาย» โดยคงค่าเดิม | แยกจาก «คุณชื่ออะไร» ซึ่งถามบอต และ «เพื่อนผมชื่อสมชาย» ซึ่งเปลี่ยนเจ้าของข้อมูล ชื่อในตัวอย่างเป็นสมมติ |
| B · «ผมมีขนม 4 ชิ้น» → «ให้เพื่อนไป 1 ชิ้น เหลือเท่าไหร่» | ประธานและกรรมของ clause แรกในเทิร์นสองถูกละ «เพื่อน» คือผู้รับ «ชิ้น» ช่วยผูกกับขนม «ไป» และ «เหลือ» เป็นหลักฐานให้ตีความว่าเกิดแล้วในบริบทนี้ | ว่าง → ขนม 4 ชิ้น → หักหนึ่งครั้งและตอบ 3 ชิ้นเมื่อเงื่อนไขผูก Entity และตีความว่าเกิดแล้วครบ | ถ้าคำบอกเวลาไม่ชัดให้ถามว่าให้แล้วหรือยัง หลีกเลี่ยงการหักซ้ำเมื่อส่ง event เดิมซ้ำ |
| C · «ผมมีขนม 4 ชิ้น» → «เมื่อกี้พูดผิด จริง ๆ มี 6 ชิ้น» | คำแก้ไขชี้กลับไปยังข้อเท็จจริงของผู้พูด หน่วยและ focus ช่วยระบุขนม | 4 → แทนด้วย 6 ชิ้นและตอบรับการแก้ไข พร้อม turn อ้างอิงของค่าใหม่ | แยก `replace` จาก «ซื้อเพิ่ม 6 ชิ้น» ถ้าแก้ได้หลาย fact ให้ยืนยันว่าหมายถึงรายการใด |
| D · «ผมมีขนม 4 ชิ้น» → «ถ้าให้เพื่อนไป 1 ชิ้น จะเหลือเท่าไหร่» → «ตอนนี้ผมมีขนมกี่ชิ้น» | «ถ้า» และ «จะ» ยกกรอบสมมติ «ตอนนี้» ชี้ไปที่ fact จริงที่ผู้พูดเคยระบุ | ว่าง → 4 → ตอบเงื่อนไขว่าเหลือ 3 แต่คง 4 → ตอบ 4 และคง 4 | ผลในคำตอบของบอตห้ามกลายเป็น fact โดยอัตโนมัติ |
| E · «ผมมีขนม 4 ชิ้น และมีส้ม 5 ลูก» → «ให้เพื่อนไป 1 เหลือเท่าไหร่» | มีสอง Entity ของผู้พูด กรรมและ classifier ของเลข 1 ถูกละ | เก็บขนม 4 กับส้ม 5 → ถาม «ให้ขนมหรือส้มไปครับ» และคงทั้งสองยอด | หากมี follow-up «ส้ม» ให้ใช้กับคำถามค้างที่ยังอยู่ในอายุที่อนุมัติและ commit ครั้งเดียว หากเปลี่ยนเรื่องให้ยกเลิกคำถามค้าง |
| F · Session A เก็บขนม 4 ชิ้น → Session B ถาม «ผมมีขนมกี่ชิ้น» → Reset A แล้วถามอีกครั้ง | Entity มีชื่อเดียวกัน แต่ไม่มี fact ใน B หรือ A หลัง Reset | B และ A หลัง Reset ตอบว่าไม่ทราบ ไม่บันทึกค่า 0 และไม่อ่าน turn หรือคำถามค้างของ A เดิม | ทดสอบสลับ A/B และเริ่มใหม่ใน process เดิม กรณี «ผมไม่มีขนมเลย» ที่เป็น statement ชัดเจนเป็นกรณีแยกสำหรับนโยบายค่า 0 |
| G · มีขนม 4 → «ผมยังไม่ได้ให้เพื่อนไป 1 ชิ้น» → «เพื่อนบอกว่า ‘ผมมีขนม 6 ชิ้น’» → «ตอนนี้เหลือกี่ชิ้น» | «ยังไม่ได้» ปฏิเสธเหตุการณ์ให้ คำอ้างมีผู้พูดในคำพูดเป็นเพื่อน ไม่ใช่เจ้าของ Session | คง 4 ทั้งจากการปฏิเสธและการอ้างคำพูด ตอบ 4 เมื่อคำถามสุดท้ายผูกกับขนมของผู้ใช้ได้ | ถ้า scope ของคำปฏิเสธหรือเจ้าของคำอ้างไม่ชัด ให้ถามกลับโดยคงค่าเดิม |

เกณฑ์ร่วมที่เสนอให้ตรวจต่อ turn ได้แก่ ชนิดข้อความ เจ้าของและ Entity ที่เลือก หรือสาเหตุที่เลือกไม่ได้ ผลคำนวณถ้ามี State ก่อนและหลัง เหตุผลที่เขียนหรือคง State และสอดคล้องกับคำตอบที่ผู้ใช้เห็น เพิ่มคู่เทียบแบบมี/ไม่มีช่องว่าง ตัวเลขไทยและคำจำนวน คำลงท้าย การเปลี่ยนหัวข้อ และการสลับ Session โดยให้ Owner ตรวจ expected outcomes ก่อนใช้เป็นสัญญา

## 9. ทางเลือกสถาปัตยกรรม

| ทางเลือก | ข้อดี | ต้นทุนและผลต่อการพอร์ต |
| --- | --- | --- |
| A · คง Stateless API และเพิ่ม Session API ที่รับ State แล้วคืนผลพร้อม State ใหม่ | replay ได้จากข้อความและ State ตั้งต้น แยกตัวตนของ Session ให้ caller จัดการ ระบุ delta ที่ยอมรับและเหตุผลได้ชัด | ต้องกำหนด contract, ownership, version และความหมายของการ commit ให้ชัด ต้นทุนต่ำเมื่อ State เล็ก โครงสร้างค่าพื้นฐานพอร์ตและเทียบผลข้ามภาษาได้ง่าย |
| B · คง Stateless API และเพิ่มอ็อบเจ็กต์ Session ที่มี `process` และ `reset` | ใช้จาก CLI หรือ app ง่าย อายุของ State ผูกกับอ็อบเจ็กต์ | API ต้องกำหนด concurrency, queue, reset และข้อผิดพลาดระหว่าง turn ระวัง caller สร้าง instance ใช้ข้ามผู้ใช้ สามารถทำเป็น adapter บนแนวทาง A เมื่อมีหลักฐานว่าจำเป็น |
| C · ให้ Application ถือประวัติแล้วประกอบ prompt หรือ payload ส่งเข้า Stateless Engine | เปลี่ยน Engine น้อยสำหรับการทดลอง UX | ถ้ายังใช้ `process_text()` เดิม การรวมข้อความจะเปลี่ยนความหมายและไม่รักษา provenance ของ turn แต่ละแอปต้องทำ policy ซ้ำ เพิ่มภาระพอร์ตและความเสี่ยงเก็บข้อมูลเกินจำเป็น |
| D · Runtime แบบ PyBot ให้หลายโมดูลเสนอคำตอบพร้อม State | โมดูลเฉพาะโดเมนพัฒนาควบคู่กันได้และใช้ arbitration ร่วมกัน | ต้องกำหนด isolation ของ hooks, state ownership และต้นทุนการ copy รวมถึง trace เมื่อเกิด failure ซับซ้อนเกินกว่ากรณีศึกษาเริ่มต้น |

เสนอ **A** สำหรับเปรียบเทียบพฤติกรรมหลัง Owner เลือก cases โดยให้ State เป็นค่าที่ชัดเจนและเล็ก แล้วพิจารณา B ตามความต้องการของ adapter ขั้นประมวลผลที่เสนอคือ อ่านข้อความและหาหลักฐาน → แปลเป็นเหตุการณ์กับ Entity → แก้ reference จาก State ที่อ่านอย่างเดียว → ตรวจ delta → ส่งผลและ State ถัดไป → ประกอบคำตอบจากผลที่สอดคล้องกับ transition ทั้งหมดนี้เป็นข้อเสนอและยังไม่มี API ใหม่

สำหรับการพอร์ต ให้ตกลงความหมายของ Unicode normalization, หน่วย offset แบบ code point, ตำแหน่งต่อ turn, รูปค่า unknown, การแทนจำนวนและการเรียงผลให้ตรงกันก่อน สร้าง fixture ที่มี state-in, text, decision, state-out และ reset เพื่อใช้ตรวจผลเทียบ Python reference ภายหลัง ให้ application adapter จัดการ I/O, lifecycle และ feedback consent ภาษาที่ใช้จริงและวิธีฝัง Core รอผล feasibility และการทดลองตามแผนเดิม [Cross-platform Feasibility](cross-platform-feasibility.md)

## 10. ข้อเสนอแนะและลำดับงานถัดไป

| ลำดับและงานที่เสนอ | Dependency และเงื่อนไขความพร้อม |
| --- | --- |
| 1 · Thai NLU และ Multi-turn Behavioral Specification | Owner เลือกกรณีและผลคาดหวังจาก §8 ให้ครอบคลุมการยืนยัน แก้ไข อ้าง ปฏิเสธ สมมติ กำกวม และ Reset ระบุพฤติกรรมเดิมที่ต้องรักษาก่อนปรับ runtime ให้ Manual Review TASK-012 เดินตามเกณฑ์เดิมและคงขอบเขตของผลแยกกัน |
| 2 · Entity, quantity, unit และการผูก reference แบบแคบ | ต้องมีขอบเขตภาษาที่อนุมัติและคู่เทียบ ผลต้องอ้างช่วงข้อความและบอกเหตุผลเมื่อ Entity/เจ้าของไม่ชัด เริ่มจาก fact ชนิดเดียวในครั้งแรกและตรวจกรณีไม่มี State |
| 3 · Bounded in-memory Session และ Response Composition | ต้องมีเกณฑ์ lifecycle และ transition ที่ Owner ยืนยัน ตรวจ isolation, reset, correction, invalid input, คำถามค้าง และผลตอบพร้อม trace เทียบ Regression เดิม และใช้ fixture หลายข้อความที่ Owner ตรวจแล้ว |
| 4 · Contextual Arithmetic แบบจำกัด | รอผลที่แสดงว่า binding และการอัปเดต State ผ่านการประเมินก่อน เริ่มจากเปรียบเทียบและบวก/ลบจำนวนเต็มในหน่วยเดียว เงื่อนไขสมมติและผลหลัง commit ต้องตรวจซ้ำได้ |
| 5 · Future Scam Detection | ต้องตกลงนิยามสัญญาณ หลักฐานข้ามข้อความ วิธีระบุผู้พูดและคำกล่าวอ้าง ชุดประเมินแยก และเกณฑ์การถามกลับหรือไม่สรุปความเสี่ยง การตรวจต้องวัด false positives และความถูกต้องของหลักฐานประกอบตามกรณี |

หลักการจาก PyBot ที่ควรใช้คือแยกการอ่าน การจำ และการตอบ พร้อมตรวจเส้นทางผู้ชนะ ส่วนวิธีตัดสินผู้พูด ขอบเขตคำอ้าง หน่วย/ลักษณนาม และสิทธิ์การอัปเดต State ควรออกแบบจากกรณีภาษาไทยของโครงการเอง ก่อนขยายจำนวนกฎหรือโดเมน

## 11. ข้อจำกัด

- การตรวจครอบคลุมเส้นทางที่อ้างและตัวอย่างโมดูลที่เกี่ยวข้องใน snapshot ไม่มีการรัน PyBot และไม่มีผล Benchmark หรือข้อสรุปความครอบคลุมทั้งหมด การยืนยันตัวอย่างของ Owner เพิ่มเติมต้องใช้ข้อความ literal และ revision ที่ Owner ใช้หรือ source เพิ่มเติมหากต่างจาก snapshot รายงานฉบับเต็มของ TASK-001 ยังเป็นหลักฐานจาก Owner
- ผลภายในของ TASK-012 ที่รายงานเป็นการตรวจอัตโนมัติบน Development Set 32 รายการ Manual Review ยัง Pending ทั้ง 32 รายการ โครงการยังไม่มีผลประเมิน Multi-turn หรือ Scam Detection และไม่มีการเข้าถึง Feedback ส่วนตัวหรือ Held-out Set สำหรับงานนี้ [Evaluation report](../reports/v0.1-development-evaluation.md)
- Terminal Chat มีหลักฐาน macOS ตาม TASK-016 ส่วน Windows และ Linux เป็น `NOT_TESTED` Native PoC, benchmark และภาษา Production ยังรอการตัดสินใจ [README](../README.md#getting-started) · [Cross-platform Feasibility](cross-platform-feasibility.md)
- ค่าที่เสนอใน §6–10 ต้องผ่าน Owner Review ก่อนใช้กำหนดงาน implementation หรือ Regression Contract

[upstream-readme]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/README.md
[commit]: https://github.com/huggingface/pybot/commit/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e
[archive]: https://codeload.github.com/huggingface/pybot/tar.gz/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e
[metadata]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/pyproject.toml
[license]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/LICENSE
[cli]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/pybot.py#L46-L160
[runtime]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py#L25-L120
[normalization]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L6687-L6920
[understanding]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py#L1557
[reading]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py#L1891-L1980
[kinds]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/kinds.py#L6065
[understand-hook]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/understand.py
[intent-hook]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/intent.py
[extract]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/facts.py#L10188
[entities]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/topics.py#L3587-L3660
[store]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/memory_store.py
[store-replies]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/store_replies.py
[memory]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/__init__.py
[forget]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/__init__.py#L533-L597
[history]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/history.py#L494-L601
[references]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L433-L485
[pet-store]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/memory_store.py#L1112-L1157
[pet-facts]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/facts.py#L6031-L6064
[counts]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/counts.py#L828-L985
[answers]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/answers.py
[math-call]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/answers.py#L11088
[math]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/maths.py#L5033-L5083
[calc]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/maths.py#L58-L131
[percent]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/maths.py#L1351-L1393
[saving]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/saving.py#L411-L446
[saving-hook]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/saving_followup.py#L65-L145
[domains]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/__init__.py#L70-L165
[lookup]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L3850
[index]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4649-L4694
[lookup-find]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L5128
[compose]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/__init__.py#L310-L350
[fallback]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fallback_chain.py
[arbiter]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py
[safety]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/safety.py#L9166
[cli-tests]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/tests/test_cli.py#L123-L133
[name-patterns]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/facts.py#L275-L309
[recall-name]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/store_replies.py#L5423-L5437
