FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

ENV FLASK_APP=app

CMD ["python", "-m", "flask", "run", "--host=0.0.0.0"]