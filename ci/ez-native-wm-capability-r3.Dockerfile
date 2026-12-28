FROM mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
USER root
SHELL ["/bin/bash","-o","pipefail","-c"]
COPY plan-guard.py /opt/ez-wm-plan-guard.py
RUN set -eu; \
  step(){ local n="$1"; shift; printf 'EZ_WM_LAYER_STEP %s begin rc=0\n' "$n"; local rc=0; "$@" || rc=$?; if ((rc)); then printf 'EZ_WM_LAYER_STEP %s fail rc=%s\n' "$n" "$rc"; exit "$rc"; fi; printf 'EZ_WM_LAYER_STEP %s pass rc=0\n' "$n"; }; \
  step cache_directory mkdir -p /tmp/ez-apt/partial; \
  step source_key test -f /usr/share/keyrings/ubuntu-archive-keyring.gpg; \
  write_sources(){ printf '%s\n' \
   'deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://archive.ubuntu.com/ubuntu noble main universe' \
   'deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://archive.ubuntu.com/ubuntu noble-updates main universe' \
   'deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://security.ubuntu.com/ubuntu noble-security main universe' >/tmp/ez-sources.list; }; \
  step source_list write_sources; \
  before_packages(){ dpkg-query -W -f='${binary:Package}\t${Version}\t${db:Status-Abbrev}\n' | awk '$3 ~ /^ii/ {print $1 "\t" $2}' | sort >/tmp/ez-before-packages; }; \
  step before_packages before_packages; \
  step exact_before python3 -I -B /opt/ez-wm-plan-guard.py before; \
  before_browser(){ (find /ms-playwright -type f -print0 | sort -z | xargs -0 -r sha256sum && find /ms-playwright -type l -printf '%p\t%l\n' | sort && find /ms-playwright -type d -print | sort) | sha256sum >/tmp/ez-before-browser; }; \
  step before_browser before_browser; \
  apt=(apt-get -o Dir::Etc::sourcelist=/tmp/ez-sources.list -o Dir::Etc::sourceparts=- -o Dir::Cache::archives=/tmp/ez-apt -o Acquire::AllowInsecureRepositories=false -o APT::Get::AllowUnauthenticated=false); \
  pkgs=(openbox=3.6.1-12build5 xdotool=1:3.20160805.1-5build1 wmctrl=1.07-7ubuntu3 x11-utils=7.7+6build2 libpangocairo-1.0-0=1.52.1+ds-1build1 libpangoft2-1.0-0=1.52.1+ds-1build1 libpango-1.0-0=1.52.1+ds-1build1 libpangoxft-1.0-0=1.52.1+ds-1build1); \
  step signed_update "${apt[@]}" update; \
  simulate(){ "${apt[@]}" -s --no-install-recommends --no-upgrade install "${pkgs[@]}" >/tmp/ez-apt-plan; }; \
  step simulation simulate; \
  step plan_guard python3 -I -B /opt/ez-wm-plan-guard.py admit; \
  make_exact_args(){ python3 -I -B /opt/ez-wm-plan-guard.py args >/tmp/ez-exact-args && test -s /tmp/ez-exact-args; }; \
  step exact_args make_exact_args; \
  mapfile -t pkgs </tmp/ez-exact-args; \
  step simulation_exact simulate; \
  step plan_guard_exact python3 -I -B /opt/ez-wm-plan-guard.py admit; \
  step download_only "${apt[@]}" -y --download-only --no-install-recommends --no-upgrade install "${pkgs[@]}"; \
  step download_guard python3 -I -B /opt/ez-wm-plan-guard.py cache
RUN --network=none set -eu; \
  step(){ local n="$1"; shift; printf 'EZ_WM_LAYER_STEP %s begin rc=0\n' "$n"; local rc=0; "$@" || rc=$?; if ((rc)); then printf 'EZ_WM_LAYER_STEP %s fail rc=%s\n' "$n" "$rc"; exit "$rc"; fi; printf 'EZ_WM_LAYER_STEP %s pass rc=0\n' "$n"; }; \
  apt=(apt-get -o Dir::Etc::sourcelist=/tmp/ez-sources.list -o Dir::Etc::sourceparts=- -o Dir::Cache::archives=/tmp/ez-apt -o Acquire::AllowInsecureRepositories=false -o APT::Get::AllowUnauthenticated=false); \
  pkgs=(openbox=3.6.1-12build5 xdotool=1:3.20160805.1-5build1 wmctrl=1.07-7ubuntu3 x11-utils=7.7+6build2 libpangocairo-1.0-0=1.52.1+ds-1build1 libpangoft2-1.0-0=1.52.1+ds-1build1 libpango-1.0-0=1.52.1+ds-1build1 libpangoxft-1.0-0=1.52.1+ds-1build1); \
  mapfile -t pkgs </tmp/ez-exact-args; \
  step offline_cache_guard python3 -I -B /opt/ez-wm-plan-guard.py cache; \
  offline_simulate(){ "${apt[@]}" -s --no-install-recommends --no-upgrade install "${pkgs[@]}" >/tmp/ez-apt-plan; }; \
  step offline_simulation offline_simulate; \
  step offline_plan_guard python3 -I -B /opt/ez-wm-plan-guard.py admit; \
  export DEBIAN_FRONTEND=noninteractive; \
  step offline_install "${apt[@]}" -y --no-download --no-install-recommends --no-upgrade install "${pkgs[@]}"; \
  after_packages(){ dpkg-query -W -f='${binary:Package}\t${Version}\t${db:Status-Abbrev}\n' | awk '$3 ~ /^ii/ {print $1 "\t" $2}' | sort >/tmp/ez-after-packages; }; \
  step after_packages after_packages; \
  package_guard(){ comm -23 /tmp/ez-before-packages /tmp/ez-after-packages >/tmp/ez-package-changes || return; printf 'EZ_WM_APT_EXISTING_CHANGED count=%s\n' "$(wc -l </tmp/ez-package-changes)"; test ! -s /tmp/ez-package-changes; }; \
  step package_guard package_guard; \
  step exact_after python3 -I -B /opt/ez-wm-plan-guard.py after; \
  after_browser(){ (find /ms-playwright -type f -print0 | sort -z | xargs -0 -r sha256sum && find /ms-playwright -type l -printf '%p\t%l\n' | sort && find /ms-playwright -type d -print | sort) | sha256sum >/tmp/ez-after-browser; }; \
  step after_browser after_browser; \
  step browser_guard cmp /tmp/ez-before-browser /tmp/ez-after-browser; \
  step receipt_directory mkdir -p /opt/ez-wm-evidence; \
  step receipt_browser cp /tmp/ez-after-browser /opt/ez-wm-evidence/browser-tree.sha256; \
  receipt_packages(){ comm -13 /tmp/ez-before-packages /tmp/ez-after-packages >/opt/ez-wm-evidence/new-packages.tsv && dpkg-query -W -f='${Package}\t${Version}\n' openbox xdotool wmctrl x11-utils >/opt/ez-wm-evidence/top-packages.tsv; }; \
  step receipt_packages receipt_packages; \
  receipt_checks(){ printf '%s\n' 'existing_packages_unchanged=1 browser_tree_exact=1 official_signed_apt=1 offline_install=1 plan_exact_new30=1 font_query_only=1 pango_old3_unchanged=1' >/opt/ez-wm-evidence/checks; }; \
  step receipt_checks receipt_checks; \
  step cleanup rm -rf /tmp/ez-apt /tmp/ez-sources.list /tmp/ez-before-packages /tmp/ez-after-packages /tmp/ez-package-changes /tmp/ez-before-browser /tmp/ez-after-browser /tmp/ez-apt-plan /tmp/ez-exact-args /tmp/ez-wm-proof /opt/ez-wm-plan-guard.py /var/lib/apt/lists/*
