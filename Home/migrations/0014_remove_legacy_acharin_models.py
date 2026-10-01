from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('Home', '0013_alter_sub_news_sub_titer'),
    ]

    operations = [
        migrations.DeleteModel(
            name='PartUsage',
        ),
        migrations.DeleteModel(
            name='FactorService',
        ),
        migrations.DeleteModel(
            name='Review',
        ),
        migrations.DeleteModel(
            name='ServiceRequest',
        ),
        migrations.DeleteModel(
            name='Factor',
        ),
        migrations.DeleteModel(
            name='Part',
        ),
    ]
