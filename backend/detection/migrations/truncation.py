from django.db import migrations, models


def ensure_input_truncated_column(apps, schema_editor):
    DetectionResult = apps.get_model("detection", "DetectionResult")
    table = DetectionResult._meta.db_table
    with schema_editor.connection.cursor() as cursor:
        columns = {
            column.name
            for column in schema_editor.connection.introspection.get_table_description(
                cursor, table
            )
        }

    if "input_truncated" in columns:
        return

    field = models.BooleanField(default=False)
    field.set_attributes_from_name("input_truncated")
    field.model = DetectionResult
    schema_editor.add_field(DetectionResult, field)


class Migration(migrations.Migration):
    dependencies = [
        ("detection", "ordering"),
    ]

    replaces = [("detection", "0003_detectionresult_input_truncated")]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(
                    ensure_input_truncated_column,
                    migrations.RunPython.noop,
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name="detectionresult",
                    name="input_truncated",
                    field=models.BooleanField(default=False),
                ),
            ],
        ),
    ]
