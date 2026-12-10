from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("accounts","0003_alter_user_address_alter_user_phone_and_more")]
    operations = [migrations.AlterField(model_name="user", name="role", field=models.CharField(max_length=20, choices=[("USUARIO","Usuario"),("TECNICO","Técnico"),("ADMINISTRADOR","Administrador"),("DESARROLLADOR","Desarrollador")], default="USUARIO"))]
