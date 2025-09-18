from django.db import migrations, models
import uuid

def convert_tokens(apps, schema_editor):
    PasswordResetRequest = apps.get_model('accounts', 'PasswordResetRequest')
    for req in PasswordResetRequest.objects.all():
        try:
            uuid.UUID(str(req.token))  # Check if already UUID
        except ValueError:
            req.token = uuid.uuid4()  # Replace invalid with new UUID
            req.save(update_fields=['token'])

class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0003_alter_passwordresetrequest_options'),
    ]

    operations = [
        migrations.RunPython(convert_tokens),
        migrations.AlterField(
            model_name='passwordresetrequest',
            name='token',
            field=models.UUIDField(default=uuid.uuid4, editable=False, unique=True),
        ),
    ]
