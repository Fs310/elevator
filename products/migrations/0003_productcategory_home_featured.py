from django.db import migrations, models


def mark_home_categories(apps, schema_editor):
    ProductCategory = apps.get_model('products', 'ProductCategory')

    home_names = [
        'مکانیکال آسانسور',
        'موتور آسانسور',
        'ریل آسانسور',
        'درب آسانسور',
        'کابین آسانسور',
        'تابلو آسانسور',
    ]

    ProductCategory.objects.filter(parent__isnull=True).update(is_featured=False)
    ProductCategory.objects.filter(name__in=home_names, parent__isnull=True).update(
        is_featured=True
    )


class Migration(migrations.Migration):

    dependencies = [
        ('products', '0002_productcategory_hierarchy'),
    ]

    operations = [
        migrations.AddField(
            model_name='productcategory',
            name='is_featured',
            field=models.BooleanField(default=False, verbose_name='نمایش در صفحه اصلی'),
        ),
        migrations.RunPython(mark_home_categories, migrations.RunPython.noop),
    ]
