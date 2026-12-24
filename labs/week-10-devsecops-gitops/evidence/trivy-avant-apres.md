# Trivy, 24 décembre 2026

Commande : `trivy image -f json <image>`

## Avant : python:3.12-slim (Debian 13.8) : 53 lignes HIGH, 16 CVE distinctes

| CVE | Paquets | Correctif Debian |
|---|---|---|
| CVE-2025-69720 | libncursesw6, libtinfo6, ncurses-base, ncurses-bin | aucun |
| CVE-2026-119373 | libsqlite3-0 | aucun |
| CVE-2026-119374 | libsqlite3-0 | aucun |
| CVE-2026-119379 | libsqlite3-0 | aucun |
| CVE-2026-119586 | libsqlite3-0 | aucun |
| CVE-2026-146838 | libc-bin, libc6 | aucun |
| CVE-2026-154739 | libsqlite3-0 | aucun |
| CVE-2026-154740 | libsqlite3-0 | aucun |
| CVE-2026-16742 | libsystemd0, libudev1 | aucun |
| CVE-2026-54369 | libacl1 | aucun |
| CVE-2026-76642 | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | aucun |
| CVE-2026-78408 | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | aucun |
| CVE-2026-78409 | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | aucun |
| CVE-2026-78410 | bsdutils, libblkid1, liblastlog2-2, libmount1, libsmartcols1, libuuid1, login, mount, util-linux | aucun |
| CVE-2026-91094 | dpkg | aucun |
| CVE-2026-9538 | perl-base | aucun |

## Après : python:3.12-alpine, apk upgrade, pip retiré

Aucune vulnérabilité connue, toutes sévérités confondues.
