FROM ubuntu:26.04
# Imagen SOLO para probar instalar.sh: Ubuntu 26.04 limpio con un sustituto de systemctl
# (docker-systemctl-replacement), porque este anfitrión no puede arrancar systemd.
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends python3 ca-certificates procps iproute2 >/dev/null && apt-get clean
# Desvío para que instalar systemd (p. ej. con mariadb-server) no lo pise.
RUN dpkg-divert --local --rename --add /usr/bin/systemctl
# systemctl3.py: https://github.com/gdraheim/docker-systemctl-replacement (files/docker/systemctl3.py)
COPY systemctl3.py /usr/bin/systemctl
RUN chmod +x /usr/bin/systemctl
CMD ["sleep", "infinity"]
