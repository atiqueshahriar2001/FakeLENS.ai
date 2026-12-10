from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("explainability", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="explanation",
            name="explanation_source",
            field=models.CharField(
                blank=True,
                choices=[("FLAN-T5", "FLAN-T5"), ("template", "Evidence template")],
                max_length=16,
            ),
        ),
    ]
