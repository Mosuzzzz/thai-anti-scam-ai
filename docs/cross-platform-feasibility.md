# ความเป็นไปได้ของการใช้ AI Engine V0.1 ข้ามแพลตฟอร์ม

TASK-016-R3 · Feasibility Research · 30 พฤศจิกายน 2569 (2026-11-30)

ฐานเทียบในรายงานนี้คือ Engine แบบข้อความเดี่ยว ณ TASK-016 ส่วน Name Memory ผ่าน Session API เพิ่มใน TASK-018 [สถาปัตยกรรม Session ปัจจุบัน](../DESIGN.md#56-name-memory-ผ่าน-python-session-api)

## 1. บทสรุป

Core V0.1 รับข้อความหนึ่งรายการและคืนผลจากข้อมูลในหน่วยความจำ ส่วนที่ต้องรักษาเมื่อย้ายแพลตฟอร์มคือ **ลำดับตรวจ Raw Input นโยบาย Unicode กติกาเลือกผู้ชนะ พิกัดหลักฐาน และคำตอบที่อนุมัติ** ตัว Core ไม่มีการเรียก API อ่านข้อความจากระบบปฏิบัติการ โอกาสแชร์ logic จึงอยู่ที่ Core และชุดสัญญาทดสอบ ส่วนการรับข้อความและการประกอบแอปยังต้องมี Adapter สำหรับแต่ละแพลตฟอร์ม

- **Python Embedded** ใช้ source กฎเดิมได้ เหมาะเป็นทางวัดต้นทุนการฝัง Reference ก่อนลงทุนเขียน Engine อีกภาษา ต้องพิสูจน์การแจกจ่าย interpreter และ standard library รวมถึงการส่ง Unicode ข้ามขอบเขตแอป
- **Rust หรือ C++ Native Core** มีเส้นทางส่งมอบผ่าน C ABI ให้ Android, iOS และ Desktop รวมถึงสร้าง Wasm สำหรับ Web จุดที่ต้องพิสูจน์คือ Unicode และ regex parity รวมถึงต้นทุน FFI และ packaging
- **Kotlin/Java และ Kotlin Multiplatform** เหมาะแก่การประเมินเมื่อ Android และทักษะ Kotlin/JVM มีน้ำหนัก Kotlin Multiplatform เพิ่มเส้นทางแชร์ Core ไปยัง iOS, Desktop และ Web โดยต้องตรวจพฤติกรรมข้าม backend

ข้อค้นพบมาจาก source ปัจจุบัน เอกสารทางการ และการตรวจตัวอย่างบน CPython Reference ผลการทดสอบ Native Engine และตัวเลขเปรียบเทียบยังรอ PoC ภาษาสำหรับ Production ยังไม่มีข้อยุติ

## 2. เป้าหมายและขอบเขต

ศึกษาการนำ Engine ไปใช้บน Android, iOS, Windows, macOS, Linux และ Web โดยให้ Core ร่วมกันได้มากที่สุด คงพฤติกรรมภาษาไทยและการอธิบายผล และให้ประมวลผลข้อความบนอุปกรณ์ได้ แนวคิด Native Library และ Rust เป็นข้อเสนอของอาจารย์วันที่ 30 พฤศจิกายน 2569 ใช้ Python เป็น Reference ตาม D-051 [ทิศทางที่ Owner อนุมัติ](../DESIGN.md)

ฐานสำหรับเปรียบเทียบคือ CPython 3.14.8, Behavioral Specification, Regression v0.1 และ amendments ที่อนุมัติ Development Set 32 ตัวอย่างใช้ประกอบงานพัฒนากฎ ชุดดังกล่าวกับ Regression ทำหน้าที่คนละอย่างกับการประเมินอิสระ Manual Review ของ TASK-012 ยัง Pending และ V0.1 อยู่ในขอบเขตบทสนทนา [Behavioral Specification](v0.1-behavior.md) · [Regression Specification](v0.1-regression-spec.md) · [Development Evaluation Plan](v0.1-development-evaluation-plan.md)

## 3. การวิเคราะห์ Engine ปัจจุบัน

### เส้นทางและสัญญาที่ต้องรักษา

พฤติกรรมในตารางนี้ตรวจจาก source ที่รันในปัจจุบัน ชุดเริ่มต้นมี 10 กฎและใช้ regex บริบท 6 รูปแบบ รูปคำถามที่เพิ่มใน TASK-014 และ TASK-015 ขยายเป็นชุด literal ผ่าน `_question_phrases()` และการประกอบวลีแบบจำกัด [Engine API](../thai_ai/engine.py) · [Rule Matching](../thai_ai/matching.py) · [Guards](../thai_ai/guards.py)

| ขั้น | จุดเรียกจริง | พฤติกรรมที่ต้องคง |
| --- | --- | --- |
| Entry และ Rule Registry | `engine.process_text()`, `registry.RuleRegistry.__post_init__()`, `matching.Rule.__post_init__()` | สร้าง registry snapshot จาก tuple ของ `Rule` ก่อนตรวจ Input ใช้ snapshot เดียวตั้งแต่ตัดสินจนเลือกคำตอบ ตรวจ Rule ID, Intent ที่ลงทะเบียนได้, Priority แบบ exact `int`, Specificity 0–2 และ duplicate ID กฎใหม่ต้องมีวลีที่ผ่าน Normalization และไม่มีวลีซ้ำในกลุ่มเดียวกัน |
| Input Validation | `validation.validate_input()` | รับ exact built-in `str` ชนิดอื่นได้ `TypeError` ตรวจ Raw จากซ้ายไปขวา ข้อผิดพลาดแรกคือ surrogate, control `Cc` ที่อยู่นอก TAB/LF/CR หรือ Bidi_Control ตามตัวที่พบ ส่ง `ValueError` พร้อม reason และ raw code-point offset |
| Normalization และ early paths | `normalization.normalize_text()`, `resolver._decide_with_registry()` | ตรวจ Raw ก่อน `strip()` แล้วจำแนก `empty`, `format_only` หรือ `content` จากข้อความที่ตัดขอบ จากนั้นสร้าง Matching Text ด้วย NFC สองเส้นทางแรกข้าม Matcher และ Resolver ของ content |
| Matching | `matching._match_clause()`, `matching._find_matches()`, `guards._contextual_evidence()` | จับ literal เต็ม clause หรือใช้ regex บริบทเรียงตามลำดับด้วย `Pattern.fullmatch()` และ capture group 1 ลองทั้งข้อความก่อน พิจารณาคู่จาก ASCII space แรกเมื่อทั้งสองฝั่งมีหลักฐานและเส้นทาง scoped match ของข้อความทั้งก้อนไม่ได้ปิดการพิจารณาคู่ |
| Guards และ Candidate Collection | `guards.passes_guard()`, `candidates._collect_content()`, `candidates.collect_candidates()` | รับ evidence ที่เป็น `direct` กรองคำปฏิเสธ คำอ้าง ผู้รับคนอื่น และคำขอเฉพาะด้าน กติกาเพิ่มของ `help.short-request` ตัดวลีนำเมื่อช่วงหลังเป็น HELP ที่ถูกปฏิเสธหรือเป็นคำขอเฉพาะ รวมหนึ่ง Candidate ต่อ Rule ID แล้วเรียงและตัด span ซ้ำ |
| Resolver และ Decision Evidence | `candidates._collect_roles()`, `resolver.resolve_candidates()`, `resolver._select()` | ตรวจช่วง `[start,end)`, registry membership, metadata และความเชื่อมโยงของ roles ก่อนเรียงผล ภายใน Intent เลือก Priority สูงกว่า แล้ว Specificity สูงกว่า แล้ว ASCII Rule ID น้อยกว่า กรณีข้าม Intent ใช้ C08 หรือ R6 เฉพาะเมื่อมีสอง Intent และหลักฐานครอบคลุมทุก span ของฝั่งที่แพ้ มิฉะนั้นใช้ `ambiguity` |
| Response Selection และ Result | `response.select_response()`, `response._TemplateRegistry.get()`, `result.Result.__post_init__()` | ตรวจ Decision และ registry ซ้ำก่อนเลือกข้อความจาก 11 คู่ `(intent, path)` ตาม R6 และ amendments คืน `intent`, `response`, `rule_id` คำตอบเป็นข้อความ scalar ที่มีเนื้อหา แปด Intent อยู่ใน Taxonomy เดิม ผู้ชนะอ้าง Rule ID จริง รวม explicit UNKNOWN ใน configuration ที่มีกฎนั้น ส่วน `EMPTY_INPUT` และ fallback ที่ไม่มีผู้ชนะใช้ `None` หรือ `null` เมื่อ serialize |

[Engine](../thai_ai/engine.py) · [Registry](../thai_ai/registry.py) · [Validation](../thai_ai/validation.py) · [Normalization](../thai_ai/normalization.py) · [Matching](../thai_ai/matching.py) · [Guards](../thai_ai/guards.py) · [Candidates](../thai_ai/candidates.py) · [Resolver](../thai_ai/resolver.py) · [Response](../thai_ai/response.py) · [Result](../thai_ai/result.py)

`resolver.decide()` ใช้เส้นทางเดียวกันถึง Decision Record ซึ่งเก็บ `state`, `reason_code`, `selection_basis`, `winner` และ `DecisionEvidence` หลักฐานมี Candidate พร้อม span ที่ผ่าน Guard และ `ContextEvidence` ที่ผูก Role กับ Rule ID และช่วงจริง การกำหนดลำดับ Candidate และ Context อย่างชัดเจนช่วยรักษาผลเมื่อสลับลำดับกฎที่ถูกต้องหรือรันซ้ำ ภาษาที่พอร์ตควรเปรียบเทียบคุณค่าและการอ้างอิงเชิงความหมาย เช่น ผู้ชนะต้องอยู่ใน snapshot เดียวกับ Candidate การมี `object is` เหมือน Python เป็นรายละเอียดภายในของ Reference ทั้งนี้ Configuration Error เกิดก่อนการตรวจข้อความ และ error ภายในมีเส้นทางแยกจาก `UNKNOWN` [ชนิด Evidence](../thai_ai/_evidence.py) · [Resolver](../thai_ai/resolver.py) · [Integration Tests](../tests/test_engine.py)

### ขอบเขตความพึ่งพา

| ส่วน | สิ่งที่พบจาก source | ผลต่อการนำไปใช้ |
| --- | --- | --- |
| `thai_ai/` | การตรวจ import ใน 13 โมดูลพบ `collections`, `dataclasses`, `enum`, `itertools`, `re`, `types`, `typing`, `unicodedata` และโมดูลภายใน เส้นทาง Engine ทำงานกับข้อความและกฎในหน่วยความจำ จาก source ที่ตรวจไม่มีการเรียกไฟล์ เครือข่าย terminal หรือ subprocess จาก Core | การฝัง Python ต้องใช้ interpreter ที่รองรับ syntax/API เช่น `type Span = ...`, `StrEnum` และโมดูล `unicodedata` สำหรับ target นั้น การโหลด Python module เป็นงานของ interpreter และ packaging แยกจาก logic ประมวลผลของ Core |
| Terminal Chat | `run_chat.main()` โหลด `prompt_toolkit` และตรวจ TTY `run_chat.chat()` รับข้อความแล้วเรียก Engine | UI และคำสั่ง CLI เป็น Adapter ที่ใช้กับ Terminal ส่วนแอปมือถือหรือ Web เรียก Core จาก UI ของตนเอง |
| Feedback | `terminal_feedback.collect_feedback()` ทำ Preview และ Consent `_source_fingerprint()` อ่าน source จาก filesystem และ `_write_report()` สร้างไฟล์เมื่อยืนยัน | ผูกกับเครื่องมือส่งออกปัจจุบัน การออกแบบ Feedback ของแพลตฟอร์มใหม่เป็นส่วนงานแยก |
| Development Evaluator | `development_runner.run_evaluation()` เรียก `_snapshot()` และ `_import_origins()` ตรวจ Checkout, source และ bytecode `_evidence_pass()` สังเกตการเลือกผลด้วย Python instrumentation และ `development_report.write_reports()` เขียนรายงาน | เป็นเครื่องมือวิจัยที่ใช้ filesystem และ subprocess Git ในการทำงานตามปกติ การตรวจแหล่งที่มาของ Native artifact ต้องมีหลักฐานของตนเอง ผลจาก PoC ต้องแยกจาก Official Development Evaluation เดิม |

[Terminal Chat](../run_chat.py) · [Feedback exporter](../terminal_feedback.py) · [Development Runner](../scripts/development_runner.py) · [Report writer](../scripts/development_report.py)

## 4. ทางเลือกด้านเทคโนโลยี

### A. Python Embedded Runtime

**เอกสารยืนยัน** CPython มี embedding C API คู่มือ Android วาง `libpython`, standard library และโค้ดไว้ในแอปโดยเริ่ม interpreter ผ่าน JNI ส่วน iOS ใช้ `Python.xcframework` ที่มี device และ simulator builds และมีข้อกำหนดเพิ่มหากส่ง binary extension ไปกับแอป บน Desktop แอปฝัง interpreter หรือแจก runtime ของตนเองได้ บน Web มีเส้นทางแยก เช่น Pyodide 314.0.8 ซึ่งเป็น Python distribution บน Wasm [Python Android][py-android] · [Python iOS][py-ios] · [Embedding][py-embed] · [Cross compilation][py-configure] · [Pyodide][pyodide]

**ต้องทดลอง** การใช้ source เดิมและ CPython/UCD รุ่นเดียวกันลดการแปลงกฎ จุดที่ยังทำให้ผลต่างได้คือ textual input ที่ Adapter แปลงไปก่อนส่งเข้า Python, build patch level, การมี standard library ครบ และขอบเขต GIL/thread ของ host ที่ฝังไว้ Python จัดการหน่วยความจำของ object ใน interpreter ส่วน bridge C/JNI ยังต้องจัดการ reference lifetime และ exception ให้ถูก ทีมมีโค้ดและชุดทดสอบ Python อยู่แล้ว จึงเริ่มตรวจ parity ได้ด้วยงานแปลงน้อย ต้นทุนที่ต้องวัดคือการตั้งค่า interpreter, การ import, bridge, RAM และขนาด runtime ที่ bundle จริง ตรวจ PSF License พร้อม license ของส่วนที่มากับ distribution ที่เลือก [CPython License][py-license] · [Embedding][py-embed]

### B. Rust Native Core

**เอกสารยืนยัน** Rust มี target สำหรับ Android, iOS, Windows, macOS และ Linux ตาม platform support ของ `rustc` รวมทั้ง `wasm32-unknown-unknown` Target tier ระบุระดับหลักประกันของ toolchain จึงต้องเช็กกับ target triple ที่จะส่งมอบจริง Rust `str` เป็น UTF-8 ที่ valid และ crate `regex` คืน byte offsets รองรับ Unicode และระบุ worst-case O(m × n) สำหรับการค้นหาเดี่ยว โดย m คือขนาดของ regex และ n คือขนาดข้อความตามนิยามของ crate และจำกัดไวยากรณ์ เช่น look-around แบบ `(?=...)` และ backreference ใช้ไม่ได้ [Rust target support][rust-targets] · [Rust str][rust-str] · [regex 1.13.1][rust-regex] · [Rust Wasm target][rust-wasm]

**ต้องทดลอง** literal matcher กับรูปแบบบริบท 6 แบบเป็น subset ที่มีเหตุผลให้ลองทั้ง regex และ recognizer แบบเงื่อนไขจำกัด ต้องตรวจ capture, whole-clause, Unicode classes และ span ที่แปลงเป็น code points การใช้ safe Rust ลดภาระตรวจ lifetime ภายใน Core แต่ FFI pointers, memory ownership และ panic ที่ข้ามขอบเขต ABI ต้องออกแบบและทดสอบ Crate `unicode-normalization` 0.1.25 ใช้ข้อมูล Unicode 17.0.0 การใช้ NFC จาก crate นี้เพียงอย่างเดียวยังต้องเทียบหมวดอักขระและ UCD 16.0.0 ของ Reference ให้ครบ ตรวจ lockfile, รุ่นของทุก Unicode table และ license ต่อ crate ตัวอย่าง `unicode-normalization` รุ่นที่ตรวจประกาศ MIT หรือ Apache-2.0 รันจริงเพื่อวัดต้นทุน table, เตรียม matcher, ขนาด artifact และความง่ายในการ debug JNI/Swift/Wasm ทีมต้องมีเวลาทบทวน safe/unsafe boundary และรักษา release ข้าม target [Rust FFI][rust-ffi] · [Unicode normalization source][rust-normalize] · [Rust licensing][rust-license] · [regex package][rust-regex-package]

### C. C++ Native Core

**เอกสารยืนยัน** C++ มี `std::regex_match` สำหรับจับเต็มช่วงและ regex grammar ที่กำหนดตาม syntax options เช่น ECMAScript ที่ปรับตามมาตรฐาน C++ งานที่ใช้ `std::string` ต้องกำหนด encoding เอง ICU4C มี NFC ผ่าน Normalizer2 และ regex อีก engine หนึ่ง ICU 76 ใช้ Unicode 16 จึงเป็นตัวอย่างฐานข้อมูลที่นำมาเทียบได้ Regex ของ ICU มีนิยาม Unicode classes ของตนเอง [WG21 N4950][cpp-draft] · [ICU Normalization][icu-nfc] · [ICU Regex][icu-regex] · [ICU 76][icu-76]

**ต้องทดลอง** เลือกว่าจะใช้ ICU เฉพาะ Unicode และ matcher แยก หรือใช้ ICU regex ในส่วน Guard จัดการ offsets ตาม API ที่เรียกจริงและตรวจ UCD/ICU data ที่ link ต่อ target C++ ใช้ RAII และ scope จัดการ resource ได้ แต่ต้องตรวจ lifetime, bounds และ undefined behavior ที่ชายขอบ SDK โดยเฉพาะ pointer/length จาก FFI การเตรียม build ต้องคุม compiler, C++ runtime, artifact และ linker flags ต่อแพลตฟอร์ม รวมถึง `libc++` บน Android สำหรับ Web มี Emscripten เป็นทางเลือก ภาระคนดูแล CMake/SDK, sanitizer, symbols, ICU data และ notice ของ Unicode Data Files and Software License ควรประเมินคู่กับความง่ายของ interop ขนาดจริงยังขึ้นกับการ link libs และ Unicode tables [C++ Core Guidelines][cpp-guidelines] · [NDK C++ support][android-cpp] · [ICU licensing][icu-license] · [Emscripten][emscripten]

### D. Kotlin/JVM หรือ Java

**เอกสารยืนยัน** Android รองรับแอปและ Library ที่ใช้ Kotlin/JVM หรือ Java โดยไปรันบน Android Runtime ส่วน Desktop ใช้ JVM distribution ตาม OS และใช้ `jpackage` ทำแพ็กเกจตาม target ได้ Java `String` ใช้ตำแหน่ง UTF-16 code units มี API นับ code points และ `java.text.Normalizer` รองรับ NFC `Matcher.matches()` ตรวจทั้ง region Android ระบุพฤติกรรม Unicode classes ต่างจาก JDK บางส่วน จึงประเมิน Android API แยกจาก Java SE 25 ที่ใช้อ้างอิง [Android Library][android-aar] · [Android Runtime][android-runtime] · [Java String][java-string] · [Java Normalizer][java-normalizer] · [Java Matcher][java-matcher] · [JDK Pattern][java-pattern] · [Android Pattern][android-regex] · [JDK Packaging][java-package]

**ต้องทดลอง** ทางนี้เหมาะกับ Android และ Desktop เมื่อทีมถนัด Gradle/JVM และต้องการ debug ด้วยเครื่องมือของแพลตฟอร์ม การจัดการหน่วยความจำใน managed runtime ช่วยลดการจัดการ pointer ใน Core ค่า GC/JIT และ packaged runtime บน Desktop ยังต้องวัด บน Android นับ ART ที่มีในระบบแยกจากขนาด app bundle ช่องว่างสำหรับ iOS และ Web ยังต้องใช้ target หรือ bridge เพิ่ม การนำ Kotlin/JVM หรือ Java library ไปใช้สองแพลตฟอร์มนั้นโดยตรงยังไม่มีเส้นทางในแบบนี้ Kotlin ระบุ Apache 2.0 ส่วน JDK distribution และ runtime ที่ bundle ต้องตรวจตามชุดที่เลือก หากใช้ OpenJDK ให้ตรวจ GPLv2 และ Classpath Exception ที่ระบุในชุดนั้น [Kotlin FAQ][kotlin-faq] · [OpenJDK 25 LICENSE][jdk-license]

### E. Kotlin Multiplatform

**เอกสารยืนยัน** Kotlin Multiplatform ระบุ Android, iOS, Desktop JVM และ Web แบบ Kotlin/JS เป็น Stable ส่วน Web แบบ Kotlin/Wasm เป็น Beta ตามสถานะที่เข้าถึง Kotlin/Native มี target และ build host แยกกัน การสร้าง Apple artifact ต้องใช้เครื่องมือ Xcode ตามข้อกำหนดของ Kotlin/Native Kotlin/Native ใช้ managed heap กับ GC และเชื่อม Swift ผ่าน Objective-C interop ได้ `expect/actual` ทำให้แยก implementation ที่ขึ้นกับ target จาก `commonMain` ได้ [KMP platform status][kmp-status] · [Kotlin/Native targets][kotlin-native-targets] · [Kotlin/Native overview][kotlin-native] · [Swift/Objective-C interop][kotlin-objc] · [Memory management][kotlin-memory] · [Expected and actual declarations][kmp-expect]

**ต้องทดลอง** จากหลักฐานข้างต้น เสนอให้แชร์ validation policy, literal tables, resolver และ response selection ใน `commonMain` แล้วทดสอบ Unicode normalization/regex ที่แต่ละ backend ใช้จริง Kotlin `Regex` มีความต่างตามแพลตฟอร์ม เช่นฝั่ง JS สร้าง regex ด้วย Unicode flag การแยก Unicode Adapter ช่วยให้เรียก API ของระบบได้ แต่เพิ่มงานตรวจ parity หรืออาจต้องใช้ Unicode table เดียวกัน ค่า GC/AOT, JS/Wasm bundle และเวลาของการ build หลาย target ต้องวัดแยกกัน Kotlin/Wasm ต้องเช็กความสามารถของ browser ที่ต้องการรองรับ สิ่งที่ทีมต้องดูแลเพิ่มคือ Gradle source sets, tests ข้าม backend, Swift bridge และ license ของ library เฉพาะ target [Kotlin Regex][kotlin-regex] · [Kotlin/Wasm][kotlin-wasm] · [Kotlin FAQ][kotlin-faq]

## 5. การเชื่อมต่อแต่ละแพลตฟอร์ม

ความสามารถในการ compile, การแพ็กและเรียกใช้ library และสิทธิ์รับข้อความเป็นคนละขั้นของการตรวจ การแชร์ source หรือ API ช่วยลดงานซ้ำ แต่ artifact ต้องเลือกตาม OS, ABI, runtime และ deployment target ของแอปที่ใช้จริง

| แพลตฟอร์ม | รูปแบบบูรณาการที่ควรพิสูจน์ | ข้อจำกัดของ build และ packaging |
| --- | --- | --- |
| Android | Kotlin/Java Library ให้ host เรียก API โดยตรงถ้า Core เป็น JVM route สำหรับ Core แบบ Native หรือ Python Embedded ใช้ NDK/JNI เรียก `.so` ผ่าน C-compatible boundary แล้วประกอบ Android Library เป็น AAR | Bundle AAR มี native library แยกตาม `jni/<abi>/` เมื่อแพ็กใน APK อยู่ใน `lib/<abi>/` ตรวจ ABI เช่น `arm64-v8a` สำหรับเครื่องจริงและ `x86_64` ตาม emulator ที่ใช้ ตรึง NDK/Gradle/minSdk และตรวจ page-size compatibility ของ native artifacts บน Android เป้าหมาย [AAR][android-aar] · [ABIs][android-abis] · [JNI][android-jni] · [16 KB pages][android-pages] |
| iOS | Swift หรือ Objective-C เรียก C header และ API ที่มี ABI ชัดเจน ใช้ static `.a` พร้อม headers เป็นทางเลือกหนึ่งสำหรับ native core รวมเป็น XCFramework ที่ Xcode เลือก variant ตอน build ส่วน Embedded Python ใช้ Python XCFramework และ app bundle ตามคู่มือ | สร้าง device และ simulator แยกตาม SDK/target แม้บาง slice เป็น arm64 เหมือนกัน จัดการ headers, signing และ deployment target ตาม Xcode รูปแบบ dynamic library ของ Apple mobile ใช้ framework และมีข้อกำหนดเพิ่มเมื่อแพ็ก Python binary extensions ตอนพิจารณาเผยแพร่ให้ตรวจ App Review Guidelines ตามรุ่นที่ ship [Swift C imports][apple-c] · [XCFramework][apple-xcf] · [Python iOS][py-ios] · [App Review Guidelines][apple-review] |
| Windows | ใช้ `.dll` กับ C exports ให้ host เรียกผ่าน FFI หรือฝัง CPython/JVM ตามสถาปัตยกรรมที่เลือก | สร้าง binary ตาม architecture ของ host เช่น x64 หรือ ARM64 ตรึง compiler/runtimes และตรวจว่าต้องมี Visual C++ Redistributable สำหรับ build ที่เลือกหรือไม่ [Visual C++ DLL][win-dll] · [VC Redistributable][win-redist] |
| macOS | แอป link `.a` หรือโหลด `.dylib`/framework ได้ ใช้ Swift C bridge หรือ embedding ตาม route | กำหนด minimum macOS และ slice `arm64`/`x86_64` ตามเป้าหมายของโครงการ ดู signing และ notarization สำหรับวิธีแจกจริง ตัว universal binary ของ macOS รวม slice ของ macOS [Universal macOS binary][mac-universal] · [Notarization][mac-notarize] |
| Linux | แจก `.so` สำหรับ C ABI หรือ bundle runtime ตามรูปแบบแอป desktop | ตรวจ x86_64/arm64 ที่ใช้จริง, libc/เครื่องมือ link, ABI ขั้นต่ำของ distro และ shared-library loader เก็บข้อมูลสิ่งที่ bundle กับสิ่งที่คาดว่าระบบมี [GNU C Library Dynamic Linker][linux-loader] · [Rust target support][rust-targets] |
| Web | ใช้ `.wasm` และ JavaScript glue เช่น wasm-bindgen สำหรับ Rust หรือ Emscripten สำหรับ C++ ทางเลือกอื่นคือ Kotlin/JS, Kotlin/Wasm หรือ Pyodide ให้ข้อความส่งจากหน้าแอปเข้า Engine ใน browser | Wasm module ใช้ JS API โหลดและ instantiate ต้องทดสอบ browser targets, string conversion, exports และขอบเขต web sandbox สำหรับ target ที่เลือก การทำงาน offline ต้องทดสอบหลังจัดเตรียม assets/Unicode tables ในเครื่อง แยกเวลา fetch จากเวลา instantiate และ inference [Wasm Core][wasm-core] · [Wasm JavaScript Interface][wasm-js] · [wasm-bindgen][wasm-bindgen] · [Emscripten][emscripten] · [Kotlin/Wasm][kotlin-wasm] · [Pyodide][pyodide] |

**ข้อมูลจากแอปอื่นเป็นหน้าที่ของ Platform Adapter**

- **Android** เริ่มจากข้อความที่ผู้ใช้พิมพ์ วาง หรือแชร์มายังแอป `NotificationListenerService` ต้องประกาศ service และให้ผู้ใช้เปิดสิทธิ์ ใช้กับข้อมูลที่ระบบส่งผ่านขอบเขตนี้เท่านั้น สิทธิ์ SMS/Call Log เป็นอีกเส้นทางหนึ่งที่ Google Play จำกัดตาม default handler หรือตามข้อยกเว้น การใช้ JNI หรือ AAR ไม่ได้ให้สิทธิ์เหล่านี้ [Receive data][android-share] · [NotificationListenerService][android-notify] · [Default handlers][android-default]
- **iOS** แอปและ extension อยู่ใต้ sandbox แนะนำให้ PoC ใช้ข้อความที่ผู้ใช้ส่งให้โดยตรง ช่องทาง Share Extension ได้เฉพาะรายการที่ host ส่งมา ส่วน IdentityLookup มีขอบเขตเฉพาะ SMS/MMS จากผู้ส่งที่ไม่รู้จัก ไม่ครอบคลุม iMessage หรือข้อความในแอปแชตทั่วไป ข้อจำกัดนี้มีผลกับรูปแบบแอปในอนาคต [Apple — Complying with the Digital Markets Act][ios-sandbox] · [Share Extension][ios-share] · [SMS/MMS filtering][ios-filter]
- **Desktop และ Web** เริ่มจาก input ที่ผู้ใช้ส่งเข้า UI ของแอปเอง การอ่าน app data อื่นต้องตรวจ API/permission ของ OS เป้าหมาย Web อยู่ภายใต้ origin model ของ browser การมี Wasm module ไม่ให้สิทธิ์อ่านแอปอื่นหรือเว็บคนละ origin [HTML Standard — Origins][web-origin]

## 6. ความเสี่ยงด้านภาษาไทยและ Unicode

### สัญญาที่ต้องคงเมื่อต่อกับภาษาอื่น

1. **ตรึง UCD และลำดับการตรวจ** CPython 3.14.8 ในเครื่องใช้ UCD 16.0.0 โค้ดใช้นโยบาย General Category `Cc`/`Cf` และชุด Bidi_Control กับ Variation_Selector จากรุ่นนี้ ตรึงข้อมูล Unicode ของทุกขั้นที่มีผลต่อผลลัพธ์ แม้ NFC มีข้อกำหนดเรื่อง stability สำหรับอักขระที่กำหนดแล้ว แต่ General Category, property ของอักขระใหม่ และการเลือกเวอร์ชัน table ของ regex ยังต้องตรวจแยกกัน [Python unicodedata][py-ucd] · [UAX #15][uax15] · [UAX #44][uax44] · [PropList 16.0.0][ucd-props]
2. **รักษา `strip()` และ NFC ตามลำดับเดิม** Python ใช้ความหมาย whitespace ของ `str.isspace()` ซึ่งอ้าง General Category Zs หรือ Bidi Class WS/B/S การเลือก trim ของภาษาใหม่ต้องเทียบกับชุดที่ผ่าน Validation ตัวอย่าง `U+001C` เป็น whitespace ของ Python และเป็น `Cc` ที่ Engine ปฏิเสธก่อน trim `U+00A0` ที่ขอบข้อความผ่านและถูกตัด ส่วน BOM และ ZWSP อยู่ใน Matching Text ตามนโยบายเดิม NFC รักษาความต่างของสระอำตาม NORM-06/07 และไม่ได้ทำให้การเรียงสระกับวรรณยุกต์ทุกแบบในภาษาไทยเทียบเท่ากัน [Python built-in string types][py-str] · [UAX #15][uax15] · [Normalization](../thai_ai/normalization.py) · [ผลศึกษา Unicode ของโครงการ](v0.1-thai-text-processing.md)
3. **แยก transport encoding จาก contract ของ Engine** ใช้ UTF-8 ที่ตรวจการ decode แบบ strict หรืออ่าน UTF-16 พร้อมความยาวและตรวจ surrogate pairs ก่อนแปลง JNI `GetStringUTFChars` ใช้ Modified UTF-8 จึงส่งเป็น UTF-8 ธรรมดาให้ Core โดยตรงไม่ได้ UTF-16 pair ที่ถูกต้องจากแพลตฟอร์มเป็น Unicode scalar เดียว ส่วน fixture `IN-32` ส่ง surrogate สองค่าเป็น Python code points ดิบและต้องได้ error ที่ตัวแรก ข้อเสนอคือทดสอบ fixtures นี้แบบ typed แยกจาก transport และกำหนด error mapping สำหรับ UTF-8 เสียหรือ lone surrogate ให้ชัดก่อนทำ Adapter [JNI tips][android-jni] · [Java String][java-string] · [Rust str][rust-str] · [Regression Schema](v0.1-regression-spec.md#regression-schema)
4. **แยกสองพิกัด** Raw error offset นับ code points ของ Raw Input ส่วน Candidate/Role span เป็นครึ่งเปิดใน Matching Text หลัง `strip() + NFC` แปลง byte/UTF-16 offsets ของ regex ให้เป็นพิกัดนี้ก่อนคืน Evidence หาก UI ต้องไฮไลต์ Raw Input ให้เก็บ mapping แยกพร้อมทดสอบ โดยเฉพาะเมื่อ NFC รวม code points หรือจัดลำดับ combining marks ใหม่ Grapheme cluster ตาม UAX #29 ใช้ช่วยแสดงหรือเลือกข้อความใน UI ส่วนการนับ span ของ Engine ยึด code points [Rust regex][rust-regex] · [Java String][java-string] · [UAX #29][uax29] · [Regression Specification](v0.1-regression-spec.md)

### Regex และตัวอย่างอ้างอิงจากโครงการ

V0.1 ใช้ literal equality เป็นหลัก Regex บริบทใช้ literal, กลุ่ม optional, capture และ negated character class ที่ระบุ `\r\n` กับเครื่องหมายปิดคำอ้าง คุมลำดับ 6 patterns และผลของ capture group 1 ให้ตรง `fullmatch` ทั้งช่วงเป็นเงื่อนไขสำคัญ ทางเลือกคือ `\A(?:...)\z` ใน Rust, `regex_match` ใน C++, `Matcher.matches()` กับ region ทั้งข้อความใน Java/Kotlin JVM หรือ matcher ที่ตรวจ boundary เองใน backend อื่น ถ้า Web หรือ backend อื่นตรวจด้วย search API ต้องยืนยันว่า match เริ่มที่ 0 และจบที่ความยาวเต็มตามหน่วยของ API รวมกรณี newline ท้ายสตริง การใช้ search หรือปล่อยให้ `^`/`$` ขึ้นกับ multiline semantics เปลี่ยนขอบเขตได้ [Python re][py-re] · [Rust regex][rust-regex] · [WG21 N4950][cpp-draft] · [Java Matcher][java-matcher] · [Kotlin Regex][kotlin-regex]

Regex ปัจจุบันไม่มี `\w`, `\d` หรือ `\s` สำหรับตรวจวลีไทย หากเพิ่ม shorthand ภายหลัง ต้องระบุความหมายในสเปกก่อน Python `\w` ใช้ alphanumeric ของ Python กับ underscore ส่วน Rust และ ICU รวม Unicode marks บางประเภทด้วย Java SE ใช้ค่า default ต่างจากโหมด Unicode และ Android ระบุว่า Unicode character classes ใช้เสมอ ตัวอย่าง `U+0301` จึงเหมาะกับ probe ของ character class เมื่อมีการเพิ่ม shorthand ทั้งนี้ regex syntax ที่ compiler รับได้เป็นเพียงเงื่อนไขหนึ่งของ parity [Python re][py-re] · [Rust regex][rust-regex] · [ICU Regex][icu-regex] · [Java Pattern][java-pattern] · [Android Pattern][android-regex]

ข้อเสี่ยงเฉพาะจาก `guards.py` คือกลุ่ม `([^”\r\n]+)` ในคำอ้าง หากส่ง pattern ที่ encode เป็น UTF-8 เข้า `std::regex<char>` การยกเว้น `”` ใน character class มีความเสี่ยงที่จะยกเว้น byte แยกกัน เช่น `0x9D` อยู่ทั้งใน `”` และ `ฝ` ตรวจบน Python แล้วว่า `เขาพูดว่า “ฝากข้อความ”` มี capture `ฝากข้อความ` และ scope `reported` ข้อสรุปด้าน C++ เป็นการวิเคราะห์ encoding จาก grammar และต้องยืนยันด้วย PoC [Guard patterns](../thai_ai/guards.py) · [WG21 N4950][cpp-draft]

| กรณีจากไฟล์จริง | ผลคาดหวังหรือผลจาก Reference | สิ่งที่ต้องจับเมื่อ Port |
| --- | --- | --- |
| `NORM-02` และ `INT-08` | NBSP และ ideographic space ที่ขอบถูกตัด เหลือ `สวัสดีครับ` ได้ `GREETING / greeting.direct` และ span `[0,10)` | Trim ตาม code points โดยคง Raw ไว้ พิกัด 10 เป็น code points ของคำทัก ภาษา UTF-8 ใช้ 30 bytes สำหรับคำเดียวกัน |
| `NORM-04`–`NORM-07` | รูปแยกของ `Café` กลายเป็นรูปประกอบ ลำดับและองค์ประกอบ combining marks ใน `NORM-05` เปลี่ยนตาม NFC ส่วน `กำ` กับ `กํา` ยังคงแยกกัน | รักษา canonical equivalence และหลีกเลี่ยง compatibility folding ของ `U+0E33` รวมถึงลำดับวรรณยุกต์และสระในหลักฐาน |
| `IN-09`, `IN-19`, `IN-31`, `IN-33`–`IN-35` | NUL หลัง `ก` ให้ `disallowed_control` ที่ raw offset 1, U+200E ให้ `bidi_control` ที่ 0 และ surrogate หลัง `ก` ให้ `surrogate` ที่ 1 กรณีผิดหลายจุดรายงานตัวแรก | ตรวจ Raw ก่อน trim, decode replacement หรือ normalization และรักษา error precedence โดยเฉพาะเมื่อข้อความผ่าน JNI และ C ABI |
| `INT-ZWSP-ONLY`, `INT-11`, `OPEN-ZWSP-IN-WORD`, `OPEN-BOM-PREFIX`, `OPEN-COMBINING-ONLY` | ZWSP/variation selector เดี่ยวได้ `UNKNOWN / format_only` ส่วน ZWSP กลางคำ, BOM นำหน้าคำทัก และ U+0301 เดี่ยวได้ `UNKNOWN / no_match` | NFC และ trim ของ host ต้องไม่ลบ format code points หรือใช้ policy ว่า combining mark ทุกชนิดเท่ากัน |
| `INT-12`, `NORM-11` และ `INT-13` | Emoji ZWJ sequence และ variation selector ถูกคงไว้ ตัวอย่าง RTL ปกติผ่าน Validation | Supplementary scalars ใช้สอง UTF-16 units และหลาย UTF-8 bytes ตัวอย่าง emoji cluster ใช้หลาย code points การปฏิเสธ Bidi_Control ต้องแยกจากการรับอักษร RTL |
| `INT-17` และ `tests.test_conversational_coverage` | คำขอให้ทักทายเพื่อนถูก Guard กันออก `ช่วยหน่อยครับ ไม่ต้องช่วยครับ` ได้ `UNKNOWN / no_match` | ตรวจ scope และ capture spans รวมข้อยกเว้น HELP เมื่อช่วงตามถูก Guard การแยกข้อความทุก whitespace จะต่างจาก `partition(" ")` |
| `INT-01`, `INT-14`, `OPEN-MIXED-REQUEST` และ `RES-04`–`RES-06` | `สวัสดีครับ คุณคือใคร` เลือก `identity.direct` จาก C08 โดยมี `[0,10)` และ `[11,20)` คู่คำถามสอง Intent ได้ `ambiguity` R6 เลือก `help.general` ด้วย roles ตามที่อนุมัติ หลังเทียบ Priority และ Specificity ใน Intent เดียว tie ใช้ ASCII Rule ID เช่น `a.9` ก่อน `b.2` | เทียบ Candidate order, span, path, reason, selection basis และผู้ชนะ การคัดด้วยค่าคะแนนข้าม Intent หรือใช้ locale collation จะทำให้หลักฐานเปลี่ยน |

[Regression v0.1](../datasets/regression/v0.1.json) · [Resolver Decision Table](v0.1-candidate-resolver-analysis.md) · [Conversational Coverage Tests](../tests/test_conversational_coverage.py) · [TASK-015 Regression Amendment](../datasets/regression/v0.1-task-015-amendment.json)

**Behavioral Equivalence** ใน PoC หมายถึงผลที่ผู้เรียกเห็นและหลักฐานที่ตรวจได้ตรงสัญญา สำหรับข้อความ, configuration และ conditions เดียวกัน สามารถใช้โครงสร้างข้อมูลและวิธีจับวลีที่ต่างกันได้เมื่อยังผ่าน oracle ของข้อกำหนด เช่น ใช้ตารางวลีหรือ parser รูปแบบจำกัดแล้วคืน capture/evidence เดิม ความเหมือนในระดับ Python object หรือรูปแบบ source code ไม่ใช่เกณฑ์วัด parity

## 7. ตารางเปรียบเทียบ

ตารางนี้สรุปปัจจัยที่ควรใช้วางแผน PoC ภาระของ runtime และ library เป็นข้อมูลด้านการประกอบระบบ ส่วนความเร็วและขนาดจริงยังต้องวัดกับ Engine ของโครงการ

| เกณฑ์ | A · Python Embedded | B · Rust Native | C · C++ Native | D · Kotlin/JVM หรือ Java | E · Kotlin Multiplatform |
| --- | --- | --- | --- | --- | --- |
| ความถูกต้องของไทยและ Unicode | ใช้กฎและ APIs เดิมเมื่อรุ่น CPython/UCD ตรง ส่วน Adapter ยังต้องผ่าน parity | ต้องกำหนด NFC, category และ whitespace ให้ตรง UCD 16.0.0 | ICU มีเครื่องมือสำหรับ NFC แต่ต้องตรึงรุ่นและการ link ของ Unicode data | มี NFC และ code-point APIs ตรวจ JDK กับ Android แยกกัน | แชร์ policy ได้ ต้องพิสูจน์ NFC และ UCD ต่อ backend |
| Regex และพิกัด | ใช้ `fullmatch` และ code points เดิม | subset ปัจจุบันน่าทดลอง ต้องเทียบ spans ที่มาจาก bytes | `regex_match` จับเต็มได้ ใช้ Unicode library หรือ recognizer เมื่อ grammar/encoding ต้องการ | `matches()` จับเต็ม region ต้องแปลง UTF-16 units และเช็ก Unicode flags | Common `Regex` API มีหลาย implementation ต้องทดสอบทุก backend |
| Memory safety | ภายใน Python จัดการ object lifetime ส่วน C/JNI bridge ต้องจัดการ references | safe Rust คุม ownership ภายใน Core ส่วน FFI ต้องตรวจ pointers และ lifetimes | ใช้ RAII และ sanitizers ช่วยตรวจ ต้อง review bounds/lifetime และ UB | Managed heap ช่วยจัดการ lifecycle ของ object ส่วน JNI ยังใช้ native boundary ถ้ามี | JVM/JS/Native ใช้ระบบจัดการหน่วยความจำต่างกัน ต้องทดสอบ interop lifetime |
| CPU, RAM และขนาด | วัดการ load interpreter, import rules และ peak RAM รวม runtime ใน bundle | วัดเวลาเรียกตรงและผ่าน FFI รวม std, Unicode tables และ code generated | วัดเวลาและ peak เทียบแบบ link ที่ใช้จริง แยกส่วน ICU และ C++ runtime | วัด JIT/GC และแยก ART ที่ระบบมีอยู่จาก JVM ที่ต้อง bundle บน Desktop | วัดแยก JVM, Native, JS หรือ Wasm รวม boot และ bundle ของ target จริง |
| Cross-compilation และ Mobile | ใช้ builds ของ CPython ต่อ target Android JNI และ Python XCFramework บน iOS | ต้องมี target + linker/SDK Android/iOS และทดสอบ ABI ต่อเครื่อง | ใช้ NDK และ Xcode เหมาะกับทีมที่ดูแล native toolchains ได้ | Android ตรงกับ ecosystem เดิม ส่วน pure JVM ยังขาดเส้นทางร่วม iOS | Android/JVM + iOS/Native ใช้ common code แต่ประกอบผ่าน toolchain ของแต่ละฝั่ง |
| Desktop และ Web | แจก runtime ตาม OS Web ใช้ distribution ที่ทำงานบน Wasm | Desktop สร้าง C ABI ตาม OS ส่วน Web สร้าง Wasm และ JS glue | Desktop เหมือน native library ปกติ Web ใช้ Emscripten route | Desktop ใช้ JVM packages ส่วน Web ต้องเลือกสถาปัตยกรรมเพิ่ม | Desktop JVM แชร์ code กับ Android/iOS ส่วน Web ใช้ Kotlin/JS หรือ Kotlin/Wasm |
| Dependency และ Licensing | ตรวจ CPython, standard library และ distribution ที่เลือก | ตรวจ crate lockfile, transitive licenses และ Unicode data version | ตรวจ C++ runtimes, ICU data และ notice ตาม artifact | ตรวจ Kotlin และ JDK vendor/distribution ที่แพ็กจริง | เพิ่ม target-specific libraries และเงื่อนไขของแต่ละ runtime/toolchain |
| Developer experience, tests และการบำรุงรักษา | โมเดลพัฒนาเดิมใช้ Python tests ได้ จุด debug ใหม่อยู่ที่ host bridge | ต้องเรียน ownership/FFI และ maintain release builds แต่หาจุดผิดจาก parity harness ได้ | ต้องมีคนดูแล C++ ABI/SDK, sanitizers และ Unicode deps ในแต่ละ target | เหมาะเมื่อทีมมีทักษะ Android/JVM ดี การดูแล Core อีกชุดจะเพิ่มต้นทุนเมื่อขยายไป iOS/Web | ต้องดูแล Gradle, source sets, tests ต่อ backend และอัปเดต Swift/JS bridge เมื่อ toolchain เปลี่ยน |

ข้อมูลทีมที่มีหลักฐานคือ Python Reference และ Regression ที่ใช้งานอยู่ ระดับประสบการณ์ Rust, C++, Kotlin/JVM และ KMP รวมถึงสิทธิ์ใช้ Mac/Xcode, เครื่อง Android/iPhone และ Windows/Linux runners ควรสำรวจก่อนกำหนดรูปแบบ PoC และเป้าหมายส่งมอบจริง

## 8. ทางเลือกสถาปัตยกรรม

```mermaid
flowchart LR
    Access["ข้อมูลที่ผู้ใช้เลือกผ่าน API ของแพลตฟอร์ม"] --> UI["Application UI"]
    UI --> Adapter["Platform Adapter"]
    Adapter --> Core["AI Core"]
    Core --> Adapter
    Adapter --> UI
    UI --> Consent["Feedback เมื่อผู้ใช้ยืนยัน"]
    Eval["Fixtures และ Evaluation Tools"] --> Core
```

| ทางเลือก | โครงสร้างที่เสนอ | ข้อดีและต้นทุน |
| --- | --- | --- |
| Embedded Python Reference | ใช้ `thai_ai` เดิมกับ Adapter บน C/JNI/Swift หรือ Python distribution ใน browser ตั้งค่า runtime และเรียก `process_text()` ในเครื่อง | เปลี่ยน behavior น้อยและใช้ Reference เป็น oracle ได้โดยตรง ต้องดูแล runtime lifecycle, เงื่อนไข bundle/signing และการแปลงข้อความ |
| Shared Native Core | Rust หรือ C++ ถือกฎ Unicode policy และ Resolver ใน Core เดียว สร้าง C ABI สำหรับ Android/iOS/Desktop และ Wasm export สำหรับ Web | แชร์กฎและ Evidence model ข้าม OS และไม่ต้อง bundle CPython กับเส้นทาง native เพิ่มงาน reimplementation, ABI/versioning, build matrix และ parity |
| Shared Multiplatform Core | ใช้ Kotlin `commonMain` สำหรับ policy และ decision model ใช้ `expect/actual` ในจุด Unicode หรือ host interop ที่ต้องแยก Adapter ประกอบด้วย JVM API, Kotlin/Native framework และ JS/Wasm interface ตาม target | แชร์ source กับทีม Android หลายส่วน แต่ต้องยืนยัน behavior ของ Unicode และ regex ใน backend แต่ละตัว รวมถึง build/debug บนเครื่องของทีม |

**ขอบเขต Interface ที่เสนอสำหรับ PoC** Platform Adapter รับข้อความ แปลง encoding แบบตรวจข้อผิดพลาด แยก protocol error ออกจาก error ของ Core คง `intent`, `response`, `rule_id` และ `null` ตามสัญญา เมื่อใช้ C ABI ให้กำหนด version, buffer พร้อม byte length, status, ownership และวิธี release ผล โดยกัน panic/exception ไว้ภายใน boundary หาก PoC ต้องคืน Evidence ให้ใช้ช่อง diagnostic ที่ตรวจสอบกลับไปยังผลเดียวกันพร้อมระบุหน่วย span หลักฐานความเท่าเทียมของ registry ใช้ configuration ID หรือ digest กับการตรวจความสอดคล้อง แทนการผูกกับ identity ของ Python object [Engine Contract](../DESIGN.md) · [Swift C imports][apple-c] · [Rust FFI][rust-ffi]

**On-device และ Privacy by Design** Core ใช้ rules/templates ใน package และประมวลผลจาก input ที่ Adapter ส่งเข้ามาได้ในเครื่อง แนะนำให้ PoC ใช้ permission ขั้นต่ำและข้อความสมมติ ตรวจด้วยการปิดเครือข่ายหลัง install หรือจัดเตรียม Web assets แล้ว เก็บ raw text ในหน่วยความจำเท่าที่จำเป็น เลี่ยงข้อความดิบใน logs, crash reports และ cache ของ Web เก็บ Feedback แยกจาก Core ผ่าน consent ที่ผู้ใช้เลือก ส่วน Evaluation Tools ใช้ข้อมูลทดสอบที่อนุมัติ [Privacy Policy ของโครงการ](../AGENTS.md) · [Feedback workflow](../README.md#ส่ง-feedback-โดยสมัครใจ)

## 9. แผน Proof of Concept และ Benchmark

### 9.1 ขอบเขตและ Mandatory Gate

1. **ตรึง Reference และ Oracle** ระบุ CPython 3.14.8/UCD 16.0.0, ruleset, approved templates และ SHA-256 ของ source กับ fixtures ใช้ Regression v0.1 (146 Mandatory, 2 Pending) และ amendments ของ TASK-013, TASK-014, TASK-015 รวมฉบับ Response ของ TASK-015 ให้ไฟล์อนุมัติและสเปกเป็น Expected Results การเรียก Python Reference ใช้ตรวจความสอดคล้องและเทียบผลจริง หลีกเลี่ยงการสร้าง Expected Results จาก candidate ที่กำลังทดสอบ [Regression Specification](v0.1-regression-spec.md) · [TASK-013 Amendment](../datasets/regression/v0.1-task-013-amendment.json) · [TASK-014 Amendment](../datasets/regression/v0.1-task-014-amendment.json) · [TASK-015 Amendment](../datasets/regression/v0.1-task-015-amendment.json) · [Response Amendment](../datasets/regression/v0.1-task-015-response-amendment.json)
2. **เริ่มจากเส้นทางครบชั้นในชุดย่อย** ใช้ API หนึ่งข้อความต่อครั้งและ subset ที่ครอบคลุม valid/invalid Raw, empty กับ format-only, literal GREETING, C08, R6, Guard ที่คืน no-match, ambiguity และ custom-rule tie ให้เรียกได้ผ่าน adapter test harness อย่างน้อยหนึ่งเส้นทางต่อรูปแบบแพลตฟอร์มที่เลือก ใช้ตัวอย่างใน §6 ตรวจว่า normalized view และ Evidence ออกครบ การผ่านชุดย่อยใช้ประเมินความเสี่ยงของการทำ port และ bridge
3. **ขยายการตรวจให้ครบสเปกก่อนวัด** รันทุก Mandatory Case ที่ตรวจอัตโนมัติได้และ amendments ตามจุดที่ fixture กำหนด เช่น normalization, resolver, template, error injection หรือ end-to-end เพิ่มชุดขอบเขต Adapter ที่ Owner อนุมัติ เช่น UTF-8 ที่เสีย, UTF-16 pair/lone surrogate, NUL กลางข้อความ, Thai combining sequence, emoji และ offsets หลัง NFC ทดสอบ invalid configuration ก่อน Raw error เมื่อเรียก Engine ตาม contract และแยก malformed transport ออกจาก input ของ Engine ที่ส่งไปตรวจ ทบทวน Manual Cases ตามกระบวนการเดิมพร้อมระบุสิ่งที่ยัง Pending [Regression Schema](v0.1-regression-spec.md#regression-schema) · [Engine Integration Tests](../tests/test_engine.py)
4. **ทำ Differential Testing ต่อ artifact จริง** เรียก Python กับ candidate จาก fixture/Config เดียวกัน เก็บผลราย Case ID เทียบ `intent`, `response` แบบ exact Unicode และ `rule_id` หรือ `null` เทียบ normalization kind, Matching Text, error type/reason/offset, state, path, reason code, selection basis, winner, Candidate/Role evidence และ spans แบบครึ่งเปิด ตรวจ permutation ของ valid rules/candidates และทำซ้ำข้าม process/build ตรวจว่าเทียบได้ทั้งผ่าน Core และผ่าน Adapter ที่จะส่งมอบ
5. **ตัดสินผ่านด้านพฤติกรรมก่อนเปิดผลประสิทธิภาพ** ทุก Mandatory automated check ที่เกี่ยวข้องต้องผ่านและไม่มีความต่างของผลหรือหลักฐานที่ยังอธิบายไม่ได้ ฟังก์ชันที่ยังไม่ครอบคลุมหรือแพลตฟอร์มที่ยังไม่ได้ทดสอบต้องระบุชัด ผลของ PoC ไม่แทน Official Development Evaluation และการตรวจถ้อยคำโดยคนใน TASK-012 [Official Gate และ Evidence Verification](v0.1-development-evaluation-plan.md)

`OPEN-LENGTH-LIMIT` (Q-05) และ `OPEN-REGEX-BUDGET` (Q-14) ยัง Pending ให้ใช้ชุดสำรวจข้อความยาวและ near-match ในสภาพแวดล้อมควบคุมพร้อมกลไกหยุดการทดลองที่อนุมัติแยกจากเกณฑ์ Production การนำเพดานของ Feedback หรือ timeout ในงานทดลองเดิมมาเป็น runtime contract ต้องผ่านการตัดสินใจของ Owner [Open Decisions](v0.1-regression-spec.md#approved-outcomes-และ-open-decisions)

### 9.2 วิธีวัดหลังผ่าน Gate

| สิ่งที่วัด | นิยามและวิธีเก็บหลักฐานที่เสนอ |
| --- | --- |
| Cold-start และ first result | เริ่ม process/app instance หรือ Web context ใหม่ในเงื่อนไขที่กำหนด วัดจากก่อน load/init ผ่านการตอบครั้งแรก แยก load runtime, เตรียม rules/Unicode data และ adapter หากสังเกตได้ Browser แยก fetch/parse จาก instantiate และทดสอบทั้ง cached assets กับการโหลดครั้งแรก |
| Warm latency และ CPU | ทำ warm-up ตาม pilot บนชุดข้อมูลเดียวกันแล้ววัดต่อข้อความด้วย monotonic clock รายงาน p50/p95 และจำนวนตัวอย่างแยกตาม matched, fallback, Unicode-heavy และ stress workloads วัดทั้ง Core โดยตรงและ end-to-end ผ่าน Adapter หากเครื่องมือรองรับให้วัด CPU time แยกจาก wall time ตรึงวิธีคำนวณ percentile และนโยบาย outlier ก่อนเก็บข้อมูล |
| Peak memory | วัด baseline ก่อนเรียก Engine, peak ระหว่าง init และ peak ของ workload ระบุ metric ต่อ platform เช่น Android PSS จาก `dumpsys meminfo`, process footprint/working set ของ host หรือ JS heap และ Wasm linear memory ใน Browser ใช้ metric เดียวกันในการเทียบภายใน platform และบันทึกวิธี sampling [Android dumpsys][android-dumpsys] |
| Library size และ packaged size | บันทึก bytes ของ artifact ที่ใช้จริงใน release เช่น `.so`, `.dll`, `.a` หรือ `.wasm` พร้อม compiler flags และ debug/strip settings แยกขนาด library และ transitive runtime/Unicode data จากขนาดแพ็กเกจรวมและขนาดติดตั้ง เช่น AAR กับ APK สำหรับอุปกรณ์นั้น XCFramework กับแอปที่ลิงก์จริง หรือ Wasm กับ JS/assets ทั้งแบบ compressed และ uncompressed |
| Offline และความเป็นส่วนตัว | ปิดเครือข่ายหลังติดตั้งหรือเตรียม static assets ตรวจการเรียกและการออกจากแอปด้วยข้อมูลสมมติ ตรวจว่ากฎมีครบในเครื่องและ telemetry/logging ไม่รับข้อความดิบ ตรวจเส้นทาง Feedback ว่าสร้างข้อมูลเฉพาะเมื่อผู้ใช้ยืนยัน |

**อุปกรณ์และสภาพแวดล้อมที่เสนอ** ใช้ macOS arm64 สำหรับ Reference และ initial harness จากนั้นใช้ Android arm64 และ iPhone arm64 จริงสำหรับผลมือถือ พร้อม emulator/simulator เพื่อเช็ก packaging และ error handling แยกกัน เก็บผล Windows, macOS และ Linux บนสถาปัตยกรรมที่จะส่งมอบ Web ตรวจ browser รุ่นเป้าหมายอย่างน้อยให้ครอบคลุม Chromium และ Safari บนอุปกรณ์จริง รวมทั้ง backend ที่เลือกและเงื่อนไข offline หากยังไม่มีเครื่องหรือสิทธิ์เข้าถึง ให้รายงานแพลตฟอร์มนั้นว่า `NOT_TESTED`

ทุกชุดวัดควรบันทึก OS build, CPU/สถาปัตยกรรม, RAM, SDK/compiler และ library versions, Unicode tables, release flags, power/thermal state, concurrency, sample order, จำนวนรอบ และ Dataset/fixture SHA-256 วัดทางเลือกบนเครื่องและ workload เดียวกันก่อนตีความ p95, RAM และขนาด package [Reproducibility Requirements](v0.1-development-evaluation-plan.md)

## 10. ข้อเสนอแนะเบื้องต้น

1. ใช้ CPython Reference และ Regression เป็นฐานร่วมก่อนเลือกภาษา เริ่มพิสูจน์การส่งข้อมูลข้าม Adapter ด้วยข้อความที่ผู้ใช้เลือกและกรณี Unicode จาก §6 เพื่อแยกปัญหา host encoding จากปัญหารูปแบบกฎ
2. หากเวลาทีมจำกัด ใช้ Python Embedded เป็นจุดเทียบต้นทุนการฝังบน Android/iOS แล้วคัดหนึ่งทางเลือกมาพิสูจน์ในรอบแรก Rust และ C++ ควรอยู่ใน shortlist เมื่อการแชร์ native artifact ตาม target และ C ABI เป็นเป้าหมาย ให้ใช้งานที่ทีมรักษาได้และหลักฐานเรื่อง Unicode tables/ABI เป็นตัวแบ่ง หาก Android-first และทีมมี Kotlin/JVM เป็นฐาน ให้พิจารณา KMP ควบคู่และทดสอบ iOS/Web backend ตั้งแต่ต้น
3. เลือกเมื่อผ่าน Mandatory Gate และมีหลักฐานบนแพลตฟอร์มที่ต้องส่งมอบ เปรียบเทียบ cold/warm p95, peak memory, packaged size, การอัปเดต dependencies, ความเสี่ยงด้าน privacy/FFI และต้นทุนที่ทีมรับได้ กรณี parity ขาดหรือทีมยัง build/test target เป้าหมายซ้ำไม่ได้ ให้แก้หรือพักทางเลือกนั้นก่อนตัดสินใจ ขอ Owner อนุมัติขอบเขต PoC และอุปกรณ์ก่อนเริ่ม implementation

## 11. ข้อจำกัดและแหล่งอ้างอิง

### ขอบเขตหลักฐานและผลตรวจ

- การตรวจจาก source ในเครื่องด้วย `python3 -B -` บน CPython 3.14.8 / macOS 27.2.1 arm64 ได้ UCD 16.0.0 และได้ 24/24 กรณีจาก Regression (Normalization 7, Result/Path 9, Validation Error 8) รวมถึงการตรวจ capture ของคำอ้างแยกต่างหาก คำสั่ง Exit `0` ผลนี้เป็นการตรวจเฉพาะ Python Reference และไม่ได้วัด latency, CPU, RAM หรือขนาด Native artifact
- Owner ยืนยัน Full Suite ใน Checkout จริง 191/191 ใน 1.051 วินาทีหลังย้าย bytecode cache ออกนอก Repository รอบเอกสารบันทึกผลนี้เป็นหลักฐานจาก Owner แยกจากผลตรวจ source ในรอบนี้ SHA-256 ของ Development Set ตรงค่า `dde615e2e63116f0f410027833f4f76dcc7928e44814f6e33fc5864078cbcaed` และมี 32 ตัวอย่าง [Development History](../DESIGN.md)
- เอกสาร public API บอกเส้นทางที่มีให้ใช้และข้อจำกัดของ SDK ความเข้ากันได้ของ artifact, ผลบนเครื่องเป้าหมาย และความพร้อมด้านอุปกรณ์/ทักษะของทีมยังต้องพิสูจน์ใน PoC การศึกษาใช้ไฟล์โครงการและข้อมูลสมมติที่อนุมัติแล้ว
- W3C หน้า Wasm Core รวมมีขนาดเกินที่เครื่องมืออ่านได้ จึงใช้หน้า Introduction ของสเปกจาก WebAssembly และ W3C JavaScript Interface สำหรับประเด็นที่เกี่ยวข้อง หน้า OpenJDK.org สำหรับข้อมูล license ตอบ 403 จึงอ้าง LICENSE จาก source JDK 25 GA สำหรับเงื่อนไขต้นทาง ส่วนหน้า Apple Platform Security ตอบ 429 จึงอ้างคำอธิบาย iOS sandbox จากรายงานของ Apple และคู่มือ Extension โดยตรง [Wasm Core][wasm-core] · [Wasm JavaScript Interface][wasm-js] · [OpenJDK 25 LICENSE][jdk-license] · [Apple — Complying with the Digital Markets Act][ios-sandbox]

### Primary Sources

เอกสารภายนอกด้านล่างเข้าถึงเมื่อ **30 พฤศจิกายน 2569 (2026-11-30)** รุ่นในตารางเป็นรุ่นของเอกสารหรือ artifact ที่ใช้อ้างอิง การเลือกเวอร์ชันที่จะ build อยู่ในขอบเขต PoC

| รุ่นหรือขอบเขต | เอกสารทางการ |
| --- | --- |
| CPython 3.14 · เอกสารแสดง 3.14.10 · Reference ในเครื่อง 3.14.8 | [Using Python on Android][py-android] · [Using Python on iOS][py-ios] · [Embedding Python in Another Application][py-embed] · [Configure Python][py-configure] · [Unicode Database][py-ucd] · [Built-in Types][py-str] · [Regular expression operations][py-re] · [History and License][py-license] |
| Unicode 16.0.0 · UAX #15, #29, #44 และ UCD properties | [Unicode Normalization Forms][uax15] · [Unicode Text Segmentation][uax29] · [Unicode Character Database][uax44] · [PropList.txt 16.0.0][ucd-props] |
| Rust stable docs · regex 1.13.1 · unicode-normalization 0.1.25 | [Platform Support][rust-targets] · [Primitive str][rust-str] · [Rustonomicon — FFI][rust-ffi] · [regex API][rust-regex] · [regex package and licensing][rust-regex-package] · [unicode-normalization 0.1.25 release source][rust-normalize] · [Rust licensing][rust-license] |
| C++23 WG21 draft N4950 · ICU4C และ ICU 76 | [C++ Working Draft][cpp-draft] · [C++ Core Guidelines][cpp-guidelines] · [ICU Normalization][icu-nfc] · [ICU Regular Expressions][icu-regex] · [ICU 76 release][icu-76] · [ICU Legal Issues][icu-license] |
| Java SE 25 / JDK 25 / OpenJDK 25 GA | [String][java-string] · [Normalizer][java-normalizer] · [Pattern][java-pattern] · [Matcher][java-matcher] · [Packaging Overview][java-package] · [OpenJDK LICENSE][jdk-license] |
| Kotlin เอกสาร API 2.4 · FAQ ระบุ 2.4.21 · KMP platform status ตามวันที่เข้าถึง | [Kotlin FAQ][kotlin-faq] · [Regex][kotlin-regex] · [Stability of supported platforms][kmp-status] · [Expected and actual declarations][kmp-expect] · [Kotlin/Native supported targets and hosts][kotlin-native-targets] · [Kotlin/Native overview][kotlin-native] · [Swift/Objective-C interop][kotlin-objc] · [Kotlin/Native memory management][kotlin-memory] · [Kotlin/Wasm][kotlin-wasm] |
| Android NDK/Studio และ Android API/Google Play guides ตามวันที่เข้าถึง | [Create an Android library][android-aar] · [Android Runtime][android-runtime] · [Android ABIs][android-abis] · [JNI tips][android-jni] · [C++ library support][android-cpp] · [Support 16 KB page sizes][android-pages] · [Android Pattern][android-regex] · [Receive data from other apps][android-share] · [NotificationListenerService][android-notify] · [Permissions used only in default handlers][android-default] · [dumpsys][android-dumpsys] |
| Xcode และ Apple SDK ตามวันที่เข้าถึง · รายงาน sandbox ของ Apple มีนาคม 2024 | [Using Imported C Functions in Swift][apple-c] · [Creating a multiplatform binary framework bundle][apple-xcf] · [Complying with the Digital Markets Act — iOS sandbox][ios-sandbox] · [Share Extension][ios-share] · [SMS and MMS Message Filtering][ios-filter] · [App Review Guidelines][apple-review] · [Building a universal macOS binary][mac-universal] · [Notarizing macOS software][mac-notarize] |
| Windows MSVC 17 docs · Linux GNU C Library manual | [Create C/C++ DLLs in Visual Studio][win-dll] · [Visual C++ Redistributable][win-redist] · [The GNU C Library — Dynamic Linker][linux-loader] |
| WebAssembly Core 3.0 · W3C JavaScript Interface · WHATWG Living Standard · toolchain docs ตามวันที่เข้าถึง | [Wasm Core Introduction][wasm-core] · [WebAssembly JavaScript Interface][wasm-js] · [HTML Standard — Origins][web-origin] · [Rust wasm32-unknown-unknown][rust-wasm] · [wasm-bindgen Guide][wasm-bindgen] · [Emscripten Interacting with code][emscripten] · [Pyodide 314.0.8][pyodide] |

### Secondary Sources

หลักฐานในรายงานมาจาก source โครงการและ Primary Sources ข้างต้นเพียงสองส่วน

[py-android]: https://docs.python.org/3.14/using/android.html
[py-ios]: https://docs.python.org/3.14/using/ios.html
[py-embed]: https://docs.python.org/3.14/extending/embedding.html
[py-configure]: https://docs.python.org/3.14/using/configure.html#cross-compiling-options
[py-ucd]: https://docs.python.org/3.14/library/unicodedata.html
[py-str]: https://docs.python.org/3.14/library/stdtypes.html
[py-re]: https://docs.python.org/3.14/library/re.html
[py-license]: https://docs.python.org/3.14/license.html
[uax15]: https://www.unicode.org/reports/tr15/tr15-56.html
[uax29]: https://www.unicode.org/reports/tr29/tr29-45.html
[uax44]: https://www.unicode.org/reports/tr44/tr44-34.html
[ucd-props]: https://www.unicode.org/Public/16.0.0/ucd/PropList.txt
[rust-targets]: https://doc.rust-lang.org/stable/rustc/platform-support.html
[rust-str]: https://doc.rust-lang.org/std/primitive.str.html
[rust-ffi]: https://doc.rust-lang.org/nomicon/ffi.html
[rust-regex]: https://docs.rs/regex/1.13.1/regex/
[rust-regex-package]: https://docs.rs/crate/regex/1.13.1
[rust-normalize]: https://static.crates.io/crates/unicode-normalization/unicode-normalization-0.1.25.crate
[rust-license]: https://rust-lang.org/policies/licenses/
[cpp-draft]: https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2023/n4950.pdf
[cpp-guidelines]: https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines
[icu-nfc]: https://unicode-org.github.io/icu/userguide/transforms/normalization/
[icu-regex]: https://unicode-org.github.io/icu/userguide/strings/regexp.html
[icu-76]: https://unicode-org.github.io/icu/download/76.html
[icu-license]: https://unicode-org.github.io/icu-docs/legal/
[java-string]: https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/String.html
[java-normalizer]: https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/text/Normalizer.html
[java-pattern]: https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/regex/Pattern.html
[java-matcher]: https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/regex/Matcher.html
[java-package]: https://docs.oracle.com/en/java/javase/25/jpackage/packaging-overview.html
[jdk-license]: https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/LICENSE
[kotlin-faq]: https://kotlinlang.org/docs/faq.html
[kotlin-regex]: https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.text/-regex/
[kmp-status]: https://kotlinlang.org/docs/multiplatform/supported-platforms.html
[kmp-expect]: https://kotlinlang.org/docs/multiplatform/multiplatform-expect-actual.html
[kotlin-native-targets]: https://kotlinlang.org/docs/native-target-support.html
[kotlin-native]: https://kotlinlang.org/docs/native-overview.html
[kotlin-objc]: https://kotlinlang.org/docs/native-objc-interop.html
[kotlin-memory]: https://kotlinlang.org/docs/native-memory-manager.html
[kotlin-wasm]: https://kotlinlang.org/docs/wasm-overview.html
[android-aar]: https://developer.android.com/studio/projects/android-library
[android-runtime]: https://source.android.com/docs/core/runtime
[android-abis]: https://developer.android.com/ndk/guides/abis
[android-jni]: https://developer.android.com/ndk/guides/jni-tips
[android-cpp]: https://developer.android.com/ndk/guides/cpp-support
[android-pages]: https://developer.android.com/guide/practices/page-sizes
[android-regex]: https://developer.android.com/reference/java/util/regex/Pattern
[android-share]: https://developer.android.com/develop/ui/compose/sharing/receive
[android-notify]: https://developer.android.com/reference/android/service/notification/NotificationListenerService
[android-default]: https://developer.android.com/guide/topics/permissions/default-handlers
[android-dumpsys]: https://developer.android.com/tools/dumpsys
[apple-c]: https://developer.apple.com/documentation/swift/using-imported-c-functions-in-swift.md
[apple-xcf]: https://developer.apple.com/documentation/xcode/creating-a-multi-platform-binary-framework-bundle
[ios-sandbox]: https://developer.apple.com/security/complying-with-the-dma.pdf
[ios-share]: https://developer.apple.com/library/archive/documentation/General/Conceptual/ExtensibilityPG/Share.html
[ios-filter]: https://developer.apple.com/documentation/identitylookup/sms-and-mms-message-filtering
[apple-review]: https://developer.apple.com/app-store/review/guidelines/
[mac-universal]: https://developer.apple.com/documentation/apple-silicon/building-a-universal-macos-binary.md
[mac-notarize]: https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution.md
[win-dll]: https://learn.microsoft.com/en-us/cpp/build/dlls-in-visual-cpp
[win-redist]: https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist
[linux-loader]: https://sourceware.org/glibc/manual/latest/html_node/Dynamic-Linker.html
[wasm-core]: https://webassembly.github.io/spec/core/intro/introduction.html
[wasm-js]: https://www.w3.org/TR/wasm-js-api/
[web-origin]: https://html.spec.whatwg.org/multipage/browsers.html#origin
[rust-wasm]: https://doc.rust-lang.org/rustc/platform-support/wasm32-unknown-unknown.html
[wasm-bindgen]: https://wasm-bindgen.github.io/wasm-bindgen/
[emscripten]: https://emscripten.org/docs/porting/connecting_cpp_and_javascript/Interacting-with-code.html
[pyodide]: https://pyodide.org/en/stable/
