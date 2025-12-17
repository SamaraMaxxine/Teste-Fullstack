# Generated migration to add PostgreSQL schema fields

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('signatures', '0001_initial'),
    ]

    operations = [
        # Add new fields to Company
        migrations.AddField(
            model_name='company',
            name='apiToken',
            field=models.CharField(blank=True, max_length=255, null=True, verbose_name='API Token'),
        ),
        
        migrations.AddField(
            model_name='company',
            name='last_updated_at',
            field=models.DateTimeField(auto_now=True, verbose_name='Última atualização'),
        ),
        
        # Add new fields to Document
        migrations.AddField(
            model_name='document',
            name='openID',
            field=models.IntegerField(blank=True, null=True, verbose_name='Open ID'),
        ),
        
        migrations.AddField(
            model_name='document',
            name='externalID',
            field=models.CharField(blank=True, max_length=255, null=True, verbose_name='External ID'),
        ),
        
        migrations.AddField(
            model_name='document',
            name='last_updated_at',
            field=models.DateTimeField(auto_now=True, verbose_name='Última atualização'),
        ),
        
        # Add new fields to Signer
        migrations.AddField(
            model_name='signer',
            name='externalID',
            field=models.CharField(blank=True, max_length=255, null=True, verbose_name='External ID'),
        ),
        
        # Update verbose names
        migrations.AlterModelOptions(
            name='company',
            options={'verbose_name': 'Empresa', 'verbose_name_plural': 'Empresas'},
        ),
        
        migrations.AlterModelOptions(
            name='document',
            options={'verbose_name': 'Documento', 'verbose_name_plural': 'Documentos'},
        ),
        
        migrations.AlterModelOptions(
            name='signer',
            options={'verbose_name': 'Signatário', 'verbose_name_plural': 'Signatários'},
        ),
    ]


