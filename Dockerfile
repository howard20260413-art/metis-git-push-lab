FROM debian:stable-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends git python3 ca-certificates && \
    rm -rf /var/lib/apt/lists/* && \
    useradd -m -s /bin/bash student

COPY setup_git_server.sh /tmp/setup_git_server.sh
COPY hooks/pre-receive /srv/git/team-app.git/hooks/pre-receive
COPY web/server.py /opt/git-web/server.py

RUN chmod +x /tmp/setup_git_server.sh /srv/git/team-app.git/hooks/pre-receive && \
    /tmp/setup_git_server.sh && \
    rm /tmp/setup_git_server.sh && \
    chown -R student:student /srv/git /opt/git-web

RUN printf '%s\n' \
    'git config --global user.name "Student"' \
    'git config --global user.email "student@metis.local"' \
    'pgrep -f "python3 /opt/git-web/server.py" >/dev/null || nohup python3 /opt/git-web/server.py >/tmp/git-web.log 2>&1 &' \
    >> /home/student/.bashrc

WORKDIR /home/student
USER student