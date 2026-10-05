from django.db import migrations, models
from django.utils.text import slugify
import django.db.models.deletion


CATEGORY_TREE = {
    "راه‌اندازی آسانسور": {
        "سنسور اضافه بار (اورلود)": [
            "اورلود سیم‌بکسلی",
            "اورلود زیرکابینی",
            "اورلود مغناطیسی",
            "اورلود هیدرولیکی",
        ],
        "سنسور (فتوسل)": [
            "فتوسل پرده‌ای",
            "فتوسل نقطه‌ای",
        ],
        "ضربه‌گیر (بافر)": [
            "بافر پلی‌یورتان",
            "بافر هیدرولیک",
        ],
        "تراول کابل آسانسور": [
            "تراول کابل ۱۲ رشته",
            "تراول کابل ۲۰ رشته",
            "تراول کابل ۲۴ رشته",
            "تراول کابل شیلددار",
        ],
        "قفل درب آسانسور": [
            "قفل درب لولایی",
            "قفل درب اتوماتیک",
        ],
        "آرام‌بند (دیکتاتور) آسانسور": [],
        "سنسور آهنربایی آسانسور": [
            "سنسور آهنربایی فلزی",
            "سنسور آهنربایی پلاستیکی",
        ],
        "جعبه ریویزیون آسانسور": [
            "جعبه ریویزیون معمولی",
        ],
        "تابلو سه‌فاز": [],
        "لیمیت سوئیچ NF": [
            "لیمیت پروانه‌ای",
            "لیمیت غلطکی",
        ],
        "سیستم محدودسازی آسانسور": [
            "محدودکننده کارتی",
            "محدودکننده کدینگ",
            "محدودکننده اثرانگشت",
        ],
        "پنل شستی آسانسور": [
            "پنل شستی طبقه",
            "پنل شستی کابین",
            "نمایشگر آسانسور",
        ],
        "روغندان و روغن‌گیر آسانسور": [],
        "یو‌پی‌اس (UPS) آسانسور": [],
        "باتری آسانسور": [],
        "مگنت (کمان) درب آسانسور": [],
        "مبدل سیم‌کارت به تلفن اضطراری": [],
        "روغن آسانسور": [],
    },
    "مکانیکال آسانسور": {
        "گاورنر آسانسور": [
            "گاورنر معمولی",
            "گاورنر دوطرفه",
        ],
        "پاراشوت آسانسور": [
            "پاراشوت معمولی",
            "پاراشوت دوطرفه",
        ],
        "فلکه هرزگرد آسانسور": [
            "فلکه هرزگرد ۴ شیار ۴۰ سانت",
            "فلکه هرزگرد ۴ شیار ۴۴ سانت",
            "فلکه هرزگرد ۵ شیار ۴۴ سانت",
        ],
        "سیم‌بکسل آسانسور": [
            "سیم‌بکسل ۶",
            "سیم‌بکسل ۸",
            "سیم‌بکسل ۱۰",
            "سیم‌بکسل ۱۱",
            "سیم‌بکسل ۱۲",
            "سیم‌بکسل ۱۳",
            "روغن سیم‌بکسل آسانسور",
        ],
        "قلاب سربکسل آسانسور": [
            "قلاب سربکسل ۱۰",
        ],
        "کفشک آسانسور": [
            "کفشک لغزشی",
            "کفشک رولر غلطکی",
        ],
        "زنجیر جبران آسانسور": [
            "زنجیر جبران روکش‌دار",
            "زنجیر جبران کنفی",
            "هدایت‌کننده زنجیر جبران",
        ],
        "وزنه آسانسور": [
            "وزنه بتنی",
            "وزنه فلزی",
            "وزنه چدنی",
            "وزنه سربی",
        ],
        "دستگاه تست کشش سیم‌بکسل": [],
    },
    "موتور آسانسور": {
        "موتور گیربکس": [
            "موتورگیربکس تک‌سرعته (3VF)",
            "موتورگیربکس دوسرعته (AC2)",
        ],
        "موتور گیرلس": [],
        "موتور روملس": [],
        "قطعات موتور گیربکس و گیرلس": [],
    },
    "ریل آسانسور": {
        "ریل آسانسور T5 و T9": [],
        "ریل آسانسور T16": [],
        "متعلقات ریل": [],
    },
    "درب آسانسور": {
        "درب‌های طبقات آسانسور": [
            "درب طبقه لولایی",
            "درب طبقه اتوماتیک",
        ],
        "درب‌های کابین آسانسور": [
            "درب اتوماتیک کابین",
            "درب نیمه‌اتومات کابین",
            "درب اتوبوسی کابین",
        ],
        "روکش استیل درب آسانسور": [],
        "قطعات درب": [
            "قطعات درب سلکوم",
            "قطعات درب فرماتور",
            "قطعات درب مریح",
        ],
        "تعمیر برد درب آسانسور": [],
    },
    "کابین آسانسور": {
        "کابین MDF استیل": [],
        "کابین تمام استیل": [],
    },
    "تابلو آسانسور": {
        "تابلو آسانسور تک‌سرعته": [],
        "تابلو آسانسور دو‌سرعته": [],
        "درایو اینورتر آسانسور": [],
    },
}


def seed_categories(apps, schema_editor):
    ProductCategory = apps.get_model("products", "ProductCategory")

    def unique_slug(name, current_id=None):
        base = slugify(name, allow_unicode=True) or "category"
        candidate = base
        suffix = 2
        while ProductCategory.objects.filter(slug=candidate).exclude(pk=current_id).exists():
            candidate = f"{base}-{suffix}"
            suffix += 1
        return candidate

    def get_or_create_category(name, parent=None):
        category = ProductCategory.objects.filter(name=name).first()

        if category is None:
            category = ProductCategory.objects.create(
                name=name,
                slug=unique_slug(name),
                is_active=True,
                parent_id=parent.id if parent else None,
            )
        else:
            updates = []
            if not category.slug:
                category.slug = unique_slug(name, category.id)
                updates.append("slug")
            if category.parent_id != (parent.id if parent else None):
                category.parent_id = parent.id if parent else None
                updates.append("parent")
            if updates:
                category.save(update_fields=updates)

        return category

    for parent_name, children in CATEGORY_TREE.items():
        parent = get_or_create_category(parent_name)

        for child_name, grand_children in children.items():
            child = get_or_create_category(child_name, parent)

            for grand_child_name in grand_children:
                get_or_create_category(grand_child_name, child)


def unseed_categories(apps, schema_editor):
    # Category data is intentionally preserved on reverse migrations because
    # administrators may have attached real products to these categories.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("products", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="productcategory",
            name="parent",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="children",
                to="products.productcategory",
                verbose_name="دسته‌بندی والد",
            ),
        ),
        migrations.RunPython(seed_categories, unseed_categories),
    ]
