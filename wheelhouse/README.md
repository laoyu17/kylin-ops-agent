# Wheelhouse Layout

This directory is reserved for prebuilt release wheels and is intentionally kept out of normal source control contents.

Expected layout:

- `wheelhouse/loongarch64-py311/`
- optional future targets such as `wheelhouse/x86_64-py313/`

The actual wheel files are not committed. Build them on the target architecture with `ops/build-wheelhouse-loongarch.sh`, then ship the resulting directory as part of the release payload.

