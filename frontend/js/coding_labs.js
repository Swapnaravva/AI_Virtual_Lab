/**
 * Starter code templates & language mapping for Engineering Virtual Lab Programming Labs.
 * Runs 100% locally at $0 budget:
 *   - Python: local venv Python 3.14 subprocess
 *   - SQL:    in-memory SQLite3 pre-loaded with `students` and `employees` tables
 *   - HTML:   sandboxed live browser iframe preview
 *   - C/Java: full editor + AI Trace/Review via Groq (or local gcc/javac if installed)
 */

const CODING_LAB_CONFIG = {
  "computer-programming-lab": {
    language: "c",
    label: "C",
    starter: `#include <stdio.h>

int main() {
    int arr[] = {64, 25, 12, 22, 11};
    int n = 5;
    for (int i = 0; i < n - 1; i++) {
        for (int j = 0; j < n - i - 1; j++) {
            if (arr[j] > arr[j + 1]) {
                int tmp = arr[j];
                arr[j] = arr[j + 1];
                arr[j + 1] = tmp;
            }
        }
    }
    printf("Sorted array: ");
    for (int i = 0; i < n; i++) printf("%d ", arr[i]);
    return 0;
}`
  },
  "data-structures-lab": {
    language: "python",
    label: "Python",
    starter: `# Binary Search + Stack demo
def binary_search(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

nums = [11, 22, 33, 44, 55, 66, 77]
target = 55
idx = binary_search(nums, target)
print(f"Found {target} at index: {idx}")

stack = []
for x in [10, 20, 30]:
    stack.append(x)
print("Popped from stack:", stack.pop())`
  },
  "ads-algorithms-lab": {
    language: "python",
    label: "Python",
    starter: `# Merge Sort (O(n log n))
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    return merged + left[i:] + right[j:]

data = [38, 27, 43, 3, 9, 82, 10]
print("Original:", data)
print("Sorted:  ", merge_sort(data))`
  },
  "oop-java-lab": {
    language: "java",
    label: "Java",
    starter: `class Student {
    String name;
    int rollNo;
    Student(String name, int rollNo) {
        this.name = name;
        this.rollNo = rollNo;
    }
    void display() {
        System.out.println("Roll: " + rollNo + ", Name: " + name);
    }
}

public class Main {
    public static void main(String[] args) {
        Student s1 = new Student("Aarav", 101);
        Student s2 = new Student("Diya", 102);
        s1.display();
        s2.display();
    }
}`
  },
  "advanced-java-lab": {
    language: "java",
    label: "Java",
    starter: `import java.util.*;

// Simulated JDBC student record list (Java Collections)
public class Main {
    public static void main(String[] args) {
        List<String> students = Arrays.asList("101 - Aarav", "102 - Diya", "103 - Kiran");
        System.out.println("=== Student Records ===");
        for (String row : students) {
            System.out.println(row);
        }
    }
}`
  },
  "dbms-lab": {
    language: "sql",
    label: "SQL (SQLite)",
    starter: `-- Pre-loaded tables: students(roll_no, name, branch, year, cgpa)
--                    employees(emp_id, emp_name, dept, salary)

SELECT branch, COUNT(*) AS student_count, ROUND(AVG(cgpa), 2) AS avg_cgpa
FROM students
GROUP BY branch
ORDER BY avg_cgpa DESC;`
  },
  "data-engineering-lab": {
    language: "sql",
    label: "SQL (SQLite)",
    starter: `-- ETL Aggregation Query on employees table
SELECT dept, COUNT(*) AS headcount, SUM(salary) AS total_payroll, AVG(salary) AS avg_salary
FROM employees
GROUP BY dept
ORDER BY total_payroll DESC;`
  },
  "operating-systems-lab": {
    language: "python",
    label: "Python",
    starter: `# FCFS vs SJF CPU Scheduling
bursts = [8, 4, 6, 2]

def avg_wait(order):
    waits, t = [], 0
    for b in order:
        waits.append(t)
        t += b
    return round(sum(waits) / len(order), 2)

print("Bursts:", bursts)
print("FCFS avg wait (ms):", avg_wait(bursts))
print("SJF  avg wait (ms):", avg_wait(sorted(bursts)))`
  },
  "os-se-lab": {
    language: "python",
    label: "Python",
    starter: `# Round Robin Scheduling Simulator
def round_robin(bursts, quantum=3):
    rem = list(bursts)
    finish = [0] * len(bursts)
    t = 0
    while any(r > 0 for r in rem):
        for i in range(len(bursts)):
            if rem[i] > 0:
                step = min(quantum, rem[i])
                rem[i] -= step
                t += step
                if rem[i] == 0:
                    finish[i] = t
    waits = [finish[i] - bursts[i] for i in range(len(bursts))]
    return round(sum(waits) / len(waits), 2)

print("RR (q=3) avg wait:", round_robin([8, 4, 6, 2], 3))`
  },
  "computer-networks-lab": {
    language: "python",
    label: "Python",
    starter: `# Data Link Layer: Bit Stuffing
def bit_stuff(bits):
    out, ones = [], 0
    for b in bits:
        out.append(b)
        if b == "1":
            ones += 1
            if ones == 5:
                out.append("0")
                ones = 0
        else:
            ones = 0
    return "".join(out)

frame = "01111110111110"
print("Original:", frame)
print("Stuffed: ", bit_stuff(frame))`
  },
  "cryptography-lab": {
    language: "python",
    label: "Python",
    starter: `# Caesar Cipher + Small-Prime RSA
def caesar(text, shift):
    out = []
    for ch in text.upper():
        if "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + shift) % 26 + 65))
        else:
            out.append(ch)
    return "".join(out)

enc = caesar("SIMUWEB", 3)
print("Caesar encrypted:", enc)
print("Caesar decrypted:", caesar(enc, -3))

p, q, e = 5, 11, 3
n, phi = p * q, (p - 1) * (q - 1)
d = pow(e, -1, phi)
M = 7
C = pow(M, e, n)
print(f"RSA M={M} -> C={C} -> Decrypted={pow(C, d, n)}")`
  },
  "data-science-lab": {
    language: "python",
    label: "Python",
    starter: `import math

data = [12, 15, 18, 22, 22, 25, 30, 35]
mean = sum(data) / len(data)
variance = sum((x - mean) ** 2 for x in data) / len(data)
print("Data:", data)
print("Mean:", round(mean, 2))
print("Variance:", round(variance, 2))
print("Std Dev:", round(math.sqrt(variance), 2))`
  },
  "ml-lab-y2": {
    language: "python",
    label: "Python",
    starter: `# Simple Gradient Descent on f(w) = (w - 3)^2
w, lr = -4.0, 0.2
for step in range(1, 16):
    loss = (w - 3) ** 2
    grad = 2 * (w - 3)
    w -= lr * grad
    if step in (1, 5, 10, 15):
        print(f"Step {step:2d}: w={w:.4f}, loss={loss:.5f}")`
  },
  "ai-ml-lab": {
    language: "python",
    label: "Python",
    starter: `# K-NN distance calculation example
import math
points = [((1, 2), "A"), ((2, 3), "A"), ((6, 5), "B"), ((7, 8), "B")]
query = (3, 3)
dists = sorted((round(math.dist(p, query), 2), label) for p, label in points)
print("Nearest neighbors:", dists[:3])`
  },
  "ml-lab-y3": {
    language: "python",
    label: "Python",
    starter: `# Linear Regression using closed-form slope/intercept
xs = [1, 2, 3, 4, 5]
ys = [2, 4, 5, 4, 5]
mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
m = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
b = my - m * mx
print(f"Model: y = {m:.2f}x + {b:.2f}")
print("Prediction at x=6:", round(m * 6 + b, 2))`
  },
  "deep-learning-lab": {
    language: "python",
    label: "Python",
    starter: `import math
# Single Perceptron forward pass with Sigmoid
def sigmoid(z):
    return 1 / (1 + math.exp(-z))

x = [0.5, 1.2, -0.3]
w = [0.8, -0.4, 0.6]
b = 0.1
z = sum(xi * wi for xi, wi in zip(x, w)) + b
print(f"z = {z:.4f}, sigmoid(z) = {sigmoid(z):.4f}")`
  },
  "data-mining-lab": {
    language: "python",
    label: "Python",
    starter: `# Support count for simple Market Basket items (Apriori step 1)
txns = [
    {"milk", "bread", "eggs"},
    {"milk", "bread"},
    {"bread", "butter"},
    {"milk", "bread", "butter"},
]
counts = {}
for t in txns:
    for item in t:
        counts[item] = counts.get(item, 0) + 1
for k, v in sorted(counts.items(), key=lambda x: -x[1]):
    print(f"{k:8s}: support = {v}/{len(txns)} ({v/len(txns):.0%})")`
  },
  "data-visualization-lab": {
    language: "python",
    label: "Python",
    starter: `# Text Histogram of sample marks
marks = [45, 52, 60, 65, 68, 72, 74, 78, 82, 85, 91]
buckets = {"40-59": 0, "60-79": 0, "80-100": 0}
for m in marks:
    if m < 60: buckets["40-59"] += 1
    elif m < 80: buckets["60-79"] += 1
    else: buckets["80-100"] += 1
for k, v in buckets.items():
    print(f"{k}: {'#' * v} ({v})")`
  },
  "nlp-lab": {
    language: "python",
    label: "Python",
    starter: `# Basic tokenization + word frequency
from collections import Counter
text = "Natural language processing enables machines to understand human language"
tokens = [w.lower() for w in text.split()]
print("Token count:", len(tokens))
print("Top words:", Counter(tokens).most_common(5))`
  },
  "information-retrieval-lab": {
    language: "python",
    label: "Python",
    starter: `# Inverted Index builder
docs = {
    1: "virtual labs help students learn fast",
    2: "students build code in virtual labs",
    3: "machine learning uses python code",
}
index = {}
for doc_id, content in docs.items():
    for word in set(content.lower().split()):
        index.setdefault(word, []).append(doc_id)
for term in ["virtual", "code", "students"]:
    print(f"{term:10s} -> docs {index.get(term, [])}")`
  },
  "big-data-lab": {
    language: "python",
    label: "Python",
    starter: `# Simulated MapReduce WordCount
lines = [
    "hadoop map reduce big data",
    "big data analytics with python",
    "map reduce scales data processing",
]
mapped = [(w, 1) for line in lines for w in line.split()]
reduced = {}
for word, val in mapped:
    reduced[word] = reduced.get(word, 0) + val
for k, v in sorted(reduced.items(), key=lambda x: -x[1]):
    print(f"{k:12s}: {v}")`
  },
  "cloud-computing-lab": {
    language: "python",
    label: "Python",
    starter: `# Round-Robin Load Balancer simulation
servers = ["vm-1", "vm-2", "vm-3"]
requests = [f"req-{i}" for i in range(1, 8)]
for i, req in enumerate(requests):
    print(f"{req} -> {servers[i % len(servers)]}")`
  },
  "ds-python-lab-eee": {
    language: "python",
    label: "Python",
    starter: `# Python Stack & Queue for EEE lab
vals = [230, 225, 220, 218]
print("Voltages:", vals)
print("Average V:", sum(vals) / len(vals))
print("Sorted:", sorted(vals))`
  },
  "fsd-2-sec": {
    language: "html",
    label: "HTML / CSS / JS",
    starter: `<!DOCTYPE html>
<html>
<head>
  <style>
    body { font-family: system-ui; background: #0f172a; color: #e2e8f0; padding: 18px; margin: 0; }
    .card { background: #1e293b; border: 1px solid #38bdf8; border-radius: 10px; padding: 16px; max-width: 340px; }
    button { background: #38bdf8; color: #05101a; border: none; padding: 8px 14px; border-radius: 6px; font-weight: 600; cursor: pointer; }
  </style>
</head>
<body>
  <div class="card">
    <h3 style="margin-top:0">Live Full-Stack Card</h3>
    <p id="msg">Click the button to test JavaScript!</p>
    <button onclick="document.getElementById('msg').textContent='Updated live at ' + new Date().toLocaleTimeString()">Click Me</button>
  </div>
</body>
</html>`
  },
  "prompt-engineering-sec": {
    language: "python",
    label: "Prompt Lab (Python)",
    starter: `# Prompt Engineering Lab: Zero-Shot vs Few-Shot vs Chain-of-Thought
# Edit the task or examples below, then click "Run Code" to measure tokens
# or click "Review with AI" to test your prompt live with Groq AI Tutor!

task = "Classify the sentiment of the review as Positive, Negative, or Neutral."
review = "The lab simulation runs smoothly, though the chart colors could be brighter."

zero_shot = f"{task}\\nReview: {review}\\nSentiment:"

few_shot = f"""{task}

Example 1:
Review: Great explanation and fast loading!
Sentiment: Positive

Example 2:
Review: The compiler crashed and showed no error.
Sentiment: Negative

Review: {review}
Sentiment:"""

cot_prompt = f"""{task}
Think step-by-step: identify pros, identify cons, then give the final label.
Review: {review}
Reasoning:"""

def est_tokens(text):
    return round(len(text.split()) * 1.33)

for name, prompt in [("Zero-Shot", zero_shot), ("Few-Shot", few_shot), ("Chain-of-Thought", cot_prompt)]:
    print(f"=== {name} (~{est_tokens(prompt)} tokens, {len(prompt)} chars) ===")
    print(prompt)
    print()`
  },
};

function getCodingLabConfig(labSlug) {
  return CODING_LAB_CONFIG[labSlug] || null;
}
