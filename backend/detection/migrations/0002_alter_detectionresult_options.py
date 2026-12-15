<<<<<<< HEAD
from django.db import migrations

=======


from django.db import migrations


>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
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
