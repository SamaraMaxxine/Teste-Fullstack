from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("signatures", "0003_remove_company_api_token_remove_company_updated_at_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="document",
            name="openID",
            field=models.CharField(max_length=255, blank=True, null=True, verbose_name="Open ID"),
        ),
    ]
