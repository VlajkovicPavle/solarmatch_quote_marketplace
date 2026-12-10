from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("marketplace", "0003_project_revision")]

    operations = [
        migrations.AddField(
            model_name="quote",
            name="revision",
            field=models.BigIntegerField(db_default=1, default=1, editable=False),
        ),
        migrations.AddConstraint(
            model_name="quote",
            constraint=models.CheckConstraint(
                condition=models.Q(revision__gte=1),
                name="quotes_revision_positive",
            ),
        ),
    ]
