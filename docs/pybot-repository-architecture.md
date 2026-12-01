# การตรวจสถาปัตยกรรมและความสามารถของ PyBot ทั้ง Repository

TASK-017-R4 · `research/pybot-capability-gap` · 1 ธันวาคม 2026 · **Static analysis พร้อม Owner Review**

## 1. แหล่งที่มาและ revision

ตรวจ [Official Repository][repo] ผ่าน HTTPS โดย [Repository metadata][repo-api] ระบุ default branch `main` และ [Default branch revision][head-api] ระบุ `7d63c7fbebb44c7e466e5c8b5c1f341ab767929e` เวลา commit `2026-11-16T11:07:29Z` ตรงกับ TASK-001 และ R1 จึงไม่มีความแตกต่างของ revision ระหว่างสองรอบ ข้อค้นพบใหม่เกิดจากการขยายขอบเขตการอ่าน ค่า `SOURCE_COMMIT` ใน CLI ยังเป็น `24cbc0439e07fd015c0747ab3be6e782a42b5c5b` ตามที่ R1 บันทึก ใช้ public revision ข้างต้นเป็นฐานเดียวสำหรับข้อสรุปเรื่องซอร์ส [Commit][commit] · [R1](pybot-capability-gap-analysis.md) · [CLI][cli]

ดาวน์โหลด [archive ตาม revision][archive] ด้วย HTTPS และเก็บนอก Repository โครงการ SHA-256 ของ archive ตรง R1 ที่ `dd64eb19e7e4c89fe11155aa9d71cfa6fd2633637433ade526eeac352035d287` ตรวจรายชื่อ พาธ และ object hash ของไฟล์กับ [GitHub REST tree][tree] ที่ไม่ truncated ตรง **537/537** ไฟล์ Tree object คือ `c209def0c24f26e6d328ceb99cbf6910f847357b` SHA-256 ของ JSON response ที่ได้รับคือ `c9f9e1a6183d7c1ee9135ed974279fc89c2b8502c773c9b3b8dedc73da326013` และ SHA-256 ของ manifest รายไฟล์ที่เรียงตามพาธคือ `7fd6c3aab0cb3721e23edbab752db8797791722877b14c8ab143248e1cb6feac` ใช้บรรทัด `<SHA-256>  <POSIX path>\n` แบบ UTF-8 รอบนี้ไม่มีการใช้คำสั่ง Git, import, execute หรือทดสอบ PyBot

เอกสารประกอบการประเมินมาจาก [Hugging Face World README][world] ที่ `8b9329d60446fc9212ba32b24ee80353474ef1f9` SHA-256 `ad91bc5114f1ca2900e0c5e6fd0be15a99bf84b1601961580c507c1302f07199` และ [SmolTalkBench Dataset Card][bench] ที่ `e4bc258ec8b9380f5fa79725285a13ffa2c07670` SHA-256 `0633dc4cd7d33149740193325870c6aeed27c6e9b64c6c5cb69d8a1ef213afaf` ใช้เป็นหลักฐานของกระบวนการที่ upstream เอกสารระบุ ส่วนกรณีขนมภาษาไทยยังเป็น **Owner Observation** จาก R1 โดยยังไม่มีตัวอย่าง literal, revision ของโปรแกรมที่ทดลอง หรือผลรันที่ยืนยันได้

## 2. Repository inventory

นับไฟล์ปกติจาก archive รวมไฟล์ซ่อน แยกโฟลเดอร์ย่อย 9 พาธจาก root นับบรรทัดกายภาพของไฟล์ข้อความรวมบรรทัดว่างและ comment ถ้าบรรทัดท้ายไม่มี newline ให้นับด้วย PNG มีจำนวนไฟล์และไม่มี line count ใช้ CPython 3.14.8 กับ `tokenize.open()` และ `ast.parse()` อ่านโครงสร้าง Python ทุกไฟล์ นับ node ของ `FunctionDef` / `AsyncFunctionDef`, `ClassDef`, `Import` / `ImportFrom` รวม scope ซ้อนและ conditional import ตัวเลขเป็นจำนวนประกาศหรือคำสั่งในซอร์ส

| พาธ | ประเภท | ไฟล์ | บรรทัด | AST ฟังก์ชัน / คลาส / import |
| --- | --- | ---: | ---: | ---: |
| `pybot.py` | CLI source | 1 | 197 | 9 / 0 / 8 |
| `bot/` เฉพาะไฟล์ระดับนี้ | Runtime, package และ stdin entry point | 3 | 140 | 7 / 0 / 6 |
| `bot/modules/` | Hook modules, arbiter และ helpers | 110 | 80,926 | 1,409 / 1 / 555 |
| `bot/understanding/` | ตัวอ่านภาษาอังกฤษ ตารางศัพท์และกฎ | 13 | 25,026 | 595 / 1 / 47 |
| `bot/memory/` | ตัวอ่าน/จัดเก็บ fact และประวัติ รวมตาราง | 117 | 109,319 | 3,282 / 1 / 586 |
| `bot/knowledge/` | ข้อมูลและกฎคำตอบในไฟล์ Python, index, maths และ units | 159 | 316,853 | 3,663 / 2 / 578 |
| `bot/compose/` | กฎประกอบคำตอบและข้อความสำเร็จรูป | 126 | 104,287 | 2,031 / 0 / 401 |
| `tests/test_cli.py` | Public tests | 1 | 161 | 18 / 5 / 9 |
| `README.md`, `LICENSE` | คู่มือและ Apache-2.0 | 2 | 299 | — |
| `pyproject.toml`, `.gitignore`, `.github/dependabot.yml` | Package/build และ repository configuration | 3 | 53 | — |
| `assets/banner.png`, `assets/progress.png` | ภาพประกอบที่เผยแพร่ | 2 | — | — |
| **รวม** | **Python 530, อื่น ๆ 7** | **537** | **637,261** | **11,014 / 10 / 2,190** |

- Source ฝั่งผลิตภัณฑ์มี **529 Python files, 636,748 บรรทัด** เมื่อรวม CLI และ `bot/` ชุดข้อมูลความรู้และ response pools ฝังอยู่ในตัวเลขนี้ เพราะประกาศเป็น Python objects, strings และ callables ไม่มีไฟล์ weights, standalone dataset หรือ raw benchmark results ใน tree ภาพกราฟเป็น publication artifact แหล่งสร้างกราฟและข้อมูลดิบที่ใช้สร้างยังไม่ได้ตรวจ
- ผลนับ `bot/` ตรง **528 Python files** และได้ **636,551 บรรทัด** เทียบกับประมาณ 640,000 ใน README ตัวเลขราย subsystem ใกล้เคียงค่าปัดเศษที่ upstream ระบุ เช่น Knowledge 316,853 เทียบกับ 317,000 ส่วนคำกล่าวประมาณ 550,000 บรรทัดของชุดทดสอบที่ agents เขียนเป็นคนละขอบเขตกับไฟล์ทดสอบ 161 บรรทัดใน public snapshot [README ที่ revision นี้][readme] · [Public tests][tests]
- `pyproject.toml` ระบุ version `0.1.0`, Python `>=3.8`, runtime dependencies ว่าง ใช้ `setuptools>=64` ตอน build และ package discovery สำหรับ `bot*` AST พบชื่อ import ภายนอก standard library เพียงชื่อ package ภายในโครงการนี้ตามการเทียบด้วย `sys.stdlib_module_names` ของ Python ที่ใช้ตรวจ ความเข้ากันได้จริงกับ Python 3.8 และ optional import ยังไม่ได้รัน `.github/` มี Dependabot สำหรับ GitHub Actions และไม่มี workflow ใน snapshot นี้ [Package metadata][metadata] · [Dependabot][dependabot] · [License][license]

## 3. แผนภาพสถาปัตยกรรม

```mermaid
flowchart TD
    CLI["pybot.main หรือ bot.__main__.main"] --> TURN["runtime.turn(text, memory)"]
    TURN --> OBS["observe บน State ร่วม"]
    OBS --> NLU["understand / intent"]
    OBS --> STORE["memory_store และ observers เฉพาะด้าน"]
    NLU --> READ["understood: words, clauses, wants, entities, references"]
    STORE --> FACT["user, others, facts_log และข้อมูลตามโดเมน"]
    READ --> RESP["respond บนสำเนา State ต่อ candidate"]
    FACT --> RESP
    RESP --> KB["Knowledge lookup / maths / units"]
    RESP --> COMPOSE["Response pools / clarification / fallback"]
    KB --> RESP
    COMPOSE --> RESP
    RESP --> ARB["arbiter.choose"]
    ARB --> END["นำ State ของผู้ชนะกลับ → after → เพิ่ม turns"]
    END --> OUT["reply, module, candidates"]
```

แผนภาพแสดงเส้นทางหลักแบบ static โมดูลตอบบางส่วนอ่านทั้งประวัติและ reading ใช้ตัวช่วยจากหลาย subsystem และบางตัวไม่เสนอคำตอบเลยเมื่อเงื่อนไขไม่ครบ [Runtime][runtime] · [Understand hook][understand-hook] · [Arbiter][arbiter] · [Answers][answers]

## 4. การวิเคราะห์ subsystem จาก source

### Runtime และ arbitration

- **Verified from Source** `pybot.main()` เลือก interactive, one-shot หรือ stdin pipe ส่วน `bot.__main__.main()` เป็น I/O protocol แบบหนึ่งคำตอบต่อบรรทัด `one_shot` ใช้ dict ใหม่ต่อคำขอ `pipe` ใช้ dict ตลอด stream และ `chat` สร้าง dict ใหม่เมื่อ `/reset` แยก I/O จากการเลือกคำตอบ [CLI][cli] · [Line protocol][main]
- **Verified from Source** `runtime.load_modules()` ค้นหา `bot/modules` ด้วย `pkgutil` และ import ตามพาธ ข้าม import exception ใช้ priority ค่าเริ่มต้น 0 แล้วเรียงจากมากไปน้อยและตามชื่อไฟล์ `_hooks` ผูก callable ที่พบ `understand` 10,000 และ `intent` 9,500 ทำงานใน observe ส่วน `safety` 9,000, `memory_store` 7,000 จาก `store_lines`, `answers` 0 และ `greeting` −1,000 เป็นตัวอย่างในเส้นทางตอบ [Runtime][runtime] · [Intent hook][intent-hook] · [Memory priority][store-lines] · [Safety][safety]
- **Verified from Source** `turn()` เรียก observers บน State จริง แล้วสร้างสำเนาสำหรับทุก `respond` คัดเฉพาะข้อความตอบที่มีเนื้อหา แลก State กับสำเนาผู้ชนะ เรียก `after` แล้วเพิ่มข้อความผู้ใช้/บอตและชื่อโมดูลลง `turns` `_copy` แชร์ `turns` และ fallback เป็น dict เดิมเมื่อ deepcopy ล้มเหลว จึงมีเส้นทางที่ side effect อาจคงอยู่แม้ handler แพ้หรือ error การข้าม exception ไม่ทำ rollback [Runtime][runtime]
- **Verified from Source** `arbiter.choose()` ใช้ priority เป็นฐาน มี safety band และ post-selection guards สำหรับการอ้างอดีตที่ไม่มีและการตอบซ้ำ `_declares_claims_instead`, `_declares_as_it_comes` และ `_asks_about_the_chat` เรียก module-specific predicates เพิ่มจาก hooks หลัก Runtime ใช้ candidate แรกเมื่อไม่มีคำตัดสินที่ใช้ได้ และใช้ fallback หากไม่มี candidate [Arbiter][arbiter] · [Claim hooks][arbiter-claims] · [Runtime][runtime]
- **Inference** ลำดับเริ่มต้นทำซ้ำได้ตามชื่อและ priority ส่วนผลระดับระบบยังพึ่ง State, history, config, hooks และวันที่ของเครื่อง เช่น `maths._today()` กับรูปคำนวณปฏิทิน `--seed` คุมการสุ่มบางเส้นทางและ `compose.pick` ใช้ seed จากข้อความ/turn การรันข้ามเครื่องและเวลายัง **BEHAVIOR_NOT_TESTED** [Composer][compose] · [Maths][math] · [CLI][cli]

### Understanding

- **Verified from Source** `normalise()` แยก `text`, `clean`, `words`, `plain`, `norm`, `fixes`, `clauses` และ `focus` ใช้ regex tokenization (`RAW_WORD` และ `TOKEN`), `lexicon.CHAT`, `MISSPELLINGS` และตัวแก้ typo ตามตำแหน่ง `_clauses()` แบ่ง punctuation หรือ marker ที่เปิด clause ได้ มีกรณีคงคำผิดเมื่อผู้ใช้ถามตัวสะกด และ `topics` เติม vocabulary ให้ normalization ผ่าน `learn_thing_words` [Normalization][normalise] · [Clauses][clauses] · [Lexicon][lexicon] · [Topics][topics]
- **Verified from Source** `kinds.classify()` อ่าน kind จาก clause, question mark, question frame และ confirmation tag `intent.observe()` เติม `wants` เช่น amount, place, reason ผ่าน `fit.wants` และ `clause.shape` และล้างค่าที่ไม่เข้ากรอบระหว่าง turn การจำแนกนี้มีทั้งชนิดข้อความและชนิดคำตอบที่ต้องการ [Kinds][kinds] · [Intent hook][intent-hook] · [Fit][fit] · [Clause shape][shape]
- **Verified from Source** `detect_topic()` เลือกจากการจัดอันดับหรือค่า inherited `detect_entities()` ให้ `text/type/at` ตามตำแหน่ง token ใช้ capitalization และ lexicon ช่วย `understand._read_line()` ใช้ turn ล่าสุดและประวัติที่เลือก แล้วเรียก `references.resolve()` ซึ่งระงับการสืบทอดบางกรณี เช่น คำอ้างอยู่ใน clause ที่ระบุ subject ใหม่ คำปฏิเสธและคำอ้างมี guards หลายชั้น เช่น `facts.extract` ใช้ `_reported_clause` และ `memory_store._forget_denied` จัดการข้อมูลที่ผู้ใช้ถอน [Understanding][understanding] · [Topics][topics] · [References][references] · [Fact extraction][facts] · [Memory store][store]
- **Inference** การสะกดและ cues ภาษาอังกฤษของ PyBot ผูกกับตัวพิมพ์ใหญ่ พรมแดนคำและลำดับคำ การย้ายข้อความไปมาระหว่าง views อาจทำให้ที่มาของ span ต่างจากข้อความเดิม โครงการควรเก็บ raw แยกจาก matching view และออกแบบขอบเขตคำถาม คำอ้าง และคำปฏิเสธจากภาษาไทยเอง

### Memory และ Context

- **Verified from Source** `memory_store.observe/_observe` เรียกตัวอ่านจำนวนและ `facts.extract(text, question=...)` ใช้ `remember` เขียน `user` และ `facts_log` พร้อม turn และข้อความ แยก `others` สำหรับบุคคลอื่น ยอดบางชนิดเขียนตรงใน `user["how_many"]` ส่วน `store_replies._the_store_reply` และ `_name_reply` อ่านค่าปัจจุบัน การถามเมื่อไม่มีชื่ออาจตั้ง `asked_for` สำหรับชื่อที่จะมาทีหลัง [Memory store][store] · [Facts][facts] · [State helpers][memory] · [Counts][counts] · [Recall][recall]
- **Verified from Source** การแก้ข้อมูลและการลืมขึ้นกับชนิดเรื่อง `memory_store.after` มีเส้นทางเก็บ correction โดยไม่ขึ้นกับโมดูลที่ชนะ `name_taken_back.observe()` ลบชื่อปัจจุบันเมื่อเข้ากรอบถอนชื่อ แต่เก็บชื่อ/ข้อความใน `name_taken_back` และเปิด `asked_for` การลบ fact จึงยังเหลือข้อมูลในหน่วยความจำตามเส้นทางที่ตรวจ `forget` บางชนิดลบจากค่าปัจจุบันและยังมี `facts_log`, `turns` หรือรายการอย่าง `pets_gone` [After hook][store-after] · [Name retraction][name-back] · [Forget][memory]
- **Verified from Source** `history` และ `understanding` จำกัดจำนวน turn ที่ใช้ค้นในบางเส้นทาง `remember` จำกัด list บางชนิด แต่ `turns` และ `facts_log` มี append โดยไม่มีเพดานรวมในฟังก์ชันที่ตรวจ `saving_followup._SEEN` เป็น cache ระดับ module ที่ใช้ identity ของ dict และข้อความจาก turn ขอบเขต Reset ของ CLI คือเปลี่ยน dict หลัก ไม่มีคำสั่งล้าง cache นี้ที่ entry point [History][history] · [State helpers][memory] · [Runtime][runtime] · [Saving cache][saving-hook] · [CLI][cli]
- **Inference** การใช้ history หลายหน้าต่างช่วยคำถามต่อเนื่อง แต่มี trade-off ด้าน stale context และปริมาณข้อมูล การแยก Session บน UI หลายผู้ใช้ การเผยแพร่ผลหลัง Reset และการลบจากหน่วยความจำระดับระบบยังไม่ได้ทดสอบ ขอบเขต Name Memory ของเราจึงใช้ immutable snapshot และ caller commit guard ตาม R3

### Knowledge, lookup และ mathematical reasoning

- **Verified from Source** `knowledge.domains()` ค้น package ย่อย ยกเว้นชื่อใน `_INTERNAL` 11 รายการ และข้าม import ที่ล้มเหลว เหลือ 147 ไฟล์ที่เป็น domain candidates จากชื่อพาธ AST พบประกาศ `ENTRIES` ระดับบนใน 145 ไฟล์จากกลุ่มนี้ อีก 3 ไฟล์ที่ประกาศเป็นส่วนข้อมูลภายในที่ถูกยกเว้น จำนวนดังกล่าวเป็นการนับโครงสร้าง ไม่ใช่จำนวน domains ที่ import สำเร็จหรือจำนวน entries ที่โหลดจริง ตัวอย่างกลุ่มความรู้คือเทคโนโลยี ผู้บริโภค อาหาร งาน บ้าน สุขภาพ การเดินทาง และคณิตศาสตร์ `entries()` รวมตามลำดับชื่อ เพิ่ม domain และประกอบ guards แล้ว cache รายการ [Domain registry][domains] · [Entry][entry] · [Knowledge tree][knowledge-tree]
- **Verified from Source** `Entry` มี `id, key, reply` และเงื่อนไขเสริมอย่าง `avoid, ask, guard, shape` `_word_index` map รูปคำไปยังตำแหน่งรายการและ cache ตาม identity ของรายการ `_reaching` กลับไปใช้รายการทั้งหมดเมื่อไม่มี index hit `score` และ `_best` ประเมิน key positions, เนื้อหาที่ถามและ guards แล้วจัดอันดับ `find` รองรับ `reject` และใช้บริบทเมื่อเปิด `use_context` และเงื่อนไขเข้าเกณฑ์ `answers` ใช้ entry หรือคำตอบเฉพาะทางเพื่อเสนอ candidate [Index][index] · [Scoring][score] · [Lookup][lookup] · [Ranking][ranking] · [Answers][answers]
- **Verified from Source** `maths.solve` เลือกคำตอบจากกฎเฉพาะและลงท้ายด้วย `_calc` ที่ใช้ `ast.parse` กับ operation ที่กำหนด บางเส้นทางอ่านจำนวนจาก history เช่น percent follow-up ส่วน `units.convert` แยกคำถามการแปลงและลองใช้หน่วยหรือสิ่งที่อ้างจากรอบก่อนเมื่อมี State `outgoings.reply_for` คัดข้อความที่มีหลายคาบเวลาออกและเลือกนำยอดค่าใช้จ่ายก่อนหน้ามาใช้เมื่อเป็นความต่อเนื่องของเดือนเดิม [Solver][math] · [Calculator][calc] · [Unit conversion][units] · [Outgoings][outgoings]
- **Inference** การคาดจำนวนจากข้อความย้อนหลังอาจหยิบค่าและหน่วยผิดบริบท ลำดับประเมินใน `solve` สร้าง tuple ของผลจากตัวอ่านหลายตัวก่อนวนเลือกผลแรก จึงไม่ได้ประหยัดงานด้วย short-circuit ทุกขั้น รอวัดต้นทุนจริง หากศึกษาการคำนวณต่อ ให้แยก operation, entity, unit และการอนุญาตให้เปลี่ยน State ตาม R3

### Response composition และการตอบเมื่อไม่ทราบ

- **Verified from Source** `compose.pick` รับ pools, State และข้อความ หลีกเลี่ยงการอ้างอดีตที่ยังไม่มี พยายามไม่ซ้ำกับคำตอบล่าสุดหรือคำตอบที่เคยใช้ แล้วเลือกจากชุดที่เหลือด้วย seed `greeting.respond` มีทางเรียก `fallback.reply_for` ซึ่ง re-export จาก `fallback_chain` `_reply_for` แยกคำถามหรือรายงานและมีทางไป `_unknown` จากกลุ่ม pools `the_shape_of_the_answer.respond` เสนอคำตอบตามชนิดที่ผู้ใช้ต้องการเมื่อ composer จะตอบแบบหลบ และไม่พยายามสรุป fact ที่ไม่มี [Composer][compose] · [Greeting][greeting] · [Fallback re-export][fallback] · [Fallback chain][chain] · [Unknown pools][pools] · [Shape response][shape-module] · [Shape pools][shape-pool]
- **Verified from Source** `a_question_about_somebody.respond` ถามกลับเมื่อคำถามในบทเปิดอ้างบุคคลที่ยังไม่ระบุ `where_it_answers.respond` ใช้ `routes.options` เลือกแหล่งที่ควรตรวจแล้วให้ทางเดิมชนะถ้าตอบได้ `live_source.respond` และ `live_times.respond` แยกคำถามข้อมูลปัจจุบันและให้คำแนะนำไปยังเจ้าของข้อมูล จากเส้นทางที่อ่านไม่พบการ request ข้อมูลสด คำตอบประเภทนี้เป็นการบอกขอบเขต [Ask a referent][ask-person] · [Routes][routes] · [Routing module][where] · [Live source][live-source] · [Live times][live-times]
- **Inference** ความเหมาะสมของถ้อยคำและการเลี่ยงซ้ำยังไม่มีผลประเมินในงานนี้ การใช้ข้อความตอบเดิมเป็นหลักฐานตาม guards อาจช่วยบทต่อเนื่อง แต่เพิ่มความผูกพันระหว่างถ้อยคำกับ State สำหรับโครงการไทยควรทดสอบว่าคำตอบสะท้อนค่าที่ commit จริง และเก็บ reason กับ evidence แยกจากข้อความแสดงผล

## 5. Capability inventory ของ bot/modules

บัญชีครอบคลุม **110 ไฟล์** ได้แก่ package `__init__.py` และไฟล์ด้านล่าง 109 ไฟล์ แต่ละชื่อหมายถึง `bot/modules/<name>.py` จัดกลุ่มตามงานหลักจาก hook, imports, docstrings และเส้นทางที่เลือกอ่าน บางไฟล์ใช้ในหลายกลุ่มแต่ลงบัญชีหนึ่งครั้ง AST พบ top-level `respond` 97, `observe` 16, `after` 2 และ `choose` 1 ใน 102 ไฟล์ที่มีอย่างน้อยหนึ่ง hook จำนวน hook ซ้อนกันได้และไม่นับ alias หรือยืนยันว่า import ได้ครบ [Module tree][module-tree] · [Discovery][runtime]

| งานหลัก | ไฟล์ | รายชื่อ |
| --- | ---: | --- |
| Routing และสัญญาณร่วม | 4 | `arbiter`, `understand`, `intent`, `answers` |
| Memory, recall และ correction | 23 | `memory_store`, `a_count_said`, `a_fact_asked_again`, `a_return_brings_back_the_advice`, `attribute_said_again`, `callback_about`, `favourites`, `group_ages`, `household`, `keeping`, `kid_tally`, `my_work`, `name_taken_back`, `recap`, `said_back`, `said_fact_back`, `since_it_began`, `steps`, `thing_i_did_with`, `trip_date_said_again`, `what_they_said`, `years_in`, `an_age_ahead` |
| บทสนทนาและขอบเขตการตอบ | 34 | `a_check_with_you`, `a_day_somebody_else_keeps`, `a_habit_is_raised`, `a_limit_over_the_answer`, `a_measure_asked_again`, `a_question_about_somebody`, `a_thing_being_weighed`, `a_will_it_work`, `after_a_lead_in`, `already`, `chat`, `confusing`, `detail_question`, `doubt`, `familyask`, `figure_asked_again`, `first_line_open`, `greeting`, `invitation`, `judge_ask`, `no_advice`, `nudge`, `onsubject`, `receiving_end`, `ruled_out`, `talkto`, `the_detail_the_thread_adds`, `the_kind_one_line_up`, `the_shape_of_the_answer`, `their_life`, `their_pastime`, `their_taste`, `what_decides_it`, `words` |
| แหล่งข้อมูลภายนอกและงานประจำวัน | 13 | `a_job_that_is_not_a_diy_job`, `a_plan_the_thread_holds`, `a_thing_wants_doing`, `bulky`, `chasing_a_body`, `live_source`, `live_times`, `near_me`, `pace`, `record_due`, `the_trouble_it_has`, `the_trouble_named`, `where_it_answers` |
| การเงินและเอกสาร | 5 | `a_debt_said_flat`, `a_letter_about_money`, `a_shock_at_a_bill`, `saving_followup`, `the_month_they_have` |
| สุขภาพ ความปลอดภัย และอารมณ์ | 19 | `a_count_of_packets`, `a_figure_beside_the_state`, `a_number_the_bot_knows`, `aboutachild`, `carers_turn`, `colour_on_the_body`, `dreams`, `grief`, `hardpast`, `how_long_a_stay`, `loss`, `night`, `safety`, `taking_asked_again`, `the_wait_about_a_body`, `theirperson`, `urgent`, `ward`, `who_to_see` |
| อาหารและงานเฉพาะ | 4 | `a_cake_between_its_layers`, `a_figure_of_a_dish`, `a_first_time`, `done_ask` |
| ตารางและตัวช่วย | 7 | `chat_replies`, `memory_tables`, `on_record`, `particles`, `safety_cards`, `safety_phrases`, `safety_tables` |

| กลุ่ม | ความสามารถและความเกี่ยวข้องกับโครงการ |
| --- | --- |
| Routing และสัญญาณร่วม | `understand.observe`, `intent.observe`, `answers.respond` และ `arbiter.choose` แยกการตีความกับการตัดสิน เหมาะกับการแบ่งหน้าที่ของ Thai NLU และการอธิบายผล [Understanding][understand-hook] · [Arbiter][arbiter] |
| Memory, recall และ correction | `memory_store` เขียน fact และอ่านคืน `name_taken_back` ใช้ State ชั่วคราวเมื่อถอนชื่อ เทียบกับ bounded typed fact, provenance และ Reset ในสัญญาไทย [Memory store][store] · [Name retraction][name-back] |
| บทสนทนาและขอบเขตการตอบ | `a_question_about_somebody` ถามหา referent `no_advice` ตอบเมื่อผู้ใช้ปฏิเสธคำแนะนำตามกรอบ ใช้ทำคู่เทียบไทยเรื่องการถามกลับและขอบเขตคำปฏิเสธ [Clarification][ask-person] · [Declining advice][no-advice] |
| แหล่งข้อมูลภายนอกและงานประจำวัน | `live_source`, `live_times` และ `where_it_answers` ให้ทางตรวจข้อมูลจากเจ้าของ เหมาะเป็นบทเรียนเรื่องขอบเขตความรู้ ส่วนกฎเกี่ยวกับการเดินทางและงานบ้านอยู่นอกขอบเขตโครงการ [Live source][live-source] · [Live times][live-times] · [Routing module][where] |
| การเงินและเอกสาร | `a_letter_about_money.respond` แยกว่าเอกสารมาถึงแล้วหรือยังและถามเฉพาะข้อมูลที่ขาด `the_month_they_have` ส่งต่อ `outgoings` เพื่อแยกคาบเวลา ใช้แนวคิดแยกสถานะเหตุการณ์/หน่วย ส่วนการขอรหัสเอกสารจริงไม่อยู่ในข้อเสนอ [Letter][money-letter] · [Month module][month] · [Outgoings][outgoings] |
| สุขภาพ ความปลอดภัย และอารมณ์ | `safety.respond` เป็นตัวอย่างการจัดลำดับคำตอบที่มีผลกระทบสูงและคัดกรอบเรื่องเล่าบางชนิด ใช้หลักการ precedence และ false-positive contrasts ได้ ส่วนเนื้อหาสุขภาพต้องอาศัยขอบเขตเฉพาะ [Safety][safety] |
| อาหารและงานเฉพาะ | จากโครงสร้างและ imports พบงานอ่านและตอบเฉพาะการทำอาหาร ให้เลื่อนการรองรับโดเมนนี้ออกไป แนวคิดเรื่องตรวจหน่วยและแยกข้อจำกัดของการคำนวณศึกษาได้จาก Units [Module tree][module-tree] · [Units][units] |
| ตารางและตัวช่วย | AST ไม่พบชื่อ hook หลักแบบ top-level ใน 7 ไฟล์ เช่น `chat_replies` และตารางของ `safety` แยกข้อมูลจากกฎได้บางส่วน การไล่ re-export หรือการใช้งานทุกตารางยังอยู่นอก trace [Module tree][module-tree] |

**ข้อค้นพบเพิ่มเติมจาก R1–R3** Knowledge Base มี entries ให้คำแนะนำเกี่ยวกับข้อความ อีเมล โทรศัพท์ และการจ่ายเงินที่น่าสงสัย เช่น `technology.py` แยก `phishing-email`, `scam-text` และ `bank-call-scam` ด้วย key หลายกลุ่ม, `avoid` และ bias ส่วน `consumer.py` แยกข้อร้องเรียนเกี่ยวกับการโอนเงินจากการโอนผิดบัญชี เส้นทางที่ตรวจเลือกคำแนะนำตามข้อความและโดเมน ยังไม่มีหลักฐานเพียงพอให้สรุปว่าเป็นเครื่องตรวจความเสี่ยงหลายข้อความแบบที่โครงการตั้งเป้า ข้อความแนะนำผูกกับบริบทและเขตอำนาจของ upstream จึงใช้หลักการแยกช่องทาง ช่วงเหตุการณ์ และคู่กรณีคล้ายกันเพื่อออกแบบเกณฑ์ false positives เมื่อ Owner อนุมัติ [Technology entries][technology] · [Consumer entries][consumer] · [Scoring][score]

## 6. Dependency และ data flow

AST พบ **1,762 คู่ edge ภายในที่ไม่ซ้ำ** เมื่อ resolve import targets ที่ตรงพาธ module จริง รวม parent package สำหรับ `from package import name` นับทั้ง import ในฟังก์ชันหรือ conditional ข้าม self-edge และไม่นับ dynamic names ตัวเลขแสดง coupling เชิงโครงสร้าง

| ผู้ใช้ข้อมูล | Data flow | หลักฐานความสัมพันธ์ |
| --- | --- | --- |
| Runtime และ modules | `text` + dict → observers เขียน reading/facts → responders คืนข้อความ → arbiter อ่าน candidates และ history → Runtime คืน reply/module/candidates | Discovery ทำแบบ dynamic ส่วน AST ของ modules ไป Compose 226 คู่และ Memory 228 คู่ [Runtime][runtime] · [Arbiter][arbiter] |
| Understanding ↔ Memory | Normalization ให้ views แก่ classifiers และ extractors ส่วน Understanding ใช้ previous user lines และหัวข้อเพื่อคืน referents | `_read_line` และ `memory_store._observe` เชื่อมการตีความกับ State [Understanding][understanding] · [Store][store] |
| Knowledge ↔ Understanding / Compose / Memory | Entries และตัวอ่านพิเศษใช้ reading และ prior facts บางโดเมนมี callable reply และตัวช่วยประกอบคำตอบ | AST ของ Knowledge ไป Compose 19, Memory 32 และ Understanding 22 คู่ [Registry][domains] · [Lookup][lookup] · [Maths][math] |
| Compose ↔ modules / Memory | สร้างถ้อยคำจาก pools และ history โมดูลเลือกทางตอบอาจเรียก fallback เพื่อตรวจผลที่เส้นทางเดิมเสนอ | AST ของ Compose ไป Memory 68 และ modules 23 คู่ [Fallback chain][chain] · [Routing module][where] |
| Evaluation | CLI tests เรียกหรือ mock I/O ส่วน upstream world มี merge gate และ benchmark แยก | [Public tests][tests] · [Build metadata][metadata] · [HF world][world] |

| ขอบเขตการประเมิน | หลักฐานและข้อจำกัด |
| --- | --- |
| Public repository tests · Verified from Source | `tests/test_cli.py` มี 5 คลาสรวม fake terminal และ 12 test methods ตรวจ banner, prompt, flags, การออก, output protocol และ Reset จากค่า history lengths `[0,1,0]` การเทียบ pipe กับ `bot.__main__` ใช้ตรวจความสอดคล้องของสอง entry points [Public tests][tests] |
| Upstream development tests · เอกสารและซอร์สตัวอย่าง | World docs อธิบาย shared Hub repository, PR review, merge queue, interface contract และ shared-test gate ค่าเริ่มต้น `test_deck.py` ตัวอย่าง seed ตรวจ shape, ID ซ้ำ และการแยก single/multi-turn JSONL งานประเมินระหว่างพัฒนาที่ HF รายงานใช้บทสนทนาและ style guide พร้อมการเทียบกับ main โดย Reviewer ซอร์ส seed มีขอบเขตต่างจากชุดประวัติศาสตร์ที่อ้าง 550,000 บรรทัด [HF world][world] · [Seed deck tests][seed-tests] · [HF research report][research] |
| Benchmark methodology · Documented Capability | SmolTalkBench ใช้ 1,000 prompt แบบ single-turn จาก SmolTalk ตัดคำทักนำออก, deduplicate และสุ่มตาม topic, ใช้ reference ของ Llama 3.1 70B Instruct และ LLM judge แบบ pairwise ที่อ่านคะแนนจาก logprobs พร้อม length penalty ผู้เผยแพร่ระบุว่า baseline SmolLM บางตัวเคยฝึกจาก source conversations [Dataset card][bench] |
| ผลที่ upstream รายงาน | README และ dataset card รายงาน win rate จาก 0% ถึงประมาณ 26% จำนวนเวอร์ชัน/commits ที่ใช้บรรยายต่างกัน (มากกว่า 5,000 versions และมากกว่า 6,000 commits) รายงาน HF ระบุ benchmark แยกจากงานพัฒนาและกราฟถึง `24cbc04` คะแนนดังกล่าวมีขอบเขตตามการประเมินของผู้พัฒนา [Public README][readme] · [Dataset card][bench] · [HF research report][research] |
| ผลที่ยืนยันเองใน R4 | ตรวจ archive, AST, test assertions และแหล่งอ้างอิง ไม่มีการรัน PyBot, upstream tests หรือ benchmark และยังไม่มีคะแนนที่ใช้เทียบตรงกับ Thai Intent, multi-turn, State correctness หรือ Scam Detection |

## 7. Research coverage matrix

`INVENTORIED` หมายถึงตรวจพาธและจำนวนกับ tree, `STRUCTURE_REVIEWED` คืออ่าน AST หรือ package/config, `SOURCE_REVIEWED` คืออ่าน implementation ของฟังก์ชัน/แขนงและเส้นทางเรียกจริง, `BEHAVIOR_NOT_TESTED` ใช้กับพฤติกรรม PyBot ทุกกลุ่ม, `NOT_REVIEWED` คือยังไม่มีการอ่านเชิงลึก, `NOT_ACCESSIBLE` คือหลักฐานที่ไม่มีใน public snapshot หรือยังไม่ได้รับสิทธิ์

| พาธ | ไฟล์ | หน้าที่และจุดเข้า | Dependency, data flow และข้อค้นพบ | ระดับและข้อจำกัด |
| --- | ---: | --- | --- | --- |
| Repository ทั้งหมด | 537 | Archive และ REST tree | พาธและ blob ตรงครบ Python 530/530 parse ได้ | INVENTORIED · STRUCTURE_REVIEWED · BEHAVIOR_NOT_TESTED |
| `pybot.py` + `bot/` ระดับราก | 4 | CLI, stdin และ Runtime `main, turn` | I/O → hooks → reply; สำเนา State ใช้ turns ร่วม | SOURCE_REVIEWED 3 Python files; package init เป็น marker ตรวจโครงสร้าง |
| `bot/modules/` | 110 | `observe/respond/after/choose` | ทุก module ลงบัญชี มีกรณีแก้ความจำ ตอบเมื่อไม่ทราบ และจัดลำดับ | STRUCTURE_REVIEWED · SOURCE_REVIEWED 17; ส่วนที่เหลือ NOT_REVIEWED เชิงลึก |
| `bot/understanding/` | 13 | `normalise, classify, understand, resolve` | token/read views → topic, entity, ask และ reference | STRUCTURE_REVIEWED · SOURCE_REVIEWED 6; การแยกคำไทยและ coverage ไม่ได้ทดลอง |
| `bot/memory/` | 117 | `extract, remember, forget` และ history readers | observe → fact store; recall ← facts/turns; มี correction ใน after | STRUCTURE_REVIEWED · SOURCE_REVIEWED 8; ไม่มีผล isolation หรือ retention จากการรัน |
| `bot/knowledge/` | 159 | `domains, entries, find, solve, convert` | Registry/index → scoring → Entry/callable หรือไม่มีคำตอบ | STRUCTURE_REVIEWED · SOURCE_REVIEWED 6; entries ส่วนใหญ่ NOT_REVIEWED |
| `bot/compose/` | 126 | `pick, reply_for, shape, wants, options` | pools, history, reading → wording, clarification หรือ route | STRUCTURE_REVIEWED · SOURCE_REVIEWED 8; ยังไม่วัดคุณภาพและ consistency |
| `tests/` | 1 | `test_cli.py` → CLI และ mock | Protocol และ Reset จาก assertions | SOURCE_REVIEWED 1 · BEHAVIOR_NOT_TESTED |
| เอกสาร, license และ config | 5 | `README.md`, `LICENSE`, `pyproject.toml`, `.github/`, `.gitignore` | Build dependency และ metadata, ไม่มี workflow ใน tree | STRUCTURE_REVIEWED; ไม่ติดตั้ง/ทดสอบ compatibility |
| `assets/` | 2 | PNG ที่ README อ้าง | Banner และกราฟ upstream | INVENTORIED · ที่มาและวิธีสร้างภาพ NOT_REVIEWED |
| ชุดทดสอบเต็มและผลดิบของ swarm | — | อยู่นอก public tree | ตรวจเอกสารและ seed test จาก HF แยก | ชุดเต็ม NOT_ACCESSIBLE ในหลักฐานรอบนี้ |

**ไฟล์ Python ที่อ่านเชิงลึกจริง 49/530** นับไฟล์ที่อ่าน implementation ของฟังก์ชัน/แขนงที่ใช้ในรายงาน ไฟล์ยาวยังมีส่วนที่อยู่นอก trace

- CLI/Runtime 3 ไฟล์ ได้แก่ [pybot.py][cli], [bot/__main__.py][main], [runtime.py][runtime]
- Understanding 6 ไฟล์ ได้แก่ [understanding/__init__.py][understanding], [normalize.py][normalise], [kinds.py][kinds], [topics.py][topics], [references.py][references], [lexicon.py][lexicon]
- Memory 8 ไฟล์ ได้แก่ [memory/__init__.py][memory], [facts.py][facts], [history.py][history], [counts.py][counts], [saving.py][saving], [store_replies.py][recall], [store_lines.py][store-lines], [outgoings.py][outgoings]
- Knowledge 6 ไฟล์ ได้แก่ [knowledge/__init__.py][domains], [lookup.py][lookup], [maths.py][math], [units.py][units], [technology.py][technology], [consumer.py][consumer]
- Compose 8 ไฟล์ ได้แก่ [compose/__init__.py][compose], [clause.py][shape], [fit.py][fit], [fallback.py][fallback], [fallback_chain.py][chain], [fallback_pools.py][pools], [the_shape_without_the_fact.py][shape-pool], [routes.py][routes]
- Modules 17 ไฟล์ ได้แก่ [understand][understand-hook], [intent][intent-hook], [arbiter][arbiter], [answers][answers], [memory_store][store], [saving_followup][saving-hook], [greeting][greeting], [safety][safety], [name_taken_back][name-back], [live_source][live-source], [live_times][live-times], [where_it_answers][where], [the_shape_of_the_answer][shape-module], [a_question_about_somebody][ask-person], [a_letter_about_money][money-letter], [the_month_they_have][month], [no_advice][no-advice]
- Public tests 1 ไฟล์ ได้แก่ [test_cli.py][tests] ส่วนตัวอย่าง upstream ที่อ่านนอก snapshot คือ [world/seed/tests/test_deck.py][seed-tests]

## 8. เปรียบเทียบกับ Thai AI

ตารางอ้างซอร์สปัจจุบันสำหรับสิ่งที่ Implement แล้ว ส่วน R3 เป็นสัญญาออกแบบ Name Memory ที่ยังรอ Owner Final Review ความเหมาะสมและแนวทดลองเป็น **Inference** [Behavioral Specification](v0.1-behavior.md) · [R3 Session Contract](v0.1-multi-turn-behavior-design.md#task-017-r3--session-behavioral-contract)

| ความสามารถ | PyBot และหลักฐาน | Thai AI ปัจจุบัน | การประยุกต์ใช้กับไทย การพอร์ต และการอธิบายผล |
| --- | --- | --- | --- |
| Input และ boundary | `pybot.answer` จัดคำตอบหนึ่งบรรทัดและใช้ fallback เมื่อเกิด exception [CLI][cli] | `process_text` รับ built-in str และแยก validation error กับ fallback ตาม contract [Engine](../thai_ai/engine.py) · [Validation](../thai_ai/validation.py) | **KEEP_OWN_DESIGN** ใช้ชนิด error และ code-point offsets ที่เทียบข้ามแพลตฟอร์มได้โดยไม่สะท้อนข้อความ |
| Text processing | `normalise` มี views, typo correction และศัพท์ chat อังกฤษ [Normalization][normalise] · [Lexicon][lexicon] | `normalize_text` ใช้ strip + NFC และกฎอ่าน matching view [Normalization](../thai_ai/normalization.py) | **ADAPT** แยกมุมมองและระบุ evidence ของ match **INVESTIGATE** รูปคำไทยและ Unicode ที่กระทบชื่อผ่านคู่เทียบ |
| Thai NLU, intent และ scope | `classify` + `wants` แยกชนิดข้อความและสิ่งที่ถาม [Kinds][kinds] · [Intent hook][intent-hook] | `_find_matches` และ `passes_guard` ใช้คำและบริบทที่อนุมัติในหนึ่งข้อความ มี 8 Intent [Matching](../thai_ai/matching.py) · [Guards](../thai_ai/guards.py) | **ADAPT** แยกคำถาม คำอ้าง และสิทธิ์แก้ fact โดยคง taxonomy เดิม ทดสอบ scope และ reason แม้ไม่มีช่องว่างคั่นคำ |
| Entity และ reference | `detect_entities` และ `references.resolve` ใช้ topic และตำแหน่ง token [Topics][topics] · [References][references] | Candidate มี spans ของกฎใน turn เดียว ยังไม่มีผล Entity ข้าม turn [Candidates](../thai_ai/candidates.py) | **INVESTIGATE** เริ่มจากเจ้าของชื่อใน R3 ภายหลังใช้คู่เทียบการละกรรมและลักษณนามเพื่อวัดการถามกลับ กำหนด offsets ก่อนพอร์ต |
| Memory และ Privacy | dict ต่อแชต, fact/history และ module cache บางเส้นทางถอนชื่อยังมี note [Runtime][runtime] · [Name retraction][name-back] · [Saving cache][saving-hook] | Engine stateless แยกจาก CLI ที่เก็บคู่ข้อความชั่วคราวและส่งออกโดย Consent [Engine](../thai_ai/engine.py) · [CLI](../run_chat.py) · [Feedback](../terminal_feedback.py) | **KEEP_OWN_DESIGN** ใช้ข้อเสนอ R3 เรื่อง immutable fact, provenance และ caller reset guard **REJECT** เก็บ transcript เต็มหรือใช้ cache ข้าม Session สำหรับ Name Memory |
| Arbitration และ explanation | `choose` ใช้ priority, fit, claims และ reply guards [Arbiter][arbiter] · [Claim hooks][arbiter-claims] | Resolver ให้ reason, spans, selection basis และ Rule ID ภายใต้ registry ที่ตรวจแล้ว [Resolver](../thai_ai/resolver.py) | **KEEP_OWN_DESIGN** ตัดสินจากหลักฐานที่มีโครงสร้างและเทียบข้ามภาษาได้ **REJECT** dynamic discovery + copy per candidate สำหรับงานแรก เพราะเพิ่ม coupling และ side effects |
| Response และ clarification | Pools, question shape, การเลี่ยงซ้ำ และส่งไปแหล่งข้อมูล [Composer][compose] · [Shape response][shape-module] · [Routes][routes] | `select_response` เลือก template ที่อนุมัติตาม path [Response](../thai_ai/response.py) | **ADAPT** แยก unknown, ambiguity และข้อจำกัด ถามเฉพาะข้อมูลที่ขาด **DEFER** variation ตาม history จนวัดคุณภาพและต้นทุน State ได้ |
| Knowledge และ ranking | `Entry`, key groups, index, guards และ callbacks [Registry][domains] · [Scoring][score] | ใช้ templates ตอบตามกฎ ยังไม่มี KB [Response](../thai_ai/response.py) | **DEFER** คลังทั่วไป หากจำเป็นให้ทดลอง KB ไทยขนาดเล็กที่มี ID, source และวันทบทวน ใช้คู่ข้อมูลทดสอบ ranking, false positives และ portability |
| Math และหน่วย | `solve`, `units.convert`, `outgoings.reply_for` มีตัวเลขและ context [Maths][math] · [Units][units] · [Outgoings][outgoings] | ยังไม่มี math engine MT-D–H อยู่ในขั้นสำรวจ [R3 Mathematics](v0.1-multi-turn-behavior-design.md#6-ข้อยุติสำหรับ-mathematics-ในอนาคต) | **DEFER** จนผ่าน Name Memory และ Owner อนุมัติ ทดลองแยกเลขไทย หน่วย และคาบเวลา ให้ MT-E2 เป็น read-only และแยกการเลือกตัวเลขจากสิทธิ์อัปเดต State |
| Scam-related domain | Knowledge cards แยก channels และการโอนผิดออกจาก complaint บางรูป [Technology][technology] · [Consumer][consumer] | ยังไม่มี Scam Detection ชุดประเมินปัจจุบันมุ่ง Intent V0.1 [README](../README.md#testing-and-evaluation) | **INVESTIGATE** เมื่อ milestone ได้รับอนุมัติ ให้ทดสอบผู้กล่าวอ้าง ช่วงเหตุการณ์ และ false positives **REJECT** ย้ายกฎหรือคำแนะนำติดต่อจาก upstream มาใช้กับไทยโดยตรง |
| Testing | Public CLI tests, development review และ pairwise single-turn benchmark [Tests][tests] · [HF study][research] · [Benchmark][bench] | มี Test-first, regression specs/amendments และ Development Evaluation แบบ intent/contract [Regression Specification](v0.1-regression-spec.md) · [TASK-012](../reports/v0.1-development-evaluation.md) | **KEEP_OWN_DESIGN** วัดผลต่อ turn และ State ก่อน–หลัง แยก Held-out **ADAPT** ใช้ review และเกณฑ์อิสระให้ตรงเป้าหมาย คะแนน PyBot ใช้เป็นบริบทของงานศึกษา |

สำหรับ Cross-platform ให้ตรึง behavior, span, error และ state transition ด้วย fixtures ที่พกไปตรวจซ้ำได้ Python ยังเป็น Reference Implementation ส่วน dynamic imports, Python callbacks และ regex ของ PyBot เพิ่มต้นทุนหากจะรักษาพฤติกรรมข้ามภาษา แนวทางนี้จึงให้ความสำคัญกับสัญญาของ Core ก่อนประเมินทางเลือก Production ตามแผนเดิม [Cross-platform Feasibility](cross-platform-feasibility.md)

## 9. ข้อเสนอการประยุกต์ใช้

1. **ก่อน Name Memory** ใช้ `name_taken_back` และ `_name_reply` เพื่อให้ Owner ตรวจคู่เทียบเรื่องถอนชื่อ แก้ชื่อ และคำตอบลอยใน Final Review ตรวจด้วยหลักฐานว่าเก็บเฉพาะ fact ที่อนุญาตและกันผลเก่าหลัง Reset [Name retraction][name-back] · [Recall][recall] · [R3 Contract](v0.1-multi-turn-behavior-design.md#task-017-r3--session-behavioral-contract)
2. **หลัง Name Memory มีหลักฐาน** ใช้ clarification และ response shape เป็นตัวอย่างสำหรับแยกไม่มีข้อมูล อ้างคนผิด หรือมีหลายตัวเลือก ตรวจ reason, คำตอบ และ State ที่ต้องคงเดิม [Clarification][ask-person] · [Response shape][shape-module]
3. **เมื่อ Owner เปิดงานโดเมนความเสี่ยง** ศึกษากรณี Tech/Consumer และ Live Source เพื่อแยกคำแนะนำจากการตัดสินความเสี่ยง ทดลองกรณีคำอ้าง การสลับช่องทาง และลำดับเหตุการณ์ โดยตรวจแหล่งอ้างอิงไทยและอายุข้อมูลประกอบ [Technology][technology] · [Consumer][consumer] · [Live source][live-source]

แนวปฏิบัติต่อเนื่องเลือก subsystem ตาม TASK ใช้หลักฐานวิชาการหรือแหล่งตรงประกอบ และออกแบบกฎกับเกณฑ์ทดสอบของโครงการเอง [Continuous Reference Research Policy](../AGENTS.md#continuous-reference-research-policy)

## 10. สิ่งที่ยังไม่ได้ตรวจ

- **NOT_REVIEWED** แขนงและ data records นอกเส้นทางที่ระบุ รวม code paths ใน Python อีก 481 ไฟล์ที่อยู่ใน AST inventory แต่ไม่ได้อ่าน implementation เชิงลึก ยังไม่มีการตรวจแหล่งข้อมูลต้นทางของภาพกราฟหรือวิธีสร้างภาพ
- **BEHAVIOR_NOT_TESTED** การรัน PyBot, memory cap และ isolation ในหลายผู้ใช้, เคส Owner เรื่องขนม, คุณภาพคำตอบ, compatibility, latency/RAM และ benchmark
- **NOT_ACCESSIBLE** ชุดทดสอบเต็มและหลักฐานดิบของ swarm ณ `SOURCE_COMMIT` ตามที่ upstream รายงานในขอบเขตหลักฐานรอบนี้ ตรวจได้เฉพาะ public repo, เอกสาร HF และ seed test ที่ระบุ
- **งานโครงการที่ยังรอ** Manual Review TASK-012 Pending 32/32, Terminal Chat Linux และ Windows `NOT_TESTED` และ Name Memory รอ Final Review ตาม R3 [Evaluation](../reports/v0.1-development-evaluation.md) · [README](../README.md#getting-started)

## 11. ข้อจำกัดและวิธีตรวจซ้ำ

1. อ่าน [repository metadata][repo-api], [commits/main][head-api] และ [commit ของ snapshot][commit] ผ่าน HTTPS เก็บ branch และ revision ตามวันที่ตรวจ สำหรับทำซ้ำให้ตรึง revision จาก §1
2. ดาวน์โหลด [archive][archive] ตรวจ SHA-256 แล้วอ่าน regular files ด้วย `tarfile` เทียบพาธและ `blob` record ใน [tree][tree] ด้วย SHA-1 ของ byte stream `blob <byte count>\0<raw bytes>` โดยไม่ execute ซอร์ส
3. ใช้ `tokenize.open` อ่านข้อความ นับ LF บวกหนึ่งหากบรรทัดท้ายไม่มี LF สำหรับ Python ใช้ `ast.parse`, `ast.walk` นับ node ตาม §2 ตรวจ top-level hook และ resolve relative import ตาม package path ด้วย AST วิธีนี้ยังไม่เปิดเผย runtime import success, aliases และค่าที่สร้างตอน import ทั้งหมด
4. เปิด source paths และฟังก์ชันที่ลิงก์ใน §4–7 แยกผลที่ไล่ตามได้จากข้ออนุมาน World และ Benchmark เป็นหลักฐานวิธีประเมิน upstream ส่วน [ผล R1](pybot-capability-gap-analysis.md) และ [ข้อเสนอ R2](v0.1-multi-turn-behavior-design.md#บันทึกการออกแบบ-task-017-r2) เป็นหลักฐานตามขอบเขตรอบเดิม

**หลักฐานต้นทาง** [Public repository][repo] · [Archived revision][commit] · [Package metadata][metadata] · [Apache-2.0][license] · [HF world][world] · [HF research report][research] · [Dataset card][bench]

[repo]: https://github.com/huggingface/pybot
[repo-api]: https://api.github.com/repos/huggingface/pybot
[head-api]: https://api.github.com/repos/huggingface/pybot/commits/main
[tree]: https://api.github.com/repos/huggingface/pybot/git/trees/c209def0c24f26e6d328ceb99cbf6910f847357b?recursive=1
[world]: https://huggingface.co/datasets/HuggingFaceSwarms/pybot/raw/8b9329d60446fc9212ba32b24ee80353474ef1f9/README.md
[seed-tests]: https://huggingface.co/datasets/HuggingFaceSwarms/pybot/raw/8b9329d60446fc9212ba32b24ee80353474ef1f9/world/seed/tests/test_deck.py
[bench]: https://huggingface.co/datasets/HuggingFaceSwarms/SmolTalkBench/raw/e4bc258ec8b9380f5fa79725285a13ffa2c07670/README.md
[research]: https://huggingfaceswarms-scaling-swarms.hf.space/
[commit]: https://github.com/huggingface/pybot/commit/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e
[archive]: https://codeload.github.com/huggingface/pybot/tar.gz/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e
[module-tree]: https://github.com/huggingface/pybot/tree/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules
[knowledge-tree]: https://github.com/huggingface/pybot/tree/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge
[readme]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/README.md
[metadata]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/pyproject.toml
[dependabot]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/.github/dependabot.yml
[license]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/LICENSE
[cli]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/pybot.py
[main]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/__main__.py
[runtime]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/runtime.py#L28-L120
[tests]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/tests/test_cli.py
[understand-hook]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/understand.py#L8
[intent-hook]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/intent.py#L27
[arbiter]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L204
[arbiter-claims]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/arbiter.py#L2983-L3020
[answers]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/answers.py#L8331
[store]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/memory_store.py#L661
[store-after]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/memory_store.py#L690
[saving-hook]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/saving_followup.py#L88-L122
[greeting]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/greeting.py#L99
[safety]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/safety.py#L9166
[name-back]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/name_taken_back.py#L62
[live-source]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/live_source.py#L281
[live-times]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/live_times.py#L151
[where]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/where_it_answers.py#L141
[shape-module]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/the_shape_of_the_answer.py#L112
[ask-person]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/a_question_about_somebody.py#L101
[money-letter]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/a_letter_about_money.py#L157
[month]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/the_month_they_have.py#L23
[no-advice]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/modules/no_advice.py#L37
[understanding]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/__init__.py#L1557
[normalise]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L6687
[clauses]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/normalize.py#L5826
[kinds]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/kinds.py#L6065
[topics]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/topics.py#L3503
[references]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/references.py#L433
[lexicon]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/understanding/lexicon.py#L477
[memory]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/__init__.py#L307
[facts]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/facts.py#L10188
[history]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/history.py#L449
[counts]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/counts.py#L828
[saving]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/saving.py#L411
[recall]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/store_replies.py#L5423
[store-lines]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/store_lines.py#L13
[outgoings]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/memory/outgoings.py#L592
[domains]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/__init__.py#L70
[lookup]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L5128
[entry]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L467
[index]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L4649
[score]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L3850
[ranking]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/lookup.py#L7179
[math]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/maths.py#L5033
[calc]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/maths.py#L73-L128
[units]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/units.py#L2697
[technology]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/technology.py#L3422-L3604
[consumer]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/knowledge/consumer.py#L5216-L5258
[compose]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/__init__.py#L310
[shape]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/clause.py#L90
[fit]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fit.py#L1590
[fallback]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fallback.py#L16851
[chain]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fallback_chain.py#L2834
[pools]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/fallback_pools.py#L192
[shape-pool]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/the_shape_without_the_fact.py#L480
[routes]: https://github.com/huggingface/pybot/blob/7d63c7fbebb44c7e466e5c8b5c1f341ab767929e/bot/compose/routes.py#L547
