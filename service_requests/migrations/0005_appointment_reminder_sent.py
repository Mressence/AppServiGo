from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('service_requests', '0004_merge_20261117_1347')]
    operations = [migrations.AddField(model_name='appointment', name='reminder_sent', field=models.BooleanField(default=False))]
