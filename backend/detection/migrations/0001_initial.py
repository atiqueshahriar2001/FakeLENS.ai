<<<<<<< HEAD
=======


>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

<<<<<<< HEAD
class Migration(migrations.Migration):
    initial = True
=======

class Migration(migrations.Migration):

    initial = True

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    dependencies = [
        ('chatbot', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='DetectionResult',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('original_text', models.TextField()),
                ('predicted_label', models.CharField(choices=[('Fake', 'Likely Fake'), ('Real', 'Likely Real')], max_length=8)),
                ('fake_probability', models.FloatField()),
                ('real_probability', models.FloatField()),
                ('confidence', models.FloatField(help_text='Winning class probability — model certainty, not accuracy.')),
                ('model_name', models.CharField(choices=[('mbert', 'mBERT'), ('xlmr_base', 'XLM-RoBERTa base'), ('distilbert', 'DistilBERT multilingual'), ('banglabert', 'BanglaBERT')], max_length=32)),
                ('detected_language', models.CharField(max_length=16)),
                ('processing_time', models.FloatField(help_text='Seconds spent in the forward pass.')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('message', models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='detection_result', to='chatbot.message')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='detection_results', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ('-created_at',),
                'indexes': [models.Index(fields=['user', '-created_at'], name='detection_d_user_id_4a911c_idx'), models.Index(fields=['user', 'predicted_label'], name='detection_d_user_id_794ee7_idx')],
            },
        ),
    ]
