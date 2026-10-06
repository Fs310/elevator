from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('Home', '0017_seed_sana_specialist_articles'),
    ]

    operations = [
        migrations.AlterField(
            model_name='client',
            name='tel',
            field=models.CharField(blank=True, max_length=11, null=True, unique=True, verbose_name='شماره تماس'),
        ),
    ]
