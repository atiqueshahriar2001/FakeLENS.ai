import django.db.models.deletion
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    replaces = [("explainability", "0001_initial")]
    dependencies = [
        ("detection", "results"),
    ]

    operations = [
        migrations.CreateModel(
            name='Explanation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('lime_data', models.JSONField(blank=True, default=list)),
                ('shap_data', models.JSONField(blank=True, default=list)),
                ('generated_explanation', models.TextField(blank=True)),
                ('explanation_source', models.CharField(blank=True, choices=[('FLAN-T5', 'FLAN-T5'), ('llm', 'External LLM'), ('template', 'Evidence template')], max_length=16)),
                ('notes', models.JSONField(blank=True, default=dict)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('detection_result', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='explanation', to='detection.detectionresult')),
            ],
            options={
                'ordering': ('-created_at',),
            },
        ),
    ]
