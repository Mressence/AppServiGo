from django.db import migrations


def consolidate_electricity(apps, schema_editor):
    Category = apps.get_model("catalog", "Category")
    ServiceType = apps.get_model("catalog", "ServiceType")
    TechnicianProfile = apps.get_model("technicians", "TechnicianProfile")
    canonical = Category.objects.filter(name__iexact="Electricidad").order_by("pk").first()
    legacy = Category.objects.filter(name__iexact="Electricista").first()
    if canonical and legacy and canonical.pk != legacy.pk:
        ServiceType.objects.filter(category_id=legacy.pk).update(category_id=canonical.pk)
        TechnicianProfile.objects.filter(category_id=legacy.pk).update(category_id=canonical.pk)
        legacy.delete()
    elif legacy and not canonical:
        legacy.name = "Electricidad"
        legacy.save(update_fields=["name"])
    # El antiguo tipo de servicio "electricista" se conserva como servicio,
    # pero queda correctamente clasificado dentro de Electricidad.
    electric = Category.objects.filter(name__iexact="Electricidad").first()
    if electric:
        ServiceType.objects.filter(name__iexact="electricista").update(
            name="Instalación eléctrica", category_id=electric.pk
        )


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0001_initial"),
        ("technicians", "0006_technicianprofile_coordinates"),
    ]
    operations = [migrations.RunPython(consolidate_electricity, migrations.RunPython.noop)]
