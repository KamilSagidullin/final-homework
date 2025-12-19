from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)
DATA_FILE = "tasks.txt"


class TaskManager:
    def __init__(self, filename):
        self.filename = filename
        self.tasks = []
        self.next_id = 1
        self.load()

    def load(self):
        if os.path.exists(self.filename):
            with open(self.filename, "r", encoding="utf-8") as f:
                self.tasks = json.load(f)
            if self.tasks:
                self.next_id = max(task["id"] for task in self.tasks) + 1

    def save(self):
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)

    def create_task(self, title, priority):
        task = {
            "id": self.next_id,
            "title": title,
            "priority": priority,
            "isDone": False
        }
        self.tasks.append(task)
        self.next_id += 1
        self.save()
        return task

    def get_all(self):
        return self.tasks

    def complete_task(self, task_id):
        for task in self.tasks:
            if task["id"] == task_id:
                task["isDone"] = True
                self.save()
                return True
        return False


manager = TaskManager(DATA_FILE)


@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.json
    if not data or "title" not in data or "priority" not in data:
        return jsonify({"error": "Invalid data"}), 400

    task = manager.create_task(data["title"], data["priority"])
    return jsonify(task), 201


@app.route("/tasks", methods=["GET"])
def get_tasks():
    return jsonify(manager.get_all())


@app.route("/tasks/<int:task_id>/complete", methods=["POST"])
def complete_task(task_id):
    success = manager.complete_task(task_id)
    if success:
        return "", 200
    return "", 404


if __name__ == "__main__":
    app.run(debug=True)
