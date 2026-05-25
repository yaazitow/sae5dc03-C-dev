FROM python:3.12-alpine

RUN mkdir /check /check/src
COPY ./src /check/src
COPY ./requirements.txt /check
RUN  pip install --upgrade pip && pip install -r /check/requirements.txt
WORKDIR /check/src
EXPOSE 5000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5000"]
