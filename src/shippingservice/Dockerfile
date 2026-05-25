FROM python:3.12-alpine

WORKDIR /ship/src
COPY ./src .
COPY ./requirements.txt .
RUN  pip install --upgrade pip && pip install -r ./requirements.txt
EXPOSE 5000
CMD ["python3.12", "./app.py"]