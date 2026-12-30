from django.core.management.base import BaseCommand, CommandError

from budget.tasks import purge_unactivated_users


class Command(BaseCommand):
    help = ("Delete accounts that never confirmed their email within 48 hours. The dev server runs this daily by itself; "
            "a server started any other way (gunicorn, a host's cron) calls this command.")

    def handle(self, *args, **options):
        result = purge_unactivated_users()
        if result.startswith("Error"):
            raise CommandError(result)
        self.stdout.write(result)
