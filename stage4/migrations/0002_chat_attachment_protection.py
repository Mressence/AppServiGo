import stage4.models
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies=[("stage4","0001_initial")]
    operations=[
        migrations.AlterField(model_name="chatmessage",name="attachment",field=models.FileField(blank=True,null=True,upload_to=stage4.models.chat_upload_path,validators=[stage4.models.validate_chat_file])),
    ]
