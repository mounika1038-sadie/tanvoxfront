# Generated migration to add facilities field to ApartmentDetails and CommercialDetails

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0002_alter_hosteldetails_hostel_type'),
    ]

    # The facilities field was added to models while the initial migration still
    # contained it. This stub migration no longer needs to change the schema, but
    # it remains in the history so that existing databases continue to recognize
    # it as applied. Leaving it empty avoids duplicate-column errors when a new
    # test database is created from scratch.
    operations = [
        migrations.RunPython(lambda apps, schema_editor: None, reverse_code=lambda apps, schema_editor: None),
    ]
