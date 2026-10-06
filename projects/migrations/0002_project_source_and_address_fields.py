# Generated for project data structure updates
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('projects', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='project',
            name='full_address',
            field=models.TextField(blank=True, verbose_name='آدرس کامل'),
        ),
        migrations.AddField(
            model_name='project',
            name='public_location',
            field=models.CharField(blank=True, max_length=250, verbose_name='موقعیت قابل نمایش'),
        ),
        migrations.AddField(
            model_name='project',
            name='source_row_number',
            field=models.PositiveIntegerField(blank=True, null=True, unique=True, verbose_name='ردیف منبع'),
        ),
        migrations.AddField(
            model_name='project',
            name='source_request_date',
            field=models.CharField(blank=True, max_length=10, verbose_name='تاریخ درخواست منبع'),
        ),
        migrations.AddField(
            model_name='project',
            name='construction_year',
            field=models.PositiveSmallIntegerField(blank=True, null=True, verbose_name='سال ساخت'),
        ),
    ]
