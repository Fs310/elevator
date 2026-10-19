import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import jdatetime
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from Home.models import Client
from projects.models import Project


NS = {'main': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


class Command(BaseCommand):
    help = 'Import project records from the Sana project Excel file without external Excel packages.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            default=str(Path(settings.BASE_DIR) / 'searchresult.xlsx'),
            help='Path to the Excel file.',
        )

    @staticmethod
    def public_location(address):
        """Return only a broad area label, never a full street address."""
        address = str(address or '').strip()
        parts = [p.strip() for p in re.split(r'\s*[,،\-–—]\s*', address) if p.strip()]
        # No reliable area boundary means we should not publish the address.
        if len(parts) < 2:
            return ''
        return parts[0]

    @staticmethod
    def jalali_to_gregorian(value):
        value = str(value or '').strip()
        if not re.fullmatch(r'\d{4}/\d{1,2}/\d{1,2}', value):
            return None
        y, m, d = map(int, value.split('/'))
        try:
            return jdatetime.date(y, m, d).togregorian()
        except ValueError:
            return None

    @staticmethod
    def _xlsx_rows(path):
        try:
            archive = zipfile.ZipFile(path)
        except (zipfile.BadZipFile, OSError) as exc:
            raise CommandError(f'Invalid Excel file: {exc}') from exc

        with archive:
            shared_strings = []
            if 'xl/sharedStrings.xml' in archive.namelist():
                root = ET.fromstring(archive.read('xl/sharedStrings.xml'))
                for item in root.findall('main:si', NS):
                    shared_strings.append(''.join(item.itertext()))

            sheet_path = 'xl/worksheets/sheet1.xml'
            if sheet_path not in archive.namelist():
                raise CommandError('Could not locate the first worksheet in the Excel file.')

            root = ET.fromstring(archive.read(sheet_path))
            for row in root.findall('.//main:sheetData/main:row', NS):
                values = {}
                for cell in row.findall('main:c', NS):
                    ref = cell.attrib.get('r', '')
                    match = re.match(r'([A-Z]+)', ref)
                    if not match:
                        continue
                    col = match.group(1)
                    value_node = cell.find('main:v', NS)
                    inline_node = cell.find('main:is', NS)
                    if inline_node is not None:
                        value = ''.join(inline_node.itertext())
                    elif value_node is None:
                        value = ''
                    else:
                        value = value_node.text or ''
                        if cell.attrib.get('t') == 's':
                            try:
                                value = shared_strings[int(value)]
                            except (ValueError, IndexError):
                                value = ''
                    values[col] = value
                yield values

    def handle(self, *args, **options):
        path = Path(options['file'])
        if not path.exists():
            raise CommandError(f'Excel file not found: {path}')

        rows = self._xlsx_rows(path)
        headers = next(rows, None)
        if not headers:
            raise CommandError('Excel sheet is empty.')

        header_map = {str(v).strip(): k for k, v in headers.items() if v is not None}
        required = ['مالک', 'تاریخ درخواست', 'آدرس', 'سال ساخت']
        missing = [h for h in required if h not in header_map]
        if missing:
            raise CommandError(f'Missing columns: {", ".join(missing)}')

        created = updated = clients_created = 0

        for row in rows:
            owner = str(row.get(header_map['مالک'], '') or '').strip()
            request_date = str(row.get(header_map['تاریخ درخواست'], '') or '').strip()
            full_address = str(row.get(header_map['آدرس'], '') or '').strip()
            source_row = row.get('A', '')
            try:
                source_row = int(float(source_row))
            except (TypeError, ValueError):
                continue

            if not owner:
                owner = 'کارفرمای نامشخص'

            client = Client.objects.filter(Cname=owner).first()
            if client is None:
                client = Client.objects.create(Cname=owner, tel=None)
                clients_created += 1

            # Prefer a manually curated public location from Excel when provided.
            public_location_column = header_map.get('موقعیت قابل نمایش')
            custom_public_location = (
                str(row.get(public_location_column, '') or '').strip()
                if public_location_column
                else ''
            )
            public_location = custom_public_location or self.public_location(full_address)
            raw_year = row.get(header_map['سال ساخت'], '')
            try:
                if raw_year in (None, '') or str(raw_year).strip() in {'0', '0.0'}:
                    construction_year = None
                else:
                    construction_year = int(float(raw_year))
                    if construction_year <= 0:
                        construction_year = None
            except (TypeError, ValueError):
                construction_year = None

            defaults = {
                'client': client,
                'title': f'پروژه {source_row} - {owner}',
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
