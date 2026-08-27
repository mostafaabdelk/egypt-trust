# Egypt Trust — النشر على Railway

## قبل الرفع
هذه النسخة Cloud Ready. لا تحتوي على كلمة مرور PostgreSQL المحلية.
التطبيق يقرأ `DATABASE_URL` من متغيرات Railway.

## 1) ارفع المشروع إلى GitHub
فك الضغط، ثم أنشئ Repository جديدًا وارفع محتويات المشروع إليه.

## 2) أنشئ مشروع Railway
- New Project
- Deploy from GitHub Repo
- اختر الـ Repository
- Railway سيستخدم Dockerfile الموجود في جذر المشروع.

## 3) أضف PostgreSQL
من نفس مشروع Railway:
- Add Service
- Database
- PostgreSQL

## 4) اربط قاعدة البيانات بالتطبيق
في خدمة التطبيق، أضف Variable باسم `DATABASE_URL`.
اجعل قيمته مرجعًا إلى متغير قاعدة PostgreSQL `DATABASE_URL` الذي توفره Railway.
لا تضع `127.0.0.1` في السحابة.

## 5) النشر
Deploy. التطبيق سيعمل على المنفذ الذي تحدده Railway تلقائيًا من متغير `PORT`.
الـ Frontend والـ Backend يعملان من نفس الخدمة، لذلك `/api` سيعمل بدون تعديل يدوي للرابط.

## 6) نقل بياناتك الحالية
بعد إنشاء قاعدة PostgreSQL السحابية، صدّر قاعدة `egypt_trust` المحلية ثم استوردها إلى قاعدة Railway.
يمكنك استخدام pg_dump/pg_restore من جهازك أو Railway CLI/واجهة قاعدة البيانات.
لا تنقل ملف SQLite مباشرة إذا كنت تستخدم PostgreSQL؛ استخدم سكربت MIGRATE_SQLITE_TO_POSTGRES.py أو dump مناسب.

## النسخ الاحتياطي
النسخة السحابية تحتوي PostgreSQL client tools داخل Docker، لذلك `pg_dump` و`pg_restore` متاحان.
لاحظ أن ملفات النسخ داخل حاوية Cloud قد لا تكون دائمة بعد إعادة النشر؛ للنسخ طويلة المدى استخدم Volume أو تخزين خارجي.
