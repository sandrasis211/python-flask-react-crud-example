FROM python:3.7-slim
WORKDIR /app
COPY Pipfile Pipfile.lock ./
RUN pip install pipenv==2022.12.19
RUN pipenv install --system --deploy
COPY . .
ENV FLASK_APP=app/http/api/endpoints.py
EXPOSE 4433
CMD ["python","-m","flask","run","--host=0.0.0.0","--port=4433"]
