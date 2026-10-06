import re
from pathlib import Path

import jdatetime
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from openpyxl import load_workbook

from Home.models import Client
from projects.models import Project


class Command(BaseCommand):
    help = 'Import project records from the Sana project Excel file.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            default=str(Path(settings.BASE_DIR) / 'searchresult.xlsx'),
            help='Path to the Excel file.',
        )

    @staticmethod
    def public_location(address):
        address = str(address or '').strip()
        parts = [p.strip() for p in re.split(r'[-–—]', address) if p.strip()]
        if not parts:
            return ''
        city = parts[0]
        if len(parts) == 1:
            return city
        second = parts[1]
        if re.search(r'پلاک|شماره|کد نوسازی', second):
            return city
        return f'{city}، {second}'

    @staticmethod
    def jalali_to_gregorian(value):
        value = str(value or '').strip()
        if not re.fullmatch(r'\\d{4}/\\d{1,2}/\\d{1,2}', value):
            return None
        y, m, d = map(int, value.split('/'))
        try:
            return jdatetime.date(y, m, d).togregorian()
        except ValueError:
            return None

    def handle(self, *args, **options):
        path = Path(options['file'])
        if not path.exists():
            raise CommandError(f'Excel file not found: {path}')

        wb = load_workbook(path, read_only=True, data_only=True)
        if 'لیست درخواست ها' not in wb.sheetnames:
            raise CommandError('Sheet «لیست درخواست ها» was not found.')

        ws = wb['لیست درخواست ها']
        rows = ws.iter_rows(values_only=True)
        headers = next(rows, None)
        if not headers:
            raise CommandError('Excel sheet is empty.')

        header_map = {str(v).strip(): i for i, v in enumerate(headers) if v is not None}
        required = ['مالک', 'تاریخ درخواست', 'آدرس', 'سال ساخت']
        missing = [h for h in required if h not in header_map]
        if missing:
            raise CommandError(f'Missing columns: {", ".join(missing)}')

        created = updated = clients_created = 0

        for row in rows:
            owner = str(row[header_map['مالک']] or '').strip()
            request_date = str(row[header_map['تاریخ درخواست']] or '').strip()
            full_address = str(row[header_map['آدرس']] or '').strip()
            source_row = row[0]
            try:
                source_row = int(source_row)
            except (TypeError, ValueError):
                continue

            if not owner:
                owner = 'کارفرمای نامشخص'

            client = Client.objects.filter(Cname=owner).first()
            if client is None:
                client = Client.objects.create(Cname=owner, tel=None)
                clients_created += 1

            public_location = self.public_location(full_address)
            construction_year = row[header_map['سال ساخت']]
            try:
                construction_year = int(construction_year) if construction_year not in (None, '') else None
            except (TypeError, ValueError):
                construction_year = None

            title = f'پروژه {source_row} - {owner}'
            defaults = {
                'client': client,
                'title': title,
                'short_description': 'پروژه ثبت‌شده در سوابق شرکت',
                'location': public_location,
                'full_address': full_address,
                'public_location': public_location,
                'source_request_date': request_date,
                'construction_year': construction_year,
                'completion_date': self.jalali_to_gregorian(request_date),
                'is_own_project': True,
                'is_active': True,
            }

            project, was_created = Project.objects.update_or_create(
                source_row_number=source_row,
                defaults=defaults,
            )
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(self.style.SUCCESS(
            f'Import complete: {created} created, {updated} updated, {clients_created} clients created.'
        ))
