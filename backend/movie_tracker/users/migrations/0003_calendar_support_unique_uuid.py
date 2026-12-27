import uuid

from django.db import migrations, models


def gen_uuid(apps, schema_editor):
    User = apps.get_model("users", "User")
    for user in User.objects.all():
        user.calendar_uuid = uuid.uuid4()
        user.save(update_fields=["calendar_uuid"])


class Migration(migrations.Migration):
    dependencies = [
        ("users", "0002_calendar_support"),
    ]

    operations = [
        migrations.RunPython(gen_uuid, reverse_code=migrations.RunPython.noop),
        migrations.AlterField(
            model_name="user",
            name="calendar_uuid",
            field=models.UUIDField(default=uuid.uuid4, editable=False, unique=True),
        ),
    ]
