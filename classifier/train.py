import pickle
import argparse
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

EXAMPLES = [
    # easy
    ("hi", "easy"),
    ("hello", "easy"),
    ("what is 2 + 2", "easy"),
    ("what is the capital of France", "easy"),
    ("what color is the sky", "easy"),
    ("who wrote hamlet", "easy"),
    ("what year did world war 2 end", "easy"),
    ("translate hello to spanish", "easy"),
    ("what does HTTP stand for", "easy"),
    ("how do you spell necessary", "easy"),
    ("what is the boiling point of water", "easy"),
    ("how many days in a year", "easy"),
    ("what is the speed of light", "easy"),
    ("who is the president of the united states", "easy"),
    ("convert 100 fahrenheit to celsius", "easy"),
    ("what is a haiku", "easy"),
    ("what is the largest planet", "easy"),
    ("how many inches in a foot", "easy"),
    # medium
    ("explain how recursion works", "medium"),
    ("summarize the french revolution", "medium"),
    ("what are the pros and cons of microservices", "medium"),
    ("write a python function to reverse a string", "medium"),
    ("explain the difference between tcp and udp", "medium"),
    ("how does a hash table work", "medium"),
    ("write a sql query to find duplicate rows", "medium"),
    ("explain gradient descent in simple terms", "medium"),
    ("compare REST and GraphQL", "medium"),
    ("write a regex to validate email addresses", "medium"),
    ("how does garbage collection work in python", "medium"),
    ("explain the cap theorem", "medium"),
    ("summarize the plot of 1984", "medium"),
    ("write a bash script to monitor disk usage", "medium"),
    ("explain docker vs virtual machines", "medium"),
    ("how does https work", "medium"),
    ("write unit tests for a stack implementation", "medium"),
    ("explain the observer design pattern", "medium"),
    ("what is the difference between process and thread", "medium"),
    # hard
    ("design a distributed rate limiter that works across multiple data centers", "hard"),
    ("implement a lock-free concurrent queue in c++", "hard"),
    ("write a detailed analysis of the causes and consequences of the 2008 financial crisis", "hard"),
    ("design a system like google maps with real-time traffic updates for 100 million users", "hard"),
    ("explain the mathematics behind transformers and attention mechanisms", "hard"),
    ("write a compiler for a simple programming language with variables and loops", "hard"),
    ("design a multi-tenant saas billing system with usage-based pricing", "hard"),
    ("compare the philosophical implications of determinism and free will using arguments from kant and hume", "hard"),
    ("implement consistent hashing with virtual nodes and explain the trade-offs", "hard"),
    ("write a full stack authentication system with oauth2, jwt refresh tokens, and rate limiting", "hard"),
    ("design a real-time collaborative document editor like google docs", "hard"),
    ("explain the proof of the halting problem and its implications for software engineering", "hard"),
    ("write a detailed research report on the trade-offs between sql and nosql databases for financial applications", "hard"),
    ("design a fault-tolerant message queue with at-least-once delivery guarantees", "hard"),
    ("implement a raft consensus algorithm from scratch", "hard"),
]

prompts, labels = zip(*EXAMPLES)

pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
    ("clf", LogisticRegression(max_iter=1000, C=1.0)),
])

pipeline.fit(prompts, labels)

parser = argparse.ArgumentParser()
parser.add_argument("--output", default="../gateway/model.pkl")
args = parser.parse_args()

with open(args.output, "wb") as f:
    pickle.dump(pipeline, f)

print(f"Model saved to {args.output}")
