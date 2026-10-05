from django.db import migrations


def remove_legacy_acharin_articles(apps, schema_editor):
    SubNews = apps.get_model("Home", "Sub_news")

    legacy_titles = [
        "یخچال شما نیاز به تعمیر دارد؟",
        "چرا لباسشویی آب تخلیه نمی‌کند؟",
        "علت نچرخیدن دیگ ماشین لباسشویی",
        "چرا یخچال برفک می‌زند؟",
        "علت صدای زیاد ماشین لباسشویی",
        "چرا ماشین ظرفشویی آب را تخلیه نمی‌کند؟",
        "علت گرم نکردن مایکروفر",
        "چرا جاروبرقی مکش ندارد؟",
        "علت روشن نشدن سشوار",
        "تعمیر لوازم خانگی در خانه؛ چه نکنیم؟",
    ]

    SubNews.objects.filter(sub_titer__in=legacy_titles).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("Home", "0014_remove_legacy_acharin_models"),
    ]

    operations = [
        migrations.RunPython(
            remove_legacy_acharin_articles,
            reverse_code=migrations.RunPython.noop,
        ),
    ]