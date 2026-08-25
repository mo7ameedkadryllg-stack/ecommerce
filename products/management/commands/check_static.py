import io
import os
from pathlib import Path

from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.conf import settings


class Command(BaseCommand):
    help = 'Check static file availability and run findstatic for a given static path (e.g. images/ceo.jpg)'

    def add_arguments(self, parser):
        parser.add_argument('path', nargs='?', default='images/ceo.jpg', help='Relative static path to check')

    def handle(self, *args, **options):
        rel_path = options['path']
        self.stdout.write(f'Checking static path: {rel_path}')

        # Print key settings
        self.stdout.write(f'STATIC_URL = {getattr(settings, "STATIC_URL", None)}')
        self.stdout.write(f'STATIC_ROOT = {getattr(settings, "STATIC_ROOT", None)}')
        self.stdout.write('STATICFILES_DIRS:')
        for d in getattr(settings, 'STATICFILES_DIRS', []):
            self.stdout.write(f'  - {d}')

        # Use Django's findstatic
        self.stdout.write('\nRunning `manage.py findstatic`...')
        out = io.StringIO()
        try:
            call_command('findstatic', rel_path, stdout=out, stderr=out)
            output = out.getvalue().strip()
            if output:
                self.stdout.write('findstatic results:')
                self.stdout.write(output)
            else:
                self.stdout.write('findstatic: no matches found')
        except Exception as exc:
            self.stdout.write(f'findstatic error: {exc}')

        # Filesystem checks against STATICFILES_DIRS and STATIC_ROOT
        self.stdout.write('\nFilesystem checks:')
        checked = False
        for d in getattr(settings, 'STATICFILES_DIRS', []):
            try:
                p = Path(d) / rel_path
                exists = p.exists()
                self.stdout.write(f'  {p} -> exists={exists}')
                checked = True
            except Exception as e:
                self.stdout.write(f'  error checking {d}: {e}')

        # Also check BASE_DIR/static as a common layout
        try:
            base_static = Path(getattr(settings, 'BASE_DIR', Path.cwd())) / 'static' / rel_path
            self.stdout.write(f'  {base_static} -> exists={base_static.exists()}')
        except Exception:
            pass

        # Check STATIC_ROOT
        sr = getattr(settings, 'STATIC_ROOT', None)
        if sr:
            try:
                p = Path(sr) / rel_path
                self.stdout.write(f'  {p} -> exists={p.exists()}')
            except Exception:
                pass

        if not checked:
            self.stdout.write('Note: STATICFILES_DIRS is empty; Django may be using app static folders or STATIC_ROOT.')

        self.stdout.write('\nTips:')
        self.stdout.write(' - If using the dev server (DEBUG=True), restart `runserver` after changing static files.')
        self.stdout.write(" - Hard-refresh the browser (Ctrl+F5) or clear cache to bypass cached 404 images.")
        self.stdout.write(' - If in production, run `python manage.py collectstatic` and ensure your webserver serves STATIC_ROOT.')
