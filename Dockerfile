FROM debian:stable-slim
RUN apt-get update && \
    apt-get install -y --no-install-recommends git python3 curl sudo ca-certificates && \
    rm -rf /var/lib/apt/lists/* && \
    useradd -m -s /bin/bash student && \
    useradd -r -s /usr/sbin/nologin gitweb

COPY setup_git_server.sh /tmp/setup.sh
RUN sed -i 's/\r$//' /tmp/setup.sh && bash /tmp/setup.sh && rm /tmp/setup.sh

# hook 要在初始 push 之後才安裝，否則建置時會被自己擋下
COPY hooks/pre-receive /srv/git/team-app.git/hooks/pre-receive
COPY web/server.py /opt/git-web/server.py
RUN sed -i 's/\r$//' /srv/git/team-app.git/hooks/pre-receive /opt/git-web/server.py && \
    chmod 0755 /srv/git/team-app.git/hooks/pre-receive && \
    chown gitweb /opt/git-web/server.py && chmod 0400 /opt/git-web/server.py && \
    echo 'student ALL=(gitweb) NOPASSWD: /usr/bin/python3 /opt/git-web/server.py' > /etc/sudoers.d/gitweb && \
    chmod 0440 /etc/sudoers.d/gitweb && \
    echo 'setsid -f sudo -n -u gitweb /usr/bin/python3 /opt/git-web/server.py >/dev/null 2>&1 </dev/null' >> /home/student/.bashrc

USER student
WORKDIR /home/student
