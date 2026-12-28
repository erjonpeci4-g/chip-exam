# The exam room: fixed versions of every tool, so a grade given today is the same grade in a year.
# Base image by digest, packages from Debian's dated archive.
FROM debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979
RUN printf 'Types: deb\nURIs: http://snapshot.debian.org/archive/debian/20261227T000000Z\nSuites: trixie\nComponents: main\nCheck-Valid-Until: no\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\n\nTypes: deb\nURIs: http://snapshot.debian.org/archive/debian-security/20261227T000000Z\nSuites: trixie-security\nComponents: main\nCheck-Valid-Until: no\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\n' > /etc/apt/sources.list.d/debian.sources \
 && apt-get -o Acquire::Retries=5 update \
 && apt-get install -y --no-install-recommends verilator=5.032-1+b2 yosys=0.52-2 yosys-abc=0.52-2 g++ make ccache python3 \
 && rm -rf /var/lib/apt/lists/* && useradd -m exam
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
USER exam
WORKDIR /exam
CMD ["python3", "-m", "exam.worker"]
