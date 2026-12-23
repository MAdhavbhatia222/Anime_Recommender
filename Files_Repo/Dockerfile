FROM python:3.12-slim

WORKDIR /usr/src/app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python Training.py

EXPOSE 9696

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:9696", "Predict:app"]
