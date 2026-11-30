
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("app1", "0010_alter_product_description"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="gender",
            field=models.CharField(
                choices=[
                    ("male", "Male"),
                    ("female", "Female"),
                    ("other", "Other"),
                    ("prefer_not_to_say", "Prefer not to say"),
                ],
                default="prefer_not_to_say",
                max_length=20,
            ),
        ),
    ]
