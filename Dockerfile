FROM openjdk
ENV APP_DIR /usr/src/myapp

COPY ./Main.java ${APP_DIR}/Main.java
WORKDIR ${APP_DIR}
RUN javac Main.java

ENTRYPOINT ["java","Main"]
CMD ["World","100","200"]