from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ("detection", "results"),
    ]

    replaces = [("detection", "0002_alter_detectionresult_options")]

    operations = [
        migrations.AlterModelOptions(
            name='detectionresult',
            options={'ordering': ('-created_at', '-id')},
        ),
    ]
