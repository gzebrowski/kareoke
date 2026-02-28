import logging
from django.core.management.base import BaseCommand
from stt.logic import transcribe_audio

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Converts mp3 file to text'

    def add_arguments(self, parser):
        parser.add_argument('-d', '--delay',
                            dest='delay',
                            type=int,
                            help='Delay in seconds before running the next cron job')
        parser.add_argument(
            '-i',
            '--input',
            type=str,
            help='Input file')

        parser.add_argument(
            '-o',
            '--output',
            type=str,
            help='Output file')

        parser.add_argument(
            '-m',
            '--model',
            type=str,
            help='Model name')

    def handle(self, *args, **options):
        model_name = options.get('model') or "large"
        assert model_name in ["tiny", "base", "small", "medium", "large"], "Invalid model name"
        input_file = options['input']
        output_file = options['output']
        result = transcribe_audio(input_file=input_file, model_name=model_name)
        with open(output_file, "w") as f:
            f.write(result["text"])
        # print(result["text"])
# python manage.py speachtotext -i file1.mp3 -o output.txt
