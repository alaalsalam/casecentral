# مبادئ المعمارية

## القرار المعماري
النظام مبني على:
- ERPNext/Frappe كمنصة
- CaseCentral كنواة حالية
- Custom App / Refactor / Extensions كنطاق التطوير

## المبادئ
### 1. Matter-Centric
كل ما في النظام يجب أن يمكن ربطه منطقيًا بالملف القانوني:
- قضايا
- جلسات
- مهام
- مستندات
- فواتير
- دفعات
- إشعارات
- ملاحظات

### 2. Decoupled Legal Layers
يجب فصل:
- Matter
- Legal Track
- Court Case
- Procedural Event
عن بعضها لتقليل التعقيد ولتغطية الحالات غير القضائية أيضًا.

### 3. Arabic-First Design
- Labels عربية
- Descriptions عربية
- Help text عربي
- طباعة عربية احترافية
- دعم أسماء عربية طويلة
- دعم RTL في النماذج والقوائم والكروت

### 4. Role-Based UX
الشاشات والداشبوردات تختلف حسب الدور:
- محامٍ
- شريك
- سكرتير
- محاسب
- مدير مكتب
- عميل Portal

### 5. Notification-Driven Operations
الإشعارات ليست ثانوية.
يجب أن تُبنى كطبقة تشغيلية:
- Event
- Rule
- Channel
- Recipient
- Escalation

### 6. Extend the Core, Do Not Fight It
استفد من قدرات Frappe/ERPNext الأساسية:
- Users/Roles
- Workflow
- Files
- Print Formats
- Notifications
- Dashboards
- Web/Portal
- Accounting
ولا تعيد اختراعها دون ضرورة.

### 7. Backward Compatibility
أي refactor على CaseCentral الحالي يجب أن يراعي:
- الحفاظ على البيانات قدر الإمكان
- migration واضحة
- عدم كسر التشغيل الحالي دون مبرر

## الطبقات المستهدفة
1. Intake & Onboarding
2. Client & Relationship Layer
3. Matter Layer
4. Court Case & Procedure Layer
5. Work Management Layer
6. Documents & Knowledge Layer
7. Legal Finance Layer
8. Notifications & Dashboards
9. Client Portal
10. Governance & Analytics
