FROM python:3
ENV APP_DIR = /usr/src/myapp

COPY ./Main.py ${APP_DIR}/Main.py
WORKDIR ${APP_DIR}
# RUN python3 Main.py

ENTRYPOINT ["python3","Main.py","Pussio"]
CMD ["100","200"]
