# ابدأ من هنا

هذه الحزمة مخصصة ليتم وضعها داخل المشروع الحالي قبل إرسال أوامر التنفيذ إلى Codex.

## الهدف
تحويل تطوير نظام المحاماة من طلبات متفرقة إلى مشروع منضبط مبني على:
- رؤية منتج واضحة
- قرارات معمارية ثابتة
- مواصفات وحدات
- حزم عمل
- مهام تنفيذ دقيقة
- معايير قبول واختبار

## الترتيب المقترح للاستخدام
1. اقرأ `project_docs/00_product_vision.md`
2. اقرأ `project_docs/01_project_rules_for_codex.md`
3. اقرأ `project_docs/02_architecture_principles.md`
4. اقرأ `project_docs/03_domain_model.md`
5. راجع `project_docs/10_release_roadmap.md`
6. افتح الـ Work Package المطلوب من مجلد `work_packages/`
7. أنشئ مهمة تنفيذية من القالب:
   `task_specs/templates/codex_task_template.md`
8. ضع المهمة في `task_specs/active/`
9. نفذ مع Codex فقط ضمن النطاق المحدد
10. بعد التنفيذ:
   - انقل المهمة إلى `task_specs/done/`
   - حدث `qa/release_notes/`
   - راجع معايير القبول والـ smoke checklist

## قاعدة أساسية
لا تطلب من Codex "كمّل المشروع" بشكل عام.
اطلب منه تنفيذ حزمة أو مهمة واحدة واضحة فقط.
