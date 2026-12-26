![UserScope Banner](assets/userscope-banner.jpg)

# UserScope

**اكتشف. ابحث. حدّد.** — *Discover. Search. Identify.*

[English](README.md) | **العربية**

**UserScope** هي أداة استخبارات مفتوحة المصدر (OSINT) احترافية تعمل من خلال سطر الأوامر (CLI) بلغة Python 3 ومصممة لنظام **Kali Linux** (وتعمل أيضاً على Windows وmacOS). تقوم الأداة بالبحث عن اسم مستخدم واحد عبر أكثر من 39 منصة من منصات التواصل الاجتماعي، ومنصات المطورين، والألعاب، والمحتوى الرقمي، والأمن السيبراني بشكل متزامن وفي الوقت الفعلي.

---

## المميزات

- **فحص متزامن وسريع:** تعتمد على `asyncio` و`httpx` مع إمكانية التحكم في عدد العمليات المتزامنة والمهلة الزمنية.
- **تصنيف دقيق من 3 حالات:**
  - `FOUND` — تم التحقق من وجود الحساب.
  - `NOT FOUND` — تم التأكد من عدم وجود الحساب.
  - `UNKNOWN` — تعذّر التحقق (بسبب حظر، تحديد الطلبات Rate Limit، أو انتهاء المهلة) ولا يُعتبر أبداً دليلاً على عدم وجود الحساب.
- **واجهة Terminal احترافية:** مبنية بمكتبة `Rich` بألوان Kali Linux (أسود وأخضر نيون) مع شعار ASCII وشريط تقدم وجداول منظمة.
- **وضع تفاعلي ووضع مباشر:** استخدم القائمة الرئيسية الكاملة أو مرّر `-u <username>` للفحص الفوري.
- **تصدير التقارير:** تصدير النتائج بصيغ **JSON** و**TXT** و**HTML** داخل مجلد `results/`.
- **سجل وإعدادات محلية:** حفظ ملخصات الفحص في `data/history.json` والإعدادات في `data/settings.json`.
- **سهولة التطوير:** إضافة منصات جديدة بسهولة عبر إضافة `PlatformSpec` داخل مجلد `modules/`.

---

## المنصات المدعومة (39 منصة)

![UserScope Supported Categories](assets/userscope-categories.jpg)

- **التواصل الاجتماعي (11):** Instagram, Facebook, TikTok, X (Twitter), Snapchat, Reddit, Pinterest, Tumblr, Threads, Telegram, Discord
- **منصات المطورين (10):** GitHub, GitLab, Bitbucket, Stack Overflow, CodePen, Replit, Dev.to, HackerOne, Behance, Dribbble
- **منصات الألعاب (6):** Steam, Twitch, Roblox, Minecraft, Xbox, PlayStation
- **منصات المحتوى (9):** YouTube, Vimeo, Dailymotion, Medium, WordPress, Blogger, Spotify, SoundCloud, Flickr
- **منصات الأمن السيبراني (3):** TryHackMe, Hack The Box, Keybase

---

## المتطلبات

- **نظام التشغيل:** Kali Linux (أو Windows / macOS مع Python 3.9+)
- **Python:** الإصدار 3.9 أو أحدث
- **المكتبات:** `httpx`, `rich`, `requests`

---

## التثبيت (Kali Linux)

```bash
# تحديث الحزم والتأكد من وجود Python 3 و pip
sudo apt update && sudo apt install -y python3 python3-pip python3-venv

# الدخول إلى مجلد المشروع
cd UserScope

# إنشاء وتفعيل بيئة افتراضية (موصى به)
python3 -m venv venv
source venv/bin/activate

# تثبيت المكتبات المطلوبة
pip install -r requirements.txt
```

---

## طريقة الاستخدام

![UserScope Terminal Preview](assets/userscope-terminal.jpg)

### الوضع التفاعلي (القائمة الرئيسية)

```bash
python3 userscope.py
```

خيارات القائمة الرئيسية:
- `[1] Scan All Platforms` — فحص جميع المنصات المفعّلة
- `[2] Scan Selected Platforms` — فحص فئات أو منصات محددة
- `[3] View Supported Platforms` — عرض جميع المنصات المدعومة
- `[4] View Previous Results` — عرض سجل الفحوصات السابقة
- `[5] Export Report` — تصدير التقرير (JSON / TXT / HTML)
- `[6] Settings` — تعديل الإعدادات
- `[0] Exit` — الخروج من الأداة

### الوضع المباشر من سطر الأوامر

```bash
# فحص اسم مستخدم مباشرة
python3 userscope.py -u rayan_marshan

# فحص وتصدير التقرير تلقائياً بصيغة JSON أو TXT أو HTML
python3 userscope.py -u rayan_marshan -e json
python3 userscope.py -u rayan_marshan -e html
```

---

## هيكل المشروع

```text
UserScope/
├── userscope.py          # نقطة التشغيل الرئيسية وواجهة Terminal
├── scanner.py            # محرك الفحص المتزامن والتصنيف
├── platforms.py          # سجل المنصات ونموذج PlatformSpec
├── config.py             # إدارة الإعدادات
├── utils.py              # التحقق من اسم المستخدم والسجل المحلي
├── exporter.py           # تصدير التقارير (JSON, TXT, HTML)
├── requirements.txt      # المكتبات المطلوبة
├── README.md             # التوثيق بالإنجليزية
├── README.ar.md          # التوثيق بالعربية
├── LICENSE               # رخصة MIT
├── assets/               # صور المشروع والبانر
├── modules/              # ملفات المنصات حسب الفئة
├── results/              # التقارير المصدرة
└── data/                 # الإعدادات وسجل الفحص المحلي
```

---

## القيود والملاحظات

- بعض المنصات تفرض حماية ضد البوتات أو تتطلب تسجيل دخول؛ في هذه الحالات تصنّف الأداة النتيجة كـ `UNKNOWN` بدلاً من افتراض عدم وجود الحساب.
- قد يتم تطبيق حدود للطلبات (Rate Limits) إذا تم رفع عدد العمليات المتزامنة بشكل كبير.
- الأداة تستخدم المعلومات العامة فقط ولا تحاول تسجيل الدخول أو تجاوز أي أنظمة حماية.

---

## الرخصة

هذا المشروع مرخص بموجب رخصة **MIT License** — راجع ملف [LICENSE](LICENSE) لمزيد من التفاصيل.

---

## معلومات المطور

- **المطور:** Rayan Marshan
- **Instagram:** `@rayanmarshann`
- **TikTok:** `@rayan_marshan`
- **YouTube:** `@rayan_marshan`
