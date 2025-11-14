#!/bin/bash

set -o errexit
set -o nounset

celery -A app.core.celery worker -l info -Q "$1" -c "$2"