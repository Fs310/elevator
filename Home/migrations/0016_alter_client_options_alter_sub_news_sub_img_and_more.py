from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('Home', '0015_cleanup_legacy_acharin_data'),
    ]

    operations = [
        migrations.DeleteModel(
            name='ServiceItem',
        ),
        migrations.DeleteModel(
            name='Services',
        ),
    ]
