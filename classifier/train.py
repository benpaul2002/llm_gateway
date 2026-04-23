import pickle
import argparse
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from generated_examples import GENERATED_EXAMPLES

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
    ("what is the capital of japan", "easy"),
    ("how many sides does a hexagon have", "easy"),
    ("what is the chemical symbol for gold", "easy"),
    ("who painted the mona lisa", "easy"),
    ("what is the square root of 144", "easy"),
    ("how many continents are there", "easy"),
    ("what language do they speak in brazil", "easy"),
    ("what is the tallest mountain in the world", "easy"),
    ("how many hours in a day", "easy"),
    ("what does cpu stand for", "easy"),
    ("what is the opposite of hot", "easy"),
    ("who invented the telephone", "easy"),
    ("what year did the titanic sink", "easy"),
    ("how many players on a basketball team", "easy"),
    ("what is the currency of japan", "easy"),
    ("what does html stand for", "easy"),
    ("how many bones in the human body", "easy"),
    ("what is the capital of australia", "easy"),
    ("how do you say thank you in french", "easy"),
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
    ("explain how jwt authentication works", "medium"),
    ("write a python class for a binary search tree", "medium"),
    ("what are the solid principles in software engineering", "medium"),
    ("explain the difference between sql joins", "medium"),
    ("how does indexing improve database performance", "medium"),
    ("write a function to find all permutations of a string", "medium"),
    ("explain how dns resolution works", "medium"),
    ("what is the difference between stack and heap memory", "medium"),
    ("summarize the causes of world war 1", "medium"),
    ("explain how a neural network learns", "medium"),
    ("write a python decorator that measures execution time", "medium"),
    ("what is eventual consistency in distributed systems", "medium"),
    ("explain the difference between concurrency and parallelism", "medium"),
    ("how does a relational database handle transactions", "medium"),
    ("write a linked list implementation in python", "medium"),
    ("explain how oauth2 works", "medium"),
    ("what are the tradeoffs of using a monolithic vs microservice architecture", "medium"),
    ("explain how the linux kernel handles system calls", "medium"),
    ("write a function to detect a cycle in a linked list", "medium"),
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
    ("design a globally distributed key-value store with tunable consistency guarantees", "hard"),
    ("write a detailed technical comparison of b-tree and lsm-tree storage engines", "hard"),
    ("design an event-driven microservices architecture for a ride-sharing platform handling 10 million rides per day", "hard"),
    ("explain the mathematical foundations of public key cryptography including rsa and elliptic curves", "hard"),
    ("implement a memory allocator in c with coalescing and splitting of free blocks", "hard"),
    ("design a real-time fraud detection system for a payment processor handling 50000 transactions per second", "hard"),
    ("write a comprehensive analysis of the tradeoffs between eventual and strong consistency in distributed databases", "hard"),
    ("design a multi-region active-active database replication system with conflict resolution", "hard"),
    ("implement a jit compiler for a subset of python", "hard"),
    ("design a kubernetes-like container orchestration system from scratch", "hard"),
    ("explain the game-theoretic foundations of mechanism design and its applications in auction theory", "hard"),
    ("write a detailed research paper on the implications of godel's incompleteness theorems for artificial intelligence", "hard"),
    ("design a petabyte-scale data lake with support for time travel queries and schema evolution", "hard"),
    ("implement a distributed transaction protocol that handles network partitions using two-phase commit and paxos", "hard"),
    ("design a low-latency high-throughput order matching engine for a stock exchange", "hard"),
]

prompts, labels = zip(*EXAMPLES + GENERATED_EXAMPLES)

pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
    ("clf", LogisticRegression(max_iter=1000, C=1.0)),
])

pipeline.fit(prompts, labels)

scores = cross_val_score(pipeline, prompts, labels, cv=5)
print(f"Classifier accuracy: {scores.mean():.1%} (+/- {scores.std():.1%})")

parser = argparse.ArgumentParser()
parser.add_argument("--output", default="../gateway/model.pkl")
args = parser.parse_args()

with open(args.output, "wb") as f:
    pickle.dump(pipeline, f)

print(f"Model saved to {args.output}")
