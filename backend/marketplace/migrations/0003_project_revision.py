from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("marketplace", "0002_quote")]

    operations = [
        migrations.AddField(
            model_name="project",
            name="revision",
            field=models.BigIntegerField(db_default=1, default=1, editable=False),
        ),
        migrations.AddConstraint(
            model_name="project",
            constraint=models.CheckConstraint(
                condition=models.Q(revision__gte=1),
                name="projects_revision_positive",
            ),
        ),
    ]
