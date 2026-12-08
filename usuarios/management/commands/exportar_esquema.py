import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Exporta la estructura de la base de datos (sin datos) a docs/smartbooking.sql.'

    def handle(self, *args, **options):
        destino = Path(settings.BASE_DIR) / 'docs' / 'smartbooking.sql'
        partes = [
            '-- Estructura de la base de datos de SmartBooking (sin datos).',
            '-- Generado con: python manage.py exportar_esquema',
            'SET FOREIGN_KEY_CHECKS = 0;',
        ]

        with connection.cursor() as cursor:
            cursor.execute('SHOW TABLES')
            tablas = [fila[0] for fila in cursor.fetchall()]

            for tabla in tablas:
                cursor.execute(f'SHOW CREATE TABLE `{tabla}`')
                definicion = cursor.fetchone()[1]
                definicion = re.sub(r' AUTO_INCREMENT=\d+', '', definicion)
                partes.append(f'DROP TABLE IF EXISTS `{tabla}`;\n{definicion};')

        partes.append('SET FOREIGN_KEY_CHECKS = 1;')
        destino.write_text('\n\n'.join(partes) + '\n', encoding='utf-8')

        self.stdout.write(self.style.SUCCESS(
            f'Esquema exportado: {len(tablas)} tablas en {destino}'
        ))