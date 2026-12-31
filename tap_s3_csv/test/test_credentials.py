import json
import os
import tempfile
import unittest
from unittest import mock

import tap_s3_csv.config
import tap_s3_csv.format_handler
import tap_s3_csv.s3

CONFIG = {'start_date': '2017-05-01', 'bucket': 'csv-bucket', 'tables': []}
KEY = {'aws_access_key_id': 'id', 'aws_secret_access_key': 'secret'}
EMPTY_KEY = {'aws_access_key_id': '', 'aws_secret_access_key': ''}
DEFAULT_CREDENTIALS = {'aws_access_key_id': None, 'aws_secret_access_key': None}


def load(config):
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, 'config.json')
        with open(path, 'w') as handle:
            json.dump(config, handle)
        return tap_s3_csv.config.load(path)


class TestCredentials(unittest.TestCase):

    def check(self, extra, expected):
        config = load(dict(CONFIG, **extra))

        with mock.patch('boto3.client') as client:
            client.return_value.list_objects_v2.return_value = {'Contents': []}
            tap_s3_csv.s3.list_files_in_bucket(config, 'csv-bucket')
        client.assert_called_once_with('s3', **expected)

        with mock.patch('boto3.resource') as resource:
            tap_s3_csv.format_handler.get_file_handle(config, 'today.csv')
        resource.assert_called_once_with('s3', **expected)

    def test_given_key(self):
        self.check(KEY, KEY)

    def test_no_key_uses_default_credentials(self):
        self.check({}, DEFAULT_CREDENTIALS)

    def test_empty_key_uses_default_credentials(self):
        self.check(EMPTY_KEY, DEFAULT_CREDENTIALS)
