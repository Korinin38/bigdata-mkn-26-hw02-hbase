FROM eclipse-temurin:11-jre-jammy
ARG HBASE_VERSION=2.6.3
ARG HBASE_SHA512=14FDA84AFCC45D287407A3C98DE0893333ABAC00542BECD4F132C3A4A85CBB2D02096278A0732BF7B73BFC5FC306121C364EF7E51C8C833A997723095F81A360
RUN apt-get update && apt-get install -y --no-install-recommends curl python3 ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && curl -fSL --retry 3 "https://archive.apache.org/dist/hbase/${HBASE_VERSION}/hbase-${HBASE_VERSION}-bin.tar.gz" -o /tmp/hbase.tar.gz \
    && echo "${HBASE_SHA512}  /tmp/hbase.tar.gz" | sha512sum -c - \
    && mkdir /opt/hbase && tar -xzf /tmp/hbase.tar.gz -C /opt/hbase --strip-components=1 \
    && rm /tmp/hbase.tar.gz
ENV HBASE_HOME=/opt/hbase PATH=/opt/hbase/bin:$PATH HBASE_HEAPSIZE=1024 HBASE_OFFHEAPSIZE=128
COPY docker/server/hbase-site.xml /opt/hbase/conf/hbase-site.xml
COPY docker/server/entrypoint.sh /usr/local/bin/start-hbase
RUN chmod +x /usr/local/bin/start-hbase
EXPOSE 9090 16010
ENTRYPOINT ["/usr/local/bin/start-hbase"]
