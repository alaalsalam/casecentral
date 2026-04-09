# Task ID
TASK-002

# Title
Matter Foundation Refactor Baseline

# Objective
تحويل Matter الحالي إلى الكيان القانوني المركزي المعتمد للمشروع مع الحفاظ على التوافق الحالي قدر الإمكان.

# Context Files
- project_docs/00_product_vision.md
- project_docs/01_project_rules_for_codex.md
- project_docs/02_architecture_principles.md
- project_docs/03_domain_model.md
- project_docs/08_arabic_ux_content_rules.md
- modules_specs/matters/overview.md
- modules_specs/matters/fields.md

# Scope
- تحديث schema الخاص بـ Matter بشكل محافظ
- اعتماد labels وdescriptions عربية للحقول الأساسية
- إبقاء الربط الحالي مع Customer وCase وTask وSales Invoice وPayment Entry
- تحسين form behavior الخاص بـ Matter فقط

# Out of Scope
- لا إنشاء Legal Track
- لا refactor لـ Case
- لا Hearing
- لا Portal
- لا Dashboards جديدة
- لا Reminder Engine

# Implementation Notes
- تم الإبقاء على الحقول القديمة المهمة للتوافق مثل customer وservice وfile_type وstatus.
- تم إدخال حقول أساسية جديدة أقرب للنموذج المستهدف: matter_title وresponsible_lawyer وpriority وconfidentiality_level وsummary وlast_action وnext_hearing_date وtotal_fees وtotal_collected.
- تم الإبقاء على قيم status الحالية بالإنجليزية لتفادي كسر السلوك الحالي، مع تعريب label والوصف.

# Migration Notes
- الحقول الجديدة ستظهر بعد `bench --site lawyer.yemenfrappe.com migrate`.
- السجلات الحالية لن تُحذف أو تُعاد هيكلتها حذفًا مدمرًا.
- عند فتح أو حفظ Matter قديم سيقوم السيرفر تلقائيًا بمحاولة تعبئة:
  - `matter_title` من نوع الملف/الخدمة/العميل
  - `summary` من الوصف إن كانت فارغة
  - `responsible_lawyer` من المالك الحالي إن كانت فارغة
  - `priority` و`confidentiality_level` من القيم الافتراضية
- تم تغيير naming series الافتراضية الجديدة إلى `MAT-.YYYY.-.####` مع الإبقاء على `MID-.YY.-.###` للتوافق مع السجلات السابقة.
- لا توجد إزالة لحقول حالية في هذه المهمة.

# Validation Notes
- نفّذ `bench --site lawyer.yemenfrappe.com migrate`
- افتح نموذج Matter جديد وتأكد من ظهور الحقول العربية الأساسية
- تأكد من بقاء روابط Case وTask وLegal Service Entry وSales Invoice وPayment Entry ضمن Matter
- أنشئ Matter جديدًا وتحقق من التوليد التلقائي لـ matter_title عند الحاجة
