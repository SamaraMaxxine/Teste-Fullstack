from django.core.management.base import BaseCommand
from django.conf import settings
from django.db import connection
from signatures.models import Company


class Command(BaseCommand):
    help = 'Cria ou atualiza a empresa padrão com o token ZapSign configurado'

    def handle(self, *args, **options):
        # Verificar se as tabelas existem
        if not self._check_tables_exist():
            self.stdout.write(
                self.style.ERROR(
                    'Tabelas do app signatures não existem. Execute as migrações primeiro:'
                )
            )
            self.stdout.write(
                self.style.WARNING(
                    'python manage.py makemigrations signatures'
                )
            )
            self.stdout.write(
                self.style.WARNING(
                    'python manage.py migrate'
                )
            )
            return
        
        token = settings.ZAPSIGN_API_TOKEN
        
        if not token:
            self.stdout.write(
                self.style.WARNING(
                    'Token ZapSign não configurado na variável de ambiente ZAPSIGN_API_TOKEN'
                )
            )
            return
        
        try:
            # Buscar ou criar empresa padrão
            company, created = Company.objects.get_or_create(
                name="Empresa Padrão",
                defaults={'apiToken': token}
            )
            
            if not created:
                # Atualizar token se a empresa já existe
                company.apiToken = token
                company.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Token ZapSign atualizado para empresa "{company.name}" (ID: {company.id})'
                    )
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Empresa "{company.name}" criada com sucesso (ID: {company.id})'
                    )
                )
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'\nToken configurado: {token[:20]}...'
                )
            )
            self.stdout.write(
                self.style.SUCCESS(
                    f'URL Base ZapSign: {settings.ZAPSIGN_BASE_URL}'
                )
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(
                    f'Erro ao criar/atualizar empresa: {e}'
                )
            )

    def _check_tables_exist(self):
        """Verifica se as tabelas do app signatures existem"""
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema='public' 
                    AND table_name LIKE 'signatures_%'
                """)
                tables = cursor.fetchall()
                return len(tables) > 0
        except Exception:
            return False


