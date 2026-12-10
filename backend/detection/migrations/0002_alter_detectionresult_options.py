

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('detection', '0001_initial'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='detectionresult',
            options={'ordering': ('-created_at', '-id')},
        ),
    ]
