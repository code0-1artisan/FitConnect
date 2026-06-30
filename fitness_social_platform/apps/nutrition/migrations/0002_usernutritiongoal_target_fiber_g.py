# Generated migration to add target_fiber_g field

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('nutrition', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='usernutritiongoal',
            name='target_fiber_g',
            field=models.DecimalField(decimal_places=2, default=25, max_digits=6),
        ),
    ]
