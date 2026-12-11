from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('stage4', '0004_paypal_order_fields')]
    operations = [
        migrations.AddField(model_name='userpreferences', name='preferred_payment_method', field=models.CharField(choices=[('PAYPAL', 'PayPal'), ('CARD', 'Tarjeta'), ('YAPPY', 'Yappy'), ('CASH', 'Efectivo')], default='PAYPAL', max_length=10)),
        migrations.AddField(model_name='supportticket', name='closed_at', field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name='supportmessage', name='attachment', field=models.FileField(blank=True, null=True, upload_to='support_evidence/%Y/%m/')),
    ]
