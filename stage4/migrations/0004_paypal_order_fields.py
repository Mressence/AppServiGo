from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("stage4", "0003_payment_checkout_and_preferences")]
    operations = [
        migrations.AddField(model_name="payment", name="paypal_order_id", field=models.CharField(blank=True, db_index=True, default="", max_length=80)),
        migrations.AddField(model_name="payment", name="paypal_capture_id", field=models.CharField(blank=True, default="", max_length=100)),
    ]
