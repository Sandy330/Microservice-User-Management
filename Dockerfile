FROM openjdk
ENV APP_DIR = /usr/src/myapp

COPY ./Main.java ${APP_DIR}/Main.java
WORKDIR ${APP_DIR}

RUN sleep 5

RUN javac Main.java

ENTRYPOINT ["java","Main"]
CMD ["Samuel","10","20"]
