from clinical.services.fhir_client import FHIRClient
from clinical.services.migration import run_migration
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Process data migration from FHIR API"

    def handle(self, *args, **options):
       run_migration()
       