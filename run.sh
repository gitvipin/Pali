#!/bin/sh
set -eu

case "$#:${1-}" in
    0:) repository_url= ;;
    1:testpypi) repository_url=https://test.pypi.org/legacy/ ;;
    1:pypi) repository_url=https://upload.pypi.org/legacy/ ;;
    *)
        printf 'Usage: %s [testpypi|pypi]\n' "$0" >&2
        exit 2
        ;;
esac

CDPATH= cd -- "$(dirname -- "$0")"

if [ -n "$repository_url" ]; then
    revision=$(git rev-parse --verify HEAD)
    tracked_status=$(git status --porcelain --untracked-files=no --ignore-submodules=none)
    if [ -n "$tracked_status" ]; then
        printf 'Publishing requires a clean tracked working tree.\n' >&2
        exit 1
    fi
fi

# Build away from the checkout so setuptools cannot overwrite local build files.
work_dir=$(mktemp -d "${TMPDIR:-/tmp}/pali-release.XXXXXXXX")
work_dir=$(CDPATH= cd -- "$work_dir" && pwd -P)
source_dir=$work_dir/source
output_dir=$work_dir/dist
trap 'rm -rf -- "$source_dir" "$work_dir/source.tar"' 0
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
mkdir -- "$source_dir" "$output_dir"

if [ -n "$repository_url" ]; then
    # Test and build the same committed snapshot, excluding untracked files.
    git archive --format=tar "$revision" > "$work_dir/source.tar"
    tar -xf "$work_dir/source.tar" -C "$source_dir"
    sh "$source_dir/tests.sh"
else
    cp -R -- pyproject.toml MANIFEST.in LICENSE README.md pali examples tests "$source_dir/"
fi

python -m build --outdir "$output_dir" "$source_dir"
set -- "$output_dir"/*.whl "$output_dir"/*.tar.gz
if [ "$#" -ne 2 ] || [ ! -f "$1" ] || [ ! -f "$2" ]; then
    printf 'Expected one wheel and one source distribution in %s.\n' "$output_dir" >&2
    exit 1
fi
python -m twine check --strict "$@"

# The second field of a wheel filename is its normalized package version.
wheel_name=${1##*/}
version=${wheel_name#*-}
version=${version%%-*}
printf 'Package version: %s\nArtifacts:\n' "$version"
printf '  %s\n' "$@"

if [ -z "$repository_url" ]; then
    exit 0
fi

printf 'Target repository: %s\n' "$repository_url"
if [ "$repository_url" = https://upload.pypi.org/legacy/ ]; then
    if [ ! -t 0 ]; then
        printf 'Production upload requires an interactive terminal.\n' >&2
        exit 1
    fi
    printf 'Type yes to upload to production PyPI: '
    if ! IFS= read -r confirmation || [ "$confirmation" != yes ]; then
        printf 'Production upload cancelled.\n' >&2
        exit 1
    fi
fi

python -m twine upload --repository-url "$repository_url" "$@"
