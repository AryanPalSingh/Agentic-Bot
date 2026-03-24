# AI and Machine Learning Concepts

## What is Machine Learning?
Machine learning (ML) is a subset of artificial intelligence that enables computers to learn from data without being explicitly programmed. Instead of writing rules manually, ML algorithms find patterns in training data and use those patterns to make predictions or decisions on new data. Common types are supervised learning (labeled data), unsupervised learning (unlabeled data), and reinforcement learning (reward-based).

## What is a Neural Network?
A neural network is a computational model inspired by the human brain. It consists of layers of interconnected nodes (neurons). The input layer receives data, hidden layers transform it through learned weights, and the output layer produces predictions. Deep neural networks have many hidden layers and form the basis of deep learning.

## What is RAG (Retrieval-Augmented Generation)?
RAG is a technique that improves large language model (LLM) responses by retrieving relevant documents from a knowledge base before generating an answer. Instead of relying solely on the model's training data, RAG fetches context at query time, making answers more accurate, up-to-date, and grounded in specific documents. It combines a retrieval step (finding relevant chunks) with a generation step (producing the answer).

## What are Embeddings?
Embeddings are numerical vector representations of text (or other data) that capture semantic meaning. Similar pieces of text will have vectors that are close together in the embedding space. They are used in semantic search, recommendation systems, and RAG pipelines. Popular embedding models include OpenAI's text-embedding-ada-002, sentence-transformers, and all-MiniLM-L6-v2.

## What is a Vector Database?
A vector database stores and efficiently searches high-dimensional embedding vectors. Given a query embedding, it returns the most similar vectors using algorithms like HNSW or FAISS. Examples include ChromaDB, Pinecone, Weaviate, Qdrant, and pgvector. They are essential for semantic search and RAG systems.

## What is a Large Language Model (LLM)?
An LLM is a neural network trained on vast amounts of text data. It learns to predict the next word given context, which enables it to generate coherent and contextually relevant text. Modern LLMs like GPT-4, Claude, and Llama are capable of complex reasoning, code generation, summarization, translation, and more.

## What is Fine-tuning?
Fine-tuning is the process of taking a pre-trained model and training it further on a smaller, domain-specific dataset. This adapts the model's general knowledge to a specific task or domain without training from scratch. For example, fine-tuning a general LLM on medical records to improve its performance on clinical questions.

## What is Prompt Engineering?
Prompt engineering is the practice of designing input prompts to elicit desired responses from LLMs. It includes techniques like few-shot prompting (providing examples), chain-of-thought prompting (asking the model to reason step by step), and system prompts (setting context or behavior). Effective prompts can dramatically improve output quality without changing model weights.

## What is Cosine Similarity?
Cosine similarity measures the angle between two vectors, yielding a value between -1 and 1. A value of 1 means the vectors point in the same direction (very similar), 0 means perpendicular (unrelated), and -1 means opposite. It is commonly used to measure similarity between text embeddings in semantic search.

## What is Chunking in RAG?
Chunking is the process of splitting large documents into smaller pieces before embedding them. Good chunking ensures that each chunk is semantically meaningful and small enough to fit in a model's context window. Common strategies include fixed-size chunking (by character count), sentence-based chunking, and paragraph-based chunking.
