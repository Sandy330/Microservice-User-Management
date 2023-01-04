FROM python:3
ENV APP_DIR = /usr/src/myapp

COPY ./Main.py ${APP_DIR}/Main.py
WORKDIR ${APP_DIR}
# RUN python3 Main.py

ENTRYPOINT ["python3","Main.py","100","200"]
# CMD ["100","200"]
