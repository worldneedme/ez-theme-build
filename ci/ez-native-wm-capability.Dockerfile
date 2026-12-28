FROM mcr.microsoft.com/playwright@sha256:42f02d323c310069b4d54c94bd91a608966a486c3492c48ae0b1cea747ec5ca2
USER root
RUN set -eu; \
  mkdir -p /tmp/ez-apt/partial; \
  test -f /usr/share/keyrings/ubuntu-archive-keyring.gpg; \
  printf '%s\n' \
   'deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://archive.ubuntu.com/ubuntu noble main universe' \
   'deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://archive.ubuntu.com/ubuntu noble-updates main universe' \
   'deb [signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] https://security.ubuntu.com/ubuntu noble-security main universe' >/tmp/ez-sources.list; \
  dpkg-query -W -f='${binary:Package}\t${Version}\t${db:Status-Abbrev}\n' | awk '$3 ~ /^ii/ {print $1 "\t" $2}' | sort >/tmp/ez-before-packages; \
  (find /ms-playwright -type f -print0 | sort -z | xargs -0 -r sha256sum; find /ms-playwright -type l -printf '%p\t%l\n' | sort; find /ms-playwright -type d -print | sort) | sha256sum >/tmp/ez-before-browser; \
  apt-get -o Dir::Etc::sourcelist=/tmp/ez-sources.list -o Dir::Etc::sourceparts=- -o Acquire::AllowInsecureRepositories=false -o APT::Get::AllowUnauthenticated=false update; \
  apt-get -o Dir::Etc::sourcelist=/tmp/ez-sources.list -o Dir::Etc::sourceparts=- -o Dir::Cache::archives=/tmp/ez-apt -o Acquire::AllowInsecureRepositories=false -o APT::Get::AllowUnauthenticated=false -s --no-install-recommends --no-upgrade install openbox=3.6.1-12build5 xdotool=1:3.20160805.1-5build1 wmctrl=1.07-7ubuntu3 x11-utils=7.7+6build2 >/tmp/ez-apt-plan; \
  ! grep -Eq '^Remv |^Inst [^ ]+ \[' /tmp/ez-apt-plan; \
  apt-get -o Dir::Etc::sourcelist=/tmp/ez-sources.list -o Dir::Etc::sourceparts=- -o Dir::Cache::archives=/tmp/ez-apt -o Acquire::AllowInsecureRepositories=false -o APT::Get::AllowUnauthenticated=false -y --download-only --no-install-recommends --no-upgrade install openbox=3.6.1-12build5 xdotool=1:3.20160805.1-5build1 wmctrl=1.07-7ubuntu3 x11-utils=7.7+6build2; \
  test -n "$(find /tmp/ez-apt -name '*.deb' -print -quit)"
RUN --network=none set -eu; \
  DEBIAN_FRONTEND=noninteractive apt-get -o Dir::Etc::sourcelist=/tmp/ez-sources.list -o Dir::Etc::sourceparts=- -o Dir::Cache::archives=/tmp/ez-apt -o Acquire::AllowInsecureRepositories=false -o APT::Get::AllowUnauthenticated=false -y --no-download --no-install-recommends --no-upgrade install openbox=3.6.1-12build5 xdotool=1:3.20160805.1-5build1 wmctrl=1.07-7ubuntu3 x11-utils=7.7+6build2; \
  dpkg-query -W -f='${binary:Package}\t${Version}\t${db:Status-Abbrev}\n' | awk '$3 ~ /^ii/ {print $1 "\t" $2}' | sort >/tmp/ez-after-packages; \
  comm -23 /tmp/ez-before-packages /tmp/ez-after-packages >/tmp/ez-package-changes; test ! -s /tmp/ez-package-changes; \
  (find /ms-playwright -type f -print0 | sort -z | xargs -0 -r sha256sum; find /ms-playwright -type l -printf '%p\t%l\n' | sort; find /ms-playwright -type d -print | sort) | sha256sum >/tmp/ez-after-browser; \
  cmp /tmp/ez-before-browser /tmp/ez-after-browser; \
  mkdir -p /opt/ez-wm-evidence; cp /tmp/ez-after-browser /opt/ez-wm-evidence/browser-tree.sha256; comm -13 /tmp/ez-before-packages /tmp/ez-after-packages >/opt/ez-wm-evidence/new-packages.tsv; \
  dpkg-query -W -f='${Package}\t${Version}\n' openbox xdotool wmctrl x11-utils >/opt/ez-wm-evidence/top-packages.tsv; \
  printf '%s\n' 'existing_packages_unchanged=1 browser_tree_exact=1 official_signed_apt=1 offline_install=1' >/opt/ez-wm-evidence/checks; \
  rm -rf /tmp/ez-apt /tmp/ez-sources.list /tmp/ez-before-packages /tmp/ez-after-packages /tmp/ez-package-changes /tmp/ez-before-browser /tmp/ez-after-browser /tmp/ez-apt-plan /var/lib/apt/lists/*
