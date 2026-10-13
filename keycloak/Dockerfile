# Pre-built ("optimized") Keycloak image: build-time options are baked in so
# containers start faster and identically every time (`start --optimized`).
FROM quay.io/keycloak/keycloak:26.7.5 AS builder

ENV KC_DB=postgres \
    KC_HEALTH_ENABLED=true \
    KC_METRICS_ENABLED=true

RUN /opt/keycloak/bin/kc.sh build

FROM quay.io/keycloak/keycloak:26.7.5
COPY --from=builder /opt/keycloak/ /opt/keycloak/
COPY --chmod=755 start-after-peer.sh /opt/keycloak/bin/start-after-peer.sh
ENV TZ=Asia/Bangkok
