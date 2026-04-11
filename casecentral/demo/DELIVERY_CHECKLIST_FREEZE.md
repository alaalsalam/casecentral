# Delivery Checklist Freeze

## القرار الحالي
- الحالة المستهدفة: `ready for initial delivery`
- لا تُفتح features جديدة بعد هذه النقطة.

## ما هو جاهز
- Matter foundation
- Legal Track / Court Case split
- Hearing / Procedural Event foundation
- Legal Document registry
- Fee Agreement + Legal Service Entry
- Invoice linkage
- Permissions / confidentiality baseline
- Internal notifications baseline
- Role-based dashboards
- Portal Share model
- Client Portal Phase 1
- Portal notifications baseline

## ما هو مؤجل بوضوح
- Client messaging
- Payment gateway
- E-sign
- Portal redesign واسع
- Dashboards جديدة أو BI layer
- Integrations خارجية مثل WhatsApp / SMS / Email للعميل

## ما يجب على الفريق فعله قبل العرض
- التأكد من أن الموقع هو: `lawyer.yemenfrappe.com`
- تشغيل:
  - `bench --site lawyer.yemenfrappe.com clear-cache`
  - `bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.seed_demo_data`
  - `bench --site lawyer.yemenfrappe.com execute casecentral.demo_readiness.run_final_smoke_test`
- فتح المستخدمين والحسابات التجريبية الجاهزة
- عدم تعديل السجلات التجريبية الأساسية قبل العرض

## ما يجب على الفريق عدم لمسه الآن
- عدم حذف Portal Shares التجريبية
- عدم تغيير reminder rules الافتراضية
- عدم إعادة هيكلة الأدوار أو الصلاحيات
- عدم تعديل نماذج البوابة أو الـ dashboards خارج bugfix مباشر
- عدم تغيير بيانات الفاتورة التجريبية submitted

## طريقة تشغيل demo
1. ابدأ من Desk بحساب إداري أو حساب داخلي مناسب.
2. افتح الملف `MAT-2026-0001` وأظهر:
   - العميل
   - المحامي المسؤول
   - الجلسة القادمة
   - المستندات والاتفاقية والفاتورة المرتبطة
3. افتح:
   - `LTR-2026-0001`
   - `CASE-2026-00001`
   - `HEAR-2026-0001`
   - `PEVT-2026-0001`
4. افتح `LDOC-2026-0001` لإظهار registry
5. افتح `FAGR-2026-0001` و`esb8f1g4rk` لإظهار المسار المالي
6. افتح `ACC-SINV-2026-00001`
7. افتح dashboards بالأدوار المختلفة
8. اختم بالبوابة عبر المستخدم العميل

## الحسابات المستخدمة في العرض
- عميل البوابة:
  - `client.demo@lawyer.yemenfrappe.com`
- المحامي:
  - `lawyer.demo@lawyer.yemenfrappe.com`
- السكرتير القضائي:
  - `secretary.demo@lawyer.yemenfrappe.com`
- مسؤول الفوترة:
  - `billing.demo@lawyer.yemenfrappe.com`

## أهم المسارات التي يجب عرضها للعميل
- ملفاتي
- تفاصيل الملف المنشور
- مستنداتي
- فواتيري
- الإشعارات البوابية

## أهم المسارات التي يجب عرضها داخليًا
- Matter
- Legal Track
- Court Case
- Hearing
- Procedural Event
- Legal Document
- Fee Agreement
- Legal Service Entry
- Sales Invoice
- Role-based dashboards
- Case Notification Log
- Portal Share

## نتيجة Smoke Test المعتمدة
- المرجع التنفيذي:
  - `casecentral.demo_readiness.run_final_smoke_test`
- النتيجة المعتمدة قبل التجميد:
  - كل البنود Passed

## ملاحظة تشغيلية
- إذا احتاج الفريق إعادة تهيئة العرض، استخدم فقط seed وsmoke test الحاليين.
- لا تُنشأ بيانات جديدة يدويًا إلا إذا كان ذلك مطلوبًا للشرح داخل العرض نفسه.
