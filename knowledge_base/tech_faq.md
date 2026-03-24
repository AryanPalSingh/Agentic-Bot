# Tech FAQ

## What is Python?
Python is a high-level, interpreted programming language known for its simplicity and readability. It supports multiple programming paradigms including procedural, object-oriented, and functional programming. Python is widely used in web development, data science, AI/ML, automation, and scripting.

## What is a REST API?
A REST (Representational State Transfer) API is an architectural style for building web services. It uses HTTP methods like GET, POST, PUT, DELETE to perform operations on resources identified by URLs. REST APIs are stateless, meaning each request contains all information needed to process it.

## What is Docker?
Docker is a platform for developing, shipping, and running applications in containers. Containers package code and its dependencies together, ensuring the application runs consistently across different environments. Docker uses images as blueprints and containers as running instances.

## What is Git?
Git is a distributed version control system that tracks changes in source code during software development. It allows multiple developers to work on the same codebase, supports branching for parallel development, and provides history of all changes. Common commands include git clone, git commit, git push, and git pull.

## What is a Virtual Environment in Python?
A virtual environment (venv) is an isolated Python environment that allows you to install packages for a specific project without affecting the global Python installation. You create one with `python -m venv venv`, activate it with `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows), and install packages with pip.

## What is an API Key?
An API key is a unique identifier used to authenticate requests to an API. It acts as a secret token passed with each request so the API provider can identify and authorize the caller. API keys should be kept secret and never committed to version control. Store them in environment variables or .env files.

## What is SQLite?
SQLite is a lightweight, serverless, embedded relational database. It stores the entire database as a single file on disk. It supports standard SQL and is great for local development, small apps, and prototyping. It does not require a separate server process unlike PostgreSQL or MySQL.

## What is JSON?
JSON (JavaScript Object Notation) is a lightweight data interchange format. It is easy for humans to read and write, and easy for machines to parse and generate. It consists of key-value pairs and arrays. Most programming languages have built-in support for parsing and generating JSON.
