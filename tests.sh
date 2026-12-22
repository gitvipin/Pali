#!/bin/sh

# Use the caller's Python environment, but discover tests from this checkout.
CDPATH= cd -- "$(dirname -- "$0")" || exit 1

coverage=false
if [ "$#" -eq 0 ]; then
    set -- python -B -m
elif [ "$#" -eq 1 ] && [ "$1" = --coverage ]; then
    coverage=true
    python -m coverage erase || exit $?
    set -- python -B -m coverage run --append --source=pali -m
else
    printf 'Usage: %s [--coverage]\n' "$0" >&2
    exit 2
fi

status=0
for group in core docs_examples misc; do
    printf '\nRunning %s tests\n' "$group"
    "$@" unittest discover -s "tests/$group" || status=$?
done

if "$coverage"; then
    python -m coverage report -m || status=$?
fi

exit "$status"
