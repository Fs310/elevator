from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('products', '0003_productcategory_home_featured'),
    ]

    operations = [
        migrations.AddField(
            model_name='productcategory',
            name='image',
            field=models.ImageField(
                blank=True,
                null=True,
                upload_to='product_categories',
                verbose_name='تصویر دسته‌بندی',
            ),
        ),
    ]
