# دليل اختبار الديمو النهائي

## 1) مقدمة قصيرة

### ما هو هذا الدليل
هذا الدليل هو مرجع اختبار عملي نهائي لتجربة نظام المحاماة الحالي المبني فوق `CaseCentral / ERPNext / Frappe` على الموقع:

- `https://lawyer.yemenfrappe.com`

### ما الهدف منه
- تنفيذ اختبار يدوي منظم للنظام من البداية إلى النهاية
- مراجعة المسارات الحرجة الحالية قبل العرض أو التسليم الأولي
- التأكد من أن بيانات الديمو والبوابة والإشعارات واللوحات تعمل بالشكل المتوقع

### كيف أستخدمه أثناء الاختبار
- نفّذ الخطوات بالترتيب
- لا تبدأ من منتصف الدليل إلا إذا كنت متأكدًا أن الـ demo data موجودة
- أمام كل خطوة:
  - نفّذ الإجراء
  - قارن النتيجة الفعلية بالنتيجة المتوقعة
  - سجّل ملاحظتك في الـ checklist النهائية

---

## 2) معلومات الدخول والبيئة

### روابط النظام
- النظام الداخلي Desk:
  - `https://lawyer.yemenfrappe.com/app`
- صفحة تسجيل الدخول:
  - `https://lawyer.yemenfrappe.com/login`
- البوابة العميلية:
  - `https://lawyer.yemenfrappe.com/portal/my_files`
- صفحات البوابة المهمة:
  - `https://lawyer.yemenfrappe.com/portal/my_files`
  - `https://lawyer.yemenfrappe.com/portal/documents`
  - `https://lawyer.yemenfrappe.com/portal/invoices`

### المستخدمون التجريبيون الحاليون
- عميل البوابة:
  - البريد: `client.demo@lawyer.yemenfrappe.com`
  - الدور: `Website User`
- المحامي:
  - البريد: `lawyer.demo@lawyer.yemenfrappe.com`
  - الأدوار: `المحامي`, `Projects User`
- السكرتير القضائي:
  - البريد: `secretary.demo@lawyer.yemenfrappe.com`
  - الأدوار: `السكرتير القضائي`, `Projects User`
- مسؤول الفوترة:
  - البريد: `billing.demo@lawyer.yemenfrappe.com`
  - الأدوار: `مسؤول الفوترة`, `Accounts User`

### ملاحظات مهمة حول تسجيل الدخول
- كلمات المرور **غير مؤكدة من الكود** ولا يمكنني استخراجها من المستودع بشكل موثوق.
- إذا لم تكن كلمات المرور معروفة للفريق:
  - استخدم `Forgot Password`
  - أو غيّر كلمة المرور من الإدارة قبل العرض
  - أو استخدم حساب `Administrator` لإعادة ضبطها

### ملاحظات بيئة مهمة
- الفرع الحالي: `version-1`
- الموقع المستهدف: `lawyer.yemenfrappe.com`
- قبل أي اختبار، يفضّل تشغيل:

```bash
bench --site lawyer.yemenfrappe.com clear-cache
bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.seed_demo_data
bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.run_final_smoke_test
```

---

## 3) السيناريو التجريبي المعتمد

### العميل
- الاسم: `شركة الأفق التجارية`

### جهة الاتصال المرتبطة
- الاسم: `سارة النعيمي`
- البريد: `client.demo@lawyer.yemenfrappe.com`

### الملف القانوني المنشور للعميل
- الرقم: `MAT-2026-0001`
- الاسم: `ملف نزاع توريد بين شركة الأفق التجارية ومؤسسة السهم السريع`

### ملف داخلي لا يجب أن يظهر في البوابة
- الرقم: `MAT-2026-0002`
- الاسم: `ملف مراجعة داخلية لعقود الامتثال التجاري`

### المسار القانوني
- الرقم: `LTR-2026-0001`
- الاسم: `مسار التقاضي الابتدائي`

### القضية القضائية
- الرقم: `CASE-2026-00001`

### الجلسة
- الرقم: `HEAR-2026-0001`
- العنوان: `جلسة نظر أولى`

### الإجراء القانوني
- الرقم: `PEVT-2026-0001`
- العنوان: `إيداع مذكرة الرد الأولى`

### المستند القانوني
- الرقم: `LDOC-2026-0001`
- العنوان: `مذكرة رد أولى`

### اتفاقية الأتعاب
- الرقم: `FAGR-2026-0001`
- العنوان: `اتفاقية أتعاب التقاضي التجاري`

### سجل الخدمة القانونية
- الرقم الحالي المزروع: `esb8f1g4rk`

### الفاتورة
- الرقم: `ACC-SINV-2026-00001`

### ما تم نشره للعميل
- الملف `MAT-2026-0001`
- الجلسة `HEAR-2026-0001`
- المستند `LDOC-2026-0001`
- اتفاقية الأتعاب `FAGR-2026-0001`
- الفاتورة `ACC-SINV-2026-00001`

---

## 4) خطوات اختبار النظام الداخلي

## أ) اختبار Matter

### المستخدم المناسب
- `Administrator`
- أو `lawyer.demo@lawyer.yemenfrappe.com`

### الصفحة أو المسار
- من Desk: `Matter`
- أو:
  - `https://lawyer.yemenfrappe.com/app/matter`

### الخطوات
1. افتح قائمة `Matter`
2. افتح السجل `MAT-2026-0001`
3. افتح السجل `MAT-2026-0002`

### ماذا أتحقق
- وجود ملفين تجريبيين
- أن `MAT-2026-0001` مرتبط بالعميل `شركة الأفق التجارية`
- أن `MAT-2026-0001` يحتوي:
  - محامي مسؤول
  - ملخص
  - وصف
  - جلسة قادمة
  - مستوى سرية `قابل للمشاركة مع العميل`
- أن `MAT-2026-0002` يحتوي مستوى سرية داخلي (`لفريق الملف فقط`)

### النتيجة المتوقعة
- الملف المنشور واضح ومترابط
- الملف الداخلي موجود لكنه غير مخصص للبوابة

---

## ب) اختبار Legal Track / Case

### المستخدم المناسب
- `Administrator`
- أو `lawyer.demo@lawyer.yemenfrappe.com`

### الصفحة أو المسار
- `Legal Track`
- `Case`

### الخطوات
1. افتح `LTR-2026-0001`
2. تأكد أنه مرتبط بـ `MAT-2026-0001`
3. افتح `CASE-2026-00001`

### ماذا أتحقق
- أن `Legal Track` ليس هو `Matter`
- أن `Case` ليست الحاوية العامة لكل شيء
- أن كلًا من `Legal Track` و`Case` مرتبطان بنفس الملف

### النتيجة المتوقعة
- الفصل المعماري واضح بين:
  - Matter
  - Legal Track
  - Court Case

---

## ج) اختبار Hearing / Procedural Event

### المستخدم المناسب
- `Administrator`
- أو `secretary.demo@lawyer.yemenfrappe.com`

### الصفحة أو المسار
- `Hearing`
- `Procedural Event`

### الخطوات
1. افتح `HEAR-2026-0001`
2. افتح `PEVT-2026-0001`

### ماذا أتحقق
- أن `Hearing` كيان مستقل
- أن `Hearing` مرتبطة بـ:
  - Matter
  - Legal Track
  - Case
- أن `Procedural Event` موجود ومستقل
- أن الجلسة والإجراء مرتبطان بنفس السياق القانوني

### النتيجة المتوقعة
- لا توجد جلسة كـ child table قديم فقط
- يوجد مسار قانوني واضح للجلسة والإجراء

---

## د) اختبار Legal Documents

### المستخدم المناسب
- `Administrator`
- أو `lawyer.demo@lawyer.yemenfrappe.com`

### الصفحة أو المسار
- `Legal Document`

### الخطوات
1. افتح `LDOC-2026-0001`

### ماذا أتحقق
- عنوان المستند
- فئة المستند
- حالة المستند
- مستوى السرية
- الربط بـ:
  - Matter
  - Legal Track
  - Case
  - Hearing
  - Procedural Event

### النتيجة المتوقعة
- المستند مصنف ومترابط وقابل للتتبع
- لا يعتمد على أسلوب قديم أو غير منضبط

---

## هـ) اختبار Fee Agreement / Legal Service Entry / Invoice

### المستخدم المناسب
- `Administrator`
- أو:
  - `lawyer.demo@lawyer.yemenfrappe.com`
  - `billing.demo@lawyer.yemenfrappe.com`

### الصفحة أو المسار
- `Fee Agreement`
- `Legal Service Entry`
- `Sales Invoice`

### الخطوات
1. افتح `FAGR-2026-0001`
2. افتح سجل الخدمة `esb8f1g4rk`
3. افتح الفاتورة `ACC-SINV-2026-00001`

### ماذا أتحقق
- أن اتفاقية الأتعاب مرتبطة بالملف والمسار
- أن سجل الخدمة مرتبط باتفاقية الأتعاب والملف
- أن الفاتورة مرتبطة بالملف
- أن الربط المالي يعمل دون كسر compatibility

### النتيجة المتوقعة
- المسار المالي الأساسي واضح وقابل للشرح في العرض

---

## و) اختبار Permissions / Confidentiality

### المستخدم المناسب
- `Administrator`
- `lawyer.demo@lawyer.yemenfrappe.com`
- `client.demo@lawyer.yemenfrappe.com`

### الخطوات
1. كمسؤول داخلي، افتح `MAT-2026-0001`
2. افتح `MAT-2026-0002`
3. سجّل دخول العميل إلى البوابة
4. تأكد أن العميل يرى المنشور فقط

### ماذا أتحقق
- العميل لا يملك وصولًا داخليًا إلى Desk
- العميل لا يرى `MAT-2026-0002`
- العميل يرى فقط العناصر المنشورة عبر `Portal Share`

### النتيجة المتوقعة
- confidentiality baseline مطبقة عمليًا
- publish model هي التي تحدد الظهور، لا مجرد الوصف

---

## ز) اختبار Notifications الداخلية

### المستخدم المناسب
- `Administrator`
- `lawyer.demo@lawyer.yemenfrappe.com`
- `billing.demo@lawyer.yemenfrappe.com`

### الصفحة أو المسار
- `Case Notification Log`

### الخطوات
1. افتح `Case Notification Log`
2. استعرض السجلات الأخيرة

### ماذا أتحقق
- وجود 3 سجلات عرض داخلية على الأقل
- ظهور تنبيهات مرتبطة بـ:
  - جلسة
  - مهمة متأخرة
  - فاتورة متأخرة

### النتيجة المتوقعة
- مشهد الإشعارات الداخلية واضح وقابل للعرض
- لا يوجد clutter كبير

---

## ح) اختبار Dashboards حسب الدور

### المستخدمون المناسبون
- `lawyer.demo@lawyer.yemenfrappe.com`
- `secretary.demo@lawyer.yemenfrappe.com`
- `billing.demo@lawyer.yemenfrappe.com`

### الصفحة أو المسار
- صفحة dashboard الداخلية المعتمدة في التطبيق

### الخطوات
1. سجّل الدخول بالمحامي
2. افتح dashboard
3. كرر مع السكرتير القضائي
4. كرر مع مسؤول الفوترة

### ماذا أتحقق
- أن لوحة المحامي تختلف عن لوحة السكرتير
- أن لوحة السكرتير تختلف عن لوحة الفوترة
- أن الكروت مرتبطة فعليًا ببيانات موجودة

### النتيجة المتوقعة
- أدوار dashboards صحيحة
- المحتوى مناسب لكل دور

---

## 5) خطوات اختبار البوابة العميلية

### كيف أدخل كمستخدم عميل
1. افتح:
   - `https://lawyer.yemenfrappe.com/login`
2. سجّل الدخول بحساب:
   - `client.demo@lawyer.yemenfrappe.com`
3. بعد الدخول يجب أن تكون نقطة البداية:
   - `/portal/my_files`

### أ) اختبار "ملفاتي"

#### الصفحة
- `https://lawyer.yemenfrappe.com/portal/my_files`

#### ماذا يجب أن أرى
- الملف المنشور `MAT-2026-0001`
- بطاقات الملخص
- إشعارات البوابة

#### ما الذي يجب ألا أراه
- `MAT-2026-0002`
- أي ملف لم يُنشر
- أي ملاحظات داخلية

#### ما الذي يثبت أن الصلاحيات صحيحة
- وجود ملف واحد منشور فقط
- عدم ظهور الملف الداخلي

### ب) اختبار "تفاصيل الملف"

#### الطريقة
- من صفحة `ملفاتي` افتح الملف المنشور

#### ماذا يجب أن أرى
- تفاصيل `MAT-2026-0001`
- الجلسة المنشورة
- المستند المنشور
- اتفاقية الأتعاب المنشورة
- الفاتورة المنشورة

#### ما الذي يجب ألا أراه
- أي حقول تشغيلية خام غير مناسبة للعميل
- أي ملاحظات داخلية

### ج) اختبار "مستنداتي"

#### الصفحة
- `https://lawyer.yemenfrappe.com/portal/documents`

#### ماذا يجب أن أرى
- `LDOC-2026-0001`
- اتفاقية الأتعاب المنشورة

#### ما الذي يجب ألا أراه
- مستندات غير منشورة
- مستندات داخلية

### د) اختبار "فواتيري"

#### الصفحة
- `https://lawyer.yemenfrappe.com/portal/invoices`

#### ماذا يجب أن أرى
- `ACC-SINV-2026-00001`

#### ما الذي يجب ألا أراه
- أي فواتير أخرى غير منشورة
- بيانات محاسبية داخلية غير مناسبة للعميل

### هـ) اختبار إشعارات البوابة

#### أين أتحقق
- من صفحة `ملفاتي`

#### ماذا يجب أن أرى
- 5 إشعارات بوابية تقريبًا مرتبطة بالنشر

#### ما الذي يثبت أن الصلاحيات صحيحة
- الإشعارات تخص فقط العناصر المنشورة للعميل نفسه

---

## 6) Checklist نهائية

انسخ هذه القائمة واستخدمها أثناء الاختبار:

| البند | ناجح | يحتاج ملاحظة | فشل |
|---|---|---|---|
| Matter المنشورة تظهر بشكل صحيح |  |  |  |
| الملف الداخلي لا يظهر في البوابة |  |  |  |
| Legal Track مرتبطة بالملف الصحيح |  |  |  |
| Court Case مرتبطة بالملف الصحيح |  |  |  |
| Hearing مرتبطة بالملف/المسار/القضية |  |  |  |
| Procedural Event موجودة وصحيحة |  |  |  |
| Legal Document registry تعمل |  |  |  |
| Fee Agreement مرتبطة بالملف |  |  |  |
| Legal Service Entry مرتبطة بالملف والاتفاقية |  |  |  |
| Sales Invoice مرتبطة بالملف |  |  |  |
| Permissions تمنع الوصول غير المناسب |  |  |  |
| Case Notification Log تعرض إشعارات العرض الداخلية |  |  |  |
| Dashboards تعمل حسب الدور |  |  |  |
| Portal Share model تعمل فعليًا |  |  |  |
| صفحة ملفاتي تعمل |  |  |  |
| صفحة تفاصيل الملف تعمل |  |  |  |
| صفحة مستنداتي تعمل |  |  |  |
| صفحة فواتيري تعمل |  |  |  |
| Portal notifications تظهر |  |  |  |

---

## 7) المشاكل المحتملة أثناء الاختبار

### إذا لم يظهر شيء في البوابة
- نفّذ:
```bash
bench --site lawyer.yemenfrappe.com clear-cache
bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.seed_demo_data
```
- تأكد أنك دخلت بحساب:
  - `client.demo@lawyer.yemenfrappe.com`
- تأكد أن `Portal Share` ما زالت موجودة ولم تُلغ

### إذا لم تظهر بيانات الديمو
- نفّذ:
```bash
bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.seed_demo_data
```

### إذا لم تعمل الإشعارات
- نفّذ:
```bash
bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.run_final_smoke_test
```
- ثم افتح:
  - `Case Notification Log`
  - `Portal Notification Log`

### إذا كانت الصلاحيات لا تسمح لي بالدخول
- تأكد من المستخدم الذي تختبر به
- إذا كانت كلمة المرور غير معروفة:
  - أعد ضبطها من الإدارة
  - أو استخدم `Forgot Password`

---

## 8) أوامر مساعدة

### تنظيف الكاش
```bash
bench --site lawyer.yemenfrappe.com clear-cache
```

### إعادة زرع بيانات الديمو
```bash
bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.seed_demo_data
```

### إعادة smoke test النهائية
```bash
bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.run_final_smoke_test
```

### الترتيب الموصى به قبل أي عرض
```bash
bench --site lawyer.yemenfrappe.com clear-cache
bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.seed_demo_data
bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.run_final_smoke_test
```

---

## 9) ملاحظات ختامية

- هذا الدليل مبني على البيانات المؤكدة الموجودة حاليًا في seed والـ smoke test
- كلمات المرور غير مؤكدة داخل المستودع، لذلك يجب أن يجهزها الفريق قبل العرض
- إذا أردت تنفيذ الاختبار بأمان، لا تعدل البيانات التجريبية الأساسية يدويًا قبل الانتهاء من الجولة
