from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("billing", "0001_initial"), ("stage4", "0004_paypal_order_fields")]
    operations = [
        migrations.AlterField(model_name="invoice", name="service_request", field=models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="invoice", to="service_requests.servicerequest")),
        migrations.AddField(model_name="invoice", name="payment", field=models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="invoice", to="stage4.payment")),
    ]
