from flask import Flask, request, jsonify
from utils_hf import summarize, task_urgency

app = Flask(__name__)

tasks = []


# ---------------- CRUD ----------------
@app.route('/tasks', methods=['GET'])
def get_tasks():
    return jsonify(tasks)


@app.route('/tasks', methods=['POST'])
def add_task():
    data = request.json
    task = {
        "id": len(tasks) + 1,
        "title": data.get("title", ""),
        "description": data.get("description", "")
    }
    tasks.append(task)
    return jsonify(task), 201


@app.route('/task/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    global tasks
    tasks = [t for t in tasks if t["id"] != task_id]
    return jsonify({"message": "Task deleted", "id": task_id})


# ---------------- IA : résumé ----------------
@app.route('/summary', methods=['GET'])
def summarize_tasks():
    if not tasks:
        return jsonify({"summary": "Aucune tâche à résumer."})
    all_text = " ".join([t["title"] + ". " + t["description"] for t in tasks])
    summary = summarize(all_text)
    return jsonify({"summary": summary})


# ---------------- IA : urgence ----------------
@app.route('/urgency', methods=['POST'])
def urgency():
    text = request.json.get("text", "")
    return jsonify({"urgency": task_urgency(text)})


if __name__ == "__main__":
    app.run(debug=True)
