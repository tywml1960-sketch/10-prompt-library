# Prompt Library · مكتبة برومبتات محلية

البرومبتات بتتكتب مرة، وتتنسى، وتتكتب تاني بشكل أسوأ. الأداة دي بتخزنها بأسماء ووسوم ومتغيرات، وبتدوّر فيها، وبتطلّعها Markdown.

## التشغيل
```bash
python3 -m prompt_lib.cli save "مراجعة كود" "راجع الكود ده وقولي الأخطاء: {{code}}" --tag كود
python3 -m prompt_lib.cli show "مراجعة كود" --set code="print(1)"
python3 -m prompt_lib.cli list --tag كود
python3 -m prompt_lib.cli export > prompts.md
```

## من الكود
```python
from prompt_lib import PromptStore, render

with PromptStore("prompts.db") as store:
    store.save("تلخيص", "لخص النص ده في ٣ سطور: {{text}}", tags=["كتابة"])
    print(render(store.get("تلخيص").body, {"text": "..."}))
```

## المتغيرات
`{{name}}` جوه النص. لو متغير ناقص، `render` بترمي خطأ بدل ما تبعت برومبت فيه فراغ — البرومبت الناقص بيرجّع رد ناقص وبيضيّع وقت.

## الاختبارات
```bash
python3 -m unittest discover -s tests -v
```
١٢ اختبار: المتغيرات، الحفظ والتحديث، البحث بالوسم والنص، التصدير، وسطر الأوامر.

## الترخيص
MIT
