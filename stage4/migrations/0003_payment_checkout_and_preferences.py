from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('stage4', '0002_chat_attachment_protection')]
    operations = [
        migrations.AddField(model_name='userpreferences', name='compact_mode', field=models.BooleanField(default=False)),
        migrations.AddField(model_name='userpreferences', name='reduce_motion', field=models.BooleanField(default=False)),
        migrations.AddField(model_name='userpreferences', name='service_reminders', field=models.BooleanField(default=True)),
        migrations.AddField(model_name='userpreferences', name='hide_phone_from_public', field=models.BooleanField(default=True)),
        migrations.AddField(model_name='userpreferences', name='preferred_contact', field=models.CharField(choices=[('CHAT','Chat de ServiGo'),('EMAIL','Correo'),('PHONE','Teléfono')],default='CHAT',max_length=12)),
        migrations.AddField(model_name='payment', name='plan_choice', field=models.CharField(blank=True,choices=[('BASIC','Gratis'),('PREMIUM6','Premium $6'),('PREMIUM11','Premium $11')],default='',max_length=12)),
    ]
