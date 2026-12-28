FROM mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
USER root
SHELL ["/bin/bash","-o","pipefail","-c"]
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
  before_browser(){ (find /ms-playwright -type f -print0 | sort -z | xargs -0 -r sha256sum && find /ms-playwright -type l -printf '%p\t%l\n' | sort && find /ms-playwright -type d -print | sort) | sha256sum >/tmp/ez-before-browser; }; \
  step before_browser before_browser; \
  apt=(apt-get -o Dir::Etc::sourcelist=/tmp/ez-sources.list -o Dir::Etc::sourceparts=- -o Dir::Cache::archives=/tmp/ez-apt -o Acquire::AllowInsecureRepositories=false -o APT::Get::AllowUnauthenticated=false); \
  pkgs=(openbox=3.6.1-12build5 xdotool=1:3.20160805.1-5build1 wmctrl=1.07-7ubuntu3 x11-utils=7.7+6build2); \
  step signed_update "${apt[@]}" update; \
  simulate(){ "${apt[@]}" -s --no-install-recommends --no-upgrade install "${pkgs[@]}" >/tmp/ez-apt-plan; }; \
  step simulation simulate; \
  plan_guard(){ test -s /tmp/ez-apt-plan || return 78; local upgrades removes news; upgrades=$(grep -Ec '^Inst [^ ]+ \[' /tmp/ez-apt-plan || true); removes=$(grep -Ec '^Remv ' /tmp/ez-apt-plan || true); news=$(grep -Ec '^Inst ' /tmp/ez-apt-plan || true); printf 'EZ_WM_APT_PLAN installs=%s existing_upgrades=%s removals=%s\n' "$news" "$upgrades" "$removes"; [[ "$upgrades" == 0 && "$removes" == 0 ]]; }; \
  step plan_guard plan_guard; \
  step download_only "${apt[@]}" -y --download-only --no-install-recommends --no-upgrade install "${pkgs[@]}"; \
  download_guard(){ local n; n=$(find /tmp/ez-apt -name '*.deb' -type f -print | wc -l); printf 'EZ_WM_APT_CACHE debs=%s\n' "$n"; ((n>0)); }; \
  step download_guard download_guard
RUN --network=none set -eu; \
  step(){ local n="$1"; shift; printf 'EZ_WM_LAYER_STEP %s begin rc=0\n' "$n"; local rc=0; "$@" || rc=$?; if ((rc)); then printf 'EZ_WM_LAYER_STEP %s fail rc=%s\n' "$n" "$rc"; exit "$rc"; fi; printf 'EZ_WM_LAYER_STEP %s pass rc=0\n' "$n"; }; \
  apt=(apt-get -o Dir::Etc::sourcelist=/tmp/ez-sources.list -o Dir::Etc::sourceparts=- -o Dir::Cache::archives=/tmp/ez-apt -o Acquire::AllowInsecureRepositories=false -o APT::Get::AllowUnauthenticated=false); \
  pkgs=(openbox=3.6.1-12build5 xdotool=1:3.20160805.1-5build1 wmctrl=1.07-7ubuntu3 x11-utils=7.7+6build2); \
  export DEBIAN_FRONTEND=noninteractive; \
  step offline_install "${apt[@]}" -y --no-download --no-install-recommends --no-upgrade install "${pkgs[@]}"; \
  after_packages(){ dpkg-query -W -f='${binary:Package}\t${Version}\t${db:Status-Abbrev}\n' | awk '$3 ~ /^ii/ {print $1 "\t" $2}' | sort >/tmp/ez-after-packages; }; \
  step after_packages after_packages; \
  package_guard(){ comm -23 /tmp/ez-before-packages /tmp/ez-after-packages >/tmp/ez-package-changes || return; printf 'EZ_WM_APT_EXISTING_CHANGED count=%s\n' "$(wc -l </tmp/ez-package-changes)"; test ! -s /tmp/ez-package-changes; }; \
  step package_guard package_guard; \
  after_browser(){ (find /ms-playwright -type f -print0 | sort -z | xargs -0 -r sha256sum && find /ms-playwright -type l -printf '%p\t%l\n' | sort && find /ms-playwright -type d -print | sort) | sha256sum >/tmp/ez-after-browser; }; \
  step after_browser after_browser; \
  step browser_guard cmp /tmp/ez-before-browser /tmp/ez-after-browser; \
  step receipt_directory mkdir -p /opt/ez-wm-evidence; \
  step receipt_browser cp /tmp/ez-after-browser /opt/ez-wm-evidence/browser-tree.sha256; \
  receipt_packages(){ comm -13 /tmp/ez-before-packages /tmp/ez-after-packages >/opt/ez-wm-evidence/new-packages.tsv && dpkg-query -W -f='${Package}\t${Version}\n' openbox xdotool wmctrl x11-utils >/opt/ez-wm-evidence/top-packages.tsv; }; \
  step receipt_packages receipt_packages; \
  receipt_checks(){ printf '%s\n' 'existing_packages_unchanged=1 browser_tree_exact=1 official_signed_apt=1 offline_install=1' >/opt/ez-wm-evidence/checks; }; \
  step receipt_checks receipt_checks; \
  step cleanup rm -rf /tmp/ez-apt /tmp/ez-sources.list /tmp/ez-before-packages /tmp/ez-after-packages /tmp/ez-package-changes /tmp/ez-before-browser /tmp/ez-after-browser /tmp/ez-apt-plan /var/lib/apt/lists/*
