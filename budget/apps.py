from django.apps import AppConfig
from datetime import datetime
import os
import sys


def serving(argv):
    """True for a process that answers requests: the dev server or gunicorn, not migrate, tests or other commands."""
    return 'runserver' in argv or os.path.basename(argv[0] if argv else '').startswith('gunicorn')


class BudgetConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'budget'

    def ready(self):
        import budget.signals
        if not serving(sys.argv):
            return

        # delay imports until here
        from apscheduler.schedulers.background import BackgroundScheduler
        from django_apscheduler.jobstores import DjangoJobStore

        # avoid double-starting on auto-reload
        if hasattr(self, 'apscheduler'):
            return

        scheduler = BackgroundScheduler()
        scheduler.add_jobstore(DjangoJobStore(), "default")

        # schedule via textual reference
        scheduler.add_job(
            func='budget.tasks:purge_unactivated_users',
            trigger='cron',
            hour=3,
            minute=0,
            id='purge_unactivated_users',
            replace_existing=True,
            # A free host sleeps when idle and can be asleep at 3:00, so every start also runs the purge once.
            next_run_time=datetime.now().astimezone(),
        )

        scheduler.start()
        self.apscheduler = scheduler