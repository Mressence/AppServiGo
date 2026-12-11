from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("technicians","0005_availability")]
    operations = [
        migrations.AddField(model_name="technicianprofile", name="latitude", field=models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Latitud")),
        migrations.AddField(model_name="technicianprofile", name="longitude", field=models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Longitud")),
    ]
