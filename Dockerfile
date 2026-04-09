FROM python:3.14
EXPOSE 5000
WORKDIR /app
RUN pip install flask
COPY . .
CMD ["flask", "run", "--host", "0.0.0.0"]

#to build and run: in terminal, manual, docker build -t rest-apis-flask-python . --then check your docker app

#how to run docker container using cmd line: docker run -p 5005:5000 rest-apis-flask-python
# 5005:5000 is port forwarding so all request coming from 5005 will be forwarded to 5000

#how to run image in background: docker run -dp 5005:5000 rest-apis-flask-python
#d, stsnds for demon

#to run the API in Docker with automtic reloading and debug mode

FROM python:3.14
EXPOSE 5000
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["flask", "run", "--host", "0.0.0.0"]