#!/bin/bash
# Start Keycloak only after the peer node is ready (or after PEER_WAIT_SECONDS).
#
# After a power cut Docker starts every container at once and ignores
# depends_on. Two Keycloak nodes booting at the same moment each give up
# joining and form separate one-node clusters (split brain). Letting one node
# go first makes the second simply join it. If the peer never comes up, this
# node starts alone after the timeout, so it is never blocked by a dead peer.
peer=${PEER_HEALTH_HOST:?}
deadline=$((SECONDS + ${PEER_WAIT_SECONDS:-90}))

while (( SECONDS < deadline )); do
  if exec 3<>"/dev/tcp/${peer}/9000" 2>/dev/null; then
    printf 'GET /health/ready HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n' >&3
    if head -1 <&3 | grep -q ' 200 '; then
      exec 3>&-
      echo "peer ${peer} is ready, starting"
      exec /opt/keycloak/bin/kc.sh "$@"
    fi
    exec 3>&-
  fi
  sleep 3
done

echo "peer ${peer} not ready after ${PEER_WAIT_SECONDS:-90}s, starting alone"
exec /opt/keycloak/bin/kc.sh "$@"
